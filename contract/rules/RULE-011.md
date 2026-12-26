---
id: "RULE-011"
title: "Sessions delegate heavy work to subagents and keep context for judgment"
type: "rule"
decision: "approved"
delivery: "implemented"
tags: ["spec/rule"]
related: ["[[RULE-010]]"]
---

# RULE-011 — Sessions delegate heavy work to subagents and keep context for judgment

Decision: approved — owner instruction 2026-12-26 ("encourage to use the subagents, not the main agent"), extending the context-economy target of [[RULE-010]] from what agents read to how they work: a session's own context is for judgment, interviewing, grounding and recording — not for bulk reading.

Delivery: implemented — the skill carries the duty and projects receive it via `update`.

## Approved behavior

A BAPO session dispatches subagents for the heavy work: broad exploration and audits, implementation waves, verification and test runs, anything long or independent. The session keeps its own context for what only it can do: conversation, elicitation, interpretation and grounding, decisions, contract edits, and the completion gate. Dispatch prompts are pointer-form per [[RULE-010]] — note IDs and file:line anchors, not pasted paragraphs — and the subagent's return comes back as conclusions with sources, not raw dumps.

Boundaries:

- The session never delegates its own same-turn disk reads of anything it is about to edit or record, and never delegates approval, grounding, or the contract validator's judgment — a subagent's output is cited evidence, never a decision.
- Subagent work is dispatched with bounded prompts and bounded expectations; a subagent that needs open-ended judgment beyond its brief returns the question instead of deciding.
- Delegation is the default for heavy work, not a prohibition: short, direct checks (a single file peek, a one-command verification) stay in the session when dispatching costs more than doing.

## Acceptance examples

- A session asked to survey a large implementation dispatches an explore subagent with note IDs and anchors, receives a conclusions summary with sources, and cites it — its own context never held the full files.
- A session about to amend [[RULE-007]] reads RULE-007 itself in the same turn — that read is never delegated, even though a subagent could have summarized it.
- A subagent returns "the evidence is ambiguous between the two notes" — the session resolves the ambiguity itself; the subagent does not pick a winner.

## Evidence

2026-12-26 — first exercised end to end: a read-heavy post-compaction integrity check of the leather-nesting contract was dispatched to a subagent with a pointer-form prompt (paths, expected counts, named checks — no pasted text), which returned sourced conclusions (file:line, counts, the validator's output line). The return caught a real regression (the Full-history pointer dropped from Home.md by a later sync commit) and correctly flagged one expectation in the dispatch itself as false — verified against the vault's full git history rather than invented. The session's own context held only the dispatch and the conclusions.
