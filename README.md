<p align="center"><img src="docs/images/hero.png" alt="Sparow Exam Skill. Seven skills for Indian government exams. Works with ChatGPT, Google Antigravity and Claude." width="100%"></p>

<p align="center">
<a href="docs/setup.md"><b>Setup</b></a> ·
<a href="#which-one-do-i-need"><b>Which one?</b></a> ·
<a href="#the-skills"><b>The skills</b></a> ·
<a href="downloads"><b>Downloads</b></a> ·
<a href="#tested"><b>Tested</b></a>
</p>

# Sparow Exam Skill

Seven skills for SSC, banking, railways and state exams in India, from the official notice to the last mock. They work in ChatGPT, Google Antigravity and Claude.

**The notice always wins.** No age limit, cut-off or photo size is built in, because they change every year. You give the notice, the skills do the work.

<img src="docs/images/steps.png" alt="Start with the notice, prepare form, plan and practice, learn from each mock." width="100%">

## Get started

| Your app | Do this |
| --- | --- |
| **ChatGPT** | [Download a ZIP](downloads), then Plugins, Skills, Add, Upload from your computer |
| **Google Antigravity**, **Codex** | Run the command below |
| **Claude app** | [Download a ZIP](downloads), then Customize, Skills, Upload a skill |
| **Claude Code** | `/plugin marketplace add dev3434patel/sparow-exam-skill`<br>`/plugin install sparow-exam-skill@sparow-exam-skill` |

```bash
npx skills add dev3434patel/sparow-exam-skill
```

The [setup guide](docs/setup.md) has every step, also without Node.js, and help if something does not start. No key and no sign-up are needed for the skills.

## Which one do I need?

| Your situation | Skill |
| --- | --- |
| A new notification is out | [`/exam-notice`](docs/skills/exam-notice.md) |
| Does my age fit? | [`/exam-eligible`](docs/skills/exam-eligible.md) |
| The form rejects my photo or signature | [`/exam-form`](docs/skills/exam-form.md) |
| I need a plan that fits my real hours | [`/exam-plan`](docs/skills/exam-plan.md) |
| Should I guess or leave it? | [`/exam-attempt`](docs/skills/exam-attempt.md) |
| My mock score is stuck | [`/exam-mock`](docs/skills/exam-mock.md) |
| I have a typing test | [`/exam-typing`](docs/skills/exam-typing.md) |

You do not have to remember names. Say what happened, and the right one starts.

## The skills

Select a picture for its guide: when to use it, what to say, what you get.

<table>
<tr>
<td width="50%" valign="top"><a href="docs/skills/exam-notice.md"><img src="docs/images/exam-notice.png" alt="Read the notice. The official PDF on one page, each fact with its page number."></a></td>
<td width="50%" valign="top"><a href="docs/skills/exam-eligible.md"><img src="docs/images/exam-eligible.png" alt="Age check. Your age on the cut-off date, to the day."></a></td>
</tr>
<tr>
<td width="50%" valign="top"><a href="docs/skills/exam-form.md"><img src="docs/images/exam-form.png" alt="Photo and signature. Fix the file before the form rejects it."></a></td>
<td width="50%" valign="top"><a href="docs/skills/exam-plan.md"><img src="docs/images/exam-plan.png" alt="Study plan. More hours where the marks are."></a></td>
</tr>
<tr>
<td width="50%" valign="top"><a href="docs/skills/exam-attempt.md"><img src="docs/images/exam-attempt.png" alt="Guess or leave. When a guess pays under negative marking."></a></td>
<td width="50%" valign="top"><a href="docs/skills/exam-mock.md"><img src="docs/images/exam-mock.png" alt="Mock analysis. See where the marks went, by reason and topic."></a></td>
</tr>
<tr>
<td width="50%" valign="top"><a href="docs/skills/exam-typing.md"><img src="docs/images/exam-typing.png" alt="Typing test. Full and half mistakes, in English, Hindi or any script."></a></td>
</tr>
</table>

## Good to know

**Your data.** The tools read files on the machine they run on and never use the internet. What you paste or upload in a chat goes to the maker of that app, as always.

**Limits.** The skills do not log in, fill or submit a form, pay a fee, change your face or create a signature. They do not predict a cut-off, a rank or a selection. A typing result is practice, not an official one. This project is not connected with any recruiting body.

## Tested

| What | How | Result |
| --- | --- | --- |
| Tools | 6,300 random cases, each compared with a second calculation | all agree |
| Hard cases | 26 real-life requests with traps, answered in one reply | **99.3%** of the points, no skill under 95% |
| The same cases without a skill | same model, same files | 92.3% of the points |
| Choosing the right skill | 91 questions for both Sparow packs, also ones that fit no skill | all right |
| Loading | Read by Codex and installed into the Antigravity and Claude Code folders | no errors |

The hard cases, their scoring lists and the scores come from separate AI testers. They did not see how the skills work and did not know which answer used one. Skills that fell short were improved and tested again with new cases, and the table shows each case's latest score. On the plainest sums a good model does as well alone; the gain is largest where a careful order of steps matters.

These are results on the test cases of 30 December 2026, not a promise for every question. The app you use, and its model, change the wording and sometimes the quality.

```bash
python3 -m unittest discover -s tests
```

Found a wrong answer? [Open an issue](https://github.com/dev3434patel/sparow-exam-skill/issues) with the question and what you expected. Leave private details out.

## Author

[Dev Patel](https://github.com/dev3434patel). Also the maker of [SparowTyping](https://sparowtyping.com), free typing practice in English and Indian languages.

Free to use and change under the [MIT License](LICENSE).
