import datetime as dt
import importlib.util
import io
import pathlib
import re
import struct
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout

ROOT = pathlib.Path(__file__).resolve().parent.parent


def tool(skill, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "skills" / skill / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


eligible, formcheck = tool("exam-eligible", "eligible"), tool("exam-form", "formcheck")
attempt, plan = tool("exam-attempt", "attempt"), tool("exam-plan", "plan")
mock, typing_score = tool("exam-mock", "mock"), tool("exam-typing", "typing_score")
D = dt.date


def quiet(call, *args):
    with redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()):
        return call(*args), out.getvalue()


class Eligible(unittest.TestCase):
    def test_window_matches_the_usual_notice_wording(self):
        self.assertEqual(eligible.window(D(2026, 8, 1), 18, 27), (D(1999, 8, 2), D(2008, 8, 1)))

    def test_boundary_days(self):
        base = ["--on", "01-08-2026", "--min", "18", "--max", "27", "--born"]
        for born, code in (("01-08-1999", 1), ("02-08-1999", 0), ("01-08-2008", 0), ("02-08-2008", 1)):
            self.assertEqual(quiet(eligible.main, base + [born])[0], code, born)

    def test_relaxation_and_age(self):
        self.assertEqual(eligible.window(D(2026, 8, 1), 18, 27, 3)[0], D(1996, 8, 2))
        self.assertEqual(eligible.age_on(D(2000, 1, 31), D(2026, 3, 1)), (26, 1, 1))
        self.assertEqual(eligible.age_on(D(2004, 2, 29), D(2026, 2, 28)), (21, 11, 30))


    def test_29_february_and_half_years(self):
        for on in (D(2028, 2, 29), D(2026, 2, 28), D(2027, 3, 1)):
            first, last = eligible.window(on, 18, 27)
            for n in range(-3, 4):
                young, old = last + dt.timedelta(days=n), first + dt.timedelta(days=n)
                self.assertEqual(eligible.age_on(young, on)[0] >= 18, young <= last, (on, young))
                self.assertEqual(eligible.age_on(old, on)[0] < 27, old >= first, (on, old))
        self.assertEqual(eligible.window(D(2027, 1, 1), 17.5, 21), (D(2006, 1, 2), D(2009, 7, 1)))
        self.assertEqual(quiet(eligible.main, "--born 01-07-2009 --on 01-01-2027 --min 17.5 --max 21".split())[0], 0)


class Form(unittest.TestCase):
    png = b"\x89PNG\r\n\x1a\n" + b"\0\0\0\rIHDR" + struct.pack(">II", 200, 230)
    jpg = b"\xff\xd8\xff\xe0\0\x04ab\xff\xc0\0\x0b\x08" + struct.pack(">HH", 230, 200) + b"\0" * 6

    def test_reads_sizes(self):
        self.assertEqual(formcheck.image_info(self.png), ("PNG", 200, 230))
        self.assertEqual(formcheck.image_info(self.jpg), ("JPEG", 200, 230))

    def test_rejects_other_files(self):
        for bad in (b"%PDF-1.7", b"\xff\xd8\xff\xda\0\x04ab"):
            with self.assertRaises(ValueError):
                formcheck.image_info(bad)

    def test_damage_and_turned_photo(self):
        whole = b"\xff\xd8\xff\xda\0\x04ab....\xff\xd9"
        self.assertEqual(formcheck.damage(whole), [])
        self.assertIn("too early", formcheck.damage(whole[:-2])[0])
        for value, faults in ((1, 0), (6, 1)):
            exif = b"Exif\0\0MM\0*\0\0\0\x08\0\x01" + struct.pack(">HHIHH", 0x0112, 3, 1, value, 0)
            self.assertEqual(len(formcheck.damage(b"\xff\xd8\xff\xe1\0\x22" + exif + whole[2:])), faults)

    def test_limits(self):
        rows = formcheck.check(60 * 1024, ("JPEG", 200, 230), kb=(20, 50), px=(200, 230), ratio=(3.5, 4.5))
        self.assertEqual([r[0] for r in rows], [False, True, False])


