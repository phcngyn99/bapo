# MEMORY

## Current goal

- 2026-12-25 — Pre-commit contract-validation hook (worktree `.worktrees/bapo-hook`, branch `feature/bapo-pre-commit-hook`, design `docs/design/2026-12-25-bapo-pre-commit-hook.md`, plan `docs/plans/2026-12-25-bapo-pre-commit-hook.md`). Verifiable steps: (1) `python3 -m unittest discover -s tests` green with hook tests; (2) `python3 contract-template/scripts/validate.py` PASS; (3) a commit touching a broken `contract/` note is blocked by `.git/hooks/pre-commit`, a valid commit passes; (4) RULE-008 amended in `contract/` with hook provisioning + acceptance examples, `python3 contract/scripts/validate.py` PASS. ALL FOUR VERIFIED 2026-12-25: tests 80/80 OK; template validator PASS; the hook blocks a broken contract commit and reports the finding; RULE-008 amendment recorded, contract validator PASS. Review gate: READY per the delta reviewer's stated condition after two fix rounds (first review NEEDS-FIXES 10 findings; round-2 delta found F1 byte-slicing + F2/F3, all closed in `10a5d1e`). Merge pending the owner's decision.

## Project context (retained 2026-12-16, owner-provided)

- Reliability pass merged and pushed as `d337e59`: manifest-aware install, status, update preview and rollback, seven behavior probes, a pickup example, shorter skill references and roadmap. 53 tests, 3 example tests and both validators passed.
- Contract discovery merged and pushed as `b484c17`: all five modes documented, proposed domain/flow rules, approved RULE-005 (dependency review) and approved RULE-006 (manual rollback). OpenCode tested dependency review and conflict handling with fresh sessions; a conflict was durably recorded when asked to update the handoff.
- Open: live cross-model and long-term validation.
- Leather Nesting BAPO skill update completed: 135 specification IDs validated, contract and project instructions preserved, old skill backed up.
