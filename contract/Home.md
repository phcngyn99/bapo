# BAPO product contract

Read [[Product]] for the objective, users and intended outcome. Start with [[AGENTS]]. This vault is a specification for humans and AI agents; documentation approval does not mean implementation.

## Browse

- [[glossary|Terms]]
- [[domain|Entities, relationships and states]]
- [[rules|Rules and questions]]
- [[flows|User flows]]
- [[views/Product.canvas|Product relationship map]]

## Review rules

![[views/Rules.base]]

## Review open and deferred questions

![[views/Questions.base]]

## How we work

Discuss a concrete example, record the decision in its ID note, and follow related links. Existing source/rationale, exceptions and acceptance examples are retained. All notes remain readable as files outside Obsidian.

Graph view shows note links. Use a local graph around a rule to inspect its references. Canvas provides a selected labeled map; it is not an exhaustive executable model. Changing terminology does not automatically rewrite prose or application code.

## Discussion workflow

See the [BAPO skill](../.agents/skills/bapo/SKILL.md). [[AGENTS]] selects this workflow for product definition and requirement changes. Development requests read approved notes without restarting discovery.

## Discovery coverage

| Area | State | Record |
|---|---|---|
| Contract questions | Reviewed | [[RULE-001]] |
| Decision questions | Reviewed | [[RULE-002]] |
| Product framing and guidance | Deferred | Confirm the wording in [[Product]], [[RULE-003]] and [[RULE-004]] during the next owner review. Existing behavior remains unchanged. |
| Dependency changes | Reviewed | [[RULE-005]] covers automatic review and preservation of unrelated decisions. |
| Discovery modes | Reviewed | [[flows]] links all five proposed discovery flows and their acceptance examples. The fresh-session check covered [[FLOW-001]]. |
| Conflicting decisions | Reviewed | [[RULE-007]] proposes how to handle conflicts in [[FLOW-004]] and [[FLOW-006]]. |
| Installation and compatibility | Reviewed | [[FLOW-007]] and [[RULE-008]] describe project boundaries and tested legacy cases; the 2026-12-25 approved amendment adds pre-commit hook provisioning. |
| Mechanical drift repair | Reviewed | [[RULE-009]] approved 2026-12-25 — `bapo.py doctor` fixes the unambiguous validator findings and reports judgment calls; delivery verified 2026-12-25. |
| Contract growth | Reviewed | [[RULE-010]] approved 2026-12-25 — `bapo.py compact` archives handoff history and superseded notes (never deletes, explicit command, persistent preference); delivery pending implementation. |
| Skill update recovery | Reviewed | [[Q-001]] resolved. [[RULE-006]] governs manual rollback within the proposed [[FLOW-002]]. |
| Long-term usability | Deferred | Requires repeated observations across real changes and fresh sessions. |

## Current discovery handoff

- Scope and next activity — [[RULE-009]] (doctor) is MERGED and DELIVERY-VERIFIED (real-world run on the leather-nesting contract; develop `3b4911d`). [[RULE-010]] (compact mode: archive handoff history and superseded notes, never delete, explicit command, persistent preference) is owner-approved and recorded; next activity: implement it test-first on a feature branch.
- Outcome — Sufficiently understood for regression testing. Coverage records what was examined. Each note owns its decision and delivery status.
- Remaining gaps — The proposed flows, [[domain]] model, [[RULE-007]] and the pre-amendment body of [[RULE-008]] still need owner review; [[RULE-009]] is approved but not implemented; the leather-nesting contract's repaired findings were recorded by its own coordinator session. Cross-model consistency and long-term usability remain unverified.
- Resume on the next material change. Check its affected IDs under [[RULE-005]], preserve unaffected decisions and compare the fresh session with prior results.
