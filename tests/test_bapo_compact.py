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


if __name__ == "__main__":
    unittest.main()
