"""Measure writing style and check a draft against a writer's samples. Standard library only.

  python style_tool.py stats FILE [FILE ...]
      Numbers for the samples: length, rhythm, punctuation, openers, signature words.
  python style_tool.py check DRAFT --samples FILE [FILE ...] [--min N] [--max N]
      Compares the draft to the samples. Exit 1 on a hard problem (em or en dash by default,
      word count outside limits, copied wording, or several machine phrases). Metric drift is a warning.

  python style_tool.py scrub DRAFT [--out FILE]
      Rewrites em and en dashes as commas (or 'to' between numbers). Idempotent. In place unless --out.

Counts are done by code so a model never has to eyeball them.
"""
import argparse
import glob
import re
import statistics
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

DASHES = "\u2014\u2013"  # em and en dash, written as escapes so this file holds none
# n't, 're, 've, 'll, 'd, 'm always; 's only after words where it means "is" or "has" or "us", so possessives ("the team's") do not count
CONTRACTION = re.compile(r"\b\w+n't\b|\b\w+'(?:re|ve|ll|d|m)\b|\b(?:it|that|there|here|what|who|he|she|how|where|when|why|let)'s\b", re.I)
STOP = set("""a an the and or but if then so of to in on at for from by with as is are was were be been being it its this that
these those i me my we our you your he she they them his her their not no do does did have has had will would can could should
may might just about into than too very more most also there here what which who whom when where why how all any each some such
out up down over under again""".split())
# Phrases that read as machine-made. A phrase only counts against a draft when the samples never use it.
AI_PHRASES = [
    "delve", "tapestry", "testament to", "it's important to note", "it is important to note", "it is worth noting",
    "in today's", "in the realm of", "navigate the", "ever-evolving", "landscape", "leverag", "underscore", "pivotal",
    "multifaceted", "game-changer", "game changer", "seamless", "robust", "plays a crucial role", "plays a vital role",
    "in conclusion", "furthermore", "moreover", "not only", "a myriad of", "embark", "unlock the",
    "let's dive", "dive into", "at the end of the day", "in summary",
]


def norm(text):
    """Word and PDF text carries curly quotes and ligatures (fi, ff) that would hide contractions and words."""
    text = unicodedata.normalize("NFKC", text)
    return text.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')


def read(paths):
    return norm("\n\n".join(Path(p).read_text(encoding="utf-8", errors="replace") for p in paths))


def words(text):
    return re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", text)


def sentences(text):
    flat = re.sub(r"\s+", " ", text)
    return [s.strip() for s in re.split(r"(?<=[.!?])[\"')\]]*\s+(?=[A-Z0-9\"'(\[])", flat) if len(words(s)) > 0]


def measure(text):
    w = words(text)
    n = max(len(w), 1)
    sents = sentences(text)
    lens = [len(words(s)) for s in sents] or [0]
    paras = [p for p in re.split(r"\n\s*\n", text) if words(p)]
    plens = [len(words(p)) for p in paras] or [0]
    per1k = lambda c: round(c * 1000 / n, 2)
    lower = [x.lower() for x in w]
    content = Counter(x for x in lower if x not in STOP and len(x) > 3)
    openers = Counter(" ".join(words(s)[:2]).lower() for s in sents if len(words(s)) > 1)
    return {
        "words": len(w),
        "sentences": len(sents),
        "sentence_len_mean": round(statistics.mean(lens), 1),
        "sentence_len_median": statistics.median(lens),
        "sentence_len_p90": sorted(lens)[int(0.9 * (len(lens) - 1))],
        "sentence_len_spread": round(statistics.pstdev(lens), 1),
        "short_sentences_pct": round(100 * sum(1 for x in lens if x <= 8) / len(lens), 1),
        "long_sentences_pct": round(100 * sum(1 for x in lens if x >= 30) / len(lens), 1),
        "paragraph_words_mean": round(statistics.mean(plens), 1),
        "avg_word_len": round(sum(len(x) for x in w) / n, 2),
        "contractions_per_1k": per1k(len(CONTRACTION.findall(text))),
        "first_person_per_1k": per1k(sum(1 for x in lower if x in {"i", "my", "me", "mine", "myself", "i'm", "i've", "i'd", "i'll"})),
        "commas_per_sentence": round(text.count(",") / max(len(sents), 1), 2),
        "semicolons_per_1k": per1k(text.count(";")),
        "colons_per_1k": per1k(text.count(":")),
        "parentheses_per_1k": per1k(text.count("(")),
        "questions_per_1k": per1k(text.count("?")),
        "exclamations_per_1k": per1k(text.count("!")),
        "dashes_per_1k": per1k(sum(text.count(d) for d in DASHES)),
        "top_openers": [f"{k} ({v})" for k, v in openers.most_common(8)],
        "signature_words": [f"{k} ({v})" for k, v in content.most_common(20)],
    }


def lifted(draft, sample, minimum):
    """Find consecutive token runs shared by a draft and a single sample."""
    draft_words = words_lower(draft)
    sample_words = words_lower(sample)
    positions = defaultdict(list)
    for start in range(len(sample_words) - minimum + 1):
        positions[tuple(sample_words[start:start + minimum])].append(start)

    runs = []
    start = 0
    while start <= len(draft_words) - minimum:
        offsets = positions.get(tuple(draft_words[start:start + minimum]), ())
        longest = 0
        for offset in offsets:
            length = minimum
            while (start + length < len(draft_words)
                   and offset + length < len(sample_words)
                   and draft_words[start + length] == sample_words[offset + length]):
                length += 1
            longest = max(longest, length)
        if longest:
            runs.append(" ".join(draft_words[start:start + longest]))
        start += longest or 1
    return runs


