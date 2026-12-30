---
name: exam-plan
description: >-
  Makes a dated day-by-day study plan for an Indian government exam from the exam date, real daily hours and present scores, with weekly mocks and a revision phase. Use for "study plan for SSC CGL", "90 day timetable", "how to divide subjects".
---

# exam-plan

A plan that ignores the person's life fails in week two. So look at the life first and at the subjects second.

**1. Think before you run anything**

- Ask for, or take from the message: exam date, real hours, marks per subject, a present score per subject from a mock. No mock yet: use 50 for each, say so, and add `"mock_first": true`. If enough is known for a first plan, make it now and list what you assumed.
- Count the days, the hours and the backlog yourself, from the files too. If a number the person gave differs, say so and use the right one.
- Put the hours that really exist next to what they hoped for or what the old plan needs. If it does not fit, say what to drop.
- Find the day after which time is not safe: a birth, a night-shift month, a fast, a wedding, harvest. Everything that must be learned ends before that day. What comes after is revision or a bonus, never a promise.
- A paper that must only be passed comes first until a test shows it is safe. Aim well above the pass mark, about 10 to 15 percent of the full marks more, then keep it warm with little time.
- Strong subjects get upkeep (10 to 15 percent together), not an equal part.
- Look at the exam week by itself. A night shift or a trip there needs leave or a swap, asked for now.

**2. Write `exam/plan.json` and run the tool**

```json
{ "start": "2027-01-04", "exam": "2027-04-05", "hours": 4,
  "subjects": [ { "name": "Maths", "marks": 50, "score": 35 }, { "name": "English", "marks": 50, "score": 70 } ] }
```

`score` is out of 100. Leave out what is not needed:

- `"off": ["Sun"]`: free weekdays. `"days": {"Sat": 6}`: other hours on a weekday.
- `"dates": {"2027-02-05": 0, "2027-02-10..2027-02-16": 1.5}`: single days and stretches. The last one listed wins.
- `"share": 15` on a subject: a fixed percent of the study hours, for upkeep or a paper to pass.
- `"mock_days": ["Sat"]`: put mocks on the day with the longest quiet block, best at the hour of the real exam. `"mock_hours": 3`: the paper **and** its review. Shorter days get no mock.
- `"learn_until": "2027-02-07"`: the last day for new topics. After it only revision and mocks.

```bash
python3 "<skill-folder>/scripts/plan.py" exam/plan.json
```

Subjects get hours by marks and by how low the score is, about one day a week is a mock, and without `learn_until` the last eighth of the days is revision. The last day is light.

**3. Check the result against the life, then answer**

Read the dated list as if you had to live it. Is anything on a day the person said they cannot study? Is each mock on a day that can hold it, review included? Is all new work done before the unsafe day? Change the file and run again until it is.

The answer: the honest sum of hours (before and after the unsafe day), what is dropped, the plan week by week with the hours, the mock dates, a rule for a missed day (never add it to the next one, plan again), and what to do today. Replace subject names with topics from the official syllabus, hardest marks first. No syllabus or book list at hand: ask for it, and give amounts to finish by date (chapters, pages) where the person named them.

After each mock use `/exam-mock`, update the scores and plan again from today. Do not promise a rank or a selection.

`<skill-folder>` is the folder that holds this file. Python 3.8 or newer runs the script, nothing to install. If you cannot run code here, do the same steps by hand and say that the script was not used.
