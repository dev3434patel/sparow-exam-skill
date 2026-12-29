# Age check: `exam-eligible`

Your age on the cut-off date, to the day.

![Age check: a question and the result](../images/exam-eligible.png)

## Use it when

- You are close to the upper limit.
- A relaxation applies to your category.
- You compare exams with different cut-off dates.
- You want to know until which year you can try.

## Say this

> Born 14 March 1997, OBC. Does my age fit?

> General, born 2 January 2000. Am I overage?

> Until which exam year can I try?

## Have ready

Birth date, category, and the limits from the notice.

## You get

- Your age in years, months and days.
- The first and last birth date allowed.
- What else you have to prove.

## It will not

- Use remembered age limits.
- Say "eligible" when only the age was checked.

## The tool inside

[`eligible.py`](../../skills/exam-eligible/scripts/eligible.py) does the exact part, so sums and dates are calculated, not guessed. It runs without the internet and also works alone:

```bash
python3 skills/exam-eligible/scripts/eligible.py --help
```

[Download this skill](../../downloads/exam-eligible.zip) · [Setup](../setup.md) · [All skills](../../README.md#the-skills)
