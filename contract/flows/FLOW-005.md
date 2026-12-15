---
id: "FLOW-005"
title: "Define a new feature with add"
type: "flow"
decision: "proposed"
tags: ["spec/flow"]
---

# FLOW-005 — Define a new feature with add

Decision: proposed — reconstructed from the [project skill](../../.agents/skills/bapo/SKILL.md) at d337e59.

A stakeholder requests `bapo add` for a capability outside the recorded behavior.

1. Retrieve affected decisions and identify the user need, intended outcome and boundaries.
2. Inspect dependencies using [[RULE-005]]. If the request changes an existing rule, use [[FLOW-006]] for that portion.
3. Resolve material gaps using [[RULE-002]]. Respect the recorded decision owner for each affected area.
4. Record agreed behavior, exceptions and examples. Identify unresolved dependencies and the next activity.

## Acceptance examples

- A shop wants a pickup reminder to reduce missed collections. Use the existing readiness state without reopening its definition.
- A coordinator suggests a reminder fee outside their authority. Keep the fee proposed and continue independent work on reminder timing.
- A request names a technology without a need. Establish the problem before recommending a mechanism.
