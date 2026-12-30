#!/usr/bin/env python3
"""Turn an exam date, daily hours and weak subjects into a dated study plan."""
import argparse
import datetime as dt
import json
import sys


DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


def weight(subject):
    """More marks and a lower present score both earn more hours."""
    return subject["marks"] * (1.2 - subject["score"] / 100)


def day_hours(data):
    """A function that gives the hours of a date: base, then weekday, then dates and date ranges."""
    base, days = float(data["hours"]), dict(data.get("days", {}))
    for d in data.get("off", []):
        days[d] = 0
    if set(days) - set(DAYS):
        raise ValueError("off and days take weekdays like Sun or Wed.")
    spans = []
    for key, hours in data.get("dates", {}).items():
        first, _, last = key.partition("..")
        spans.append((dt.date.fromisoformat(first), dt.date.fromisoformat(last or first), float(hours)))
        if spans[-1][0] > spans[-1][1]:
            raise ValueError(f"{key}: the first date comes first.")
    if not base > 0 or any(not 0 <= h <= 16 for h in [base, *days.values(), *(s[2] for s in spans)]):
        raise ValueError("hours must be the real hours you have in a day, up to 16.")

    def hours_on(date):
        for first, last, hours in reversed(spans):
            if first <= date <= last:
                return hours
        return float(days.get(DAYS[date.weekday()], base))
    return hours_on


def shares(subjects):
    """A fixed "share" in percent is kept, for a paper you only have to pass. The rest is split by weight."""
    fixed = sum(s.get("share", 0) for s in subjects)
    free = sum(weight(s) for s in subjects if "share" not in s)
    if any(s.get("share", 1) <= 0 for s in subjects) or fixed > 100 or (free and fixed == 100):
        raise ValueError("share is a percent above 0, and all shares together must leave room for the other subjects.")
    return {s["name"]: s["share"] / (100 if free else fixed) if "share" in s else (1 - fixed / 100) * weight(s) / free for s in subjects}


def validate(data):
    start = dt.date.fromisoformat(data["start"])
    exam = dt.date.fromisoformat(data["exam"])
    if (exam - start).days < 7:
        raise ValueError("A plan needs at least 7 days before the exam.")
    if not data["subjects"]:
        raise ValueError("Name at least one subject.")
    hours_on = day_hours(data)
    if not any(hours_on(start + dt.timedelta(days=n)) for n in range((exam - start).days - 1)):
        raise ValueError("every day is off, so there is no day left to study.")
    for s in data["subjects"]:
        if s["marks"] <= 0 or not 0 <= s["score"] <= 100:
            raise ValueError(f"{s['name']}: marks must be above 0 and score from 0 to 100.")
    return start, exam, hours_on


def build(data):
    start, exam, hours_on = validate(data)
    subjects = data["subjects"]
    total_days = (exam - start).days
    final = min(15, max(3, total_days // 8))
    if data.get("learn_until"):
        final = min(total_days, max(1, (exam - dt.date.fromisoformat(data["learn_until"])).days - 1))
    mock_days = set(data.get("mock_days", []))
    if mock_days - set(DAYS):
        raise ValueError("mock_days takes weekdays like Sun or Wed.")
    given = {s["name"]: 0.0 for s in subjects}
    share = shares(subjects)
    week = [hours_on(start + dt.timedelta(days=n)) for n in range(7)]
    full = max(hours_on(start + dt.timedelta(days=n)) for n in range(total_days - 1))
    short = data.get("mock_hours", min(full, 2))  # a day with less time than this holds no mock
    rows, study, since, mocked, owed = [], 0.0, 0, False, False
    between = max(3, 6 - week.count(0))  # study days between two mocks: about one mock a week
    for n in range(total_days):
        date = start + dt.timedelta(days=n)
        fits = hours_on(date) >= short and (not mock_days or DAYS[date.weekday()] in mock_days)
        if n == total_days - 1:
            rows.append((date, "Light", [("Papers, admit card, travel, sleep", 0)]))
            continue
        hours = hours_on(date)
        if not hours:
            rows.append((date, "Off", [("Rest", 0)]))
            continue
        if data.get("mock_first") and not mocked and hours >= short and n < total_days - final:
            mocked = True
            rows.append((date, "Mock", [("First mock, to get real scores", hours)]))
            continue
        if n >= total_days - final:
            since += 1
            rest = sum(r[1] == "Mock" for r in rows[-4:])  # a long revision phase keeps two mocks a week at most
            owed = owed or bool(mock_days) or ((total_days - n) % 3 == 0 and not (final > 15 and rest))  # every third day, or the next day that is long enough
            kind = "Mock" if owed and fits and total_days - n >= 3 and rows[-1][1] != "Mock" else "Revise"
            owed = owed and kind != "Mock"
            rows.append((date, kind, [("Full mock, then every mistake" if kind == "Mock" else "Own notes and mistake list", hours)]))
            continue
        full_mock_tomorrow = n + 1 == total_days - final and final % 3 == 0
        if (since >= between or (mock_days and since)) and fits and (mock_days or not full_mock_tomorrow):
            since = 0
            test = min(hours, data.get("mock_hours", hours))
            rows.append((date, "Mock", [("Mock or sectional, then every mistake", test)]))
            if hours - test < 0.5:
                continue
            hours -= test  # a long day holds the mock and some study
        else:
            rows.append((date, "Study", []))
            since += 1
        today = {}
        for _ in range(2):  # two blocks a day, both for the same subject when it is far behind
            study += hours / 2
            name = max(given, key=lambda s: share[s] * study - given[s])
            given[name] += hours / 2
            today[name] = today.get(name, 0) + hours / 2
        rows[-1][2].extend(today.items())
    return rows, given


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", help="JSON with start, exam, hours and subjects")
    a = ap.parse_args(argv)
    try:
        with open(a.file, encoding="utf-8") as handle:
            rows, given = build(json.load(handle))
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Cannot plan: {error}", file=sys.stderr)
        return 2
    everything = sum(h for _, _, blocks in rows for _, h in blocks)
    count = lambda kind: sum(r[1] == kind for r in rows)
    print(f"{len(rows)} days before the exam: {count('Study')} study, {count('Mock')} mock, {count('Revise')} revision, {count('Off')} off. {everything:g} hours in all.\n")
    print("Study hours by subject")
    for name, hours in sorted(given.items(), key=lambda item: -item[1]):
        print(f"  {name:22} {hours:.0f}")
    if min(given.values()) == 0:
        print("Warning: a subject got no hours. There are too few study days for this many subjects.")
    print()
    for date, kind, blocks in rows:
        text = ", ".join(name + (f" {hours:g} h" if hours else "") for name, hours in blocks)
        print(f"{date:%a %d %b %Y}  {kind:6}  {text}")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
