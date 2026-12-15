---
id: "FLOW-006"
title: "Change agreed behavior with update"
type: "flow"
decision: "proposed"
tags: ["spec/flow"]
---

# FLOW-006 — Change agreed behavior with update

Decision: proposed — reconstructed from the [project skill](../../.agents/skills/bapo/SKILL.md) at d337e59.

A decision owner requests `bapo update` for an existing requirement. Skill installation uses [[FLOW-002]] instead.

1. Locate the owning note, current decision, source and affected references. Record the reason if known.
2. Distinguish an explicit replacement from a suggestion or unresolved conflict using [[RULE-007]].
3. For an authorized replacement, preserve history using [[REL-001]]. Follow [[RULE-005]] across examples, values, indexes, open questions and dependent flows.
4. Mark obsolete verification evidence stale. Record outstanding delivery work separately from approval and refresh the handoff.

## Acceptance examples

- The owner moves the cancellation cutoff from ready to packing. Link the old and new rules and check the exact packing boundary. Earlier test results cannot verify the new behavior.
- The owner asks what an earlier cutoff might cost. Answer without replacing the existing rule.
- The owner changes a cutoff without explaining why. Preserve the decision and leave its rationale unknown.
