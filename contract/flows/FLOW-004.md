---
id: "FLOW-004"
title: "Reconstruct an existing product with discover"
type: "flow"
decision: "proposed"
tags: ["spec/flow"]
---

# FLOW-004 — Reconstruct an existing product with discover

Decision: proposed — reconstructed from the [project skill](../../.agents/skills/bapo/SKILL.md) at d337e59.

An analyst requests `bapo discover` for a working product with incomplete notes.

1. Read existing decisions and coverage. Inspect relevant code, tests, manuals and available owner evidence.
2. Record what each source establishes, including revision and whether the check ran. Apply [[STATE-001]].
3. Identify discrepancies. Use [[RULE-005]] to preserve applicable decisions and [[RULE-007]] for conflicts.
4. Leave a handoff that separates observed behavior, approved intent and unresolved questions.

## Acceptance examples

- Code allows cancellation during packing and no decision covers that state. Describe the observed cutoff and ask whether to retain it.
- An approved rule prohibits cancellation during packing. Report the implementation mismatch. Do not ask the owner to approve the rule again.
- An inaccessible service prevents a runtime check. Name the missing evidence and continue independent analysis.
