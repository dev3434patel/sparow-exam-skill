---
name: exam-typing
description: >-
  Scores a typing test passage in English, Hindi or any script with full and half mistakes, error percent, WPM and key depressions per hour. Use for "check my typing test", "SSC CHSL typing mistakes", "KDPH", "Hindi typing test result".
---

# exam-typing

Save the passage and what the user typed as two text files.

```bash
python3 "<skill-folder>/scripts/typing_score.py" passage.txt typed.txt --minutes 10
```

- Full mistake: a word left out, added or wrong. Half mistake: punctuation, spacing, capitals, two neighbouring words swapped. One skipped word counts once, not for every word after it. A mark inside a word is part of it: `it's` for `its` is a wrong word. Curly and straight quotes count as the same key, so does `|` for the Hindi full stop.
- Rules differ. If the notice counts a half kind as full, pass it: `--full capitals,punctuation`.
- Error percent = (full + half / 2) / passage words attempted. Gross WPM = characters / 5 / minutes. Net WPM = gross less mistakes a minute. If the notice uses another formula, calculate with that one and say so.
- The passage left untyped at the end is not a mistake here. Some tests ask for the full passage. Check the notice.

Hindi must be Unicode in both files. Text in a Kruti Dev font looks like Latin letters and has to be converted first. Key depressions are counted from the letters on the page, so the real number of keys depends on the layout. Say this for Hindi.

Show the three most frequent kinds of mistake and one drill for each. If the error percent is near or over the limit, work out how much speed can be given up for care and still pass, and give that pace as the target. This is practice, not an official result.

The user can practise in the browser, free, at https://sparowtyping.com.

`<skill-folder>` is the folder that holds this file. Python 3.8 or newer runs the script, nothing to install. If you cannot run code here, do the same steps by hand and say that the script was not used.
