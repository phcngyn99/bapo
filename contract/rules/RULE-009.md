---
id: "RULE-009"
title: "Doctor repairs mechanical defects and reports judgment calls"
type: "rule"
decision: "approved"
delivery: "verified"
tags: ["spec/rule"]
related: ["[[RULE-008]]"]
---

# RULE-009 — Doctor repairs mechanical defects and reports judgment calls

Decision: approved — the owner chose "fix mechanical, report judgment" and the recorded shape (a CLI subcommand `python3 scripts/bapo.py doctor <project>`; the skill's Sync routes mechanical findings to it) on 2026-12-25.
Delivery: verified — implemented, reviewed and executed against real contracts (evidence below).

## Approved behavior

`doctor` runs the contract validator, then:

Auto-repairs only unambiguous defects:

- A missing frontmatter on an ID note, when the body carries its own status/delivery lines — id/title/type derived from the filename, the note-type folder and those body lines; the body is never rewritten below the status lines.
- A missing navigation-index entry for an existing ID note, appended with the note's real frontmatter title.
- Status sync by the latest record (owner-confirmed 2026-12-25 at the code-review gate; first recorded as an agent inference, now approved): status disagreements between frontmatter and the body resolve by the note's own latest record — the last column-0 plain `Decision:`/`Delivery:`/`Status:` line in the body (chronological amendments; an arrow's final segment) is the note's current word, and frontmatter plus a stale migrated header line are synced to it while per-amendment lines keep their historical text. A header sync replaces only the value token: any trailing rationale or evidence text on the line survives. Indented or prose-buried status lines are never records. Any disagreement the latest record cannot settle (only a header line in the body, or an unknown latest value) is reported, never repaired.
- A non-vocabulary status/delivery wording that has exactly one legal synonym (`CHECKED` → `verified`).

Reports without repairing anything:

- Delivery conflicts (two surfaces disagree with no unambiguous winner — for example when the evidence supports the body against the frontmatter), wrong-but-legal content, notes whose body carries no status line to derive missing frontmatter values from, orphan and edge questions.

Every repair is printed as file plus change. `doctor` never edits an ID note's body beyond its status/delivery lines, never resolves a conflict, never sets an approval, and never touches Home.md, values.yaml, Canvas or Base files.

## Acceptance examples

- A project has a body-only RULE note carrying `Status: APPROVED` / `Delivery: implemented` lines. `doctor` adds the complete frontmatter derived from those lines and reports the repair; the body below the status lines is unchanged.
- The contract's index misses an existing rule note. `doctor` appends an index line for it — its wikilink plus the frontmatter title — to the matching index file.
- A note's body says `Delivery: CHECKED (live-verified …)` over frontmatter `verified`. `doctor` rewrites the word to `verified` and preserves the parenthetical.
- A rule's frontmatter says `implemented` and its body says `not checked`, and the note's evidence section supports the body. `doctor` reports the conflict and repairs nothing.
- A question note has neither status frontmatter nor a body status line. `doctor` reports it as underivable and touches nothing.

Boundary: the validator must fail before and pass after a repair run; a `doctor` run that ends with the validator still failing reports the remaining findings as judgment items and exits nonzero. Doctor never writes through a symlink, never adds a second frontmatter block to a BOM-prefixed note, and reports unreadable or malformed notes and continues the wave rather than crashing half-repaired.

## Review evidence (2026-12-25)

An independent code review of the implementation found one Critical and four Important issues; all were fixed and regression-tested before merge: the header sync originally destroyed trailing rationale text (now token-preserving), indented example lines could fabricate a delivery claim (records are column-0 only), malformed or unreadable files crashed the run mid-wave (now reported and skipped), and a BOM-prefixed note got a duplicate frontmatter block. The owner confirmed the latest-record sync rule at that gate.

## Evidence

2026-12-25 — implemented on `feature/bapo-doctor` (96 tests green, including one per acceptance example and per review finding), independently code-reviewed (1 Critical + 4 Important found and fixed), merged to develop as `25cda8a`, and executed against a real contract: `python3 scripts/bapo.py doctor /Users/FinNguyen/Work/not-finn/leather-nesting` returned "Contract format is valid." with exit 0 and wrote nothing — the boundary, the already-valid passthrough and the real-world run all verified. The four repair classes were additionally verified by the end-to-end fixture test (all four defect classes planted, doctor repairs them, the validator passes after; the conflict case reported with the file unchanged).
