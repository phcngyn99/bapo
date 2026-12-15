---
id: "RULE-007"
title: "Resolve conflicting requirements without losing prior decisions"
type: "rule"
decision: "proposed"
delivery: "implemented"
tags: ["spec/rule"]
related: ["[[RULE-005]]", "[[REL-001]]", "[[FLOW-004]]", "[[FLOW-006]]"]
---

# RULE-007 — Resolve conflicting requirements without losing prior decisions

Decision: proposed — reconstructed from [[AGENTS]] and the [change checks](../../.agents/skills/bapo/references/ripples.md).
Delivery: implemented — instructions inspected at d337e59.

Check whether the claims cover the same actor, event, conditions and product version. If both can apply, record their distinct scopes. If they conflict, inspect the owning notes, source authority and replacement history.

- During discovery or a handoff update, preserve both sources if no authorized replacement resolves the conflict. Open a question linking the affected IDs. Ask the responsible owner which takes precedence under [[RULE-002]]. Pause only dependent work.
- For contradictory implementation evidence, report the mismatch and check delivery separately. Do not infer a new decision from code, a test or the newest file timestamp.
- For an explicit replacement from the responsible owner, follow [[REL-001]]. Resolve the question with a link to the settling decision and follow [[RULE-005]].

For a pure question, follow [[RULE-001]]. Explain the conflict without editing the contract.

## Acceptance examples

- Buyers cannot cancel during packing, but staff may intervene. Different actors explain the difference. No precedence question is needed.
- Two policies give different cutoffs to the same buyer in the same state. Keep the last confirmed decision visible and flag applicability until the owner resolves the conflict.
- The application permits a prohibited action. Keep the approved rule and report the delivery gap.

## Evidence

On 2026-12-16, [two fresh OpenCode sessions](../../docs/eval/2026-12-16-contract-discovery.md) with the d337e59 skill identified the same conflict. The explicit handoff request produced an open question linking both approved rules. The earlier question about readiness produced only a reply. The sessions used different handoff contexts.
