"""Tests for scripts/bapo.py doctor: mechanical contract-format repair."""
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


class DoctorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="bapo-doctor-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        subprocess.run(["git", "init", "-q", str(self.tmp)], check=True)
        run_bapo("new", self.tmp)
        for note in (self.tmp / "contract").rglob("*.md"):
            text = note.read_text(encoding="utf-8")
            if "example: true" in text:
                note.write_text(text.replace("example: true\n", ""), encoding="utf-8")

    def contract(self, relpath):
        return self.tmp / "contract" / relpath

    def test_doctor_on_valid_contract_says_valid(self):
        result = run_bapo("doctor", self.tmp)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("valid", result.stdout.lower())

    BODY_ONLY = (
        "# RULE-100 — Doctor fixture\n\n"
        "**Status: APPROVED (owner, 2026-12-25).**\n"
        "**Delivery: implemented.**\n"
        "Rule: sample text.\n"
    )

    def test_doctor_adds_derived_frontmatter(self):
        self.contract("rules/RULE-100.md").write_text(self.BODY_ONLY, encoding="utf-8")
        result = run_bapo("doctor", self.tmp)
        text = self.contract("rules/RULE-100.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        self.assertIn('id: "RULE-100"', text)
        self.assertIn('type: "rule"', text)
        self.assertIn('decision: "approved"', text)
        self.assertIn('delivery: "implemented"', text)
        self.assertIn('title: "Doctor fixture"', text)
        self.assertIn("**Status: APPROVED", text)  # body untouched below the added block
        self.assertIn("frontmatter added", result.stdout)  # the repair is reported
        # exit stays 0 only because Task 3's index repair lands in the same run

    def test_doctor_reports_underivable_frontmatter(self):
        self.contract("questions/Q-090.md").write_text(
            "# Q-090 — Underivable\n\nA question note with no status line anywhere.\n", encoding="utf-8")
        original = self.contract("questions/Q-090.md").read_text(encoding="utf-8")
        result = run_bapo("doctor", self.tmp)
        self.assertNotEqual(result.returncode, 0)  # validator still fails: no frontmatter
        self.assertIn("underivable", result.stdout.lower())
        self.assertEqual(self.contract("questions/Q-090.md").read_text(encoding="utf-8"), original)

    def write_valid_rule(self, stem, title):
        self.contract(f"rules/{stem}.md").write_text(
            f"---\n"
            f'id: "{stem}"\n'
            f'title: "{title}"\n'
            f'type: "rule"\n'
            f'decision: "approved"\n'
            f'delivery: "not checked"\n'
            f'tags: ["spec/rule"]\n'
            f"---\n\n"
            f"# {stem} — {title}\n\n"
            f"Decision: approved\nDelivery: not checked\nRule: sample.\n", encoding="utf-8")

    def test_doctor_adds_missing_index_entry_after_its_family(self):
        self.write_valid_rule("RULE-101", "Indexed fixture")
        result = run_bapo("doctor", self.tmp)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        index = (self.tmp / "contract" / "rules.md").read_text(encoding="utf-8")
        self.assertIn("[[RULE-101]] — Indexed fixture", index)
        self.assertLess(index.index("[[RULE-101]]"), index.index("## Questions"))  # family placement
        self.assertIn("rules.md", result.stdout)

    def test_doctor_syncs_frontmatter_to_the_latest_body_record(self):
        self.write_valid_rule("RULE-102", "Lagging fixture")
        note = self.contract("rules/RULE-102.md")
        text = note.read_text(encoding="utf-8")
        note.write_text(text + "\nAmendment record:\nDelivery: implemented (live-verified 2026-12-25)\n",
                        encoding="utf-8")
        result = run_bapo("doctor", self.tmp)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        out = note.read_text(encoding="utf-8")
        self.assertIn('delivery: "implemented"', out)  # frontmatter follows the latest record
        body = out.split("---", 2)[2]
        self.assertIn("Decision: approved\nDelivery: implemented", body)  # header line synced
        self.assertIn("live-verified 2026-12-25", out)  # evidence untouched

    def test_doctor_reports_conflict_without_body_records(self):
        self.write_valid_rule("RULE-103", "Conflicting fixture")
        note = self.contract("rules/RULE-103.md")
        original = note.read_text(encoding="utf-8")
        note.write_text(original.replace('delivery: "not checked"', 'delivery: "implemented"'),
                        encoding="utf-8")
        # the body still carries only its header Delivery: not checked — the sole record;
        # fm vs sole record has no chronology to arbitrate -> report, change nothing
        result = run_bapo("doctor", self.tmp)
        self.assertIn("conflict", result.stdout.lower())
        self.assertEqual(note.read_text(encoding="utf-8"),
                         original.replace('delivery: "not checked"', 'delivery: "implemented"'))

    def test_doctor_fixes_checked_wording(self):
        self.write_valid_rule("RULE-104", "Wording fixture")
        note = self.contract("rules/RULE-104.md")
        note.write_text(note.read_text(encoding="utf-8") + "\nDelivery: CHECKED (live-verified 2026-12-23)\n",
                        encoding="utf-8")
        result = run_bapo("doctor", self.tmp)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        out = note.read_text(encoding="utf-8")
        self.assertIn("Delivery: verified (live-verified 2026-12-23)", out)
        self.assertNotIn("CHECKED", out)

    def test_doctor_repair_wave_leaves_validator_green(self):
        # all four defect classes at once, the leather-nesting shape
        self.contract("rules/RULE-105.md").write_text(self.BODY_ONLY, encoding="utf-8")
        self.write_valid_rule("RULE-106", "Unindexed fixture")
        self.write_valid_rule("RULE-107", "Lagging fixture")
        self.contract("rules/RULE-107.md").write_text(
            self.contract("rules/RULE-107.md").read_text(encoding="utf-8")
            + "\nAmendment record:\nDelivery: implemented (live-verified 2026-12-25)\n",
            encoding="utf-8")
        self.write_valid_rule("RULE-108", "Wording fixture")
        self.contract("rules/RULE-108.md").write_text(
            self.contract("rules/RULE-108.md").read_text(encoding="utf-8")
            + "\nDelivery: CHECKED (live-verified 2026-12-23)\n", encoding="utf-8")
        result = run_bapo("doctor", self.tmp)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("REPAIRED", result.stdout)
        for stem in ("RULE-105", "RULE-106", "RULE-107", "RULE-108"):
            self.assertIn(stem, result.stdout)  # every repair names its file
        check = subprocess.run([sys.executable, str(self.contract("scripts/validate.py"))],
                               capture_output=True, text=True)
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)  # validator green after

    def test_doctor_without_validator_reports_and_exits_nonzero(self):
        shutil.rmtree(self.contract("scripts"))
        result = run_bapo("doctor", self.tmp)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("validator", result.stdout + result.stderr)

    def test_doctor_preserves_header_rationale_when_syncing(self):
        note = self.contract("rules/RULE-109.md")
        note.write_text(
            '---\nid: "RULE-109"\ntitle: "Rationale fixture"\ntype: "rule"\n'
            'decision: "approved"\ndelivery: "not checked"\ntags: ["spec/rule"]\n---\n\n'
            "# RULE-109 — Rationale fixture\n\n"
            "Decision: approved — the owner chose this on 2026-12-25 after review\n"
            "Delivery: not checked — postponed pending the test run\n\n"
            "Amendment record:\n"
            "Delivery: implemented (live-verified 2026-12-25)\n", encoding="utf-8")
        result = run_bapo("doctor", self.tmp)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        body = note.read_text(encoding="utf-8").split("---", 2)[2]
        self.assertIn("Decision: approved — the owner chose this on 2026-12-25 after review", body)
        self.assertIn("Delivery: implemented — postponed pending the test run", body)
        self.assertIn("live-verified 2026-12-25", body)

    def test_doctor_ignores_indented_example_lines(self):
        self.write_valid_rule("RULE-112", "Example-line fixture")
        note = self.contract("rules/RULE-112.md")
        original = note.read_text(encoding="utf-8")
        note.write_text(original + "\nAcceptance examples:\n- Given x, when y:\n"
                        "  Delivery: verified\n", encoding="utf-8")
        result = run_bapo("doctor", self.tmp)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        out = note.read_text(encoding="utf-8")
        self.assertIn('delivery: "not checked"', out)  # the indented line never drove the sync
        self.assertNotIn('delivery: "verified"', out)

    def test_doctor_survives_unclosed_frontmatter_and_reports_it(self):
        self.contract("rules/RULE-113.md").write_text(
            "---\nid: \"RULE-113\"\ntitle: \"Broken\"\n", encoding="utf-8")
        self.write_valid_rule("RULE-114", "Healthy neighbour")
        result = run_bapo("doctor", self.tmp)
        self.assertIn("RULE-113", result.stdout)
        self.assertIn("RULE-114", result.stdout)  # the wave continued past the broken file

    def test_doctor_survives_unreadable_file(self):
        self.contract("rules/RULE-115.md").write_bytes(b"\xff\xfe\x00bad")
        self.write_valid_rule("RULE-116", "Healthy neighbour two")
        result = run_bapo("doctor", self.tmp)
        self.assertIn("RULE-115", result.stdout)
        self.assertIn("RULE-116", result.stdout)

    def test_doctor_drops_bom_and_adds_one_frontmatter(self):
        self.contract("rules/RULE-117.md").write_text(
            "﻿---\nid: \"RULE-117\"\ntitle: \"BOM fixture\"\ntype: \"rule\"\n"
            'decision: "approved"\ndelivery: "not checked"\ntags: ["spec/rule"]\n---\n\n'
            "# RULE-117 — BOM fixture\n", encoding="utf-8")
        result = run_bapo("doctor", self.tmp)
        text = self.contract("rules/RULE-117.md").read_text(encoding="utf-8")
        self.assertFalse(text.startswith("﻿"))
        self.assertEqual(text.count("id:"), 1)
        self.assertIn("RULE-117", result.stdout)

    def test_doctor_is_idempotent(self):
        self.contract("rules/RULE-105.md").write_text(self.BODY_ONLY, encoding="utf-8")
        first = run_bapo("doctor", self.tmp)
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        second = run_bapo("doctor", self.tmp)
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        self.assertIn("valid", second.stdout.lower())
        self.assertNotIn("REPAIRED:", second.stdout)

    def test_doctor_places_question_entries_in_the_questions_section(self):
        self.contract("questions/Q-091.md").write_text(
            "---\nid: \"Q-091\"\ntitle: \"Placed question\"\ntype: \"question\"\n"
            'status: "open"\ntags: ["spec/question"]\n---\n\n'
            "# Q-091 — Placed question\n\nStatus: open\n", encoding="utf-8")
        result = run_bapo("doctor", self.tmp)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        index = (self.tmp / "contract" / "rules.md").read_text(encoding="utf-8")
        self.assertIn("[[Q-091]] — Placed question", index)
        self.assertGreater(index.index("[[Q-091]]"), index.index("## Questions"))


if __name__ == "__main__":
    unittest.main()