class Attempt(unittest.TestCase):
    def test_guessing(self):
        self.assertAlmostEqual(attempt.guess_value(4, 1, 0.25), 0.0625)
        self.assertAlmostEqual(attempt.guess_value(4, 2, 2 / 3), 0)
        self.assertLess(attempt.guess_value(4, 1, 0.5), 0)
        self.assertAlmostEqual(attempt.break_even(2, 0.5), 0.2)

    def test_fractions_and_shares(self):
        text = quiet(attempt.main, "--right 1 --wrong 1/3".split())[1]
        self.assertIn("+0.000  no gain", text)
        self.assertIn("no gain", quiet(attempt.main, "--right 1 --wrong 0.33".split())[1])
        with self.assertRaises(SystemExit):
            quiet(attempt.main, "--right 1 --wrong 0.25 --accuracy 0.8 --target 50".split())

    def test_out_of_reach_says_what_is_needed(self):
        code, text = quiet(attempt.main, "--right 2 --wrong 0.5 --questions 100 --target 150 --accuracy 78".split())
        self.assertEqual(code, 0)
        self.assertIn("need 80% right", text)

    def test_needed(self):
        self.assertEqual(attempt.needed(140, 0.8, 2, 0.5), 94)  # 1.5 marks each
        self.assertIsNone(attempt.needed(10, 0.1, 1, 0.25))


class Plan(unittest.TestCase):
    data = {"start": "2027-01-01", "exam": "2027-04-01", "hours": 4, "subjects": [
        {"name": "Maths", "marks": 50, "score": 30}, {"name": "English", "marks": 50, "score": 80},
        {"name": "GK", "marks": 50, "score": 50}]}

    def test_every_day_once_and_weak_first(self):
        rows, given = plan.build(self.data)
        self.assertEqual([r[0] for r in rows], [D(2027, 1, 1) + dt.timedelta(days=i) for i in range(90)])
        self.assertGreater(given["Maths"], given["GK"])
        self.assertGreater(given["GK"], given["English"])
        self.assertGreater(given["English"], 0)
        self.assertTrue(all(sum(h for _, h in r[2]) == 4 for r in rows[:-1]))

    def test_days_off_first_mock_and_no_double_mock(self):
        rows, _ = plan.build({**self.data, "off": ["Sun"], "mock_first": True})
        self.assertEqual(rows[0][1], "Mock")
        self.assertTrue(all(r[1] == "Off" for r in rows[:-1] if r[0].weekday() == 6))
        for length in range(20, 130):
            days = plan.build({**self.data, "exam": str(D(2027, 1, 1) + dt.timedelta(days=length))})[0]
            self.assertFalse(any(a[1] == b[1] == "Mock" for a, b in zip(days, days[1:])), length)

    def test_two_subjects_get_their_share(self):
        two = [{"name": "Maths", "marks": 50, "score": 35}, {"name": "English", "marks": 50, "score": 70}]
        given = plan.build({**self.data, "subjects": two})[1]
        self.assertAlmostEqual(given["Maths"] / sum(given.values()), 0.63, delta=0.02)

    def test_few_study_days(self):
        rows, given = plan.build({**self.data, "off": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]})
        self.assertGreater(min(given.values()), 0)
        kinds = [r[1] for r in plan.build({**self.data, "off": ["Sun"]})[0]]
        mocks = [i for i, k in enumerate(kinds) if k == "Mock"]
        gaps = [b - a for a, b in zip(mocks, mocks[1:])]
        self.assertLessEqual(max(gaps), 8)
        with self.assertRaises(ValueError):
            plan.build({**self.data, "off": list(plan.DAYS)})

    def test_real_life_hours(self):
        data = {**self.data, "days": {"Sat": 6, "Sun": 0}, "dates": {"2027-02-05": 0, "2027-02-08..2027-02-14": 1.5}, "mock_first": True}
        rows = {r[0]: (r[1], sum(h for _, h in r[2])) for r in plan.build(data)[0]}
        self.assertEqual(rows[D(2027, 2, 5)], ("Off", 0))
        self.assertEqual(rows[D(2027, 2, 6)][1], 6)
        self.assertEqual(rows[D(2027, 2, 9)], ("Study", 1.5))
        self.assertEqual(rows[D(2027, 2, 14)][1], 1.5)
        self.assertEqual(rows[D(2027, 2, 21)][0], "Off")
        for change in ({"dates": {"2027-02-09..2027-02-01": 1}}, {"days": {"Sat": 20}}, {"dates": {"2027-01-01..2027-04-01": 0}}):
            with self.assertRaises(ValueError):
                plan.build({**self.data, **change})

    def test_revision_still_has_mocks_in_a_busy_week(self):
        busy = {**self.data, "days": {d: 1 for d in plan.DAYS[:5]}, "mock_hours": 3}
        self.assertGreaterEqual(sum(r[1] == "Mock" for r in plan.build(busy)[0][-12:]), 1)

    def test_mock_day_and_last_learning_day(self):
        rows = plan.build({**self.data, "mock_days": ["Sat"], "learn_until": "2027-02-07"})[0]
        mocks = [r[0] for r in rows if r[1] == "Mock"]
        self.assertTrue(all(d.weekday() == 5 for d in mocks))
        self.assertGreaterEqual(len(mocks), 11)
        self.assertEqual(max(r[0] for r in rows if r[1] == "Study"), D(2027, 2, 7))
        long = [r[1] for r in plan.build({**self.data, "learn_until": "2027-02-07"})[0]][40:]
        self.assertLessEqual(long.count("Mock"), 14)
        self.assertGreaterEqual(long.count("Mock"), 5)

    def test_long_day_holds_mock_and_study(self):
        rows = plan.build({**self.data, "days": {"Sat": 5}, "mock_days": ["Sat"], "mock_hours": 2})[0]
        saturday = next(r for r in rows if r[1] == "Mock" and r[0].weekday() == 5)
        self.assertEqual((saturday[2][0][1], sum(h for _, h in saturday[2])), (2, 5))

    def test_fixed_share_for_a_paper_to_pass(self):
        subjects = [*self.data["subjects"], {"name": "Pass paper", "marks": 300, "score": 20, "share": 10}]
        given = plan.build({**self.data, "subjects": subjects})[1]
        self.assertAlmostEqual(given["Pass paper"] / sum(given.values()), 0.1, delta=0.02)

    def test_bad_input(self):
        for change in ({"off": ["Funday"]}, {"exam": "2027-01-03"}, {"hours": 0}, {"subjects": []}):
            with self.assertRaises(ValueError):
                plan.build({**self.data, **change})


