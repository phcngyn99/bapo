"""Tests for scripts/bapo.py compact: archive contract growth without deleting anything."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "bapo.py"


def run_bapo(*args, cwd=REPO_ROOT):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], cwd=cwd,
                          capture_output=True, text=True)


class CompactTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="bapo-compact-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        subprocess.run(["git", "init", "-q", str(self.tmp)], check=True)
        run_bapo("new", self.tmp)
        for note in (self.tmp / "contract").rglob("*.md"):
            text = note.read_text(encoding="utf-8")
            if "example: true" in text:
                note.write_text(text.replace("example: true\n", ""), encoding="utf-8")

    def contract(self, relpath):
        return self.tmp / "contract" / relpath

    def test_compact_on_valid_contract_reports_no_work(self):
        result = run_bapo("compact", self.tmp)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("nothing", result.stdout.lower())

    def test_compact_refuses_failing_validator(self):
        self.contract("rules/RULE-090.md").write_text("body only, no frontmatter\n", encoding="utf-8")
        result = run_bapo("compact", self.tmp)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("doctor", result.stdout + result.stderr)

    HISTORY = (
        "- OLD RULE WORK (2026-12-01, owner): the earlier scope closed; its decisions live in the notes.\n"
        "- OLDER QUESTION SETTLED (2026-12-02, owner): resolved; see [[Q-001]].\n"
        "- CURRENT STATE (2026-12-25, the bapo sync restatement — supersedes the historical bullets below as "
        "the working state; they remain as history): the working state today.\n"
    )

    def add_history(self):
        home = self.contract("Home.md")
        home.write_text(home.read_text(encoding="utf-8") + self.HISTORY, encoding="utf-8")

    def test_compact_archives_handoff_history_around_the_marker(self):
        self.add_history()
        result = run_bapo("compact", self.tmp)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        home_text = self.contract("Home.md").read_text(encoding="utf-8")
        self.assertIn("CURRENT STATE", home_text)  # the marker bullet stays
        self.assertIn("Full history: [[archive]]", home_text)  # pointer added
        self.assertNotIn("OLD RULE WORK (2026-12-01", home_text)  # history leaves Home.md
        archive = self.contract("archive.md").read_text(encoding="utf-8")
        self.assertIn("## Handoff history", archive)
        self.assertIn("- OLD RULE WORK (2026-12-01", archive)
        self.assertLess(archive.index("OLD RULE WORK"), archive.index("OLDER QUESTION SETTLED"))
        self.assertNotIn("CURRENT STATE (2026-12-25", archive)  # the marker never archives
        self.assertIn("## Start a project", home_text)  # the rest of Home.md survives

    def test_compact_without_marker_writes_nothing(self):
        home = self.contract("Home.md")
        home.write_text(home.read_text(encoding="utf-8")
                        + "- PLAIN DATED BULLET (2026-12-01, owner): no marker anywhere.\n",
                        encoding="utf-8")
        original = home.read_text(encoding="utf-8")
        result = run_bapo("compact", self.tmp)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("marker", result.stdout.lower())
        self.assertEqual(home.read_text(encoding="utf-8"), original)
        self.assertFalse(self.contract("archive.md").exists())

    def write_note(self, relpath, frontmatter, body):
        self.contract(relpath).write_text(
            "---\n" + frontmatter + "---\n\n" + body, encoding="utf-8")

    def test_compact_moves_superseded_notes_and_keeps_links(self):
        self.write_note(
            "rules/RULE-091.md",
            'id: "RULE-091"\ntitle: "Old way"\ntype: "rule"\ndecision: "superseded"\n'
            'delivery: "not checked"\ntags: ["spec/rule"]\n',
            "# RULE-091 — Old way\n\nSuperseded by [[RULE-092]].\n")
        self.write_note(
            "rules/RULE-092.md",
            'id: "RULE-092"\ntitle: "New way"\ntype: "rule"\ndecision: "approved"\n'
            'delivery: "not checked"\nrelated: ["[[RULE-091]]"]\ntags: ["spec/rule"]\n',
            "# RULE-092 — New way\n\nSupersedes [[RULE-091]].\n")
        self.write_note(
            "questions/Q-091.md",
            'id: "Q-091"\ntitle: "Settled question"\ntype: "question"\nstatus: "resolved"\n'
            'tags: ["spec/question"]\n',
            "# Q-091 — Settled question\n\nStatus: resolved\n")
        # index entries so the validator's index-completeness check sees live notes
        index = self.contract("rules.md")
        index.write_text(index.read_text(encoding="utf-8")
                         + "- [[RULE-091]] — Old way\n- [[RULE-092]] — New way\n"
                           "- [[Q-091]] — Settled question\n", encoding="utf-8")
        result = run_bapo("compact", self.tmp)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse(self.contract("rules/RULE-091.md").exists())
        self.assertTrue(self.contract("archive/RULE-091.md").exists())
        self.assertTrue(self.contract("rules/RULE-092.md").exists())  # approved never moves
        self.assertTrue(self.contract("questions/Q-091.md").exists())  # resolved never moves
        check = subprocess.run([sys.executable, str(self.contract("scripts/validate.py"))],
                               capture_output=True, text=True)
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)  # link into archive/ resolves

    def test_compact_dry_run_prints_and_writes_nothing(self):
        self.add_history()
        self.write_note(
            "rules/RULE-093.md",
            'id: "RULE-093"\ntitle: "Old way three"\ntype: "rule"\ndecision: "superseded"\n'
            'delivery: "not checked"\ntags: ["spec/rule"]\n',
            "# RULE-093 — Old way three\n\nSuperseded by its replacement rule.\n")
        index = self.contract("rules.md")
        index.write_text(index.read_text(encoding="utf-8")
                         + "- [[RULE-093]] — Old way three\n", encoding="utf-8")
        home_before = self.contract("Home.md").read_text(encoding="utf-8")
        note_before = self.contract("rules/RULE-093.md").read_text(encoding="utf-8")
        result = run_bapo("compact", self.tmp, "--dry-run")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("dry-run", result.stdout.lower())
        self.assertIn("RULE-093", result.stdout)
        self.assertIn("handoff history", result.stdout)
        self.assertEqual(self.contract("Home.md").read_text(encoding="utf-8"), home_before)
        self.assertEqual(self.contract("rules/RULE-093.md").read_text(encoding="utf-8"), note_before)
        self.assertFalse(self.contract("archive.md").exists())
        self.assertFalse(self.contract("archive/RULE-093.md").exists())

    def test_compact_full_wave_leaves_validator_green_and_is_idempotent(self):
        self.add_history()
        self.write_note(
            "rules/RULE-094.md",
            'id: "RULE-094"\ntitle: "Old way four"\ntype: "rule"\ndecision: "superseded"\n'
            'delivery: "not checked"\ntags: ["spec/rule"]\n',
            "# RULE-094 — Old way four\n\nSuperseded by its replacement rule.\n")
        index = self.contract("rules.md")
        index.write_text(index.read_text(encoding="utf-8")
                         + "- [[RULE-094]] — Old way four\n", encoding="utf-8")
        first = run_bapo("compact", self.tmp)
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        self.assertIn("COMPACT done", first.stdout)
        self.assertTrue(self.contract("archive/RULE-094.md").exists())
        check = subprocess.run([sys.executable, str(self.contract("scripts/validate.py"))],
                               capture_output=True, text=True)
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        second = run_bapo("compact", self.tmp)
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        self.assertIn("Nothing to compact", second.stdout)


if __name__ == "__main__":
    unittest.main()
