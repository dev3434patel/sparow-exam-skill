---
name: exam-eligible
description: >-
  Checks whether a birth date fits the age limit of an Indian government exam on the cut-off date, with relaxation, and prints the allowed birth dates. Use for "am I eligible", "age limit", "am I overage for SSC", "OBC relaxation".
---

# exam-eligible

Take the cut-off date, limits and relaxation from `exam/notice.md` or the notice. Do not use remembered limits: they differ by post and year.

```bash
python3 "<skill-folder>/scripts/eligible.py" --born 15-06-2000 --on 01-08-2026 --min 18 --max 27 --relax 0
```

- `--relax` is extra years for the user's category, as the notice prints it. Half years like `17.5` work. Ask which category applies. Do not guess it from a name.
- Ex-servicemen: many notices take the service off the age first, then allow some years. Follow the order in the notice.
- The upper limit is read as "not yet reached that age", the usual wording. Compare the two printed birth dates with the notice. If they differ, the notice wins.
- Age is one condition. Then check qualification, its cut-off date, attempts, nationality and certificates, and list what the user still has to prove.

Say "the age fits", never "you are eligible", until every condition was checked.

`<skill-folder>` is the folder that holds this file. Python 3.8 or newer runs the script, nothing to install. If you cannot run code here, do the same steps by hand and say that the script was not used.
