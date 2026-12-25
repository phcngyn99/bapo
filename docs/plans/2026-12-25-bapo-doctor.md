# BAPO doctor Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** `bapo.py doctor <project>` restores Obsidian validity — repairs the mechanical validator findings (missing frontmatter, missing index entries, stale status lines, non-vocabulary wording) and reports the judgment calls.

**Architecture:** A `cmd_doctor` in `scripts/bapo.py` reusing the existing helpers (`files`, `load_yaml`, `checked_path`). Pipeline: run validator → scan ID notes → apply repairs in memory → write → re-run validator → print a report (REPAIRED / REPORTED sections) → exit 0 only if the final validator passes.

**Tech Stack:** Python 3 stdlib; `unittest` with the `run_bapo` harness + a `make_vault` fixture helper building temp contract trees from `contract-template`.

**Working directory:** worktree `.worktrees/bapo-doctor`, branch `feature/bapo-doctor`. Baseline: 80/80 tests green, template validator PASS. Spec: `docs/design/2026-12-25-bapo-doctor.md`, contract `rules/RULE-009.md`.

---

### Task 1: `doctor` command skeleton — validator-first, exit codes

**Files:** `tests/test_bapo_doctor.py` (create), `scripts/bapo.py`

**Step 1:** Failing test:

```python
def test_doctor_on_valid_contract_says_valid(self):
    run_bapo("new", self.tmp)   # setUp: temp dir + git init like test_bapo_hook
    result = run_bapo("doctor", self.tmp)
    self.assertEqual(result.returncode, 0, result.stderr)
    self.assertIn("valid", result.stdout.lower())
```

**Step 2:** Run — FAIL (`choice: invalid choice: 'doctor'`).
**Step 3:** Implement: register the `doctor` subcommand (target arg like the others); `cmd_doctor(args)`: locate `contract/scripts/validate.py`; run it; on success print `Contract format is valid (N notes checked).` and return; if the validator file is missing, print the skip and exit 1. Store the validator's output for later tasks.
**Step 4:** PASS. **Step 5:** Commit `feat: doctor command skeleton`.

### Task 2: Repair missing frontmatter (derived from the note's own body)

**Files:** `tests/test_bapo_doctor.py`, `scripts/bapo.py`

**Step 1:** Failing test — a body-only rule note with bold status lines:

```python
BODY_ONLY = (
    "# RULE-100 — Doctor fixture\n\n"
    "**Status: APPROVED (owner, 2026-12-25).**\n"
    "**Delivery: implemented.**\n"
    "Rule: sample text.\n"
)

def test_doctor_adds_derived_frontmatter(self):
    run_bapo("new", self.tmp)
    (self.tmp / "contract" / "rules" / "RULE-100.md").write_text(BODY_ONLY)
    result = run_bapo("doctor", self.tmp)
    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
    text = (self.tmp / "contract" / "rules" / "RULE-100.md").read_text()
    self.assertTrue(text.startswith("---\n"))
    self.assertIn('id: "RULE-100"', text)
    self.assertIn('type: "rule"', text)
    self.assertIn('decision: "approved"', text)
    self.assertIn('delivery: "implemented"', text)
    self.assertIn('title: "Doctor fixture"', text)
    self.assertIn("**Status: APPROVED", text)  # body untouched below the added block
```

**Step 2:** Run — FAIL. **Step 3:** Implement `repair_frontmatter(vault, report)`: scan ID-shaped files lacking `---`; derive per the design (folder→type map; last `Decision`/`Delivery`/`Status` line, bold-stripped, arrow-final-segment, vocabulary-checked); write `---\n…\n---\n\n` + original text; record the repair. A note with no derivable decision (rules/flows) or status (questions) → REPORT `underivable`, no write.
**Step 4:** PASS. **Step 5:** Commit `feat: doctor derives frontmatter from the note's own body`.

### Task 3: Repair missing index entries (family-based insertion)

**Files:** `tests/test_bapo_doctor.py`, `scripts/bapo.py`

**Step 1:** Failing test:

```python
def test_doctor_adds_missing_index_entry(self):
    run_bapo("new", self.tmp)
    self.write_valid_note("rules/RULE-101.md", title="Indexed fixture")  # frontmattered, legal, NOT indexed
    result = run_bapo("doctor", self.tmp)
    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
    index = (self.tmp / "contract" / "rules.md").read_text()
    self.assertIn("[[RULE-101]] — Indexed fixture", index)
    # family placement: after the last [[RULE- line, before the ## Questions section
    self.assertLess(index.index("[[RULE-101]]"), index.index("## Questions"))
```

**Step 2:** FAIL. **Step 3:** Implement `repair_index(vault, report)`: for every frontmattered ID note whose stem is absent from its mapped index, insert `- [[<stem>]] — <title>` after the last line matching `^- \[\[<FAMILY>-` (family = the prefix before the first `-`), else append at EOF. Record the repair.
**Step 4:** PASS. **Step 5:** Commit `feat: doctor inserts family-placed index entries`.

