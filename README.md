# In My Words

**Make anything an AI writes sound like you wrote it.**

In My Words is an [Agent Skill](https://agentskills.io) that learns your voice from your own writing, then writes or rewrites any text in it. Feed it papers, essays, emails, posts, messages, notes, anything you have written. The more the better. It keeps them in a private library, builds a profile of how you write, and checks every draft for both meaning and voice before you see it.

Plain AI text has a look: even rhythm, safe transitions, "it is important to note", a tidy closing line nobody asked for. This skill replaces that with your sentence lengths, your openers, your favorite words, your punctuation, and your habit of getting to the point (or not).

## Table of contents

- [How it works](#how-it-works)
- [Install](#install)
- [Use it](#use-it)
- [Your voice library](#your-voice-library)
- [The style check](#the-style-check)
- [What is in the box](#whats-in-the-box)
- [Tests and results](#tests-and-results)
- [Privacy and responsible use](#privacy-and-responsible-use)
- [Limits](#limits)
- [Contributing](#contributing)
- [License](#license)

## How it works

1. **Collect.** You hand over your writing: pasted text, files (txt, md, docx, pdf), a folder, or an export. The skill cleans out what is not yours (quoted replies, signatures, references, code), stores each piece verbatim, and tags it by register: casual, academic, work, and so on.
2. **Measure and profile.** A small script counts what can be counted (sentence length and spread, contractions, first person, punctuation, favorite words). The agent reads a spread of your samples and writes a short `STYLE.md`, where every claim is backed by a number or a quote from your own text.
3. **Write.** For any task, the agent first reads the two to four real samples closest to the job, lists the facts it has to keep, then drafts two complete versions, each built on the shape of a different sample of yours. Only then does it apply the profile and the code check. For a rewrite it keeps every claim and every hedge. For new writing it uses only what you gave it, and it never invents experiences, quotes or numbers for you.
4. **Check and choose.** Code checks catch dashes, word limits, machine phrases and lines copied from your samples. A fresh reader with no samples checks that the meaning matches the source exactly. Another fresh reader ranks the drafts blind against a real sample of yours. The best ranked draft that passes both gates is the one you get.

Your samples are the truth. The profile is only a summary, so the agent reads real samples every time and does not rely on the summary alone.

## Install

The skill is a folder with a `SKILL.md`. Put it wherever your agent loads skills from.

**Claude Code**

```bash
git clone https://github.com/sachdevaethan5-prog/in-my-words-skill ~/.claude/skills/in-my-words
```

**Claude.ai and the Claude desktop app**

Download this repository as a zip and upload it as a custom skill (Settings, then the Skills section).

**RemoteSkill**

Add the repository link with your RemoteSkill `add_skills` tool, or from its dashboard:
`https://github.com/sachdevaethan5-prog/in-my-words-skill`

**Other agents that read `SKILL.md` skills** (Codex, Cursor, Gemini CLI and similar)

Copy the folder into that agent's skills directory.

It needs Python 3 for the measuring script (standard library only, nothing to install). Without Python the skill still works; you lose the code checks.

## Use it

Just say what you want. The skill triggers on phrases like these:

- "Here are 12 of my papers. Learn my writing style." (starts a library)
- "Rewrite this in my voice." (paste any AI output)
- "Write a reply to this email, in my words."
- "Draft my discussion post on chapter 4, the way I'd write it."
- "Does this sound like me?" (checks a draft against your samples)
- "Add these to my writing samples." (grows the library and refreshes the profile)
- "Get to know how I write." (an optional, skippable voice interview)

A session looks like this:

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

You are not asked where your writing is every time. The skill remembers it in a one-line pointer file (`.in-my-words` in your home folder). The first time, it creates an `in-my-words-library` folder in your Documents and tells you where. A private RemoteSkill companion skill is used only if you explicitly choose remote storage for that voice. Say "use my work folder" or "move my library to X" any time to change it. A folder you name for one task only is used for that task and does not move your library. You can keep several voices, such as `work` and `casual`.

Rules the skill follows with your library:

- Samples are never edited. Your typos and quirks are part of your voice.
- Only text you wrote goes in. AI drafts are never added. Wording you confirm you wrote while editing a draft can go in, tagged `edited-from-draft`.
- Nothing from the library is sent anywhere or published without your say-so.

How much do you need? More is better. A few hundred words gives a rough match, and a few thousand words of the kind of writing you want help with gives a much better one.

## The style check

A draft can fail by sounding wrong or by saying the wrong thing, so those are checked by different readers. No reader grades text it wrote.

| Layer | What it does |
|---|---|
| Code check | Fails the draft on any em or en dash (always off unless you explicitly ask to keep yours), a word count outside the task's limits, six or more words in a row copied from one of your samples, or three or more machine phrases ("delve", "moreover", "plays a crucial role") that neither you nor the source use. Warns where rhythm, contractions, first person or punctuation drift more than 35 percent from your samples. |
| Fidelity gate | A fresh reader with the source but none of your samples lists anything the draft drops, adds, or states with more or less certainty than the source. A draft passes only if all three lists are empty. Nothing that fails is ever delivered. |
| Blind lineup | A fresh reader with your other samples ranks the passing drafts against one real sample of yours, unlabeled and shuffled, and says which look machine made. The top ranked draft wins. If the reader spots it as machine made, it is revised on wording and rhythm only and re-checked, at most twice. |

Calibration keeps the reader honest. When a profile is built from a large enough library, one of your real samples is held out and run through the lineup (it should rank at or near the top) next to a plain AI paragraph on a similar topic (it should rank last). If the reader cannot tell them apart, the profile is fixed before it is used.

You can run the code check yourself:

```bash
python scripts/style_tool.py stats my-samples/*.txt
python scripts/style_tool.py check draft.md --samples my-samples/*.txt --source source.txt
python scripts/style_tool.py scrub draft.md
```

## What's in the box

```
in-my-words-skill/
  SKILL.md                    when to trigger, the library, the writing workflow, the rules
  references/
    ingest.md                 adding and cleaning samples
    profile.md                building STYLE.md
    style-check.md            code check, fidelity gate, blind lineup, calibration
    get-to-know-you.md        the optional voice interview and learning from corrections
  scripts/style_tool.py       measures style, runs the code checks, scrubs dashes (stdlib only)
  tests/                      unit tests and fictional writers used for testing
```

## Tests and results

The script has 20 unit tests, covering dash handling, copied runs, machine phrases, curly apostrophes, possessives, small libraries and file patterns on Windows.

The skill was also tested end to end with blind judges, who ranked shuffled, unlabeled rewrites by how likely each was the writer's own:

- **Three small fictional writers (about 350 to 600 words of samples each):** a plain "rewrite this in their voice" baseline beat earlier versions of the skill every time. Those versions squeezed rewrites to the source's length and kept the source's stock phrasing. The workflow above (samples first, two drafts, one built on a sample's arc and one plain, blind ranking) was rebuilt to fix that.
- **One real writer (academic samples, with pieces held out that no writer saw):** an early version scored 9 against 8 for the baseline. A later version lost 3 of 4 blind lineups to the baseline; readers flagged a reused summary closer and over-built sentences. The current version adds the rules against both and won all 4 lineups on two new sources, with the baseline second. The fidelity reader passed every plain draft and marked each built draft "minor" for one added framing line, which the fidelity gate exists to catch and cut before delivery.

These are small tests: two sources and two readers per round. Treat them as a good sign, not proof, and trust your own read.

Run the unit tests with:

```bash
python -m unittest discover tests
```

## Privacy and responsible use

- Your samples stay in your library. The skill never uploads or publishes them without your say-so. This repository holds no personal writing: the files in `tests/fixtures` are fictional writers made for testing.
- Build a voice only from your own writing, or writing its author has agreed to share. This skill is not for impersonating other people.
- It matches voice. It does not promise to get past AI detectors, and that is not its aim. Whether AI help is allowed in your school or workplace is your call and your responsibility.
- It will not invent facts about you. A rewrite keeps only the source's claims, and new writing uses only what you gave it or approved.

## Limits

- Voice comes from samples. With very few, the match is rough, and the agent says so.
- A voice is learned per register. A library of formal essays will not teach a casual text-message voice, so add some of each kind you want.
- The readers are models too. Calibration helps, but your own read is the final check.
- A faithful rewrite cannot add your stories or opinions, so it will always sound a little less personal than something you wrote from scratch.
- The measuring script is tuned for English text.

## Contributing

Issues and pull requests are welcome. Keep `SKILL.md` short and put detail in `references/`. Add a unit test with any change to `scripts/style_tool.py`, and do not add real people's writing to the repository.

## License

[MIT](LICENSE)