class Mock(unittest.TestCase):
    def test_summary(self):
        text = ("subject,topic,result,marks,negative,seconds,reason\n"
                "Maths,Ratio,wrong,2,0.5,90,careless\nMaths,Ratio,right,2,0.5,40,\nGK,Polity,skipped,2,0.5,,\n")
        s = mock.summary(mock.load(io.StringIO(text)))
        self.assertEqual((s["score"], s["full"], s["accuracy"], s["negative"]), (1.5, 6, 0.5, 0.5))
        self.assertEqual(s["reasons"], [("careless", 2.5)])
        self.assertEqual(s["topics"][0][0], ("Maths", "Ratio"))

    def test_subjects_missing_topics_and_an_older_mock(self):
        head = "subject,topic,result,marks,negative,seconds\n"
        s = mock.summary(mock.load(io.StringIO(head + "Maths,,wrong,2,0.5,\nMaths,,right,2,0.5,\nMaths,Ratio,skipped,2,0.5,\n")))
        self.assertEqual((s["subjects"]["maths"][1:], s["no_topic"], s["cost"], s["open"]), ([1, 1, 1, 1.5], 2, 2.5, 2))
        self.assertEqual([t[0][1] for t in s["topics"]], ["Ratio"])
        file = str(ROOT / "examples/mock.csv")
        self.assertIn("change +0 marks", quiet(mock.main, [file, "--before", file])[1])

    def test_minus_and_letter_case(self):
        text = "subject,topic,result,marks,negative,seconds\nMaths,Ratio,wrong,2,-0.5,\nmaths,ratio ,skipped,2,-0.5,\n"
        s = mock.summary(mock.load(io.StringIO(text)))
        self.assertEqual((s["score"], s["topics"]), (-0.5, [(("Maths", "Ratio"), 2, 4.5)]))

    def test_bad_row_names_its_line(self):
        with self.assertRaisesRegex(ValueError, "Line 2"):
            mock.load(io.StringIO("subject,topic,result,marks,negative,seconds\nA,B,maybe,1,0,1\n"))


