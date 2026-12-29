# Guess or leave: `exam-attempt`

When a guess pays under negative marking.

![Guess or leave: a question and the result](../images/exam-attempt.png)

## Use it when

- You lose marks to wild guesses.
- You leave too many questions.
- You have a target and want a number of attempts.
- The marking changed from last year.

## Say this

> 2 marks right, 0.5 off for wrong. Should I guess?

> One third off, 4 options. Is a blind guess worth it?

> I want 65 at 85% accuracy. How many questions?

## Have ready

Marks for right and wrong, number of options, and your accuracy in mocks.

## You get

- How sure you must be to mark an answer.
- How many questions your target needs.
- Two rules short enough for the hall.

## It will not

- Invent a "safe score".
- Promise that averages hold in one paper.

## The tool inside

[`attempt.py`](../../skills/exam-attempt/scripts/attempt.py) does the exact part, so sums and dates are calculated, not guessed. It runs without the internet and also works alone:

```bash
python3 skills/exam-attempt/scripts/attempt.py --help
```

[Download this skill](../../downloads/exam-attempt.zip) · [Setup](../setup.md) · [All skills](../../README.md#the-skills)
