"""Run: python -m unittest discover tests   (from the repo root). Standard library only."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "scripts" / "style_tool.py"
EM = "\u2014"
SAMPLE = "I think planning saves time. I didn't plan at first, and it cost me. Now I make a list. It works.\n\nI'm still learning. It's slow, but I'll get there."


def run(*args):
    return subprocess.run([sys.executable, "-X", "utf8", str(TOOL), *map(str, args)], capture_output=True, text=True, encoding="utf-8")


class StyleTool(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.d = Path(directory.name)
        self.sample = self.d / "s.txt"
        self.sample.write_text(SAMPLE, encoding="utf-8")

    def draft(self, text):
        p = self.d / "d.md"
        p.write_text(text, encoding="utf-8")
        return p

    def test_stats_counts_words_and_contractions(self):
        out = run("stats", self.sample).stdout
        self.assertIn("words: 30", out)
        self.assertNotIn("contractions_per_1k: 0.0", out)

    def test_clean_draft_passes(self):
        r = run("check", self.draft("I think a list helps me a lot. I'm glad I started. It works."), "--samples", self.sample)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_dash_always_fails_by_default(self):
        r = run("check", self.draft(f"I think it works {EM} mostly."), "--samples", self.sample)
        self.assertEqual(r.returncode, 1)
        self.assertIn("dash", r.stdout)

    def test_dash_allowed_only_when_the_user_asks(self):
        r = run("check", self.draft(f"It works {EM} mostly."), "--samples", self.sample, "--allow-dashes")
        self.assertFalse([l for l in r.stdout.splitlines() if l.startswith("HARD") and "dash" in l])

    def test_scrub_removes_dashes_and_the_check_then_passes(self):
        EN = "\u2013"
        d = self.draft(f"It works {EM} mostly. Pages 10{EN}20 {EN} see them. Fine{EM}really.")
        r = run("scrub", d)
        self.assertEqual(r.returncode, 0, r.stderr)
        fixed = d.read_text(encoding="utf-8")
        self.assertNotIn(EM, fixed)
        self.assertNotIn(EN, fixed)
        self.assertIn("10 to 20", fixed)
        self.assertEqual(run("check", d, "--samples", self.sample).returncode, 0)
        run("scrub", d)
        self.assertEqual(d.read_text(encoding="utf-8"), fixed)

    def test_scrub_preserves_other_punctuation_and_line_endings(self):
        d = self.d / "mixed.md"
        original = b"Keep, ; legal punctuation.\r\n\r\nMore\n"
        d.write_bytes(original)
        run("scrub", d).check_returncode()
        self.assertEqual(d.read_bytes(), original)

        d.write_bytes(f"Keep, ; legal punctuation.\r\n\r\nPages 10{EM}20.\n".encode())
        run("scrub", d).check_returncode()
        self.assertEqual(d.read_bytes(), b"Keep, ; legal punctuation.\r\n\r\nPages 10 to 20.\n")

    def test_scrub_does_not_turn_numbers_on_separate_lines_into_a_range(self):
        d = self.draft(f"Finish page 10\n{EM} 20 pages remain.\n")
        run("scrub", d).check_returncode()
        self.assertEqual(d.read_text(), "Finish page 10\n20 pages remain.\n")

    def test_word_limits(self):
        r = run("check", self.draft("Too short."), "--samples", self.sample, "--min", "50")
        self.assertEqual(r.returncode, 1)
        r = run("check", self.draft("word " * 30), "--samples", self.sample, "--max", "10")
        self.assertEqual(r.returncode, 1)

    def test_machine_phrase_fails_unless_writer_uses_it(self):
        bad = self.draft("It is important to note that we must delve into this, and moreover it plays a crucial role.")
        self.assertEqual(run("check", bad, "--samples", self.sample).returncode, 1)
        owns = self.d / "owns.txt"
        owns.write_text("It is important to note that I delve into things. I do it a lot.", encoding="utf-8")
        r = run("check", bad, "--samples", owns)
        hard = [l for l in r.stdout.splitlines() if l.startswith("HARD")]
        self.assertFalse([l for l in hard if "machine-sounding" in l], hard)

    def test_small_samples_warn_once_not_per_metric(self):
        r = run("check", self.draft("Considerably longer sentences, which the writer rarely produces, appear throughout this particular draft, and they go on."), "--samples", self.sample)
        warns = [l for l in r.stdout.splitlines() if l.startswith("WARN")]
        self.assertEqual(len(warns), 1, warns)
        self.assertIn("rough", warns[0])

    def test_curly_apostrophes_and_ligatures_are_counted(self):
        curly = self.d / "curly.txt"
        curly.write_text("I don\u2019t think it\u2019s hard. The o\ufb03ce is closed. I\u2019ll try.", encoding="utf-8")
        out = run("stats", curly).stdout
        self.assertNotIn("contractions_per_1k: 0.0", out)
        self.assertIn("words: 11", out)

    def test_possessives_are_not_contractions(self):
        f = self.d / "poss.txt"
        f.write_text("The team's plan and today's news are the company's own. In today's world it works.", encoding="utf-8")
        self.assertIn("contractions_per_1k: 0.0", run("stats", f).stdout)

    def test_long_copied_run_fails_short_overlap_only_warns(self):
        copied = self.draft("Honestly I think planning saves time. I didn't plan at first, and it cost me, so now I check twice.")
        r = run("check", copied, "--samples", self.sample)
        self.assertEqual(r.returncode, 1)
        self.assertIn("copied word for word", r.stdout)
        ok = self.draft("Planning saves time, as I keep finding out.")
        r2 = run("check", ok, "--samples", self.sample)
        self.assertNotIn("copied word for word", r2.stdout)

    def test_source_wording_is_not_blamed_on_the_writer(self):
        src = self.d / "src.txt"
        src.write_text("In today's world foster care plays a crucial role in many communities.", encoding="utf-8")
        d = self.draft("Foster care matters. In today's world foster care plays a crucial role in many communities, I think.")
        r = run("check", d, "--samples", self.sample, "--source", src)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_runs_are_matched_per_sample_not_across_the_seam(self):
        one, two = self.d / "one.txt", self.d / "two.txt"
        one.write_text("We tried the new plan and it worked well enough for now.", encoding="utf-8")
        two.write_text("Honestly the rest of the week felt much slower than it should have.", encoding="utf-8")
        seam = self.draft("We stopped there, enough for now. Honestly the rest")
        r = run("check", seam, "--samples", one, two)
        self.assertNotIn("copied word for word", r.stdout)

    def test_overlapping_fragments_do_not_count_as_one_copied_run(self):
        sample = self.d / "fragments.txt"
        sample.write_text("Amber birch cedar dogwood elm. Elsewhere, birch cedar dogwood elm fir.")
        draft = self.draft("Amber birch cedar dogwood elm fir.")
        result = run("check", draft, "--samples", sample)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("phrase taken", result.stdout)

    def test_verbatim_source_wording_is_exempt_from_sample_overlap(self):
        source = self.d / "source.txt"
        source.write_text("The project is open to every student in the college.")
        draft = self.draft(source.read_text())
        result = run("check", draft, "--samples", source, "--source", source)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_one_machine_phrase_warns_three_fail(self):
        r1 = run("check", self.draft("It plays a crucial role, I think."), "--samples", self.sample)
        self.assertEqual(r1.returncode, 0, r1.stdout)
        r3 = run("check", self.draft("Moreover it plays a crucial role, and we must delve into it."), "--samples", self.sample)
        self.assertEqual(r3.returncode, 1)

    def test_unexpanded_glob_is_expanded(self):
        (self.d / "s2.txt").write_text(SAMPLE, encoding="utf-8")
        r = run("check", self.draft("I think a list helps me a lot. It works."), "--samples", str(self.d / "*.txt"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotEqual(run("stats", str(self.d / "nothing*.txt")).returncode, 0)

    def test_empty_inputs_do_not_crash(self):
        empty = self.d / "e.txt"
        empty.write_text("", encoding="utf-8")
        self.assertEqual(run("stats", empty).returncode, 0)
        self.assertIn(run("check", empty, "--samples", empty).returncode, (0, 1))


if __name__ == "__main__":
    unittest.main()
