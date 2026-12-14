---
name: in-my-words
description: Makes any text sound like the user actually wrote it. Learns from a pile of the user's own writing (papers, essays, emails, posts, messages, notes, the more the better), keeps it in a private voice library, then writes or rewrites anything in their voice, including AI output, drafts, replies, posts, bios, and assignments. Use whenever the user says "make this sound like me", "write this in my voice or style", "in my own words", "rewrite this so it doesn't sound like AI", "humanize this as me", or gives or points to samples of their writing to learn from, or asks to update their voice profile, or asks whether a draft sounds like them or what in it sounds like AI. Also use when the user asks to get to know them, learn their writing preferences, interview them about their voice, or remember a writing correction. Also use before drafting anything that will go out under the user's name when a voice library already exists.
metadata:
  version: "1.2.0"
---

# In My Words

AI text drifts toward one generic voice, and readers notice. This skill fixes that with the user's own writing as the ground truth: collect it, write from it the way a person who had read all of it would, and check the result against a reader that did not write it.

Samples are the primary evidence for writing habits. The profile summarizes them. Current instructions, explicit boundaries and applicable corrections take priority over historical habits. Samples alone never authorize personal claims.

## The voice library

The user's writing lives in a library, kept apart from this skill. A skill is often shared or public, and the samples are private. Never put them in a public repo, a shared skill, or an outside service without the user's say-so.

```
<library>/<voice>/
  STYLE.md      measured habits and separately labeled stated preferences
  ABOUT.md      optional interview status, permission, approved details and boundaries
  LESSONS.md    optional scoped writing corrections, pending or folded
  INDEX.md      one line per sample: file | register | words | date | note
  samples/      the user's own text, verbatim, one piece per file
```

One folder per voice (their name, or "work", "casual").

After the first library setup or profile build, follow [get-to-know-you.md](references/get-to-know-you.md) to offer an optional voice check once per voice. Finish requested writing first. Skip automated runs, urgent requests and "just write it". Never require the interview.

Remember the library so the user never has to provide its location twice. For an explicitly one-off folder or pasted samples, read those samples directly. Keep any working files in task-local scratch and leave the saved library and pointer alone. When the user names only a source draft, continue looking for their library. Resolve a persistent library in this order and use the first hit:

1. A library the user names in this message ("use my work folder").
2. The pointer file `.in-my-words` in the user's home folder. It holds one line: the path of the library root (the folder that contains the voice folders), or `remoteskill:<skill name>`. Honor a remote pointer only when the user explicitly chose remote storage for this voice.
3. Auto-find: a folder named `in-my-words-library` in their Documents or home folder, or, only with the user's explicit permission for this voice, a private companion skill in their RemoteSkill library named `<voice>-voice-library` (check `list_skills`).
4. Nothing exists yet. Do not ask. Create `in-my-words-library` in their Documents folder and say in one line where it went and that they can say "move my library to X" any time. Remote storage (a RemoteSkill companion skill) requires explicit permission for this voice, because it means their writing is stored on a remote service. Using a remote service for other skills is not permission. When the user wants a chat-only interaction, skip library creation and pointer changes.

Write or update the pointer file when you create a library (step 4), when auto-find locates one because there was no pointer (step 3), or when the user says that place is their library or asks to move it. A place named for one task is used for that task only and does not change the pointer. If the pointer names a place that is gone, fall to step 3 and rewrite it.

If the library holds more than one voice, pick the one that fits the task or the name the user used. Ask only when two voices fit equally well and the choice changes the output.

## What to do

| The user wants | Read |
|---|---|
| To add writing (pasted, files, a folder, an export) | [references/ingest.md](references/ingest.md) |
| To build or refresh the profile | [references/profile.md](references/profile.md) |
| To get acquainted, refine preferences or learn from corrections | [references/get-to-know-you.md](references/get-to-know-you.md) |
| Text written or rewritten in their voice | the next section |
| To know whether a draft sounds like them | [references/style-check.md](references/style-check.md) |
| To see what sounds like AI in a text, without a rewrite | the audit in [references/style-check.md](references/style-check.md) |

The script is `scripts/style_tool.py` inside the skill's own folder, so run it by that full path, or from the skill folder. If the skill is not on disk, fetch the file with the harness's skill reader and save it to a temporary folder outside any skill folder.

Do not stall. With no library and a pasted request, take whatever writing the user gives, even one piece, and say once that the match improves with more. Ask for samples only when there are none at all and nothing to work from. With fewer than about 1,500 words, go ahead with one line of caveat.

## Writing in the voice

The method that wins is simple: write the way a person would who has read a lot of this writer, then check the draft with someone else. Do it in this order.

