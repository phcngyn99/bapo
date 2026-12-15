---
id: "RULE-004"
title: "Sync corrects the session from disk"
type: "rule"
decision: "proposed"
delivery: "implemented"
tags: ["spec/rule"]
related: ["[[RULE-001]]", "[[RULE-003]]"]
---

# RULE-004 — Sync corrects the session from disk

Decision: proposed — wording reconstructed from the shipped Sync instructions at e26d047.
Delivery: implemented — see the Sync section of the project skill.

On `bapo sync` or an equivalent request, read the handoff and coverage in Home.md, all relevant notes and values.yaml from disk in this turn. State the scope, current mode if any, approved decisions, open gaps and next step. Name and correct earlier session claims that conflict with the record. Start no mode, ask no discovery questions and write nothing.

## Acceptance examples

- A session claims cancellation remains available until delivery. No note supports that claim. Identify the unsupported claim and withdraw it without inventing a replacement.
- If the project has no contract, explain that and point to the start or resume instructions. Do not create files.

## Evidence

[Cycle 22](../../docs/eval/2026-12-11-bapo-sync-cycle.md) tested OpenCode on BAPO revision 37883aa on 2026-12-11. The agent corrected an unsupported cancellation claim. Project checksums matched under a read-only constraint. The missing-contract case was outside that run.