### Task 4: Latest-record status sync + CHECKED wording

**Files:** `tests/test_bapo_doctor.py`, `scripts/bapo.py`

**Step 1:** Failing tests:

```python
def test_doctor_syncs_frontmatter_to_the_latest_body_record(self):
    run_bapo("new", self.tmp)
    note = self.vault("rules/RULE-102.md")  # valid template note
    text = note.read_text().replace('delivery: "not checked"', 'delivery: "not checked"')  # keep fm
    note.write_text(text + "\nAmendment record:\nDelivery: implemented (live-verified 2026-12-25)\n")
    # the body's LAST Delivery line says implemented; fm and header still say not checked
    result = run_bapo("doctor", self.tmp)
    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
    out = note.read_text()
    self.assertIn('delivery: "implemented"', out)                     # frontmatter follows the latest record
    self.assertIn("Delivery: implemented", out.split("---", 2)[2].splitlines()[3])  # header line synced
    self.assertIn("live-verified 2026-12-25", out)                    # evidence untouched

def test_doctor_reports_conflict_without_body_records(self):
    run_bapo("new", self.tmp)
    note = self.vault("rules/RULE-103.md")
    note.write_text(note.read_text().replace('delivery: "not checked"', 'delivery: "implemented"'))
    # body still says Delivery: not checked — the ONLY body record, so fm vs body conflicts with no latest record to arbitrate… 
```

Wait — the only body record IS the header; the latest record = the header = `not checked`; fm says `implemented` → latest record governs → fm synced BACK to `not checked`?? That would un-do a deliberate frontmatter update. Per the refinement: "Any disagreement the latest record cannot settle … reported". With only the header line, the latest record equals the header — the disagreement is between fm and the sole body record; there is no chronology to arbitrate → REPORT, no write. So the test asserts the file is UNCHANGED and `conflict` appears in stdout. (This is the RULE-038-shaped case: frontmatter updated, body header stale — a deliberate fm update must not be silently reverted.)

```python
    result = run_bapo("doctor", self.tmp)
    self.assertIn("conflict", result.stdout.lower())
    self.assertIn('delivery: "implemented"', note.read_text())  # untouched
```

And the wording test:

```python
def test_doctor_fixes_checked_wording(self):
    run_bapo("new", self.tmp)
    note = self.vault("rules/RULE-104.md")
    note.write_text(note.read_text() + "\nDelivery: CHECKED (live-verified 2026-12-23)\n")
    result = run_bapo("doctor", self.tmp)
    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
    out = note.read_text()
    self.assertIn("Delivery: verified (live-verified 2026-12-23)", out)
    self.assertNotIn("CHECKED", out)
```

**Step 2:** FAIL. **Step 3:** Implement `repair_status(vault, report)`: for each frontmattered ID note, collect plain `Decision|Delivery|Status` lines; last value (arrow-final, bold-stripped); normalize wording (checked→verified) in every such line; if the latest value is legal and differs from frontmatter AND there is more than one body record (chronology exists) → sync fm + the FIRST line's bare form; else if fm ≠ latest and only the header exists → REPORT conflict, no write. **Step 4:** PASS. **Step 5:** Commit `feat: doctor syncs status by the latest record, reports conflicts`.

### Task 5: End-to-end — the leather-nesting shape, validator green after

**Files:** `tests/test_bapo_doctor.py`

**Step 1:** Test replicating the real 26-finding shape: one body-only bold rule, one unindexed note, one CHECKED line, one fm/header lag — then:

```python
def test_doctor_repair_wave_leaves_validator_green(self):
    run_bapo("new", self.tmp)
    # plant all four defect classes
    ...write BODY_ONLY rule, unindexed valid rule, CHECKED line, fm/header lag...
    result = run_bapo("doctor", self.tmp)
    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
    self.assertIn("REPAIRED", result.stdout)
    check = subprocess.run([sys.executable, str(self.tmp / "contract" / "scripts" / "validate.py")],
                           capture_output=True, text=True)
    self.assertEqual(check.returncode, 0, check.stdout + check.stderr)   # validator green after
```

**Step 2:** Run — should PASS if Tasks 2–4 are right; fix fallout until green. **Step 3:** Also assert the report names REPAIRED per file. **Step 4:** Commit `test: end-to-end doctor repair wave`.

### Task 6: Full suite + validators + docs state

**Step 1:** `python3 -m unittest discover -s tests` → 80 + new, green.
**Step 2:** `python3 contract-template/scripts/validate.py` → PASS; `(cd contract && python3 scripts/validate.py)` → PASS (the RULE-009 refinement note is on develop — the worktree carries it).
**Step 3:** Commit any stragglers.

### Task 7 (post-merge, separate): real-world proof on leather-nesting

After the merge and the owner's confirmation of the proposed refinement: run `doctor` against the leather-nesting contract (a planted defect first, then a clean run) — recorded as RULE-009's delivery evidence. NOT part of this branch.
