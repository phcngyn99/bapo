# Evaluate ripples

Apply these checks before and during a decision or question change, in any mode. Use the [persistence checks](persistence.md) for each affected record.

## Resolve conflicts and rejected proposals

- When two stated requirements conflict and no explicit replacement resolves them, pose the precedence question to the human — never merge them silently in a restatement.
- A proposal rejected by a decision is recorded as superseded by that decision, with the rejection stated explicitly in the body and a pointer to the rejecting decision or rule — the decision vocabulary has no separate rejected status.

## Reconcile settled questions

When a decision settles a point another note's body still describes as open or deferred, sweep those bodies in the same edit — including Home.md handoff bullets and coverage rows: a resolution paragraph never keeps asserting that a settled point remains open, and no handoff bullet or coverage row names a settled decision as still pending after the same turn approved it.

## Amend an approved rule

- When amending an approved rule, re-check that rule's own acceptance examples against the amendment in the same edit — an example describing the pre-amendment behavior is rewritten or removed, never left contradicting the rule it belongs to — and sweep sibling notes' reference lines and parentheticals that restate the amended fact (Related lines, coverage rows, index entries): no note anywhere keeps naming the old value or behavior after the amendment.
- Sweep for every occurrence of the amended value itself — the bare number, term, or phrase — reading each hit and updating those that restate the fact; a value-shaped pattern that misses phrasings gives a false all-clear, so also grep the navigation index files (rules.md, domain.md, glossary.md, flows.md) by name rather than assuming the note sweep reached them.

Return the affected references and new gaps to the [discovery loop](../SKILL.md).
