# Design — BAPO pre-commit contract validation hook

Date: 2026-12-25 · Status: approved (owner confirmed in session) · Branch: feature/bapo-pre-commit-hook

## Understanding summary

- **What:** `scripts/bapo.py` provisions a git `pre-commit` hook in the target project. Any commit with staged paths under `contract/` runs `python3 contract/scripts/validate.py`; a failing validation blocks the commit.
- **Why:** The leather-nesting contract audit (2026-12-25) proved format damage escapes the agent-run validator when the agent skips it — 13 frontmatter-less notes invisible to validation and to Obsidian's Bases views. Enforcement must be a property of the repository, not agent discipline.
- **Who:** Every project provisioned by `bapo.py new` and every existing installation refreshed by `bapo.py update`.
- **Constraints (owner rulings):** validate only `contract/` changes; provisioned by both `new` and `update`; existing pre-commit hooks gain an appended marked block, never overwritten; re-runs replace the block in place.
- **Non-goals:** no CI; no other hook types; no product-code linting; no semantic checks beyond the validator's own scope.

## Decision log

| Decision | Alternatives considered | Why chosen |
|---|---|---|
| Hook block generated inline by `bapo.py` | Ship `hook.sh` in the skill tree; adopt the `pre-commit` framework | Generated code touches no skill files, so the manifest/checksum machinery and RULE-008's skill-tree boundary stay clean; no external dependency (YAGNI) |
| Trigger only on staged `contract/` paths | Validate every commit | Everyday commits stay fast; the risky commits are exactly the contract ones |
| Provision on `new` and `update` | `new` only; explicit subcommand | Existing projects (leather-nesting) gain enforcement on their next update without re-provisioning |
| Append a marked block to an existing hook | Skip if a hook exists; `core.hooksPath` takeover | User hooks are preserved byte-identical; markers make re-runs idempotent |
| Insert before a trailing `exit 0` | Append unconditionally | A hand-written hook usually ends `exit 0`; a block appended after it would never run |
| Deletions trigger validation | Filter to added/modified only | `git rm` removes the worktree file, so the validator sees the post-deletion tree and catches link breakage — the graph-view failure mode. Known rare false positive: `git rm --cached` only |
| No bypass env var | `BAPO_SKIP_VALIDATE=1` | Git's own `--no-verify` is the escape hatch (YAGNI) |
| Hook failures are non-fatal to install | Refuse the install | A hook must never prevent the skill/contract installation itself; the gap is reported |

## Assumptions

- Hook paths are relative to the repository root (git runs hooks with the repo top-level as CWD).
- A new hook file carries `#!/bin/sh` so git can exec it; an existing hook's file mode is left untouched.
- A custom `core.hooksPath` is respected by skipping (the installer does not take over the setting).
- `contract/scripts/validate.py` missing → the block still installs and exits 0 with a stderr notice.
- Ruby's YAML availability remains the validator's existing requirement, unchanged.

## Final design

Hook block (managed, replaced wholesale between markers):

```sh
# >>> bapo contract validation (managed block; replaced wholesale by bapo.py update) >>>
if git diff --cached --name-only | grep -q '^contract/'; then
  if [ -f contract/scripts/validate.py ]; then
    python3 contract/scripts/validate.py || exit 1
  else
    echo "bapo: contract/scripts/validate.py not found; skipping contract validation" >&2
  fi
fi
# <<< bapo contract validation <<<
```

Installer integration:

- `cmd_new`: dry-run resolves the same skip checks and prints the honest plan; real run provisions the hook after the contract and skill land.
- `manage` (update): provisions/refreshes the hook on every update run that writes — including when the skill is already current — before the post-update validator run. `--check` never touches hooks; `rollback` never touches hooks.
- Skips, reported not fatal: no `.git`, custom `core.hooksPath`, hook write errors.

Testing: `tests/test_bapo_hook.py` over temp git repositories (the `run_bapo` harness), covering: executable hook on `new`; idempotent replacement; insertion before a trailing `exit 0`; skips (no git, hooksPath); commit blocking on a broken contract; commit passing on a valid contract; non-contract commits unaffected; `update` provisioning a missing hook.

Contract recording: RULE-008 (installer project boundary) is amended in BAPO's own `contract/` to include hook provisioning, with acceptance examples, before the behavior ships; Home.md handoff updated in the same turn.
