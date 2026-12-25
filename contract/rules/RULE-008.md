---
id: "RULE-008"
title: "Protect project files during installation and upgrades"
type: "rule"
decision: "proposed"
delivery: "implemented"
tags: ["spec/rule"]
related: ["[[FLOW-007]]", "[[FLOW-002]]", "[[RULE-006]]", "[[RULE-009]]"]
---

# RULE-008 — Protect project files during installation and upgrades

Decision: proposed — reconstructed from [the installer](../../scripts/bapo.py) and [guide](../../docs/guide.md) at d337e59.
Delivery: implemented — see the limited compatibility evidence below.

## Project boundary

Install the skill under the target project's `.agents/skills/bapo/`. Preserve unrelated skills and existing root instructions. Refuse provisioning if the contract or BAPO skill already exists. A skill upgrade replaces only the installed skill and manages its backup. It does not migrate the contract, rewrite project instructions or update the project's validator.

## Approved amendment — pre-commit contract-validation hook (2026-12-25)

Decision: approved — the owner approved the design in session on 2026-12-25 (mechanical enforcement of the contract validator, no CI). Delivery: implemented on the feature branch; see the hook tests.

On `new` and on `update`, the installer provisions the project's git `pre-commit` hook with a managed block that runs `python3 contract/scripts/validate.py` whenever a commit stages paths under `contract/`; a failing validation blocks the commit. Scope and limits:

- The block is delimited by BAPO markers and replaced wholesale on re-provisioning; hooks outside the markers are never modified. An existing hook whose last line is exactly `exit 0` receives the block before that line so the validation actually runs; a hook ending in any other unconditional `exit` gets the block appended with a report that it may never run.
- Linked worktrees are supported: their `.git` file resolves to the worktree's own git directory and the hook installs there (pre-commit hooks are per-worktree).
- The hook operates on bytes and refuses a symbolic-link hook; non-ASCII staged paths are matched because the block disables `core.quotepath` for its diff.
- Skips, reported and never fatal: no `.git`; a custom `core.hooksPath`; a symbolic-link hook; hook write errors.
- Missing `contract/scripts/validate.py` → the block exits 0 with a notice.
- Git's own `--no-verify` is the bypass; no environment-variable bypass exists.
- `--check`, `status` and `rollback` never touch hooks. Rollback does not remove the hook.

The mechanical-repair counterpart to this gate is [[RULE-009]]: `bapo.py doctor` auto-fixes the unambiguous validator findings (missing frontmatter derivable from the note's own body lines, missing index entries, status-line sync, single-synonym wording) and only reports the judgment calls. The installer's contract-writing boundary is defined there.

## Compatibility and recovery

- Use the installed manifest to compare original file checksums with current files. Report local differences separately from source changes.
- A legacy copy without a manifest can adopt one when its files match the source. Stop on divergent legacy files, invalid manifests, local edits or dirty source unless the maintainer explicitly overrides those checks.
- Preserve local work independently before a forced replacement. Even a forced update must refuse an untrusted backup or a missing skill entry point.
- Keep the last installation available for manual recovery. A no-op preserves the backup. Rollback requires an intact backup and unchanged, recognizable current installation. A restored legacy copy may lack a manifest, so a second swap is not guaranteed.
- Follow [[RULE-006]] if the project validator fails after replacement. Only run updates against trusted projects because the installer executes their validator when present.

## Acceptance examples

- A project has a different skill and custom instructions. Installation adds BAPO while preserving both.
- A maintainer deletes a paragraph from an installed skill. A normal update refuses to overwrite it. Preview leaves the project unchanged.
- A project has an edited backup. A forced update refuses to rotate it.
- A fresh install in a git project gains an executable pre-commit hook carrying the BAPO markers.
- A commit staging a contract note whose frontmatter was removed is blocked with the validator's findings; a commit touching no `contract/` path is unaffected.
- A project with a hand-written pre-commit hook ending in `exit 0` gains the BAPO block before that line; the user's lines stay byte-identical.
- A linked worktree provisions its own hook under its resolved git directory; re-provisioning leaves the hook bytes identical.
- An `update` on an existing installation provisions the hook when it is missing; a re-run leaves the hook bytes identical.

## Evidence and limits

See the [historical snapshot checks](../../docs/eval/2026-12-16-contract-discovery.md). These checks establish file preservation in the tested cases. They do not establish compatibility with every historical contract schema, host or future release.
