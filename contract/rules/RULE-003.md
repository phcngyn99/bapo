---
id: "RULE-003"
title: "Help explains how to begin"
type: "rule"
decision: "proposed"
delivery: "implemented"
tags: ["spec/rule"]
related: ["[[RULE-001]]", "[[RULE-004]]"]
---

# RULE-003 — Help explains how to begin

Decision: proposed — wording reconstructed from the shipped Help instructions at e26d047.
Delivery: implemented — see the Help section of the project skill.

When someone asks for `bapo help` or equivalent guidance, show the documentation modes table. Explain that help starts no mode and records nothing. Point to `contract/AGENTS.md` and the skill instructions for starting or resuming. Do not start discovery or write files. Handle a subsequent request on its own terms.

## Acceptance examples

- A first-time user asks for help. The response explains init, discover, resume, add and update and where to start.
- An interrupted session has a pending question. Help leaves the question and handoff unchanged. Only a subsequent request to resume continues discovery.

## Evidence

[Cycle 21](../../docs/eval/2026-12-11-bapo-help-cycle.md) tested OpenCode on BAPO revision 82d9ba0 on 2026-12-11. Project checksums matched. The response omitted the table's completion column. This run constrained writes and did not establish exact table fidelity.
