# In My Words

**Make anything an AI writes sound like you wrote it, without putting words in your mouth.**

[![tests](https://github.com/sachdevaethan5-prog/in-my-words-skill/actions/workflows/tests.yml/badge.svg)](https://github.com/sachdevaethan5-prog/in-my-words-skill/actions/workflows/tests.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

```bash
npx skills add sachdevaethan5-prog/in-my-words-skill
```

In My Words is an [Agent Skill](https://agentskills.io) that learns your voice from your own writing, then writes or rewrites any text in it. Feed it papers, essays, emails, posts, messages, notes, anything you have written. The more the better. It keeps them in a private library, and it checks every draft twice before you see it: once by code and once by a fresh reader who never saw your samples.

A humanizer takes the AI out of a text. In My Words puts you into it, and refuses to make things up about you while doing it.

## Before and after

This is a real run on Maya, one of the fictional writers in [`tests/fixtures`](tests/fixtures/maya). Her samples are casual, short sentences, parentheses, and "honestly".

**The AI paragraph:**

> Sleep plays a crucial role in overall health and academic performance. In today's fast-paced world, students often sacrifice rest in pursuit of success; however, research consistently shows that adequate sleep enhances memory, concentration, and emotional well-being. Moreover, a consistent sleep schedule can foster better decision-making and reduce stress. It is important to note that even small improvements, such as going to bed thirty minutes earlier, can yield significant benefits. By prioritizing sleep, individuals can unlock their full potential and navigate the demands of daily life more effectively.

**Plain "rewrite this in her voice" with no skill:**

> Okay so sleep. I used to treat it like the first thing to cut when things got busy. Everyone does, right? [...] You make better calls and you're less stressed (I learned this the hard way during finals). [...] Small thing, but it matters. Honestly, if you want to do your best at school and keep up with everything else, sleep is the part that makes the rest possible, I think.

It sounds like her, but a blind fidelity reader failed it: it **invents two personal experiences**, drops the research and the health claim, and turns "can help" into "helps". "Small thing, but it matters" and "the part that makes ... possible, I think" are **lifted from her samples**. The code check flags both.

**With In My Words** (after one revision round, as the skill's check step prescribes):

> Okay, sleep. Turns out it's a big deal, for your health and for your grades. Students cut it all the time to get ahead. I get why. But the research keeps landing in the same place: enough sleep means better memory, better focus and a better mood. Going to bed at the same time every night can help you make better calls and stress less too. And it doesn't have to be some huge change. Going to bed thirty minutes earlier can make a real difference. Thirty minutes! So yeah. Sleep more, and you can get more out of yourself and handle everything else better. Not exciting, I know. Still worth it.

Same reader: nothing invented, no meaning changed. Every claim and hedge from the source is still there, in her rhythm.

The honest part: a blind voice reader still ranked the no-skill version higher on voice, because invented stories are what make Maya sound like Maya. In My Words will not buy voice with made-up facts. If you want your stories in a piece, tell it the story, or approve details once in the voice interview, and it uses them.

## Table of contents

- [How it works](#how-it-works)
- [Install](#install)
- [Use it](#use-it)
- [Your voice library](#your-voice-library)
- [The checks](#the-checks)
- [Never write a dash again](#never-write-a-dash-again)
- [How it compares](#how-it-compares)
- [Tests and results](#tests-and-results)
- [Privacy and responsible use](#privacy-and-responsible-use)
- [Limits](#limits)
- [Contributing](#contributing)

## How it works

1. **Collect.** You hand over your writing: pasted text, files (txt, md, docx, pdf), a folder, or an export. The skill cleans out what is not yours (quoted replies, signatures, references, code), stores each piece verbatim, and tags it by register: casual, academic, work, and so on. It skips pieces that already look AI-polished, and it learns most from an AI draft next to the version you rewrote by hand.
2. **Measure and profile.** A small script counts what can be counted (sentence length and spread, contractions, first person, punctuation, favorite words). The agent reads a spread of your samples and writes a short `STYLE.md`, where every claim is backed by a number or a quote from your own text.
3. **Write.** For any task, the agent first reads the two to four real samples closest to the job, lists the facts it has to keep, then puts the source away and drafts twice: once on the shape of one of your pieces, once plain. Only then does it apply the profile.
4. **Check and choose.** Code catches dashes, machine phrases, machine sentence shapes, lines copied from your samples, and lost or added numbers, links and quotes. A fresh reader with no samples checks the meaning. Another fresh reader ranks the drafts blind against a real piece of yours. You get the best ranked draft that passes both gates.

Your samples are the truth. The profile is only a summary, so the agent reads real samples every time.

## Install

**Any agent, with the [skills CLI](https://github.com/vercel-labs/skills)** (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more):

```bash
npx skills add sachdevaethan5-prog/in-my-words-skill
```

**Claude Code, as a plugin:**

```text
/plugin marketplace add sachdevaethan5-prog/in-my-words-skill
/plugin install in-my-words@in-my-words
```

**Claude.ai and the Claude desktop app:** download the repository as a zip, zip the `skills/in-my-words` folder on its own, and upload that in Settings, under Skills.

**RemoteSkill:** add `https://github.com/sachdevaethan5-prog/in-my-words-skill` with `add_skills` or from the dashboard.

**By hand:** copy the `skills/in-my-words` folder into your agent's skills folder (for Claude Code, `~/.claude/skills/in-my-words`).

It needs Python 3 for the checks (standard library only, nothing to install). Without Python the skill still writes in your voice, but the code checks are skipped.

## Use it

Just say what you want:

- "Here are 12 of my papers. Learn my writing style." (starts a library)
- "Rewrite this in my voice." (paste any AI output)
- "Write a reply to this email, in my words."
- "Draft my discussion post on chapter 4, the way I'd write it."
- "Does this sound like me?" (checks a draft against your samples)
- "What in this sounds like AI? Don't rewrite it." (an audit: every tell, quoted, with the smallest fix)
- "Add these to my writing samples." (grows the library and refreshes the profile)
- "Get to know how I write." (an optional, skippable voice interview)

```
You:    Here is a folder of my essays. Add them to my voice and rewrite the
        paragraph below so it sounds like me.
Agent:  Added 9 files, 11,200 words (academic 8,400, casual 2,800).
        Library: Documents/in-my-words-library (say "move my library" to change it).
        [your paragraph, in your voice]
        Ranked first in a blind lineup against one of your own essays.
        Fidelity check passed. Code check passed.
```

## Your voice library

Your writing is kept in a library, separate from the skill, because skills get shared and your writing is private.

```
<library>/<voice>/
  STYLE.md      the profile built from your samples
  ABOUT.md      optional: interview status, approved details, boundaries
  LESSONS.md    optional: corrections you gave, scoped and dated
  INDEX.md      one line per sample: file, register, words, date
  samples/      your writing, verbatim, one piece per file
```

You are never asked where your writing is twice. The skill remembers it in a one-line pointer file (`.in-my-words` in your home folder). The first time, it creates `in-my-words-library` in your Documents and tells you where. Say "move my library to X" any time. You can keep several voices, such as `work` and `casual`. A private RemoteSkill companion skill is used only if you explicitly choose remote storage.

- Samples are never edited. Your typos and quirks are part of your voice.
- Only text you wrote goes in. AI drafts are never added.
- Nothing from the library is sent anywhere or published without your say-so.

How much do you need? More is better. A few hundred words gives a rough match, and a few thousand words of the kind of writing you want help with gives a much better one.

## The checks

A draft can fail by sounding wrong or by saying the wrong thing, so those are checked by different readers. No reader grades text it wrote.

| Layer | What it catches |
|---|---|
| Code check | Any em or en dash. Six or more words copied from one of your samples. Three or more **machine tells** you do not use yourself: phrases ("delve", "moreover", "plays a crucial role") and sentence shapes ("It's not X. It's Y.", "The result? ...", ", allowing teams to...", stacked lists of three, one-line dramatic paragraphs, a tidy "In short" closer). A shape you use about as often in your own samples is yours and is left alone. |
| Fact check (code) | For a rewrite: a number, link, email address or quotation the draft loses or adds ("three" still counts as "3"). Warnings for a dropped hedge ("may help" became "helps"), new certainty words ("proves", "clearly"), changed negations, and names the source does not have. |
| Fidelity gate | A fresh reader with the source and none of your samples lists anything the draft drops, adds, or states with more or less certainty. Nothing that fails is delivered. |
| Blind lineup | A fresh reader with your other samples ranks the drafts against one real piece of yours, unlabeled and shuffled, and says which look machine made. The top ranked draft wins. It is revised on wording and rhythm at most twice. |

Run the code checks yourself:

```bash
python skills/in-my-words/scripts/style_tool.py stats my-samples/*.txt
python skills/in-my-words/scripts/style_tool.py check draft.md --samples my-samples/*.txt --source source.txt
python skills/in-my-words/scripts/style_tool.py check any-text.md        # audit only, no samples needed
python skills/in-my-words/scripts/style_tool.py scrub draft.md          # dashes out, in place
```

## Never write a dash again

Em and en dashes are the most recognizable sign of machine text, so In My Words never writes them, whatever your samples show. Every draft is scrubbed and the check fails if one is left. Only if you explicitly ask to keep your dashes does it allow them.

To enforce it everywhere in Claude Code, not just inside this skill, add the optional hook. After Claude writes or edits any `.md` or `.txt` file, it reports any dash outside code, and Claude fixes it on the spot. Add this to `~/.claude/settings.json`, with the full path to the script:

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write|Edit|MultiEdit",
        "hooks": [{ "type": "command", "command": "python \"/path/to/in-my-words/scripts/dash_hook.py\"" }]
      }
    ]
  }
}
```

## How it compares

| | In My Words | Humanizers (blader/humanizer and similar) | Other voice skills |
|---|---|---|---|
| Learns your voice from many samples, kept in a reusable library | Yes | One pasted sample | Yes |
| Remembers where your writing is | Yes, never asks twice | No library | Usually asks or needs setup |
| Machine phrases and sentence shapes caught by code | Yes, judged against your own habits | Listed for the model to avoid | Some, in code |
| Numbers, links and quotes checked by code | Yes | Some | Some |
| Meaning checked by a separate reader that never saw your samples | Yes | No | No |
| Drafts ranked blind against a real piece of yours | Yes | No | No |
| Fails text copied from your own samples | Yes | No | Some |
| Never invents your experiences | Enforced by the fidelity gate | Says it may add facts | Varies |

## Tests and results

There are 28 unit tests, run in CI on Linux, Windows and macOS. One of them is a false-alarm gate: every real piece by the fictional writers, checked against that writer's other pieces, must not fail on machine tells. The same check run on 7 pieces of real academic writing by one person found 0 failures, while the generic AI paragraph above fails with 6 tells.

Blind end-to-end tests, where fresh readers rank shuffled, unlabeled drafts against held-out writing:

- **Small fictional writers (about 350 to 600 words of samples each):** a plain "rewrite this in their voice" prompt often wins on voice, as in the example above, mostly by inventing details and borrowing lines. In the run above, that win failed the fidelity gate.
- **One real writer (academic samples, held-out pieces no writer saw):** version 1.1.0 lost 3 of 4 lineups to the baseline. Readers flagged a reused summary closer and over-built sentences. Version 1.1.1 added rules against both and won all 4 lineups on two new sources, with the baseline second. The drafts the fidelity reader marked "minor" for one added "not" line are the ones the 1.2.0 fact check now warns about.

These are small tests: a few sources and two readers per round. Treat them as a good sign, not proof, and trust your own read.

```bash
python -m unittest discover tests
```

## Privacy and responsible use

- Your samples stay in your library. The skill never uploads or publishes them without your say-so. This repository holds no personal writing: `tests/fixtures` holds fictional writers made for testing.
- Build a voice only from your own writing, or writing its author has agreed to share. This skill is not for impersonating other people.
- It matches voice. It does not promise to get past AI detectors, and that is not its aim. Whether AI help is allowed in your school or workplace is your call and your responsibility.
- It will not invent facts about you. A rewrite keeps only the source's claims, and new writing uses only what you gave it or approved.

## Limits

- Voice comes from samples. With very few, the match is rough, and the agent says so.
- A voice is learned per register. Formal essays will not teach a casual text-message voice, so add some of each kind you want.
- A faithful rewrite cannot add your stories or opinions, so it will sound a little less personal than something you wrote from scratch. Give it the story and it will use it.
- The readers are models too. Your own read is the final check.
- The checks are tuned for English.

## Contributing

Issues and pull requests are welcome. Keep `SKILL.md` short and put detail in `references/`. Add a unit test with any change to the scripts, keep the false-alarm gate passing, and do not add real people's writing to the repository. See the [CHANGELOG](CHANGELOG.md).

## License

[MIT](LICENSE)
