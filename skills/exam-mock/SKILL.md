---
name: exam-mock
description: >-
  Analyses a mock test question by question: score, marks lost to negative marking, reasons for wrong answers and the topics to fix first. Use for "analyse my mock", "why is my score stuck", "which topics are weak".
---

# exam-mock

A mock is worth more after it than during it. Make `exam/mock.csv`, one row per question:

`subject,topic,result,marks,negative,seconds,reason`

- `result`: right, wrong or skipped.
- `reason`, for wrong answers: `concept` (did not know), `careless` (knew it), `time` (rushed) or `guess`. Ask the user. Do not choose for them. If they are missing, give the score first, then ask.

The user can give a scorecard, a screenshot or a list. If time per question is missing, leave `seconds` empty.

```bash
python3 "<skill-folder>/scripts/mock.py" exam/mock.csv
```

Then give at most three actions for this week, each tied to a line of the output. `concept` needs study, `careless` needs a checking habit, `time` needs sectional tests, `guess` needs `/exam-attempt`. Topics marked "thin evidence" have under three questions: watch them, do not rebuild the plan around them.

Compare with older files in `exam/` only when the pattern of the paper is the same.

`<skill-folder>` is the folder that holds this file. Python 3.8 or newer runs the script, nothing to install. If you cannot run code here, do the same steps by hand and say that the script was not used.
