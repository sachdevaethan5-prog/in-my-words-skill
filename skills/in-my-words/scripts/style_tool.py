"""Measure writing style and check a draft against a writer's samples. Standard library only.

  python style_tool.py stats FILE [FILE ...]
      Numbers for the samples: length, rhythm, punctuation, openers, signature words.
  python style_tool.py check DRAFT [--samples FILE ...] [--source FILE] [--min N] [--max N]
      Exit 1 on a hard problem: an em or en dash, a word count outside limits, wording copied from a
      sample, three or more machine tells (phrases and sentence shapes the writer does not use), or,
      with --source, a number, URL, email or quotation lost or added. Lost hedges, lost negations,
      new certainty words and new names are warnings. Metric drift is a warning.
      Without --samples it is an audit: every machine tell is listed with the line it is on.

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
    "here's the thing", "the truth is", "the reality is", "let that sink in", "make no mistake",
    "a testament", "stands as", "serves as a", "in an era", "rich history", "nestled", "vibrant",
    "i hope this helps", "great question", "it's worth noting",
]

# Sentence shapes that mark machine text. Each is judged against how often the writer's own samples use it.
SHAPES = {
    "'not X but Y' contrast": r"\bnot (?:just|only|merely|simply|about|because)\b[^.!?\n]{0,80}?\b(?:but|it's|it is)\b"
                               r"|\b(?:it's not|it is not|this isn't|this is not|that's not|that is not)\b[^.!?\n]{1,60}[.;,]\s+(?:it's|it is|this is|that's)\b",
    "short question answered at once": r"(?:^|(?<=[.!?]\s))[A-Z]\w*(?:\s+\w+){0,3}\?\s+(?=[A-Z])",
    "trailing '-ing' benefit clause": r",\s+(?:allowing|enabling|ensuring|helping|making it|highlighting|underscoring|reflecting|showcasing|fostering|paving|empowering)\b",
    "list of three": r"\b\w+(?:\s+\w+)?,\s+\w+(?:\s+\w+)?,?\s+and\s+\w+",
    "one-line dramatic paragraph": None,  # counted in shape_hits
}
CLOSER = re.compile(r"^\W*(?:in short|in summary|to sum up|to summarize|overall|ultimately|in the end|all in all|at the end of the day"
                    r"|in conclusion|the bottom line|keep in mind|remember|note that|that's why|that is why|so,? in the end)\b", re.I)
NUMBER_WORDS = {w: str(i) for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
NEGATION = re.compile(r"\b(?:not|no|never|none|nobody|nothing|neither|nor|without|cannot)\b|n't\b", re.I)
HEDGE = re.compile(r"\b(?:may|might|could|perhaps|possibly|probably|likely|unlikely|suggests?|suggested|appears?|seems?|roughly|approximately)\b", re.I)
BOOSTER = re.compile(r"\b(?:proves?|proven|definitely|certainly|clearly|undeniabl\w*|always|guarantee[sd]?|without a doubt|no doubt)\b", re.I)
LINK = re.compile(r"https?://[^\s)>\]]+|www\.[^\s)>\]]+|[\w.+-]+@[\w-]+\.[\w.]+")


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


def paragraphs(text):
    return [p.strip() for p in re.split(r"\n\s*\n", text) if words(p)]


def last_paragraph_closer(text):
    paras = paragraphs(text)
    return bool(paras) and len(paras) > 1 and bool(CLOSER.match(paras[-1]))


def shape_hits(text):
    """Return {shape: [snippets]} for each machine sentence shape in the text."""
    hits = {}
    for name, rx in SHAPES.items():
        if rx:
            flags = re.M if name.startswith("short") else re.M | re.I
            found = [m.group(0).strip() for m in re.finditer(rx, text, flags)]
        else:  # a paragraph of six words or fewer, ending in a full stop, between longer paragraphs
            paras = paragraphs(text)
            found = [p for p in paras[1:] if len(words(p)) <= 6 and p.rstrip().endswith((".", "!")) and len(paras) > 2]
        if found:
            hits[name] = found
    if last_paragraph_closer(text):
        hits["summary or caveat closer"] = [paragraphs(text)[-1][:60]]
    return hits


def tells(draft, sample_texts, source=""):
    """Machine tells in the draft that the writer's samples (and the source) do not account for."""
    low_s, low_d, low_src = "\n".join(sample_texts).lower(), draft.lower(), source.lower()
    out = [f"phrase '{p}'" for p in AI_PHRASES if p in low_d and p not in low_s and p not in low_src]
    dw = max(len(words(draft)), 1)
    sw = sum(len(words(t)) for t in sample_texts)
    sample_hits = [shape_hits(t) for t in sample_texts]
    for name, found in shape_hits(draft).items():
        if name == "summary or caveat closer":
            share = sum(1 for h in sample_hits if name in h) / len(sample_texts) if sample_texts else 0
            if share >= 0.34 or CLOSER.match(paragraphs(source)[-1] if paragraphs(source) else ""):
                continue
        else:
            rate = sum(len(h.get(name, [])) for h in sample_hits) * 1000 / sw if sw else 0
            minimum = 2 if name == "list of three" else 1
            expected = rate * dw / 1000  # how many the writer would use in a piece this long
            if len(found) < minimum or (rate and len(found) <= max(2 * expected, 1)):
                continue
        out.append(f"shape {name}: '{found[0][:70]}'" + (f" (+{len(found) - 1} more)" if len(found) > 1 else ""))
    return out


