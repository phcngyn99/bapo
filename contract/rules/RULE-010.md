---
id: "RULE-010"
title: "Compact mode archives contract growth without deleting anything"
type: "rule"
decision: "approved"
delivery: "implemented"
tags: ["spec/rule"]
related: ["[[RULE-009]]"]
---

# RULE-010 — Compact mode archives contract growth without deleting anything

Decision: approved — the owner's target, stated 2026-12-26: (a) the **agent reading set** — a fresh session reads the current handoff and current law only; history is opt-in via the archive, never a default read; and (b) **context economy** — every line of old text in the working set is context an agent burns before any real work; compact keeps that spend at the minimum. The immediate occasion: leather-nesting's Home.md carried hundreds of lines of dated history behind one current-state bullet, and superseded notes sat in the working folders forever. The owner approved full scope now and an explicit command as the trigger, with a persistent preference recorded in the contract.

Delivery: implemented — built, reviewed and exercised (evidence below).

## Approved behavior

The preference is a line in the project's Home.md recording `Compaction: compact` (owner, date). Once recorded, BAPO's sync and consult replies default to compact form — bullet-first, minimal restatement, citations by note ID without quoting full text — and `bapo full` restores full detail for a turn. Compaction itself never runs automatically: `python3 scripts/bapo.py compact <project>` is explicit, supports `--dry-run`, prints every move, and never deletes.

- **The restatement is a pointer, not a narrative.** The sync's `CURRENT STATE` bullet carries a size ceiling of about ten lines: it names the current state, cites the owning note IDs, and lists open items — it cites instead of narrating. Details live in the ID notes; a fresh session follows links only for its actual thread. A restatement that needs more than the ceiling is a signal its content belongs in notes, not in Home.md. A sync rewriting the handoff section preserves its non-bullet lines byte-for-byte: the Full-history pointer to `archive.md` is compact's output, and a sync never removes, rewords or moves it.

The command's mechanical rules:

- **Home.md handoff history.** If the Current discovery handoff section carries a bullet beginning `CURRENT STATE` (the marker the sync restatement already writes), that bullet stays and every other bullet in the section moves to `contract/archive.md` — dated, appended in order, nothing rewritten — and Home.md keeps a one-line pointer to the archive. Without the marker the command reports and changes nothing: designating the current state is the owner's sync, not the command's guess.
- **Superseded notes.** An ID note whose frontmatter decision is `superseded` moves to `contract/archive/`, replacement links intact. Obsidian resolves wikilinks by filename regardless of folder, so no link breaks; navigation indexes keep their entries (indexes are never compacted). Notes that are merely resolved, deferred or approved never move.
- **Never touched:** the handoff block and per-area coverage structure (non-waivable), all decision values, questions, values.yaml, Canvas and Base files, and anything outside the two rules above.

The validator must pass before and after a compaction run; `archive/` is part of the vault — links into it must resolve, and a run that leaves the validator failing exits nonzero.

## Acceptance examples

- A project's handoff section holds a CURRENT STATE bullet above hundreds of dated history bullets. `compact` moves every non-current bullet to archive.md in order, leaves the CURRENT STATE bullet and the coverage table in place, and the validator passes.
- The same project's handoff has no CURRENT STATE marker. `compact` reports the missing marker and writes nothing.
- A rule note has `decision: "superseded"` with a replacement link. `compact` moves it to archive/; a wikilink to it from a live note still resolves; its index entry remains.
- A question note has `status: "resolved"`. `compact` leaves it in place.
- `--dry-run` prints the complete move list and writes nothing.
- A Home.md whose coverage rows would be altered by the move — they are not: the run leaves the coverage table byte-identical.

## Evidence

2026-12-26 — implemented on `feature/bapo-compact` (107 tests green, one per acceptance example plus the review regressions), independently code-reviewed (2 Critical + 1 Important found and fixed with red tests before merge: missing-newline corruption in both protected files, a no-marker run that still moved notes, and blank-line-separated paragraphs swept into the archive), merged to develop as `5d48bc1`. Real-world exercise: `bapo.py compact /Users/FinNguyen/Work/not-finn/leather-nesting --dry-run` returned the complete move list — 469 handoff history bullets to archive.md plus 7 superseded notes (RULE-032/033/034/036/039/045, FLOW-007) — wrote nothing, and left the contract untouched. The dry-run path is therefore verified against a real, growing contract; an actual compaction run has not yet been applied anywhere and remains each project owner's explicit act.