class Typing(unittest.TestCase):
    def kinds(self, passage, typed, **options):
        s = typing_score.score(passage, typed, 1, **options)
        return s["full"], s["half"], s["attempted"]

    def test_each_kind(self):
        text = "The quick brown fox, runs home today"
        self.assertEqual(self.kinds(text, text), (0, 0, 7))
        self.assertEqual(self.kinds(text, "The quick fox, runs home today"), (1, 0, 7))
        self.assertEqual(self.kinds(text, "The quick big brown fox, runs home today"), (1, 0, 7))
        self.assertEqual(self.kinds(text, "The quack brown fox, runs home today"), (1, 0, 7))
        self.assertEqual(self.kinds(text, "The quick brown fox runs home today"), (0, 1, 7))
        self.assertEqual(self.kinds(text, "the quick brown fox, runs home today"), (0, 1, 7))
        self.assertEqual(self.kinds(text, "The quickbrown fox, runs home today"), (0, 1, 7))
        self.assertEqual(self.kinds(text, "The brown quick fox, runs home today"), (0, 1, 7))

    def test_mark_inside_a_word_is_part_of_it(self):
        self.assertEqual(self.kinds("on its bank", "on it's bank"), (1, 0, 3))
        self.assertEqual(self.kinds("pay 10.5 now", "pay 105 now"), (1, 0, 3))

    def test_same_key_other_sign(self):
        for a, b in (("he said \u201cit\u2019s\u201d", "he said \"it's\""), ("यह सच है।", "यह सच है|"), ("a\u200d b", "a b"), ("x \u2013 y", "x - y")):
            self.assertEqual(self.kinds(a, b)[:2], (0, 0), a)

    def test_joined_with_a_capital_and_wide_gap(self):
        self.assertEqual(self.kinds("In to town", "into town"), (0, 2, 3))
        self.assertEqual(self.kinds("one two three", "one  two three"), (0, 1, 3))

    def test_much_more_typed_than_asked(self):
        self.assertEqual(self.kinds("a b", "x " * 150)[0], 150)

    def test_long_passage(self):
        words = [f"word{i * 7919 % 9973}" for i in range(1200)]
        typed = [w for i, w in enumerate(words) if i % 40]
        self.assertEqual(self.kinds(" ".join(words), " ".join(typed) + " end")[0], 31)

    def test_untyped_end_is_free_and_strict_mode_is_not(self):
        self.assertEqual(self.kinds("one two three four", "one two"), (0, 0, 2))
        self.assertEqual(self.kinds("one, two", "one two", half=()), (1, 0, 2))

    def test_hindi_and_numbers(self):
        self.assertEqual(self.kinds("भारत एक देश है।", "भारत एक दश है"), (1, 1, 4))
        s = typing_score.score("abcd " * 100, "abcd " * 100, 2)
        self.assertAlmostEqual(s["gross"], 49.9)
        self.assertEqual(s["net"], s["gross"])


class Files(unittest.TestCase):
    def test_every_skill_has_matching_frontmatter(self):
        folders = sorted((ROOT / "skills").iterdir())
        self.assertEqual(len(folders), 7)
        for folder in folders:
            text = (folder / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith(f"---\nname: {folder.name}\ndescription: >-\n  "), folder.name)
            for script in folder.glob("scripts/*.py"):
                self.assertIn(script.name, text)

    def test_examples_run(self):
        self.assertIn("Maths", quiet(plan.main, [str(ROOT / "examples/plan.json")])[1])
        self.assertEqual(quiet(mock.main, [str(ROOT / "examples/mock.csv")])[0], 0)
        names = [str(ROOT / "examples" / f) for f in ("passage.txt", "typed.txt")]
        self.assertIn("Full mistakes 1", quiet(typing_score.main, names + ["--minutes", "1"])[1])

    def test_downloads_match_the_skills(self):
        spec = importlib.util.spec_from_file_location("build", ROOT / "tools/build.py")
        build = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(build)
        for folder in sorted((ROOT / "skills").iterdir()):
            zipped = zipfile.ZipFile(ROOT / "downloads" / f"{folder.name}.zip")
            fresh = zipfile.ZipFile(io.BytesIO(build.pack(folder)))
            self.assertEqual({n: zipped.read(n) for n in zipped.namelist()}, {n: fresh.read(n) for n in fresh.namelist()}, folder.name)
            self.assertIn(f"{folder.name}/SKILL.md", zipped.namelist())

    def test_links_in_the_pages_exist(self):
        for page in [ROOT / "README.md", *(ROOT / "docs").rglob("*.md")]:
            text = page.read_text(encoding="utf-8")
            for link in re.findall(r"\]\(([^)#\s]+)[^)]*\)|(?:src|href)=\"([^\"#]+)", text):
                link = link[0] or link[1]
                if "://" not in link:
                    self.assertTrue((page.parent / link).exists(), f"{page.name}: {link}")


if __name__ == "__main__":
    unittest.main()
