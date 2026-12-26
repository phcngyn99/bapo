# Design — BAPO compact mode (contract-growth archival)

Date: 2026-12-25 · Status: owner-approved (RULE-010, full scope, explicit command) · Branch: feature/bapo-compact

## The target

A long-lived project's contract grows unboundedly: the Home.md handoff accumulates dated history bullets (leather-nesting: ~479 lines behind one current-state bullet) and superseded notes sit in the working folders forever. `compact` archives that growth **without deleting anything** — history relocated, every link still resolving, the validator green before and after.

## What compact is

`python3 scripts/bapo.py compact <project> [--dry-run]` — a CLI subcommand of the installer, per [RULE-010](../../contract/rules/RULE-010.md). Explicit command only; compaction never happens automatically or silently.

## Mechanical rules

1. **Home.md handoff archiving.** In the `## Current discovery handoff` section (up to the next `## ` heading or EOF): if a bullet begins `- CURRENT STATE`, that bullet stays; every other bullet (a `- ` line plus its continuation lines) moves to `contract/archive.md` in original order, under a dated `## Handoff history` heading. Home.md keeps the heading, the CURRENT STATE bullet, and a one-line pointer (`Full history: [[archive]]`). No marker → report, write nothing — designating the current state is the owner's sync, not the command's guess. The coverage table and every other Home.md section are byte-untouched.
2. **Superseded-note relocation.** An ID note with frontmatter `decision: "superseded"` moves to `contract/archive/` (folder created as needed). Wikilinks resolve by filename regardless of folder; navigation indexes keep their entries. Questions (`status:` vocabulary) and everything not superseded never move.
3. **Persistent preference (skill side).** When the contract records `Compaction: compact` in Home.md, the skill's sync/consult replies go compact: bullet-first, minimal restatement, citations by note ID, no full-text quotes; `bapo full` restores detail for one turn. Sync may route compaction to the command (dry-run preview first); it never runs it unprompted.

## Safety

- The validator must pass before the run; a failing contract is refused (route to doctor first).
- `--dry-run` prints the complete move list and writes nothing.
- Every move is printed as file + destination. Nothing is ever deleted; archive.md is append-only.
- The validator must pass after the run; otherwise exit nonzero with the findings.
- The template validator already scans the whole vault (`root.rglob('*.md')`), so `archive/` needs no validator change — links into it resolve by construction.

## Decision log

| Decision | Why |
|---|---|
| Explicit command, never automatic | Compaction changes the owner's working file; it must be a visible decision every time (owner-confirmed) |
| CURRENT STATE bullet as the marker | The hardened sync already writes exactly that bullet superseding history — the designation already exists, machine-readable |
| Relocate, never delete | Rulings and history are the record; the vault keeps them reachable |
| Indexes untouched | They are navigation, and completeness is a validator check |
| `archive/` inside the vault | Keeps every wikilink resolving with zero link rewriting |

## Assumptions

- Home.md bullets in the handoff section are single lines (leather-nesting's are); continuation lines travel with their bullet.
- `decision: "superseded"` is already legal vocabulary in the validator.
