# Setup

Choose your app. Each way takes about two minutes, and you need it once.

| App | Best way | Where it lands |
| --- | --- | --- |
| [ChatGPT](#chatgpt) | Upload a ZIP, or Codex with one command | Your ChatGPT skills, or `~/.agents/skills` |
| [Google Antigravity](#google-antigravity) | One command | `~/.gemini/config/skills` |
| [Claude app](#claude-app) | Upload a ZIP | Your Claude skills |
| [Claude Code](#claude-code) | Two lines | A plugin |

## One command for all of them

If you have [Node.js](https://nodejs.org) 22.20 or newer, this installs every skill for Codex, Antigravity and Claude Code:

```bash
npx skills add dev3434patel/sparow-exam-skill -g -a codex -a antigravity -a claude-code --skill '*'
```

Leave out `-g` to install into the open project only. Add `--skill exam-attempt` in place of `'*'` for a single one.

## ChatGPT

**In the ChatGPT app**

1. Download the ZIP of the skill you want from [`downloads`](../downloads). Do not unpack it.
2. Open **Plugins** in the sidebar, then the **Skills** tab.
3. Choose **Add**, then **Upload from your computer**, and pick the ZIP. ChatGPT scans it first.
4. In a new chat, type `@` and choose the skill, or just ask.

No Skills tab? Not every plan and workspace has it yet. In a work account an admin may have to allow uploads. Use Codex, or open the skill's `SKILL.md`, and paste its text into the instructions of a ChatGPT Project. Pasted text works without the exact tools.

**In Codex** (desktop app, terminal, editor)

Use the command above, or copy the folders to `~/.agents/skills`. Type `$` and the name of a skill, or `/skills` for the list.

Official page: [Build skills](https://learn.chatgpt.com/docs/build-skills)

## Google Antigravity

Use the command above. Without Node.js, copy the folders:

```bash
git clone https://github.com/dev3434patel/sparow-exam-skill.git
mkdir -p ~/.gemini/config/skills
cp -r sparow-exam-skill/skills/* ~/.gemini/config/skills/
```

On Windows the folder is `%USERPROFILE%\.gemini\config\skills`. For one project only, use `.agents/skills` inside it.

Start a new conversation. Ask in your own words, or type `/exam-attempt`.

Official page: [Antigravity skills](https://antigravity.google/docs/skills)

## Claude app

1. Open **Settings**, then **Capabilities**, and turn on **Code execution and file creation**.
2. Download the ZIP of the skill you want from [`downloads`](../downloads). Do not unpack it.
3. Open **Customize**, then **Skills**. Choose **+**, **Create skill**, **Upload a skill**, and pick the ZIP. In newer versions, look under **Plugins**, then **Add**.
4. Ask in your own words.

Official page: [Using skills](https://support.claude.com/en/articles/12512180)

## Claude Code

```
/plugin marketplace add dev3434patel/sparow-exam-skill
/plugin install sparow-exam-skill@sparow-exam-skill
```

## Check that it works

Ask:

> 2 marks for right, 0.5 off for wrong, 4 options. Should I guess?

The answer should follow the steps on the skill's [guide page](../README.md#the-skills).

| Problem | Try this |
| --- | --- |
| The skill does not start | Name it: "Use exam-attempt". Start a new chat after installing. |
| "Python not found" | Install [Python](https://www.python.org/downloads/) 3.8 or newer. Nothing else is needed. In the ChatGPT and Claude apps the tools run on their side. |
| The ZIP is refused | Upload one skill at a time, and do not unpack and zip it again. |
| An old version answers | Remove the old folder or skill first, then add the new one. |

## Update and remove

`npx skills update` brings new versions. `npx skills remove exam-attempt` removes one. In the apps, delete the skill where you added it.
