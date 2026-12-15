---
id: "RULE-006"
title: "Keep the updated skill until the operator chooses rollback"
type: "rule"
decision: "approved"
delivery: "implemented"
tags: ["spec/rule"]
related: ["[[FLOW-002]]", "[[Q-001]]"]
---

# RULE-006 — Keep the updated skill until the operator chooses rollback

Decision: approved — the product owner chose manual recovery in [[Q-001]].
Delivery: implemented — observed in [the installer](../../scripts/bapo.py) at d337e59.

## Approved recovery decision

If the project validator fails after the skill was replaced, keep the new skill installed. The operator decides whether to restore the previous copy. A contract error may predate the update.

## Recovery example

- After a failed check, the operator investigates the error. The updated skill stays active.
- If the operator requests rollback and the recovery checks pass, the previous copy becomes active.
- A failure before replacement is outside this rule.

## Observed CLI behavior

The following details describe implementation only. At d337e59, the CLI returns the validator’s exit status and reports whether the skill changed. After replacement it also explains how to roll back.

## Test evidence

On 2026-12-15, Python unittest on BAPO d337e59 passed `test_upgrade_replaces_tree_noop_preserves_backup_and_rollback_swaps` and `test_validation_failure_reports_installed_state_and_allows_rollback` in [test_bapo.py](../../tests/test_bapo.py). These cover replacement, backup retention, a failing validator and recovery.

On 2026-12-16 a separate temporary-project check at d337e59 ran an update with the current skill, a previous backup and a test validator that returned 7. The CLI returned 7 and reported “Skill unchanged.” All project files matched their pre-run bytes, including the backup and its checksum.
