---
name: exam-attempt
description: >-
  Works out when guessing pays under negative marking and how many questions to attempt for a target score. Use for "should I guess", "negative marking", "how many questions to attempt", "safe score".
---

# exam-attempt

```bash
python3 "<skill-folder>/scripts/attempt.py" --right 2 --wrong 0.5 --options 4 --questions 100 --target 140 --accuracy 80
```

Marks come from the notice, accuracy from the user's own mocks. `--wrong` can be `0.5` or `1/3`, `--accuracy` is in percent.

Say the break-even point as a percent ("worth it when you are more than 20% sure") and the average gain for each number of options left. Then turn the output into two rules the user can remember in the hall, for example: "Two options ruled out: mark it. Nothing ruled out: leave it."

Some papers take marks for a blank, or disqualify for too many blanks. Then say in numbers how many blanks your advice leaves and what they cost: 94 marked out of 120 leaves 26 blank. A rule about blanks beats every other rule here.

A fixed line to pass changes the advice. Above the line on sure answers alone, a blind guess can only drag the person under it: stop there. Below it, a guess is worth its risk. Count only questions the person really knows with the accuracy from mocks, a 50-50 guess counts as half.

Be honest about what it shows. A guess with a small plus is an average over many guesses, and one paper can go the other way. If the target needs more questions than the paper has, say that accuracy is the work, not speed.

Past cut-offs come only from the recruiting body's own result notices, with the year. Never invent a "safe score".

`<skill-folder>` is the folder that holds this file. Python 3.8 or newer runs the script, nothing to install. If you cannot run code here, do the same steps by hand and say that the script was not used.
