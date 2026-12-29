# Photo and signature: `exam-form`

Fix the file before the form rejects it.

![Photo and signature: a question and the result](../images/exam-form.png)

## Use it when

- The upload fails and the form does not say why.
- A PNG was renamed to .jpg.
- A signature is under the lowest size.
- You want the document list ready.

## Say this

> Make my photo and signature fit this form.

> Signature must be 10 to 20 KB, mine is 8.

> Why does the form reject my photo?

## Have ready

The photo, the signature on white paper, and the limits from the notice.

## You get

- PASS or FIX for format, size, pixels and shape.
- A resized copy. The original stays.
- A list of documents to keep ready.

## It will not

- Change your face, skin or background.
- Create a signature.

## The tool inside

[`formcheck.py`](../../skills/exam-form/scripts/formcheck.py) does the exact part, so sums and dates are calculated, not guessed. It runs without the internet and also works alone:

```bash
python3 skills/exam-form/scripts/formcheck.py --help
```

[Download this skill](../../downloads/exam-form.zip) · [Setup](../setup.md) · [All skills](../../README.md#the-skills)
