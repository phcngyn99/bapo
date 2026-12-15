---
id: "RULE-001"
title: "Name-mention and bapo ask answer from the contract by default"
type: "rule"
decision: "approved"
delivery: "implemented"
tags: ["spec/rule"]
---

# RULE-001 — Name-mention and bapo ask answer from the contract by default

Decision: approved
Delivery: implemented — the Consult section shipped in `.agents/skills/bapo/SKILL.md` on the feature branch merged 2026-12-11.
Source / rationale: Owner decisions 2026-12-11 (Captain, this session): users address BAPO by name as an assistant ("bapo tell me about flow 1"); the owner chose "both" triggers (implicit name-mention plus the explicit `bapo ask` command), then amended the semantics — answering from the contract is the default behavior, and BAPO chooses the mode from that grounding, rather than consulting merely in addition to a mode.
Related: [[RULE-002]], [[RULE-003]], [[RULE-004]]

Rule: When the human addresses BAPO by name ("bapo …") or uses the explicit "bapo ask …", answering from the contract is the default behavior, and mode selection follows from that grounding: the agent reads Home.md and the owning notes for the topic from disk, cites each claim's note ID, and labels what is approved, proposed, or observed. From that grounding the agent chooses the mode the request needs — `add` or `update` when the human asks to record or change something, `resume` when continuing a recorded scope — and states the choice in one sentence; a pure question needs no mode.
Exceptions: A consult reply records nothing and triggers no discovery by itself; an answered question is not a decision made. When the contract cannot answer, the agent names the specific missing note and offers to record it. The reply must cite the owning note ID for every claim, must label what is approved, proposed, or observed, and must name what the contract lacks when it cannot fully answer; the layout beyond those invariants is the agent's.

Acceptance examples:
- Given a contract with an approved RULE-* note on a topic, when the human asks "bapo <topic question>", then the reply cites that note ID and labels the claim approved, without starting a mode or writing any file.
- Given a contract with no note covering the asked topic, when the human asks "bapo ask <topic>", then the reply names the specific missing note and offers `add` or `update`, instead of answering from memory.

Evidence: Behavioral — eval cycle 23 (`docs/eval/2026-12-11-bapo-consult-cycle.md`) exercised the reply shape with zero writes; cycle 22 already showed the underlying drift-correction behavior. Acceptance examples have not been executed as automated tests.
