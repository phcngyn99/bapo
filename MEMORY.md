# MEMORY

## Current goal

- 2026-12-25 — DONE bapo doctor (RULE-009; merged-pending decision; worktree .worktrees/bapo-doctor, branch feature/bapo-doctor, design docs/design/2026-12-25-bapo-doctor.md, plan docs/plans/2026-12-25-bapo-doctor.md). Verifiable steps: (1) python3 -m unittest discover -s tests green with doctor tests; (2) python3 contract-template/scripts/validate.py PASS; (3) doctor on a fixture with all four defect classes repairs them and the validator passes after; (4) the conflict case is reported, never repaired; (5) review gate passed (1 Critical + 4 Important found and fixed, f462bb4), latest-record refinement owner-confirmed and recorded in RULE-009, MEMORY bullet flipped. Remaining: the merge decision (owner).

## Project context (retained 2026-12-16, owner-provided)

- Reliability pass merged and pushed as `d337e59`: manifest-aware install, status, update preview and rollback, seven behavior probes, a pickup example, shorter skill references and roadmap. 53 tests, 3 example tests and both validators passed.
- Contract discovery merged and pushed as `b484c17`: all five modes documented, proposed domain/flow rules, approved RULE-005 (dependency review) and approved RULE-006 (manual rollback). OpenCode tested dependency review and conflict handling with fresh sessions; a conflict was durably recorded when asked to update the handoff.
- Open: live cross-model and long-term validation.
- Leather Nesting BAPO skill update completed: 135 specification IDs validated, contract and project instructions preserved, old skill backed up.
