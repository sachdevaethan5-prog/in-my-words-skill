# Adding writing to the library

More is better. About 5,000 words gives a usable profile and 20,000 or more a strong one, spread over the kinds of writing the user wants help with. There is no upper limit: the profile is built from measurements plus a spread of samples, so a large library does not have to be read in full each time.

## What to accept

Anything the user wrote: papers, essays, discussion posts, emails, work updates, social posts, chat or text messages, journals, notes, cover letters, reviews. Take pasted text, files (txt, md, docx, pdf, html), a folder, or an export (mail, chat, a blog). Ask which pieces were co-written or heavily edited by someone else and leave those out unless the user says they are fine.

## Clean it first

Samples must be only the user's words, as plain UTF-8 text:

- Convert docx, pdf and html to plain text with whatever the harness offers (a file reader, `pdftotext`, `python-docx`). Check the result reads right: rejoin hard-wrapped lines, restore ligature glyphs (the single characters for fi and ff), and drop running page headers and page numbers.
- One file may hold several pieces. Split at titles, headings or repeated header blocks. If the paragraph breaks were lost, find the boundaries from the content and say what you did.
- Strip what is not theirs: bibliographies and reference lists, block quotes from sources, code, signatures, legal footers, quoted reply chains, headers, and the teacher's or recipient's text.
- Keep their own quirks: their punctuation, spelling habits, line breaks, even typos. Do not tidy, fix or reword anything. The mess is part of the voice.
- In emails, drop the header lines (From, To, Subject, dates). Keep the greeting and sign-off words the user wrote themselves ("Sam, thanks for the draft", "Happy to talk Thursday"), because openers and closers are part of a voice. Drop the name block and any legal footer.
- If you cannot tell whether the user wrote a piece (no author line in a mixed dump), ask. When you cannot ask, leave it out and say so in your report. A sample from the wrong person is worse than a missing one.
- Leave out text under about 40 words unless it is a message batch or a short writing exercise the user did for this skill.
- Writing produced in the interview follows [get-to-know-you.md](get-to-know-you.md): save only with permission, keep each response verbatim, and exclude prompts, interview answers, A/B options and generated reflections. Put `elicited` in the index note.
- Put `edited-from-draft` in the index note for wording the user confirms they wrote while revising a draft and agrees to save. Exclude any surviving generated passage. If authorship cannot be separated, leave the piece out.
- Be wary of recent, very polished pieces. If a piece reads like it already went through an AI tool (stock phrases, even rhythm, tidy closers), ask, or run `style_tool.py check <file>` with no samples and leave it out if it fails. Training on AI-polished text teaches the machine voice.
- An AI draft next to the version the user rewrote by hand is the most useful evidence there is, because it shows exactly what they cut, add and change. Save only the user's version as a sample (tagged `edited-from-draft`), and record what they consistently changed as lessons in `LESSONS.md` (for example "cuts every opening sentence that restates the question").
- Batch only pieces with the same register, language and origin.
- Drop exact duplicates.

## Store it

1. Create `<voice>/samples/` if it is missing. Write one piece per file, named `NN-register-slug.txt` (for example `07-academic-urban-parks.txt`). Short messages go together in batch files by register, such as `msgs-casual-01.txt`, with a blank line between messages.
2. Tag each file with a register: `casual`, `academic` (course papers, essays and discussion posts), `work`, `social`, `creative`, or one the user names. Ask only if you cannot tell.
3. Add one line per file to `INDEX.md`: `file | register | word count | date written, or "unknown" | note`. Count words with `scripts/style_tool.py stats <file>`; the first line of its output is `words:`. A date is nice to have (a voice drifts over years) but never worth stalling for.
4. Only when the user explicitly chose remote storage for this voice, in a RemoteSkill library, write each file with `write_skill_file` (about 1 MiB a file, 512 files a skill). A piece over the limit is split into parts. In a folder, write the files directly.
5. Copy, never move. The user's original files stay exactly where they are.
6. Report what was added: files, words per register, and the library total.

## After adding

If the total grew by a quarter or more since the profile was built, or there is no profile, offer to rebuild it ([profile.md](profile.md)). During an interview, hold the offer until the interview is done. Say what kinds of writing are still thin: a library of essays alone will not teach a casual voice.
