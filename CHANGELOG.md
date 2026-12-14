# Changelog

## 1.2.0

- **Fact check in code.** `check --source` fails a rewrite that loses or adds a number, link, email address or quotation, and warns on dropped hedges, new certainty words ("proves", "clearly"), changed negations and new names. In blind testing, the drafts a fidelity reader flagged for an added "That is not the case." line are the ones this now warns about.
- **Machine sentence shapes.** The code check now catches "not X but Y" contrasts, short questions answered at once, trailing "-ing" benefit clauses, stacked lists of three, one-line dramatic paragraphs, and summary or caveat closers, each judged against how often the writer's own samples use it. No real piece of writing in the test set (19 pieces from 4 writers) fails on it.
- **Audit mode.** `check <text>` with no samples lists every machine tell with the line it is on, without rewriting.
- **Dash hook.** An optional Claude Code hook (`scripts/dash_hook.py`) reports any em or en dash in a .md or .txt file the moment Claude writes it, outside code.
- **Learning from edits.** An AI draft next to the user's hand-edited version is now used to record what they consistently change. Samples that look AI-polished are checked before they go in.
- **Install anywhere.** The skill moved to `skills/in-my-words/`, with a Claude Code plugin marketplace, so `npx skills add` and `/plugin install` work.
- **Windows.** File patterns such as `samples/*.txt` now work in PowerShell and cmd.
- Tests run on Linux, Windows and macOS in CI. 28 tests.

## 1.1.1

- The second draft is a plain rewrite. No added glosses or summary closers, and every draft is read against the source before the code check. Based on blind lineups against held-out samples.

## 1.1.0

- No em or en dashes by default, with an automatic `scrub` command.
- Optional get-to-know-you interview and scoped lessons from corrections.
- The library location is remembered, so the user is never asked twice.

## 1.0.0

- First release: voice library, profile, code check, fidelity gate, blind lineup.
