# Design — BAPO doctor (mechanical format repair)

Date: 2026-12-25 · Status: owner-approved (RULE-009 + the latest-record refinement, proposed pending review confirmation) · Branch: feature/bapo-doctor

## The target

**Every ID note is always valid to Obsidian**: flat frontmatter that parses as properties, a `type`/`decision`/`status` vocabulary the Bases views can filter on, wikilinks that resolve in the graph, and an index entry so navigation reaches the note. The validator measures this; the pre-commit hook protects it; `doctor` restores it when drift slips through — so a contract never has to be hand-repaired again.

## What doctor is

`python3 scripts/bapo.py doctor <project>` — a CLI subcommand of the installer, per [RULE-009](../../contract/rules/RULE-009.md). Runs the project's contract validator first, applies the mechanical repairs, reports the judgment calls, and re-runs the validator to prove the result.

## Auto-repairs (mechanical, unambiguous)

1. **Missing frontmatter** on an ID note — derived, never invented: `id` from the filename, `type` from the folder map (rules→rule, flows→flow, terms→term, domain ENT/REL/STATE→entity/relationship/state, questions→question), `title` from the first `# <ID> — <title>` heading (else the stem), `decision`/`delivery`/`status` from the note's own body status lines (bold `**Status: …**` wrappers tolerated), each value accepted only if it is legal vocabulary. A value that cannot be derived legally is left out and reported.
2. **Missing index entry** — appended after the last sibling line of the same ID family (`- [[RULE-…`, `- [[Q-…`, …) in the mapped index file (rules→rules.md, questions→rules.md, flows→flows.md, terms→glossary.md, domain→domain.md); with the note's real frontmatter title; at end-of-file when no sibling exists.
3. **Status sync by the latest record** (RULE-009 refinement, proposed): the last plain `Decision:`/`Delivery:`/`Status:` line in the body (an arrow's final segment) is the note's current word; frontmatter and a stale first (header) line are synced to it; per-amendment lines keep their historical text. Disagreements the latest record cannot settle are reported, never repaired.
4. **Single-synonym wording** — `CHECKED` → `verified` on any plain `Delivery:` line, parenthetical preserved; applied to every such line (the word was never legal vocabulary, so normalizing rewrites no ruling).

## Reports without repairing

Delivery conflicts the latest record cannot settle; wrong-but-legal content; notes with no derivable status; orphan/edge observations. Judgment never becomes an automatic edit — that is how a hallucination gets laundered into approved text.

## Boundaries

- Doctor never edits inside an ID note's body beyond its status/delivery lines; never touches Home.md, values.yaml, `.canvas` or `.base` files; never resolves a conflict or sets an approval it was not given.
- Every repair prints file + change. Exit 0 only when the validator passes after repairs; otherwise the remaining findings are listed and the exit is nonzero.
- The validator's vocabulary is the single source of truth for what "valid" means — doctor and the validator share one definition (the validator is the acceptance check, run before and after).

## Decision log

| Decision | Why |
|---|---|
| CLI subcommand in the installer, not a skill mode | Fixing files is code; the skill routes to it (RULE-009) |
| Fix mechanical, report judgment (owner) | A wrong auto-fix launders a hallucination into the record |
| Latest record governs status sync (agent refinement, proposed) | A bare stale header points either way in real data; the note's own last amendment is the only derivable truth |
| Family-based index insertion, not end-of-file | End of rules.md is the Questions section; a rule appended there lands in the wrong view |
| Bold status lines tolerated | Real contracts (leather-nesting) wrote migrated headers as `**Status: …**` |

## Assumptions

- The project's validator lives at `contract/scripts/validate.py` (doctor skips with a report when absent).
- `decision`/`delivery`/`status` vocabularies mirror the validator's enums exactly.
