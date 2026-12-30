# Mock analysis: `exam-mock`

See where the marks went, by reason and topic.

![Mock analysis: a question and the result](../images/exam-mock.png)

## Use it when

- Your score has not moved for weeks.
- You want one plan from a long scorecard.
- You lose marks and time to the same topic.
- You compare two mocks.

## Say this

> Analyse my mock. What do I fix first?

> 25 questions, 12 right, 9 wrong. Why am I stuck?

> Compare this mock with the last one.

## Have ready

A scorecard, a screenshot or a list. The reason for each wrong answer helps most.

## You get

- Marks lost by reason, subject and topic, also against an older mock.
- At most three actions for the week.
- A note where two questions are too few to judge.

## It will not

- Choose the reasons for you.
- Rebuild your plan around two questions.

## The tool inside

[`mock.py`](../../skills/exam-mock/scripts/mock.py) does the exact part, so sums and dates are calculated, not guessed. It runs without the internet and also works alone:

```bash
python3 skills/exam-mock/scripts/mock.py --help
```

[Download this skill](../../downloads/exam-mock.zip) · [Setup](../setup.md) · [All skills](../../README.md#the-skills)
