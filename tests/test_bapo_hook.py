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

    def test_no_git_repo_skips_hook(self):
        shutil.rmtree(self.tmp / ".git")
        result = run_bapo("new", self.tmp)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.hook().exists())
        self.assertIn("no git repository", result.stdout)

    def test_custom_hooks_path_skips_hook(self):
        subprocess.run(["git", "-C", str(self.tmp), "config", "core.hooksPath", "githooks"], check=True)
        result = run_bapo("new", self.tmp)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.hook().exists())
        self.assertIn("core.hooksPath", result.stdout)

    def commit(self, *paths, message="t"):
        subprocess.run(["git", "-C", str(self.tmp), "add", *paths], check=True)
        return subprocess.run(["git", "-C", str(self.tmp), "-c", "user.name=t", "-c",
                               "user.email=t@example.com", "-c", "core.hooksPath=.git/hooks",
                               "commit", "-m", message],
                              capture_output=True, text=True)

    def test_commit_with_broken_contract_blocked(self):
        run_bapo("new", self.tmp)
        note = self.tmp / "contract" / "rules" / "RULE-001.md"
        note.write_text("# RULE-001 — Body only\n\nDecision: approved\n")  # frontmatter removed
        result = self.commit("contract/rules/RULE-001.md")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Missing frontmatter", result.stdout + result.stderr)  # the hook ran and reported

    def test_commit_with_valid_contract_passes(self):
        run_bapo("new", self.tmp)
        note = self.tmp / "contract" / "rules" / "RULE-001.md"
        note.write_text(note.read_text() + "\n")  # harmless whitespace edit
        result = self.commit("contract/rules/RULE-001.md")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_commit_outside_contract_unaffected(self):
        run_bapo("new", self.tmp)
        note = self.tmp / "contract" / "rules" / "RULE-001.md"
        note.write_text("# RULE-001 — Body only\n\nDecision: approved\n")  # broken, but not staged
        scratch = self.tmp / "scratch.txt"
        scratch.write_text("hello\n")
        result = self.commit("scratch.txt")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_deleted_contract_note_triggers_validation(self):
        run_bapo("new", self.tmp)
        for note in (self.tmp / "contract").rglob("*.md"):  # replace template examples first
            text = note.read_text(encoding="utf-8")
            if "example: true" in text:
                note.write_text(text.replace("example: true\n", ""), encoding="utf-8")
        extra = self.tmp / "contract" / "rules" / "RULE-005.md"
        extra.write_text(
            "---\n"
            'id: "RULE-005"\n'
            'title: "Fixture rule"\n'
            'type: "rule"\n'
            'decision: "approved"\n'
            'delivery: "not checked"\n'
            'tags: ["spec/rule"]\n'
            "---\n\n"
            "# RULE-005 — Fixture rule\n\n"
            "Decision: approved\n"
            "Delivery: not checked\n"
            "Rule: a second rule so a deletion can be staged.\n"
        )
        index = self.tmp / "contract" / "rules.md"
        index.write_text(index.read_text() + "\n- [[RULE-005]] — fixture note\n")
        self.commit(".", message="init")  # track everything so git rm applies
        # Break a DIFFERENT note so the post-deletion tree has a real defect to catch.
        other = self.tmp / "contract" / "rules" / "RULE-001.md"
        other.write_text("# RULE-001 — Body only\n\nDecision: approved\n")
        subprocess.run(["git", "-C", str(self.tmp), "rm", "-q", "contract/rules/RULE-005.md"], check=True)
        result = subprocess.run(["git", "-C", str(self.tmp), "-c", "user.name=t", "-c",
                                 "user.email=t@example.com", "commit", "-m", "delete"],
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)

    def test_exit0_insertion_variants_preserve_user_bytes(self):
        run_bapo("new", self.tmp)
        for raw in (b"#!/bin/sh\necho hi\nexit 0",
                    b"#!/bin/sh\necho hi\nexit 0\n\n",
                    b"#!/bin/sh\necho hi\r\nexit 0\r\n"):
            with self.subTest(raw=raw):
                self.hook().write_bytes(raw)
                self.module().provision_hook(self.tmp)
                data = self.hook().read_bytes()
                self.assertEqual(data.count(HOOK_START.encode()), 1)
                self.assertEqual(data.replace(self.module().HOOK_BLOCK.encode(), b"", 1), raw)  # user bytes preserved exactly

    def test_dead_exit_reported(self):
        import contextlib
        import io
        run_bapo("new", self.tmp)
        self.hook().write_text("#!/bin/sh\nexit 1\n")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.module().provision_hook(self.tmp)
        self.assertIn("may never run", buf.getvalue())
        self.assertEqual(self.hook().read_text().count(HOOK_START), 1)

    def test_dry_run_reports_hooks_path_skip(self):
        run_bapo("new", self.tmp)
        subprocess.run(["git", "-C", str(self.tmp), "config", "core.hooksPath", "githooks"], check=True)
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.module().provision_hook(self.tmp, dry_run=True)
        self.assertIn("core.hooksPath", buf.getvalue())
        self.assertNotIn("Would install", buf.getvalue())

    def test_update_provisions_missing_hook(self):
        run_bapo("new", self.tmp)
        self.hook().unlink()
        # --force: the source checkout may legitimately carry uncommitted test work.
        result = run_bapo("update", self.tmp, "--force")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.hook().is_file())

    def test_linked_worktree_gets_hook(self):
        run_bapo("new", self.tmp)
        self.commit(".", message="init")
        subprocess.run(["git", "-C", str(self.tmp), "worktree", "add", "-q", str(self.tmp / "wt")], check=True)
        wt = self.tmp / "wt"
        self.module().provision_hook(wt)
        # The linked worktree's .git is a FILE pointing at <main>/.git/worktrees/<name>.
        linked = self.tmp / ".git" / "worktrees" / "wt" / "hooks" / "pre-commit"
        self.assertTrue(linked.is_file(), "hook must land in the linked worktree's own hooks dir")
        self.assertIn(HOOK_START, linked.read_text())

    def test_non_utf8_hook_still_provisions(self):
        run_bapo("new", self.tmp)
        self.hook().write_bytes(b"#!/bin/sh\necho caf\xe9\n")
        self.module().provision_hook(self.tmp)
        data = self.hook().read_bytes()
        self.assertEqual(data.count(HOOK_START.encode()), 1)
        self.assertIn(b"caf\xe9", data)  # user content survives byte-identically

    def test_symlinked_hook_is_skipped(self):
        run_bapo("new", self.tmp)
        real = self.tmp / ".git" / "hooks" / "real-hook"
        real.write_text("#!/bin/sh\nexit 0\n")
        self.hook().unlink()
        self.hook().symlink_to(real)
        self.module().provision_hook(self.tmp)
        self.assertEqual(real.read_text(), "#!/bin/sh\nexit 0\n")  # target untouched
        self.assertTrue(self.hook().is_symlink())  # skip, never rewrite through the link

    def test_exit0_insertion_is_byte_stable(self):
        run_bapo("new", self.tmp)
        self.hook().write_text("#!/bin/sh\necho user check\nexit 0\n")
        self.module().provision_hook(self.tmp)
        after_insert = self.hook().read_bytes()
        self.module().provision_hook(self.tmp)
        self.assertEqual(after_insert, self.hook().read_bytes())  # no byte-changing re-run

    def test_non_ascii_staged_path_triggers_validation(self):
        run_bapo("new", self.tmp)
        note = self.tmp / "contract" / "rules" / "RULE-001.md"
        note.write_text("# RULE-001 — Body only\n\nDecision: approved\n")
        foreign = self.tmp / "contract" / "règles.md"
        foreign.write_text("# na\\303\\257ve\n")
        result = self.commit("contract/règles.md")
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
