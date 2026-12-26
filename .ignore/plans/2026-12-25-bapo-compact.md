# BAPO compact Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** `bapo.py compact <project>` archives contract growth — handoff history and superseded notes — without deleting anything, keeping the validator green.

**Architecture:** A `cmd_compact` in `scripts/bapo.py` reusing the doctor helpers (`frontmatter_props`, the record regexes, validator invocation). Pipeline: validator gate → parse Home.md handoff section → classify superseded notes → compute the move list → write (unless `--dry-run`) → re-run validator → report → exit 0 only if green after.

**Tech Stack:** Python 3 stdlib; `unittest` with the `run_bapo` harness and template-vault fixtures.

**Working directory:** worktree `.worktrees/bapo-compact`, branch `feature/bapo-compact`. Baseline: 96/96 tests, both validators PASS. Spec: `docs/design/2026-12-25-bapo-compact.md`, contract `rules/RULE-010.md`.

---

### Task 1: `compact` command skeleton — validator gate + dry-run plumbing

**Files:** `tests/test_bapo_compact.py` (create), `scripts/bapo.py`

**Step 1:** Failing tests:

```python
def test_compact_on_valid_contract_reports_no_work(self):
    run_bapo("new", self.tmp)
    result = run_bapo("compact", self.tmp)
    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
    self.assertIn("nothing", result.stdout.lower())

def test_compact_refuses_failing_validator(self):
    run_bapo("new", self.tmp)
    (self.tmp / "contract" / "rules" / "RULE-090.md").write_text("body only, no frontmatter\n")
    result = run_bapo("compact", self.tmp)
    self.assertNotEqual(result.returncode, 0)
    self.assertIn("doctor", result.stdout + result.stderr)   # routed to doctor
```

**Step 2:** Run — FAIL. **Step 3:** Implement: register `compact` subcommand with `--dry-run` flag; `cmd_compact`: validator gate (refuse with a doctor pointer when failing); `compact_home` + `compact_notes` return move lists; print `COMPACT: <n> moves (dry-run — nothing written)` or perform and print each; print `COMPACT: nothing to compact` when both lists are empty. **Step 4:** PASS. **Step 5:** Commit `feat: compact command skeleton`.

### Task 2: Home.md handoff archiving (the CURRENT STATE marker rule)

**Files:** `tests/test_bapo_compact.py`, `scripts/bapo.py`

**Step 1:** Failing tests:

```python
def test_compact_archives_handoff_history_around_the_marker(self):
    run_bapo("new", self.tmp)
    home = self.tmp / "contract" / "Home.md"
    home.write_text(home.read_text() + EXTRA_HISTORY)  # 2 dated bullets + CURRENT STATE bullet
    result = run_bapo("compact", self.tmp)
    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
    home_text = home.read_text()
    self.assertIn("CURRENT STATE", home_text)                       # marker stays
    self.assertIn("Full history: [[archive]]", home_text)           # pointer added
    self.assertNotIn("OLD RULE WORK (2026-12-01", home_text)        # history gone from Home
    archive = (self.tmp / "contract" / "archive.md").read_text()
    self.assertIn("OLD RULE WORK (2026-12-01", archive)             # ... and archived
    self.assertIn("OLDER QUESTION SETTLED (2026-12-02", archive)    # order preserved
    self.assertIn("## Handoff history", archive)
    # coverage table byte-identical
    self.assertIn("## Discovery coverage", home_text)

def test_compact_without_marker_writes_nothing(self):
    # a handoff section with plain dated bullets but no CURRENT STATE marker
    ... assertIn("marker", stdout.lower()); archive.md does not exist
```

**Step 2:** FAIL. **Step 3:** Implement `compact_home(vault)`: locate the handoff section (from the `## Current discovery handoff` heading to the next `## ` or EOF); collect bullets (a `- ` line plus following non-heading, non-blank continuation lines); require a bullet whose first line starts `- CURRENT STATE`; move the others. Write archive.md (create with `# Contract archive` header when absent) under `## Handoff history (moved <date>)`. **Step 4:** PASS. **Step 5:** Commit `feat: compact archives handoff history around the CURRENT STATE marker`.

### Task 3: Superseded-note relocation

**Files:** `tests/test_bapo_compact.py`, `scripts/bapo.py`

**Step 1:** Failing tests:

```python
def test_compact_moves_superseded_notes_and_keeps_links(self):
    run_bapo("new", self.tmp)
    # a superseded rule + a live rule linking to it + a resolved question
    self.write_superseded_rule("RULE-091", replaced_by="RULE-092")
    self.write_live_rule("RULE-092", body="Supersedes [[RULE-091]].")
    self.write_resolved_question("Q-091")
    result = run_bapo("compact", self.tmp)
    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
    self.assertFalse((self.tmp / "contract" / "rules" / "RULE-091.md").exists())
    self.assertTrue((self.tmp / "contract" / "archive" / "RULE-091.md").exists())
    self.assertTrue((self.tmp / "contract" / "questions" / "Q-091.md").exists())  # resolved stays
    check = subprocess.run([sys.executable, str(self.tmp / "contract" / "scripts" / "validate.py")],
                           capture_output=True, text=True)
    self.assertEqual(check.returncode, 0, check.stdout + check.stderr)  # link into archive resolves
```

**Step 2:** FAIL. **Step 3:** Implement `compact_notes(vault)`: for each note folder, frontmattered ID notes with `decision == "superseded"` → move to `archive/`; print each move; skip and report anything ambiguous (no frontmatter, unreadable). **Step 4:** PASS. **Step 5:** Commit `feat: compact relocates superseded notes to archive/`.

### Task 4: Dry-run, end-to-end wave, idempotency

**Files:** `tests/test_bapo_compact.py`

**Step 1:** Failing tests: dry-run prints every planned move and writes nothing (no archive.md, no moved file, Home byte-identical); the combined wave (history + superseded note + resolved question) leaves the validator green and prints every move; a second compact run reports nothing to compact.

**Step 2:** FAIL → fix fallout. **Step 3:** Commit `test: compact dry-run + end-to-end wave + idempotency`.

### Task 5: Skill compact-preference + guide

**Files:** `.agents/skills/bapo/SKILL.md`, `docs/guide.md`

**Step 1:** SKILL.md: a "Compact preference" paragraph — when Home.md records `Compaction: compact`, sync/consult replies are bullet-first and terse with ID citations; `bapo full` restores detail for one turn; sync names compaction candidates and may route them to `python3 scripts/bapo.py compact <project> --dry-run` for the owner's approval; compaction never runs automatically. **Step 2:** guide.md: the compact paragraph mirroring RULE-010. **Step 3:** template validator PASS. **Step 4:** Commit `feat: skill + guide compact preference`.

### Task 6: Full suite + validators + real-world dry-run

**Step 1:** `python3 -m unittest discover -s tests` → 96 + new, green. **Step 2:** both validators PASS. **Step 3:** `python3 scripts/bapo.py compact /Users/FinNguyen/Work/not-finn/leather-nesting --dry-run` — evidence of the real-world move list (NOT applied; applying it there is the owner's call via lnes-bapo). Commit stragglers.

### Task 7 (post-merge): announcement + adoption decision

After merge, announce to lnes-bapo; whether leather-nesting ADOPTS compact (runs it for real, records the preference) is its owner's decision, not ours.
