# Building the profile

`STYLE.md` is a short, evidence-backed summary of how the user writes. It saves the writer from re-reading everything, but it is a summary and never replaces the samples.

## Steps

1. **Measure.** Run `python scripts/style_tool.py stats <all sample files>` for the whole voice, and again per register when a register has at least 1,500 words. If the skill is not on disk, fetch `scripts/style_tool.py` with the harness's skill reader and save it to a temporary folder outside any skill folder. It needs only Python 3.
2. **Read a spread.** Read every sample if the library is under about 15,000 words. Otherwise read about ten, chosen across registers and dates, longest and shortest included.
3. **Write `STYLE.md`** with the sections below. Back every measured habit with a short quote (25 words or fewer) from a sample, or with a number from step 1. Remove unsupported measured claims. Keep separately labeled stated preferences and scoped corrections through every rebuild. Never count interview answers, A/B picks or lessons as measured evidence.
4. **Calibrate** (see [style-check.md](style-check.md), "Calibration"). If the check cannot tell the user's own held-out writing from the profile's idea of them, fix the profile before using it.

## Template

```markdown
# Voice: <name>
Built <date> from <n> samples, <words> words. Registers: <casual 3,100 | academic 8,400 | ...>.

## Stated preferences
- <audience or register> | <drafting decision> | <self-report, A/B, correction or tentative interpretation> | <date>

Keep these apart from measured habits. Record the actual difference selected in an A/B choice. Hard exclusions live in `ABOUT.md`. Do not copy personal facts into the profile.

## Numbers
Sentence length mean and spread, short and long sentence share, paragraph length, contractions
and first person per 1,000 words, commas per sentence, punctuation habits (dashes, semicolons,
colons, parentheses, questions, exclamations). One line each, from the stats.

## Voice
Person and stance (I, we, you, one), tone, humor, confidence versus hedging, how personal.
How they open a piece, how they close it. Quote one example of each.

## Sentences and rhythm
The usual shape, the mix of short and long, fragments, run-ons, questions, how a paragraph builds.

## Vocabulary
Words and phrases they reach for (with counts), words they avoid, formality, slang, transitions
they use and ones they never do.

## Mechanics
Contractions, capitalization, lists, numbers, spelling variants, anything unusual.

## Registers
One short paragraph per register where the habits differ: length, structure, formality.

## Signature moves
Three to six recurring moves, each with a quote.

## Never
Things that would read as not them: phrases, structures, punctuation. Include any machine
phrases that never occur in their samples.
```

Keep it under about 1,200 words. A shorter profile that is all evidence beats a long one that guesses.

**Small libraries (under 1,500 words) get tendencies, not laws.** Three short pieces cannot prove that someone never writes a sentence over 20 words or never hedges, and a profile that says so makes the writer rigid and the scorer harsh when the person's next piece breaks the "rule". Write ranges ("usually 6 to 15 words, one 25 word sentence in the longest piece"), say "tends to" and "in these samples", and put a one-line warning at the top: how many words the profile rests on and which registers are missing. Absence from a small sample is weak evidence, so describe it as unobserved. Apply the skill-wide dash default and any explicit boundaries in `ABOUT.md`. Use the code check for machine phrasing.

## Refreshing

Rebuild when the library grows by a quarter or more, when the user says the output feels off, or when a new register is added. Note the date and sample count at the top. Read [get-to-know-you.md](get-to-know-you.md) when handling corrections: reusable style guidance goes in `LESSONS.md` and applies on the next draft. At five pending lessons or the next profile refresh, merge them into `Stated preferences` with their scope and date, deduplicate and replace superseded guidance, and mark them folded only after the profile is saved. Never promote a correction to a measured habit without independent sample evidence.
