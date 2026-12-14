# Style check

A draft can fail in two different ways: it can sound wrong, or it can say the wrong thing. Those are checked separately, by different readers, because a reader who knows the source reads voice more kindly and a reader who does not cannot judge fidelity.

Before anything else, check every draft by hand against the voice's `ABOUT.md` (never-mention and never-say lists), pending lessons and the current instructions. Reject prohibited wording and implications even if the script passes. Do not send private material to any reader on another provider or an outside service without the user's permission.

Four steps. The code checks run first. Use a fresh reader for fidelity and another for voice when the harness supports it. A delegated writer can return the drafts and lists of permitted reviewer inputs to its coordinator to run those checks. If no fresh reader or session is available, do a separate manual pass for fidelity, compare drafts against comparable samples, and report that both reviews were self-checked. Apply the same fidelity standard and report the review only as it was performed.

## 1. Code check

```
python scripts/style_tool.py check <draft.md> --samples <sample files> [--source <source text>] [--min N] [--max N]
```

Pass the samples of the draft's register, one path each (the tool matches runs against each sample separately). Pass `--source` for a rewrite, so wording that comes from the source is not blamed on the writer. It exits 1 on:

- any em or en dash (the default is none, whatever the samples show; run `python scripts/style_tool.py scrub <draft>` first, and use `--allow-dashes` only for a user who explicitly asked to keep theirs)
- a word count outside limits the task gave (it has no default limits)
- six or more words in a row copied from one sample, unless that wording occurs in the rewrite source
- three or more machine tells that neither the samples nor the source account for. A tell is a phrase ("delve", "moreover", "plays a crucial role") or a sentence shape: a "not X but Y" contrast, a short question answered at once ("The result? ..."), a trailing "-ing" benefit clause (", allowing..."), stacked lists of three, a one-line dramatic paragraph, or a summary or caveat closer ("In short", "Overall", "Keep in mind"). A shape the writer uses about as often in their samples is theirs and is not counted, and a closer counts only if fewer than a third of their pieces end that way.
- with `--source`: a number, link, email address or quotation of the source that the draft loses, or a number or link the draft adds. Spelled numbers count ("three" keeps "3").

With `--source` it also warns when the draft has fewer hedges than the source ("may" became a plain claim), certainty words the source lacks ("proves", "clearly"), more or fewer negations (a new "That is not the case." is usually an added claim), or capitalized names the source does not have. Treat each of those as a question for the fidelity gate, and cut what the source does not support.

It warns, without failing, on one or two machine tells, on shorter runs borrowed from a sample, and on metrics that drift more than 35 percent from the samples. With under 1,500 sample words it stops warning metric by metric and says the numbers are rough.

**Audit only.** When the user asks what sounds like AI in a text and does not want a rewrite, run `check <text>` with no `--samples` (add their samples if a library exists). Quote each flagged line, name the tell, and suggest the smallest fix. Do not rewrite unless asked.

## 2. Fidelity gate (a fresh reader, no samples)

Give a fresh subagent the source (or the user's notes for new writing), the drafts, and a separate short list of approved facts from `ABOUT.md` that are relevant to this audience and purpose (empty for a faithful rewrite unless the user asked for additions). It reads no samples. Ask:

> Compare each draft with the source. List (1) every point in the source that the draft leaves out, (2) every claim, number, name, source, experience or opinion in the draft that neither the source nor the supplied list of approved additions supports, including implied ones, and (3) every place the draft is more or less certain than the source ("may help" became "helps", "suggests" became "shows", a hedge dropped or added). Decide per draft: PASS only if all three lists are empty. Rhetorical framing, an aside, or a closing line that adds no claim is not an addition. Change no files.

A draft that fails goes back for a fix, and the fix restores the source's meaning exactly. Nothing that fails the gate is ever delivered as the answer. Claims need support from the current task, the source or an approved addition from `ABOUT.md`. Samples, preferences and lessons never authorize a claim by themselves: a writer's past life stays in the samples.

## 3. Blind lineup (a fresh reader, no source)

This is the step that decides. An absolute score is easy to inflate (in testing, an internal 8 out of 10 sat beside blind judges ranking the same text last), so the draft is judged against alternatives.

Build a lineup: the drafts that passed steps 1 and 2, plus one **real sample** of the same kind and about the same length, unlabeled and shuffled. Give a fresh subagent the library's other samples (not the decoy), `STYLE.md`, the lineup, and a brief with the relevant never-say list and scoped corrections (flag violations apart from the voice score; do not include approved personal facts or the full `ABOUT.md`). With no separate reader, follow the fallback above. If there is no suitable real sample for a lineup, skip the lineup and say so. Never invent a reference sample, ranking or score.

> One person wrote the reference texts. The lineup holds several texts: some were written by this person and some were not. You do not know which. Rank them from most to least likely to be this person's own writing. For each, score 0, 1 or 2 on voice, vocabulary, rhythm, organization and no_filler (2 only if you can quote the line that earns it for voice and for rhythm). Say which text or texts you think are machine-made and why, and how confident you are. Quote phrases that look lifted from the references and any generic or AI-sounding phrase. Fixes may be about wording, rhythm and structure only: never add a story, detail, number or claim. Change no files.

Then:

- **Pick the top-ranked draft.** If drafts tie, take the one with fewer flagged phrases.
- **If the reader picks the best draft out as machine-made with medium or high confidence,** revise it using the reasons about wording, rhythm and structure. Ignore reasons that ask for stories or specifics the task forbids you to invent: that is the honest cost of rewriting someone else's facts. Re-run steps 1 to 3 on the revised draft against the previous winner, and keep whichever the reader ranks higher. Revise at most twice.
- **Never ship an unchecked edit.** Anything changed after the last lineup is checked again or discarded.

## 4. Deliver

Ship the winner. Say its result in one line: where it ranked, the fidelity result, and anything the reader still flagged.

If no draft clears every step (small libraries often cannot reach the top rank), ship the best draft that passed the fidelity gate and the code check, and say plainly what is still off. If every draft fails the fidelity gate, fix fidelity first and ship the closest voice match that passes it. Never trade the source's meaning for a better voice score.

## Calibration

Calibrate when a profile is built, and whenever results seem too easy. It tells you whether the reader and the profile can separate the person from a generic text.

**Libraries of 1,500 words or more (about four or more pieces):**

1. **Reserve first.** Pick one real sample before anything is measured or read for the profile, and keep it away from the profile builder (a separate subagent builds the profile from the rest, or you do it without opening the reserved file).
2. Run step 3 with the reserved piece as a "draft" among the remaining samples, using the profile built without it. Task line: "These are all by the person except any machine-made text; there is no source." It should rank at or near the top and score 8 or more. Much lower means the profile or the reader's inputs are off, so fix the profile first. Do not tune the profile on what the reader said about the reserved piece and then call the new score proof: it is now in the profile, so a rise only shows the fix took. The first number is the honest one.
3. Put the reserved piece back and rebuild the final profile from everything.
4. Run the lineup with a plain generic AI paragraph on a similar topic as the "draft". It should rank last and score 5 or less. If it scores 7 or more, the reader is too lenient, so tighten the quote requirement.

**Smaller libraries:** holding a sample out would gut the profile. Do only step 4 (use a plain generic paragraph separate from the current rewrite source) and write "held-out check skipped, library too small" in `STYLE.md`. Tell the user the match is rough and what to add.

Record the scores at the top of `STYLE.md`. Calibration scores are not revision rounds.
