---
id: "FLOW-003"
title: "Start a new product with init"
type: "flow"
decision: "proposed"
tags: ["spec/flow"]
---

# FLOW-003 — Start a new product with init

Decision: proposed — reconstructed from the [project skill](../../.agents/skills/bapo/SKILL.md) at d337e59.

A product owner requests `bapo init` for a new product.

1. Establish the target project. Read its instructions and check for an existing [[TERM-001]] before creating anything.
2. If the project lacks a contract, use the available template and point the project instructions to the local skill. Treat example notes as placeholders.
3. Establish the problem, users, desired outcome and scope before recommending behavior. Use [[RULE-002]] for missing decisions.
4. Record the next activity, supporting decisions and remaining gaps in the handoff.

## Acceptance examples

- An owner wants shorter queues for pickup customers. Retain that objective and ask about the highest-impact missing detail.
- A target already contains a handoff. Preserve it and determine whether [[FLOW-001]] applies. Never overwrite it to start again.
- If the target is ambiguous, establish the directory before creating files.
