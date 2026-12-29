---
name: exam-attempt
description: >-
  Works out when guessing pays under negative marking and how many questions to attempt for a target score. Use for "should I guess", "negative marking", "how many questions to attempt", "safe score".
---

# exam-attempt

```bash
python3 "<skill-folder>/scripts/attempt.py" --right 2 --wrong 0.5 --options 4 --questions 100 --target 140 --accuracy 80
```

Marks come from the notice, accuracy from the user's own mocks. `--wrong` is a positive number.

Turn the output into two rules the user can remember in the hall, for example: "Two options ruled out: mark it. Nothing ruled out: leave it."

Be honest about what it shows. A guess with a small plus is an average over many guesses, and one paper can go the other way. If the target needs more questions than the paper has, say that accuracy is the work, not speed.

Past cut-offs come only from the recruiting body's own result notices, with the year. Never invent a "safe score".

`<skill-folder>` is the folder that holds this file. Python 3.8 or newer runs the script, nothing to install. If you cannot run code here, do the same steps by hand and say that the script was not used.
