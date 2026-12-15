---
id: "FLOW-001"
title: "Resume discovery after a requirement changes"
type: "flow"
decision: "proposed"
tags: ["spec/flow"]
---

# FLOW-001 — Resume discovery after a requirement changes

Decision: proposed
Actor: Product owner and a fresh agent
Preconditions: The project has a [[TERM-001]] with a handoff and a recorded change.
Rules: [[RULE-001]], [[RULE-002]], [[RULE-005]]

1. The owner requests `bapo resume`. The agent reads the current scope, coverage and linked notes from disk.
2. The agent follows [[REL-001]] to the current decision and checks affected dependencies. It distinguishes approval from delivery using [[STATE-001]].
3. The agent applies [[RULE-005]] as soon as it detects a changed dependency. If a question remains necessary, it follows [[RULE-002]].
4. The agent updates the handoff with the next activity, affected IDs, remaining gaps and evidence needed.

Outcome: The next session can continue without the previous chat.
Alternatives / failure: If evidence conflicts, preserve the recorded decision and explain which dependent work must wait. A read-only question follows [[RULE-001]].
Open questions: None in this flow.

## Acceptance examples

- A fresh session receives a changed ferry agreement. Apply [[RULE-005]] even when the owner did not request a review.
- A handoff awaits a provider response. Without new evidence, preserve that gap and continue only independent work.
- If the user asks only for an answer, follow [[RULE-001]] without updating the handoff.

Source — Project skill at d337e59, resume and completion instructions.