def number_set(text, spelled):
    found = {n.replace(",", "") for n in re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", text)}
    if spelled:
        found |= {NUMBER_WORDS[w] for w in words_lower(text) if w in NUMBER_WORDS}
    return found


def facts(source, draft):
    """Compare what a rewrite must keep. Returns (hard, warn)."""
    hard, warn = [], []
    lost = number_set(source, False) - number_set(draft, True)
    added = number_set(draft, False) - number_set(source, True)
    hard += [f"the source's number {n} is missing" for n in sorted(lost)]
    hard += [f"the draft adds the number {n}, which the source does not have" for n in sorted(added)]
    strip = lambda xs: {x.rstrip(".,;:!?'\"").lower() for x in xs}
    src_links, dr_links = strip(LINK.findall(source)), strip(LINK.findall(draft))
    hard += [f"the source's link or address {x} is missing" for x in sorted(src_links - dr_links)]
    hard += [f"the draft adds the link or address {x}" for x in sorted(dr_links - src_links)]
    flat = lambda t: re.sub(r"\s+", " ", t).lower()
    for q in re.findall(r'"([^"\n]{8,})"', source):
        if flat(q) not in flat(draft):
            hard.append(f"the quotation \"{q[:60]}\" is not kept word for word")
    ns, nd = len(NEGATION.findall(source)), len(NEGATION.findall(draft))
    if nd < ns:
        warn.append(f"the source has {ns} negations (not, no, never, n't) and the draft {nd}. Check that no 'not' was lost")
    elif nd > ns:
        warn.append(f"the draft has {nd} negations and the source {ns}. A new 'not' line is often an added claim, such as 'That is not the case.'")
    hs, hd = len(HEDGE.findall(source)), len(HEDGE.findall(draft))
    if hd < hs:
        warn.append(f"the source has {hs} hedges (may, might, suggests) and the draft {hd}. Check the draft is not more certain")
    new_boost = {m.lower() for m in BOOSTER.findall(draft)} - {m.lower() for m in BOOSTER.findall(source)}
    if new_boost:
        warn.append("certainty words the source does not use: " + ", ".join(sorted(new_boost)))
    src_vocab = set(words_lower(source))
    names = set()
    for sent in sentences(draft):
        for w in words(sent)[1:]:
            if w[0].isupper() and w != "I" and not w.startswith("I'") and w.lower() not in src_vocab:
                names.add(w)
    if names:
        warn.append("names or capitalized terms the source does not have: " + ", ".join(sorted(names)) + ". Never add a person, place or source")
    return hard, warn


def cmd_stats(a):
    for k, v in measure(read(a.files)).items():
        print(f"{k}: {', '.join(v) if isinstance(v, list) else v}")


def cmd_check(a):
    sample_texts = [read([f]) for f in a.samples]
    samples, draft = "\n\n".join(sample_texts), norm(Path(a.draft).read_text(encoding="utf-8", errors="replace"))
    source = read([a.source]) if a.source else ""
    md = measure(draft)
    hard, warn = [], []
    if md["dashes_per_1k"] > 0 and not a.allow_dashes:
        hard.append("draft has an em or en dash (run: style_tool.py scrub <draft>). Dashes are a leading sign of machine text, so the default is none")
    if a.min and md["words"] < a.min or a.max and md["words"] > a.max:
        hard.append(f"{md['words']} words, allowed {a.min or 0} to {a.max or 'any'}")
    source_words = " " + " ".join(words_lower(source)) + " "
    for file, sample in zip(a.samples, sample_texts):
        for run in lifted(draft, sample, 6):
            if f" {run} " not in source_words:
                hard.append(f"copied word for word from {Path(file).name}: '{run}'. Reuse the move, not the sentence")
        for run in lifted(draft, sample, 4):
            if len(run.split()) < 6 and f" {run} " not in source_words:
                warn.append(f"phrase taken from {Path(file).name}: '{run}'. Fine if it is a stock phrase, otherwise reword")
    found = tells(draft, sample_texts, source)
    whose = "the writer never uses" if sample_texts else "found"
    if len(found) >= 3:
        hard.append(f"{len(found)} machine tells {whose}: " + "; ".join(found))
    else:
        warn += [f"machine tell {whose}: {t}" for t in found]
    if source:
        fh, fw = facts(source, draft)
        hard += fh
        warn += fw
    if sample_texts:
        ms = measure(samples)
        rough = ms["words"] < 1500  # too little text for per-metric drift to mean anything
        if rough:
            warn.append(f"only {ms['words']} sample words, so the numbers are rough")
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
    if sample_texts:
        print("RESULT:", "FAIL" if hard else "PASS (code checks only; the fidelity gate and the blind lineup still decide)")
    else:
        print("RESULT:", "FAIL" if hard else "PASS (audit only: no samples, so voice was not compared)")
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
    c.add_argument("--samples", nargs="+", default=[])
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
            if not getattr(a, key) and key == "files":
                ap.error(f"no files match {key}")
    a.fn(a)
