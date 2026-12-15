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

Discuss a concrete example, record the decision in its ID note, and follow related links. Existing source/rationale, exceptions and acceptance examples are retained. All notes remain readable as files outside Obsidian. Templates contain illustrative placeholders, not approved requirements.

Graph view shows note links. Use a local graph around a rule to inspect its references. Canvas provides a selected labeled map; it is not an exhaustive executable model. Changing terminology does not automatically rewrite prose or application code.

## Discussion workflow

See the [BAPO skill](../.agents/skills/bapo/SKILL.md). [[AGENTS]] selects this workflow for product definition and requirement changes. Development requests read approved notes without restarting discovery.

## Discovery coverage

| Area | State | Record |
|---|---|---|
| Contract questions | Reviewed | [[RULE-001]] |
| Decision questions | Reviewed | [[RULE-002]] |
| Product framing and guidance | Deferred | Confirm the wording in [[Product]], [[RULE-003]] and [[RULE-004]] during the next owner review. Existing behavior remains unchanged. |
| Long-term usability | Deferred | Requires repeated observations across real changes and fresh sessions. |

## Current discovery handoff

- Scope and next activity — Regression checks for contract answers, decision questions, help and sync. See [[rules]].
- Outcome — Sufficiently understood for testing the existing behavior. The historical checks do not verify the current build.
- Remaining gaps — The help and sync notes describe shipped behavior. Exact wording and the proposed user grouping still need owner review.
- Resume when the owner reviews those descriptions or a new evaluation shows a discrepancy. Compare the affected note with the observed reply. Preserve unaffected decisions.

Only genuine product notes count toward coverage. The remaining template examples in other folders and the illustrative Canvas do not establish product facts.