1. **Load the voice.** Read `INDEX.md`, then pick the register the task calls for (casual, academic, work, social). Choose the **anchor samples**: the two to four pieces closest to the task in kind, length and formality. Read them in full. Prefer matches in audience, language, genre and polish. Then read this voice's `ABOUT.md` and `LESSONS.md` if present and apply their boundaries and pending corrections. Missing optional files never block writing. Do not start from the profile, the rules or the checks: those make a writer mechanical, and imitation of real text is what produces a human result.
2. **List the source's points.** For a rewrite, write down the source's claims as a plain list: facts, steps, hedges ("may help"), numbers, who said what, how sure it is. Then put the source text away. Writing from the list instead of from the source's sentences is what stops the source's stock phrasing ("full potential", "demands of daily life", "yield benefits") from leaking into the result. For new writing, list what the user told you plus any facts or views explicitly approved in `ABOUT.md` for this audience and purpose. For a faithful rewrite, add approved details only when the user asks for them. Never infer related details, and never use a sample as permission.
3. **Draft cold, twice.** Write two complete drafts of the whole piece. Build the first on one anchor sample's *arc*: how that piece opens, develops an idea, turns, qualifies a point, interrupts itself, and lands. Write the second plain: the points in the list's order, in the simplest sentence shapes the anchors use, with no borrowed arc. In testing, the plain draft kept the source's meaning most reliably and the built draft ranked higher on voice, so both are real candidates and the checks decide. Use fresh words. Reproduce the person's habits and how often they use them, not their sentences. Every point from the list goes in, at the length and pace their pieces of this kind run. Never squeeze it into the source's length, and never pad past what they would write. Add no sentence the list does not need: no gloss that explains a point, no line that restates one, and no summary closer unless their pieces of this kind and length end that way. Keep sentence shape inside the writer's range, with no stacked clauses or hedged connectives they do not use. A signature phrase (a favorite closer or transition) appears no more often than in their samples of the same length, and never in every candidate.
4. **Refine with the profile.** Now read `STYLE.md`, and apply its stated preferences (kept apart from measured habits) and any never-say phrases and pending lessons. Then run the code check, with `--source` for a rewrite so it also checks numbers, links, quotations, hedges and negations against the source. Fix what it shows: punctuation habits, contractions, first person, words they avoid, machine phrasing. Keep their informality and quirks when those are patterns. Do not add typos they do not make. Before the code check, for a rewrite, put the source beside each draft and cut any sentence or clause that is not on the list. Run the dash scrub on each candidate unless the user explicitly asks to keep their dashes.
5. **Check and choose.** Run [the style check](references/style-check.md): the code check, the fidelity gate, and a blind lineup that ranks the drafts against a real sample. If you're drafting on behalf of a coordinator, hand off the candidates so they can run the final checks. Otherwise deliver the highest-ranked draft that passes the code and fidelity checks.
6. **Deliver** the text, then one line: how it did and anything still off. No lecture about the process.

**Voice versus content.** A framing line, closer, rhetorical question or wry aside can carry the voice when it leaves the claims intact. Use an opinion marker or hedge only where it preserves the source's level of certainty. A story, a feeling, a number, a source or a fact they did not give you: content, which you never invent, because the text goes out under their name and a made-up detail becomes their claim. Do not strengthen or soften what the source says either: "research suggests" is not "research shows".

## Rules and why

- **Samples are verbatim and only the user's own.** Never edit them. Never add AI-written text to the library, because a profile trained on machine text teaches the machine voice. An edited draft contributes only wording the user confirms they wrote and agrees to save, tagged `edited-from-draft`; any surviving generated passage stays out.
- **No em or en dashes, automatically.** Apply this default regardless of the samples. After the last edit of every candidate, run `style_tool.py scrub <draft>` (it is safe to run every time), and the code check fails any draft that still has one. The only exception is a user who explicitly asks to keep their dashes: skip the scrub and pass `--allow-dashes` for the current task. Save a standing preference in `ABOUT.md` only if the user asks to remember it. Other punctuation habits (semicolons, exclamation marks, parentheses) follow the samples.
- **Machine phrasing and machine shapes are tells.** Phrases like "delve", "it is important to note", "plays a crucial role", "moreover", and shapes like "It's not X. It's Y.", "The result? ...", ", allowing teams to...", and a tidy "In short" closer mark text as written by a model. The code check flags them unless the writer's own samples use them about as often.
- **Do not copy their sentences.** Reuse how they write, in new words. A run of six or more words lifted straight from a sample fails the code check, because recycled lines are a tell too.
- **Only the task's own limits count.** Enforce a word limit when the user or the assignment gives one. Otherwise there is no required length; match the pace of their pieces.
- **A tests or fixtures folder beside the skill is never the user's voice.** Only the library is.
- **Do not impersonate other people.** Build a voice only from the user's own writing, or writing the owner has agreed to share.
- **Do not promise to beat AI detectors.** This skill matches voice. Whether a school or workplace allows AI assistance is the user's call, and they are responsible for following its rules.
