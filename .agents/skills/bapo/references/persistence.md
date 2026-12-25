# Record contract knowledge

Apply these checks before quoting a note or editing the contract, including during a pause or close. For changes to decisions or questions, also read [Evaluate ripples](ripples.md) **before** editing so same-edit checks happen together.

Throughout this skill, "same edit" means within the note's own single edit; "same turn" means within the same reply, which may contain several file edits.

## Read the current record

- A passage attributed to a note ("the note says…", "quoted from…") is backed by a same-turn read of that note — quoting from chat memory while claiming a note as the source is a defect.
- Before editing an existing note (or a values.yaml entry), read its current disk content in the same turn and derive every change from that read — a sweep built from chat memory has overwritten direct human edits and is a defect.
- Direct human edits are intended input that survive every sweep.
- When more than one agent session may be writing to the contract, re-read a shared index (Home.md, values.yaml) immediately before each write to it — concurrent sessions have minted conflicting records in the window between a read and a write.

## Create a note

- A new ID note is created complete: flat YAML frontmatter (id, title, type, and decision; delivery or status as applicable) is written in the same edit as the body — a body-first note silently escapes the structural validator and every property view, and no later sweep can see what its body-only status claims.
- The note's navigation index gains its entry in the same turn: rules.md for rules and questions, flows.md, domain.md, glossary.md. An unindexed note is invisible to a fresh agent navigating the indexes.
- Frontmatter vocabularies are exact: decision proposed | approved | superseded; delivery not checked | missing | partial | implemented | verified; question status open | deferred | resolved; type term | entity | relationship | state | rule | flow | question.

## Rewrite an existing note

- Authoring new wording for a rule does not make its note new: a note that already exists on disk is edited, not written, however much of its text changes.
- The required sequence for any rewrite of an existing note is: read the note, change it with edits against the read content (a chain of targeted edits is fine) — never compose a replacement file from memory and write it whole — and after a rewrite spanning more than five lines, re-read the note before moving on and confirm every section that should survive it did.
- Composing a replacement file from memory and writing it whole is a defect even when no human edit is live; a chain of edits against the read content may replace every section and remains compliant.

## Keep status and resolution together

- Keep the note's frontmatter status and its body status line in agreement at every write — a body saying approved over a frontmatter saying proposed is a defect.
- This includes question notes: resolving, deferring, or reopening a question updates the frontmatter `status` and the body status line in the same edit — never one without the other — and both stay inside the legal question vocabulary (open, deferred, resolved).
- Delivery obeys the same discipline: the frontmatter `delivery` value and the body `Delivery:` lines use the exact vocabulary (not checked | missing | partial | implemented | verified) — a local abbreviation such as `checked` in place of `verified` is a defect, not a dialect — and a migrated or header body line that disagrees with frontmatter is reconciled at the next edit of that note, not left as a standing contradiction.
- When an amendment changes a rule's behavior, the same edit marks the prior evidence stale and sets delivery back to `not checked` until the change is reviewed — the note's most-verified history never keeps rating behavior the note no longer describes.
- A body status line is the status word optionally followed by a prose qualifier after an em-dash or period (`Status: resolved — superseded, not answered`); an arrow (`->`) in a body status line denotes a transition whose final segment is read as the current status, so arrows are only for transitions between legal question statuses — a superseded question is recorded as resolved with a prose qualifier, never as `resolved -> superseded`.
- When a question is resolved or superseded, its note gains a pointer in the same edit to whatever replaced it — another question, or the rule that settled it — and a resolution line must never keep asserting a definition that a later decision replaced.

## Record rules and shared values

- Before recording a rule, reconcile its wording against the glossary and surface any internal tension (units, clock times versus dates, boundary wording) — an unreconciled synonym or an unstated tension never reaches an approved note.
- When an approved rule fixes a concrete shared value (a number, duration, limit, or count), record that value in `values.yaml` with a dated comment naming the owning rule ID — `values.yaml` owns shared confirmed values; a configured value living only inside a rule note is a gap.
- After approving a rule, sweep its text for every remaining concrete number, duration, limit, or count: each one lands in `values.yaml` the same way, or the note states deliberately that it is note-local.
- When approving a rule, also reconcile any `values.yaml` entry whose comment says the owning rule is pending: if this rule fixes that value, update the comment to name this rule ID — no confirmed value keeps a pending marker once its rule is approved.
- When approving a rule, also cross-check every values.yaml entry's named owning rule: the named note must itself claim that value — a comment pointing at a rule that never mentions the value is mis-pointed and is corrected to the true owner.
- When an update supersedes a value that a direct human edit had changed on disk, record the full amendment chain in the values.yaml comment and the owning note — including the owner's intermediate edit — so the history survives on disk and a fresh session never sees an unexplained jump.

## Record evidence

Recorded verification evidence names the exact revision each result was produced at — a result from one revision is never reported under another; re-running at a new revision records the new revision with it, and unverifiable owner claims are never recorded as verified status.

## Maintain Home.md

- Whenever a question or decision changes state, update its coverage rows in the same turn: no duplicate rows for one area, no stale bullets left contradicting the table, and the open/deferred question list always matching the questions' current statuses.
- Home.md housekeeping is replacement, not accumulation: when a handoff bullet or coverage row is superseded by newer state, rewrite or remove it in the same edit — stale bullets must never survive under a newer handoff, the handoff block contains exactly one bullet per topic (a newer handoff replaces all earlier ones, never appends alongside them), and each coverage row stays on its own table line.

Resume the [calling task](../SKILL.md). Quoting a note alone starts no discovery and authorizes no write.
