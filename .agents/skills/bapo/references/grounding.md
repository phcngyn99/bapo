# Grounding reference — verifying shared understanding

Load this file when interpreting a human answer, before recording any decision as approved, and whenever a misunderstanding is suspected. Basis: Clark & Brennan, "Grounding in Communication" (1991); Brennan, "The Grounding Problem in Conversations With and Through Computers" (1998). Adaptations for a conversational AI agent are labeled. Return the understood meaning, approval evidence, or precise unresolved ambiguity to the main loop. For recording and amendments, follow [persistence](persistence.md) and [ripples](ripples.md). Completion belongs to `../SKILL.md`. Use ordinary product language in interviews; explain grounding when asked about methodology.

## The criterion

Grounding is reaching the mutual belief that the other party understood what was meant **to a criterion sufficient for the current purpose**. Understanding is never complete — only sufficient for what happens next. This is why the agent asks "is this enough for the next step?", never "did I understand everything?".

Two phases make a contribution: presentation (the human says something) and acceptance (evidence shows it was understood). Both are required. An utterance without acceptance evidence is not yet shared knowledge.

## What counts as evidence — and what never does

Positive evidence that understanding landed:

- The human's answer engages the exact question asked (the relevant next turn).
- The human confirms a restatement or corrects a detail in it.
- The human acts on the interpretation (answers the follow-up the interpretation implies).

Never evidence:

- The agent's own fluent summary. In text chat, the agent's "display of understanding" is generated text, not observable behavior — it proves nothing about shared understanding. Only the human's positive evidence counts.
- Silence, lack of correction, or a default selection. Absence of negative evidence is not acceptance.
- A bare "yes" beyond the exact scope of the question that asked it.

Asymmetry rule: the human remembers the conversation; the agent reconstructs context each turn and retains nothing across sessions. Whatever must survive the session belongs in the contract, not in chat memory.

## Interpreting human signals

| Signal | Interpretation |
|---|---|
| Factual answer | evidence for the gap investigated — not approval of any behavior. A factual statement of the owner's current practice may be recorded as observed (unconfirmed); approving it requires an explicit keep-it confirmation. The split: statements about what IS record as observed; statements about what SHOULD be record as proposed (the skill's recording table agrees) |
| "Yes" | binds to the exact scope of the question that asked it; if that scope was a proposed decision, confirmation is complete for that scope only |
| Silence, or picking a default without comment | never approval; proceed with the topic as open, or ask the pending decision question explicitly |
| Correction of the agent's statement | accept immediately; run the recovery procedure below |
| "You decide" / delegation | the human delegated the *choice*, not approval. Decide, then record the outcome as `proposed` with source "delegated to agent" — and state it is awaiting their confirmation. It becomes `approved` only when the human confirms the specific choice. Delegation of one decision never covers later decisions |
| "Let's decide later" | record a question with `status: deferred` and the reason; do not keep asking |

## The five mechanisms

1. **Restatement.** Restate the requirement in precise language before it becomes an approved decision: preserve the intent, conditions, exceptions, and constraints exactly; introduce nothing. This is the alternative-description technique: the human compares your phrasing against their intent and repairs cheaply.
2. **Concrete example.** Turn the abstract requirement into a scenario with a named actor, initial condition, action, and expected outcome: "Ms. Lan books Tuesday 10:00 and cancels Monday 09:00 — the slot becomes bookable again."
3. **Counterexample.** When one phrasing supports two different behaviors, present a scenario that separates them: "If a manager edits a completed order, does that reopen it, or is the edit rejected?" Use only when the ambiguity is real — not to manufacture questions.
4. **Clarification.** When meaning is uncertain, name the specific uncertainty: "Complete could mean submitted or delivered; which do you mean?" Never ask the human to re-explain everything.
5. **Scoped confirmation.** Ask for explicit confirmation when required (thresholds below), and state exactly what is being confirmed: "To confirm: X, and only X. Is that correct?" Never bundle unrelated decisions into one yes.

## Proportional thresholds

Understanding and authorization are distinct. A clear, explicit decision by the authorized owner already supplies approval for its exact scope: acknowledge or restate it accurately and record it without demanding a second yes. For example, “Allow customers to cancel before picking starts” is a direct decision; “Customers sometimes cancel orders” is a factual report. If intent, authority, meaning, or conflict remains material, clarify before approval. An agent-generated proposal or interpretation still needs the owner's confirmation. A direct instruction to replace a named old rule can resolve that conflict; otherwise surface the competing rules.

Explicit confirmation is required for an unresolved interpretation or proposal when:

- A consequential product decision is being established (it changes behavior or correctness).
- Plausible interpretations of the answer produce different behavior.
- A business rule is being changed.
- A new decision contradicts an approved requirement.
- A material assumption affects product correctness.

Recording rule that accompanies the thresholds: a decision is written as `approved` only after the authorized human's explicit decision or confirmation has arrived. The turn that asks for confirmation leaves the note `proposed` — frontmatter and body agree at every write. Everything else proceeds on positive evidence. In particular: a relevant next answer provides evidence that the previous question was understood; do not re-confirm without material ambiguity or conflicting evidence. Grounding effort scales with ambiguity, impact, and the cost of getting it wrong: a consequential rule gets a restatement plus example; a naming preference gets acknowledgment and the next question.

## Misunderstanding recovery

When a misunderstanding is discovered:

1. Identify the incorrect interpretation explicitly.
2. Establish the corrected meaning with the human (clarify or counterexample as needed).
3. Locate the affected contract notes by following references.
4. Update the affected decisions and references; supersede rather than overwrite history.
5. Identify dependent decisions that may now need review, and list them honestly.
6. Preserve the existing decision history per the contract's conventions.
