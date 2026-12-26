# MEMORY archive

# MEMORY

## Current goal

- 2026-12-09 — Relocate the product-contract skill to `.agents/skills/product-contract/`, add `scripts/new-project.py` provisioning with tests, retarget all references, add `CHANGELOG.md`. Steps: (1) DONE skill moved and self-reference updated, (2) DONE in-vault references retargeted, validator PASS, commit 86d1dd2, spec+quality review approved, (3) DONE repo rules updated, commit 335db9f, spec+quality review approved, (4) DONE script + 5 unittest cases green, TDD red-green evidence, C1/I1 fixed and re-review approved (commits 4df7036, ae58a28), (5) DONE README updated, commit 070f02c, spec+quality review approved, (6) DONE changelog added, commit cb5247f, spec reviewed + inline quality check passed, (7) DONE end-to-end provisioning verified: provision exit 0, generated validator PASS, refusal exit 1, dry-run inert, suite 5/5 OK, tree clean. Plan: `docs/plans/2026-12-09-agents-skills-relocation.md`.
# MEMORY

## Current goal

- 2026-12-09 — Implement framework-driven product discovery for the product-contract skill per `docs/plans/2026-12-09-framework-driven-discovery.md` (design approved). Steps: (1) DONE `references/baccm.md` created, (2) DONE `references/elicitation.md` created, (3) DONE `references/grounding.md` created, (4) DONE `SKILL.md` rewritten, (5) DONE contract AGENTS.md assumption rule, (6) DONE README + CHANGELOG, (7) DONE full structural battery green (8 tests OK, validator PASS ×3, provisioning carries references), (8) DONE 5 live behavioral scenarios pass — evaluation report in design doc §16, one-question rule hardened from findings, (9) final review approved, merged into `develop`, pushed.
- Leather Nesting BAPO skill update completed: 135 specification IDs validated, contract and project instructions preserved, old skill backed up.
- 2026-12-25 — DONE bapo doctor (RULE-009; merged-pending decision; worktree .worktrees/bapo-doctor, branch feature/bapo-doctor, design docs/design/2026-12-25-bapo-doctor.md, plan docs/plans/2026-12-25-bapo-doctor.md). Verifiable steps: (1) python3 -m unittest discover -s tests green with doctor tests; (2) python3 contract-template/scripts/validate.py PASS; (3) doctor on a fixture with all four defect classes repairs them and the validator passes after; (4) the conflict case is reported, never repaired; (5) review gate passed (1 Critical + 4 Important found and fixed, f462bb4), latest-record refinement owner-confirmed and recorded in RULE-009, MEMORY bullet flipped. Remaining: the merge decision (owner).
