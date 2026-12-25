# Product documentation contract

This folder is the shared product specification for humans and AI agents. The owner discusses and approves behavior; agents maintain the documents. The user manual remains separate.

## Choose the workflow

- For new product definition, continuing requirements discussions, or changes to agreed behavior, read [the BAPO skill](../.agents/skills/bapo/SKILL.md) and use it alongside this maintenance contract.
- For implementation or testing requests, read the relevant approved notes and follow repository instructions. Do not restart full brainstorming; clarify only gaps that materially affect the requested work.
- A missing contract alone does not trigger discovery. The user's task must involve product definition. In a new project, the root AGENTS.md should point here; if contract/ is absent but contract-template/ exists, read the template's AGENTS.md and the project-root skill at `.agents/skills/bapo/SKILL.md` to initialize it safely.
- Agents discover the skill automatically from the project root `.agents/skills/` path where the host supports it (for example OpenCode); otherwise it is loaded explicitly through this instruction.

## Read and resolve

1. Read this file, then Home.md and the relevant terms/, domain/, rules/, flows/ and questions/ notes. The root glossary.md, domain.md, rules.md and flows.md are navigation indexes.
2. Read current disk content before every edit. Preserve direct human edits and unrelated changes. Never restore an older chat assumption over current text.
3. Authority follows ownership: terms/ notes own terminology; values.yaml owns shared confirmed values; domain/ notes own entities/relationships/states; rules/ notes own behavior/exceptions; flows/ notes own user sequences; questions/ notes own unresolved decisions and resolution history. A flow cannot override a rule. This file governs document maintenance.
4. Explicit current user decisions update affected documents. A substantive conflict within or between documents remains unresolved until clarified; file timestamps do not decide authority. Continue independent work while awaiting clarification.
5. Approved requirements define intended behavior. Code and tests describe implementation evidence; they do not silently override requirements. Flag conflicts with legacy specifications and applicable repo instructions.

## Inspect before asking

- Assume a fresh agent has no prior chat context. Use the BAPO skill at the project root to reconstruct product understanding and maintain scope-based discovery coverage in Home.md. Review relevant business-analysis areas systematically; do not repeat documented answers or declare completeness without reviewing remaining gaps.

- Before asking about behavior in an existing product, inspect the relevant current implementation, handlers, contracts and tests. Use available runtime evidence when needed; identify the checkout/revision and distinguish code inspection from executed verification.
- For behavior already implemented, briefly describe what it does and ask the owner to confirm keeping it only when intended behavior is not already explicitly approved and applicable. Do not reopen it as an unexplored design choice or ask questions the implementation already answers.
- Ask exploratory questions only for new behavior, missing requirements, contradictions or genuinely unclear intent. If inspection cannot resolve a gap, explain that specific gap.
- Code inspection establishes observed implementation, not business approval. Record the observation separately until the owner confirms the intended rule. Preserve prior explicit decisions and flag any mismatch.

## Maintain during discussion

- Reuse confirmed knowledge while its scope and assumptions remain applicable. For important claims, retain source or decision owner, applicable context/version, dependencies, supporting evidence and review triggers in the owning note body. Use existing IDs and statuses; do not add mandatory schema fields.
- Reopen knowledge for a stated reason: changed behavior, stakeholder/context changes, contradictory evidence, an incident, changed dependency, or a review trigger for a volatile assumption. Age alone does not require another interview. Preserve historical approval while recording a question about current applicability; supersede only when the replacement decision is established.
- A clear direct decision from the authorized owner is explicit approval for its exact scope. Do not demand a second yes. Clarify material ambiguity or unresolved conflict; agent proposals and inferred behavior still require confirmation.
- Record the current scope, intended next activity and session outcome in Home.md: sufficiently understood, paused, or awaiting evidence. Keep affected IDs, remaining gaps, next evidence source/action and resumption reason. These outcomes do not replace existing note statuses. A time or question budget ending never establishes completeness.

