"""Tests for the pre-commit contract-validation hook provisioned by scripts/bapo.py."""
import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "bapo.py"
HOOK_START = "# >>> bapo contract validation (managed block; replaced wholesale by bapo.py update) >>>"
HOOK_END = "# <<< bapo contract validation <<<"


def run_bapo(*args, cwd=REPO_ROOT):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], cwd=cwd,
                          capture_output=True, text=True)


class HookTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="bapo-hook-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        subprocess.run(["git", "init", "-q", str(self.tmp)], check=True)

    def hook(self):
        return self.tmp / ".git" / "hooks" / "pre-commit"

    def test_new_provisions_executable_hook(self):
        result = run_bapo("new", self.tmp)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.hook().is_file())
        self.assertTrue(self.hook().stat().st_mode & 0o111)
        text = self.hook().read_text()
        self.assertIn(HOOK_START, text)
        self.assertIn(HOOK_END, text)
        self.assertIn("#!/bin/sh", text)
        self.assertIn("contract/scripts/validate.py", text)

    def module(self):
        spec = importlib.util.spec_from_file_location("bapo", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_reprovision_replaces_block_in_place(self):
        run_bapo("new", self.tmp)
        before = self.hook().read_text()
        self.module().provision_hook(self.tmp)
        after = self.hook().read_text()
        self.assertEqual(before, after)  # idempotent: identical bytes
        self.assertEqual(after.count(HOOK_START), 1)
        self.assertEqual(after.count(HOOK_END), 1)

    def test_existing_hook_exit_zero_gets_block_before_it(self):
        run_bapo("new", self.tmp)
        self.hook().write_text("#!/bin/sh\necho user check\nexit 0\n")
        self.module().provision_hook(self.tmp)
        text = self.hook().read_text()
        self.assertIn("echo user check", text)
        self.assertEqual(text.count(HOOK_START), 1)
        self.assertLess(text.index(HOOK_END), text.rindex("exit 0"))
        self.assertTrue(text.endswith("exit 0\n"))


if __name__ == "__main__":
    unittest.main()
