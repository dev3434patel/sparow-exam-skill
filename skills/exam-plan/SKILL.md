---
name: exam-plan
description: >-
  Makes a dated day-by-day study plan for an Indian government exam from the exam date, real daily hours and present scores, with weekly mocks and a revision phase. Use for "study plan for SSC CGL", "90 day timetable", "how to divide subjects".
---

# exam-plan

Ask for four things: exam date, hours the user really has on a working day, marks per subject, and a present score per subject from a mock. No mock yet? Use 50 for each, say so, and add `"mock_first": true`.

Write them to `exam/plan.json`:

```json
{ "start": "2027-01-04", "exam": "2027-04-05", "hours": 4,
  "subjects": [ { "name": "Maths", "marks": 50, "score": 35 }, { "name": "English", "marks": 50, "score": 70 } ] }
```

`score` is out of 100. Free weekdays go in as `"off": ["Sun"]`; without it every day counts, so ask. Then run:

```bash
python3 "<skill-folder>/scripts/plan.py" exam/plan.json
```

How it divides the time: a subject gets more hours for more marks and for a lower score. Every seventh day is a mock. The last eighth of the days (3 to 15) is revision and mocks only. The last day is light.

Then replace subject names with topics from the official syllabus, hardest marks first. No syllabus at hand: keep the names and ask for it. Keep the dates and hours the tool printed.

After each mock run `/exam-mock`, update the scores and plan again from today. A missed day is not added to the next one. Plan again instead.

Do not promise a rank or a selection.

`<skill-folder>` is the folder that holds this file. Python 3.8 or newer runs the script, nothing to install. If you cannot run code here, do the same steps by hand and say that the script was not used.
