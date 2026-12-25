"""Tests for the unreplaced-template-example guard in validate.py."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TEMPLATE = REPO / "contract-template"
VALIDATE = TEMPLATE / "scripts" / "validate.py"

REAL_NOTE = """---
id: "ENT-090"
title: "Real entity"
type: "entity"
decision: "approved"
tags: ["spec/entity"]
---

# ENT-090 — Real entity

Decision: approved
Meaning: A real approved entity added by the owner.
"""


class TestExampleGuard(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="validate-guard-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.vault = self.tmp / "contract"
        shutil.copytree(TEMPLATE, self.vault, ignore=shutil.ignore_patterns(".DS_Store", "__pycache__", ".obsidian"))

    def run_validator(self):
        return subprocess.run(
            [sys.executable, str(self.vault / "scripts" / "validate.py")],
            capture_output=True, text=True,
        )

    def test_fresh_template_passes(self):
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_example_beside_real_note_fails(self):
        (self.vault / "domain" / "ENT-090.md").write_text(REAL_NOTE, encoding="utf-8")
        result = self.run_validator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unreplaced template example", result.stdout + result.stderr)
        self.assertIn("ENT-001", result.stdout + result.stderr)

    def test_folder_with_only_real_notes_passes(self):
        for note in (self.vault / "domain").glob("*.md"):
            text = note.read_text(encoding="utf-8")
            note.write_text(text.replace("example: true\n", ""), encoding="utf-8")
        (self.vault / "domain" / "ENT-090.md").write_text(REAL_NOTE, encoding="utf-8")
        index = self.vault / "domain.md"
        index.write_text(index.read_text(encoding="utf-8") + "\n- [[ENT-090]] — fixture note\n", encoding="utf-8")
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