- Record explicit decisions as approved; recommendations as proposed; unresolved choices as open questions. Do not treat questions, examples, or silence as approval. An assumption is never recorded as approved: assumptions, owner statements not yet confirmed, and agent inferences are recorded as proposed with their source named, or kept in conversation when short-lived.
- Direct human edits are intended input. Keep clear approved edits; flag ambiguous or conflicting edits without inventing approval or authorship.
- Use stable IDs: TERM-*, ENT-*, REL-*, STATE-*, RULE-*, FLOW-*, Q-*. Never reuse IDs. For a replacement, retain the old ID as superseded and link its replacement.
- Define each fact once in its owning file. Reference its ID elsewhere. Follow affected references after a change, including manuals, code, and tests; report remaining work.
- Decision status: proposed | approved | superseded. Delivery status: not checked | missing | partial | implemented | verified. Approval does not imply implementation.
- Acceptance examples describe required outcomes. Verification evidence records actual test/check, result, date, repository and revision/environment. When behavior changes, mark prior evidence stale and delivery not checked until reviewed.
- Keep an entry's source/rationale concise. Keep questions in questions/ and mark their status open, deferred or resolved. Do not fill unknown domain details from examples or current code alone.

## Develop and test

- Before implementation, identify the affected approved rule IDs and acceptance examples, and re-read them from disk in the same turn as the first implementation edit; an earlier read in this session, however recent, does not ground the work. Follow repo development and verification instructions.
- Block only work dependent on unresolved decisions. Do not implement proposed behavior without authorization.
- Test acceptance examples and relevant boundaries. Link test evidence to rule IDs. Never label behavior verified solely because a test file exists or was previously green.
- Report documentation, implementation and verification gaps separately. Updating this specification does not itself authorize product code changes, merges or deployment.

## Values and adoption

- Each TERM/ENT/REL/STATE/RULE/FLOW/Q has one Markdown note named with its stable ID. Use flat YAML frontmatter for id, title, type, decision, delivery, status and related links as applicable. The body owns complete conditions, exceptions, examples and evidence. Do not treat a graph edge as a complete business rule. Every ID note carries its frontmatter from birth — a note created body-first escapes the validator and every property view, and its status claims become invisible.
- A new note's entry lands in its navigation index (rules.md, flows.md, domain.md, glossary.md) in the same turn as the note; an unindexed note is invisible to a fresh agent.
- Use quoted wikilinks in related properties and wikilinks in prose. Link by stable filename; use display aliases only for readability. A term rename does not change its ID. Shared term/value substitution is not automatic.
- Edit authoritative notes directly. Do not duplicate definitions in indexes, Bases or Canvas. Bases are views of note properties; Canvas file nodes reference notes. Drawings explain the specification and cannot override text.
- glossary.yaml is a compatibility pointer only. values.yaml owns shared confirmed values; never infer values from examples. Root indexes preserve older entry points but are not parallel specifications.
- Keep machine identifiers stable when display names change. Update display wording and references consistently. Never reinterpret a business rule as a label change.
- Copy the template vault for each project. Replace illustrative notes/placeholders, retain this maintenance contract, and point workspace/repo AGENTS.md files here. Template example notes are not approved product requirements. Standalone worktrees also need a resolvable pointer.
- Keep one decision or concept per ID note; group notes in the existing folders. This folder is not proof that the product is fully specified.

## Obsidian and verification

- Open this folder as a vault. No community plugins, Sync or Publish are required. Agents can read and edit the same files without Obsidian running.
- Run `python3 scripts/validate.py` from this folder after structural edits (requires Ruby with its standard YAML library). Validate unique IDs, YAML properties, internal links and Canvas file/edge targets — plus frontmatter presence and the type vocabulary on every ID note, body delivery values, and index completeness. This validates document structure, not business correctness or product behavior.
- Read Home.md for navigation. Inspect local graph for selected notes; a global graph is navigation, not a state machine or cardinality model.
- Flat properties are intentional; use body text for detailed acceptance examples. A decision remains approved/proposed/superseded independently from delivery. Questions use status open/deferred/resolved.

- Frontmatter owns decision/delivery metadata for filtering. During migration, original Decision/Delivery lines were retained in note bodies for traceability; keep them synchronized if editing status. Do not infer verified status from an acceptance example.
