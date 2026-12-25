# BAPO pre-commit hook Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** `bapo.py` provisions a git pre-commit hook that blocks any commit touching `contract/` when the contract validator fails.

**Architecture:** A marked POSIX-sh block is generated inline by `scripts/bapo.py` into `.git/hooks/pre-commit` (function `provision_hook`). `cmd_new` calls it after provisioning; `manage` calls it on `update` after the skill exchange, before the post-update validator run. Skips are reported, never fatal.

**Tech Stack:** Python 3 stdlib (`scripts/bapo.py`), POSIX sh (generated block), `unittest` (tests follow the `run_bapo` subprocess harness in `tests/test_bapo.py`).

**Working directory:** the worktree `.worktrees/bapo-hook`, branch `feature/bapo-pre-commit-hook`. Run tests with `python3 -m unittest discover -s tests` from the worktree root. Baseline: 62/62 green (commit 4754bc4).

Git commits inside tests need an identity: use `git -c user.name=t -c user.email=t@example.com commit …`.

---

### Task 1: `provision_hook` creates an executable hook on `new`

**Files:**
- Create: `tests/test_bapo_hook.py`
- Modify: `scripts/bapo.py`

**Step 1: Write the failing test**

```python
"""Tests for the pre-commit contract-validation hook provisioned by scripts/bapo.py."""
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


if __name__ == "__main__":
    unittest.main()
```

**Step 2: Run to verify it fails** — `python3 -m unittest tests.test_bapo_hook -v` → FAIL (no hook created).

**Step 3: Minimal implementation** in `scripts/bapo.py` (after `move()`):

```python
HOOK_START = "# >>> bapo contract validation (managed block; replaced wholesale by bapo.py update) >>>"
HOOK_END = "# <<< bapo contract validation <<<"
HOOK_BLOCK = f"""{HOOK_START}
if git diff --cached --name-only | grep -q '^contract/'; then
  if [ -f contract/scripts/validate.py ]; then
    python3 contract/scripts/validate.py || exit 1
  else
    echo "bapo: contract/scripts/validate.py not found; skipping contract validation" >&2
  fi
fi
{HOOK_END}
"""


def provision_hook(project, dry_run=False):
    if dry_run:
        print("Would install the pre-commit contract-validation hook.")
        return
    if not (project / ".git").is_dir():
        print("No git repository; pre-commit hook not installed.")
        return
    configured = subprocess.run(["git", "-C", str(project), "config", "core.hooksPath"],
                                capture_output=True, text=True)
    if configured.returncode == 0 and configured.stdout.strip():
        print(f"core.hooksPath is set to '{configured.stdout.strip()}'; pre-commit hook not installed.")
        return
    hook = project / ".git" / "hooks" / "pre-commit"
    try:
        hook.parent.mkdir(parents=True, exist_ok=True)
        if hook.exists():
            text = hook.read_text(encoding="utf-8")
            start = text.find(HOOK_START)
            if start >= 0:
                end = text.find(HOOK_END, start)
                if end < 0:
                    print("Existing hook has an unterminated BAPO block; left untouched.")
                    return
                hook.write_text(text[:start] + HOOK_BLOCK + text[end + len(HOOK_END):], encoding="utf-8")
            else:
                hook.write_text(text.rstrip("\n") + "\n" + HOOK_BLOCK + "\n", encoding="utf-8")
        else:
            hook.write_text("#!/bin/sh\n" + HOOK_BLOCK + "\n", encoding="utf-8")
            hook.chmod(0o755)
    except OSError as error:
        print(f"Pre-commit hook not installed: {error}")
        return
    print(f"Pre-commit hook installed at {hook}.")
```

Call it in `cmd_new`: in the dry-run branch add `provision_hook(project, dry_run=True)` before `return`; after the real installation (after the `undo.pop_all()`) add `provision_hook(project)`.

**Step 4: Run test — PASS.**

**Step 5: Commit** `git add -A && git commit -m "feat: provision a pre-commit contract-validation hook on new"`

---

### Task 2: Idempotent replacement

**Files:** `tests/test_bapo_hook.py`, `scripts/bapo.py`

**Step 1: Failing test** — after `new`, re-run `new` must refuse, so exercise replacement via a second provisioning call: run `new`, capture hook text, then run `update` (fresh install is already current → update exits early without provisioning!). So instead: delete the skill dir is wrong. Simplest honest path: call the function twice through `new` on two repos? No — test replacement by directly invoking the module:

```python
    def test_reprovision_replaces_block_in_place(self):
        run_bapo("new", self.tmp)
        before = self.hook().read_text()
        spec = importlib.util.spec_from_file_location("bapo", SCRIPT)
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        module.provision_hook(self.tmp)
        after = self.hook().read_text()
        self.assertEqual(before, after)  # idempotent: identical bytes
        self.assertEqual(after.count(HOOK_START), 1)
```

(add `import importlib.util` at top.)

**Step 2: Run — PASS or FAIL?** The Task-1 code already replaces between markers, so this should pass; if it fails, fix the replacement slice. This test pins the invariant.

**Step 3: Commit** `git commit -am "test: pin idempotent hook block replacement"`

---

### Task 3: Insert before a trailing `exit 0`

**Files:** `tests/test_bapo_hook.py`, `scripts/bapo.py`

**Step 1: Failing test**

