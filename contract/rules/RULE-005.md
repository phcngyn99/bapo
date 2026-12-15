---
id: "RULE-005"
title: "Review affected requirements when a dependency changes"
type: "rule"
decision: "approved"
delivery: "implemented"
tags: ["spec/rule"]
related: ["[[FLOW-001]]", "[[RULE-002]]"]
---

# RULE-005 — Review affected requirements when a dependency changes

Decision: approved — the product owner confirmed automatic review of affected requirements while preserving unrelated confirmed decisions.
Delivery: implemented — policy inspected in the project skill and its BACCM and elicitation references at d337e59. Live behavior across models remains unverified.

When BAPO detects a dependency change during discovery or resume, review affected requirements without waiting for a separate request. Follow relevant links and check which conditions still hold. Preserve unrelated confirmed decisions without asking the owner to repeat them.

Review does not revoke approval. If applicability remains uncertain, identify the gap and preserve the prior decision until an authorized replacement is established.

## Related guidance

[[AGENTS]] also identifies contradictions and recorded review triggers. Age alone does not require another interview.

The [elicitation guidance](../../.agents/skills/bapo/references/elicitation.md) applies when choosing the next action. Inspect available evidence first. Ask only if an unresolved gap matters to the next activity. No minimum question count applies. If a time or effort budget ends, record the remaining gap. Never infer completion from the budget.

## Acceptance examples

- A fresh session finds a current approved rule and no material gap. Continue without asking for confirmation again.
- An agreement that determines a fare changes. Review the fare and retain the independent cancellation decision. Preserve prior approval while current applicability remains uncertain.
- A new agreement explicitly preserves the fare. Complete the review without reopening the fare decision or asking for confirmation.

## Evidence

The [evaluation runner](../../scripts/eval_bapo.py) checks the fare and cancellation scenario with an explicit review prompt. The six offline runner tests passed on BAPO d337e59 on 2026-12-15. They check scoring and replay. A [fresh OpenCode session](../../docs/eval/2026-12-16-contract-discovery.md) on 2026-12-15 with the d337e59 skill received only the change and a resume request. It reopened the fare question, preserved the approval and left the unrelated cancellation note byte-identical. This result covers one session.
