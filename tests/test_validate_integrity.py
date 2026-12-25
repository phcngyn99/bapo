"""Tests for the integrity checks in validate.py: frontmatter presence, type vocabulary,
body delivery values and delivery/frontmatter agreement, related wikilink form, index completeness."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TEMPLATE = REPO / "contract-template"

RULE = """---
id: "{rid}"
title: "Sample rule"
type: "{type}"
decision: "approved"
delivery: "{delivery}"
tags: ["spec/rule"]
---

# {rid} — Sample rule

Decision: approved
Delivery: {body_delivery}
Rule: sample rule text.
"""


class TestIntegrity(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="validate-integrity-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.vault = self.tmp / "contract"
        shutil.copytree(TEMPLATE, self.vault, ignore=shutil.ignore_patterns(".DS_Store", "__pycache__", ".obsidian"))
        for note in self.vault.rglob("*.md"):
            text = note.read_text(encoding="utf-8")
            if "example: true" in text:
                note.write_text(text.replace("example: true\n", ""), encoding="utf-8")

    def run_validator(self):
        return subprocess.run(
            [sys.executable, str(self.vault / "scripts" / "validate.py")],
            capture_output=True, text=True,
        )

    def write(self, relpath, text):
        path = self.vault / relpath
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def index(self, *stems):
        path = self.vault / "rules.md"
        entries = "".join(f"\n- [[{stem}]] — fixture note" for stem in stems)
        path.write_text(path.read_text(encoding="utf-8") + entries, encoding="utf-8")

    def test_missing_frontmatter_fails(self):
        self.write("rules/RULE-100.md", "# RULE-100 — Body only\n\nDecision: approved\nRule: no frontmatter at all.\n")
        result = self.run_validator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Missing frontmatter", result.stdout + result.stderr)
        self.assertIn("RULE-100", result.stdout + result.stderr)

    def test_missing_frontmatter_names_the_consequence(self):
        self.write("rules/RULE-100.md", "# RULE-100 — Body only\n\nDecision: approved\n")
        result = self.run_validator()
        self.assertIn("property view", result.stdout + result.stderr)

    def test_invalid_type_fails(self):
        self.write("rules/RULE-101.md", RULE.format(rid="RULE-101", type="ruel", delivery="not checked", body_delivery="not checked"))
        self.index("RULE-101")
        result = self.run_validator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Invalid type", result.stdout + result.stderr)

    def test_invalid_body_delivery_value_fails(self):
        self.write("rules/RULE-102.md", RULE.format(rid="RULE-102", type="rule", delivery="verified", body_delivery="CHECKED (live-verified 2026-12-23)"))
        self.index("RULE-102")
        result = self.run_validator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Invalid body delivery value", result.stdout + result.stderr)

    def test_delivery_mismatch_fails(self):
        self.write("rules/RULE-103.md", RULE.format(rid="RULE-103", type="rule", delivery="implemented", body_delivery="not checked"))
        self.index("RULE-103")
        result = self.run_validator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Delivery mismatch", result.stdout + result.stderr)

    def test_matching_delivery_passes(self):
        self.write("rules/RULE-104.md", RULE.format(rid="RULE-104", type="rule", delivery="implemented", body_delivery="implemented — owner-verified on the local stack"))
        self.index("RULE-104")
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_related_without_wikilink_fails(self):
        self.write(
            "rules/RULE-105.md",
            """---
id: "RULE-105"
title: "Bare related"
type: "rule"
decision: "approved"
delivery: "not checked"
related: ["RULE-001"]
tags: ["spec/rule"]
---

# RULE-105 — Bare related

Decision: approved
Rule: a related entry without wikilink brackets creates no graph edge.
""",
        )
        self.index("RULE-105")
        result = self.run_validator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Related entry without wikilink", result.stdout + result.stderr)

    def test_index_missing_note_fails(self):
        self.write("rules/RULE-106.md", RULE.format(rid="RULE-106", type="rule", delivery="not checked", body_delivery="not checked"))
        result = self.run_validator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Index missing note", result.stdout + result.stderr)
        self.assertIn("RULE-106", result.stdout + result.stderr)

    def test_well_formed_note_passes(self):
        self.write("rules/RULE-107.md", RULE.format(rid="RULE-107", type="rule", delivery="not checked", body_delivery="not checked"))
        self.index("RULE-107")
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
