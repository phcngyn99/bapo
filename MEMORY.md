# MEMORY

## Current goal

- 2026-12-25 — bapo compact (RULE-010; worktree .worktrees/bapo-compact, branch feature/bapo-compact, design docs/design/2026-12-25-bapo-compact.md, plan docs/plans/2026-12-25-bapo-compact.md). Verifiable steps: (1) python3 -m unittest discover -s tests green with compact tests; (2) both validators PASS; (3) handoff history archives around the CURRENT STATE marker, coverage untouched; (4) without the marker nothing is written; (5) superseded notes move to archive/ with links resolving, resolved questions stay; (6) --dry-run writes nothing; (7) review gate passed (2 Critical + 1 Important found and fixed with red tests, plus 6 minors folded; the marker now gates the whole run; 107 tests green), MEMORY bullet flipped. Remaining: the merge decision (owner).

## Project context (retained 2026-12-16, owner-provided)

- Reliability pass merged and pushed as `d337e59`: manifest-aware install, status, update preview and rollback, seven behavior probes, a pickup example, shorter skill references and roadmap. 53 tests, 3 example tests and both validators passed.
- Contract discovery merged and pushed as `b484c17`: all five modes documented, proposed domain/flow rules, approved RULE-005 (dependency review) and approved RULE-006 (manual rollback). OpenCode tested dependency review and conflict handling with fresh sessions; a conflict was durably recorded when asked to update the handoff.
- Open: live cross-model and long-term validation.
- Leather Nesting BAPO skill update completed: 135 specification IDs validated, contract and project instructions preserved, old skill backed up.