def cmd_stats(a):
    for k, v in measure(read(a.files)).items():
        print(f"{k}: {', '.join(v) if isinstance(v, list) else v}")


def cmd_check(a):
    samples, draft = read(a.samples), norm(Path(a.draft).read_text(encoding="utf-8", errors="replace"))
    source = read([a.source]) if a.source else ""
    ms, md = measure(samples), measure(draft)
    hard, warn = [], []
    if md["dashes_per_1k"] > 0 and not a.allow_dashes:
        hard.append("draft has an em or en dash (run: style_tool.py scrub <draft>). Dashes are a leading sign of machine text, so the default is none")
    if a.min and md["words"] < a.min or a.max and md["words"] > a.max:
        hard.append(f"{md['words']} words, allowed {a.min or 0} to {a.max or 'any'}")
    source_words = " " + " ".join(words_lower(source)) + " "
    for file in a.samples:
        sample = read([file])
        for run in lifted(draft, sample, 6):
            if f" {run} " not in source_words:
                hard.append(f"copied word for word from {Path(file).name}: '{run}'. Reuse the move, not the sentence")
        for run in lifted(draft, sample, 4):
            if len(run.split()) < 6 and f" {run} " not in source_words:
                warn.append(f"phrase taken from {Path(file).name}: '{run}'. Fine if it is a stock phrase, otherwise reword")
    low_s, low_d, low_src = samples.lower(), draft.lower(), source.lower()
    hits = [p for p in AI_PHRASES if p in low_d and p not in low_s and p not in low_src]
    if len(hits) >= 3:
        hard.append("machine-sounding phrases the writer never uses: " + ", ".join(f"'{p}'" for p in hits))
    else:
        warn += [f"machine-sounding phrase the writer never uses: '{p}' (fine if it is the topic's own term)" for p in hits]
    if ms["words"] < 1500:
        warn.append(f"only {ms['words']} sample words, so the numbers are rough")
    rough = ms["words"] < 1500  # too little text for per-metric drift to mean anything
    print(f"{'metric':26}{'samples':>10}{'draft':>10}")
    for k, v in ms.items():
        if isinstance(v, list) or k in ("words", "sentences"):
            continue
        d = md[k]
        flag = ""
        if not rough and v and abs(d - v) / abs(v) > 0.35 and max(abs(v), abs(d)) >= 1:
            flag = "  <- off by more than 35%"
            warn.append(f"{k}: samples {v}, draft {d}")
        print(f"{k:26}{v:>10}{d:>10}{flag}")
    print(f"draft words: {md['words']}")
    for h in hard:
        print("HARD:", h)
    for x in warn:
        print("WARN:", x)
    print("RESULT:", "FAIL" if hard else "PASS (code checks only; the fidelity gate and the blind lineup still decide)")
    sys.exit(1 if hard else 0)


def scrub_text(text):
    dashes = r"[\u2013\u2014]+"
    text = re.sub(rf"(?<=\d)[ \t]*{dashes}[ \t]*(?=\d)", " to ", text)
    text = re.sub(rf"(?m)^([ \t]*){dashes}[ \t]*", r"\1", text)
    text = re.sub(rf"[ \t]*{dashes}[ \t]*(?=[,.;:!?\r\n]|$)", "", text)
    text = re.sub(rf"(?<=[,.;:!?])[ \t]*{dashes}[ \t]*", " ", text)
    return re.sub(rf"[ \t]*{dashes}[ \t]*", ", ", text)


def cmd_scrub(a):
    src = Path(a.draft)
    out = Path(a.out) if a.out else src
    with src.open(encoding="utf-8", newline="") as input_file:
        text = input_file.read()
    fixed = scrub_text(text)
    if fixed != text or a.out:
        with out.open("w", encoding="utf-8", newline="") as output_file:
            output_file.write(fixed)
    left = sum(fixed.count(dash) for dash in DASHES)
    print(f"scrubbed {sum(text.count(dash) for dash in DASHES)} dash(es), {left} left")


def words_lower(text):
    return [x.lower() for x in re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?", text)]


if __name__ == "__main__":
    if not sys.flags.utf8_mode:  # Windows consoles default to cp1252
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("stats")
    s.add_argument("files", nargs="+")
    s.set_defaults(fn=cmd_stats)
    c = sub.add_parser("check")
    c.add_argument("draft")
    c.add_argument("--samples", nargs="+", required=True)
    c.add_argument("--allow-dashes", action="store_true", help="only when the user explicitly asked to keep their dashes")
    c.add_argument("--source", help="the text being rewritten; wording from it is not blamed on the writer")
    c.add_argument("--min", type=int, default=0)
    c.add_argument("--max", type=int, default=0)
    c.set_defaults(fn=cmd_check)
    f = sub.add_parser("scrub")
    f.add_argument("draft")
    f.add_argument("--out")
    f.set_defaults(fn=cmd_scrub)
    a = ap.parse_args()
    # Windows shells pass "*.txt" through unexpanded, so expand patterns here.
    for key in ("files", "samples"):
        if hasattr(a, key):
            setattr(a, key, [m for p in getattr(a, key) for m in (sorted(glob.glob(p)) if glob.has_magic(p) else [p])])
            if not getattr(a, key):
                ap.error(f"no files match {key}")
    a.fn(a)