```python
    def test_existing_hook_exit_zero_gets_block_before_it(self):
        run_bapo("new", self.tmp)
        user_hook = "#!/bin/sh\necho user check\nexit 0\n"
        self.hook().write_text(user_hook)
        spec = importlib.util.spec_from_file_location("bapo", SCRIPT)
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        module.provision_hook(self.tmp)
        text = self.hook().read_text()
        self.assertIn("echo user check", text)
        self.assertEqual(text.count(HOOK_START), 1)
        self.assertLess(text.index(HOOK_END), text.rindex("exit 0"))
        self.assertTrue(text.endswith("exit 0\n"))
```

**Step 2: Run — FAIL** (current code appends after `exit 0`).

**Step 3: Implement** — in `provision_hook`, the no-marker branch becomes:

```python
            else:
                lines = text.rstrip("\n").split("\n")
                if lines and lines[-1].strip() == "exit 0":
                    body = "\n".join(lines[:-1]) + "\n" + HOOK_BLOCK + "\n" + lines[-1] + "\n"
                else:
                    body = text.rstrip("\n") + "\n" + HOOK_BLOCK + "\n"
                hook.write_text(body, encoding="utf-8")
```

**Step 4: Run — PASS.**

**Step 5: Commit** `git commit -am "feat: insert the hook block before a trailing exit 0"`

---

### Task 4: Skips — no git, custom hooksPath

**Files:** `tests/test_bapo_hook.py`

**Step 1: Failing tests**

```python
    def test_no_git_repo_skips_hook(self):
        shutil.rmtree(self.tmp / ".git")
        result = run_bapo("new", self.tmp)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.hook().exists())
        self.assertIn("No git repository", result.stdout)

    def test_custom_hooks_path_skips_hook(self):
        subprocess.run(["git", "-C", str(self.tmp), "config", "core.hooksPath", "githooks"], check=True)
        result = run_bapo("new", self.tmp)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.hook().exists())
        self.assertIn("core.hooksPath", result.stdout)
```

**Step 2: Run — PASS** (Task-1 code already skips; the tests pin the behavior).

**Step 3: Commit** `git commit -am "test: pin hook skip conditions (no git, core.hooksPath)"`

---

### Task 5: End-to-end commit blocking

**Files:** `tests/test_bapo_hook.py`

**Step 1: Failing tests** (commit inside the temp repo; identity via `-c` flags; `cwd=self.tmp`)

```python
    def commit(self, *paths, message="t"):
        subprocess.run(["git", "-C", str(self.tmp), "add", *paths], check=True)
        return subprocess.run(["git", "-C", str(self.tmp), "-c", "user.name=t", "-c",
                               "user.email=t@example.com", "commit", "-m", message],
                              capture_output=True, text=True)

    def test_commit_with_broken_contract_blocked(self):
        run_bapo("new", self.tmp)
        note = self.tmp / "contract" / "rules" / "RULE-001.md"
        note.write_text("# RULE-001 — Body only\n\nDecision: approved\n")  # frontmatter removed
        result = self.commit("contract/rules/RULE-001.md")
        self.assertNotEqual(result.returncode, 0)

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
```

Note: `new` provisions the hook AFTER creating contract files, so the initial commit-less repo contains the template contract; a whitespace edit stays valid. The broken-contract test relies on the fixture being broken on disk when staged — the validator reads the worktree, which matches.

**Step 2: Run — expected PASS** (the Task-1 block already implements the behavior; these pin it end-to-end). If the broken-contract commit is NOT blocked, debug the block (grep pattern, cwd) before proceeding.

**Step 3: Commit** `git commit -am "test: end-to-end pre-commit blocking on contract changes"`

---

### Task 6: `update` provisions a missing hook

**Files:** `tests/test_bapo_hook.py`, `scripts/bapo.py`

**Step 1: Failing test**

```python
    def test_update_provisions_missing_hook(self):
        run_bapo("new", self.tmp)
        self.hook().unlink()
        result = run_bapo("update", self.tmp)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.hook().is_file())
```

**Step 2: Run — FAIL** (update never provisions).

**Step 3: Implement** — in `manage()`, in the update path after the `changed` exchange block and BEFORE `validate(validator, changed)`:

```python
    if args.command == "update":
        provision_hook(args.project)
```

(Position it so `--check` and `status`/`rollback` early-returns already happened.)

**Step 4: Run — PASS.**

**Step 5: Commit** `git commit -am "feat: provision the hook on update"`

---

### Task 7: Full suite + validator

**Step 1:** `python3 -m unittest discover -s tests` → expect 62 + new tests, 0 failures.
**Step 2:** `python3 contract-template/scripts/validate.py` → PASS.
**Step 3:** Commit any stragglers: `git commit -am "chore: hook wave complete"` (or skip if clean).

---

### Task 8: Record the behavior in BAPO's own contract

**Files:**
- Modify: `contract/rules/RULE-008.md` (amendment: the installer also provisions the pre-commit hook — scope, skips, idempotency, escape hatch; acceptance examples: fresh install gains hook; commit touching broken contract blocked; commit outside contract/ unaffected)
- Modify: `contract/Home.md` (handoff bullet for this scope + coverage row "Mechanical enforcement" → reviewed, link RULE-008)

Follow the bapo skill's persistence rules: read both files from disk in the same turn, read the affected TERM/RULE references, run `python3 contract/scripts/validate.py` after the edit.

**Commit** `git commit -am "docs(contract): record hook provisioning in RULE-008"`

---

### Task 9: docs touch-up (optional, small)

- `docs/guide.md`: one sentence under installation — projects get a pre-commit hook that validates the contract on commit; `--no-verify` bypasses.

**Commit** `git commit -am "docs: note the pre-commit hook in the guide"`
