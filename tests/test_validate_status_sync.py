"""Tests for the status-sync check in validate.py: frontmatter vs body status."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TEMPLATE = REPO / "contract-template"

QUESTION = """---
id: "{qid}"
title: "{title}"
type: "question"
status: "{fm_status}"
tags: ["spec/question"]
---

# {qid} — {title}

Affects: none
Question: {question}
Status: {body_status}
"""

RULE = """---
id: "{rid}"
title: "Sample rule"
type: "rule"
decision: "{fm_decision}"
delivery: "not checked"
tags: ["spec/rule"]
---

# {rid} — Sample rule

Decision: {body_decision}
Delivery: not checked
Rule: sample rule text.
"""


class TestStatusSync(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="validate-status-sync-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.vault = self.tmp / "contract"
        shutil.copytree(TEMPLATE, self.vault, ignore=shutil.ignore_patterns(".DS_Store", "__pycache__", ".obsidian"))
        for note in self.vault.rglob("*.md"):
            text = note.read_text(encoding="utf-8")
            if "example: true" in text:
                note.write_text(text.replace("example: true\n", ""), encoding="utf-8")

    def run_validator(self):
        return subprocess.run(
            [sys.executable, str(self.vault / "scripts" / "validate.py")],
            capture_output=True, text=True,
        )

    def write(self, relpath, text):
        path = self.vault / relpath
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def index(self, relpath, *stems):
        """Register fixture notes in their navigation index (required since index completeness is validated)."""
        path = self.vault / relpath
        text = path.read_text(encoding="utf-8")
        entries = "".join(f"\n- [[{stem}]] — fixture note" for stem in stems)
        path.write_text(text + entries, encoding="utf-8")

    def test_question_frontmatter_lagging_body_fails(self):
        self.write(
            "questions/Q-090.md",
            QUESTION.format(qid="Q-090", title="Sample question", fm_status="open",
                            body_status="resolved", question="Sample question text."),
        )
        result = self.run_validator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Q-090", result.stdout + result.stderr)
        self.assertIn("status mismatch", (result.stdout + result.stderr).lower())

    def test_rule_decision_sync_passes(self):
        self.write(
            "rules/RULE-090.md",
            RULE.format(rid="RULE-090", fm_decision="approved", body_decision="approved (owner confirmed)"),
        )
        self.index("rules.md", "RULE-090")
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_note_without_body_status_line_passes(self):
        self.write(
            "questions/Q-091.md",
            """---
id: "Q-091"
title: "No body status"
type: "question"
status: "open"
tags: ["spec/question"]
---

# Q-091 — No body status

Question: a question whose body carries no status line.
""",
        )
        self.index("rules.md", "Q-091")
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_arrow_final_segment_checked(self):
        self.write(
            "questions/Q-093.md",
            """---
id: "Q-093"
title: "Arrow final state"
type: "question"
status: "open"
tags: ["spec/question"]
---

# Q-093 — Arrow final state

Question: sample question text.
Status: open -> resolved
""",
        )
        result = self.run_validator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Q-093", result.stdout + result.stderr)

    def test_status_line_with_affects_clause_still_checked(self):
        self.write(
            "questions/Q-094.md",
            """---
id: "Q-094"
title: "Affects clause"
type: "question"
status: "open"
tags: ["spec/question"]
---

# Q-094 — Affects clause

Question: sample question text.
Status: resolved. Affects: [[RULE-001]]
""",
        )
        result = self.run_validator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Q-094", result.stdout + result.stderr)
        self.assertIn("body says resolved", result.stdout + result.stderr)

    def test_affects_pointer_with_arrow_not_misparsed(self):
        self.write(
            "questions/Q-095.md",
            """---
id: "Q-095"
title: "Affects pointer with arrow"
type: "question"
status: "open"
tags: ["spec/question"]
---

# Q-095 — Affects pointer with arrow

Question: sample question text.
Status: open. Affects: Q-001 -> Q-002
""",
        )
        self.index("rules.md", "Q-095")
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_alias_mentioning_self_id_passes(self):
        self.write(
            "rules/RULE-092.md",
            """---
id: "RULE-092"
title: "Alias mention"
type: "rule"
decision: "approved"
delivery: "not checked"
related: ["[[RULE-001|supersedes RULE-092 behaviour]]"]
tags: ["spec/rule"]
---

# RULE-092 — Alias mention

Decision: approved
Rule: a rule linking elsewhere whose alias mentions this note's ID.
""",
        )
        self.index("rules.md", "RULE-092")
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_prefix_collision_link_passes(self):
        self.write(
            "rules/RULE-092.md",
            """---
id: "RULE-092"
title: "Prefix collision"
type: "rule"
decision: "approved"
delivery: "not checked"
related: ["[[RULE-092b]]"]
tags: ["spec/rule"]
---

# RULE-092 — Prefix collision

Decision: approved
Rule: a rule linking to a distinct note whose ID extends this one.
""",
        )
        self.write(
            "rules/RULE-092b.md",
            """---
id: "RULE-092b"
title: "Longer ID"
type: "rule"
decision: "approved"
delivery: "not checked"
tags: ["spec/rule"]
---

# RULE-092b — Longer ID

Decision: approved
Rule: a distinct note with an extending ID.
""",
        )
        self.index("rules.md", "RULE-092", "RULE-092b")
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_pending_marker_with_approved_rule_fails(self):
        self.write(
            "rules/RULE-090.md",
            """---
id: "RULE-090"
title: "Approved owner"
type: "rule"
decision: "approved"
delivery: "not checked"
tags: ["spec/rule"]
---

# RULE-090 — Approved owner

Decision: approved
Rule: the owning rule is approved but values.yaml still says pending.
""",
        )
        self.write(
            "values.yaml",
            "grace_period_minutes: 15   # owning rule RULE-090 pending confirmation\n",
        )
        result = self.run_validator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Pending marker", result.stdout + result.stderr)

    def test_pending_marker_with_proposed_rule_passes(self):
        self.write(
            "rules/RULE-091.md",
            """---
id: "RULE-091"
title: "Proposed owner"
type: "rule"
decision: "proposed"
delivery: "not checked"
tags: ["spec/rule"]
---

# RULE-091 — Proposed owner

Decision: proposed
Rule: the owning rule is proposed, so a pending marker is legitimate.
""",
        )
        self.index("rules.md", "RULE-091")
        self.write(
            "values.yaml",
            "grace_period_minutes: 15   # owning rule RULE-091 pending confirmation\n",
        )
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_body_related_self_link_fails(self):
        self.write(
            "rules/RULE-093.md",
            """---
id: "RULE-093"
title: "Body self link"
type: "rule"
decision: "approved"
delivery: "not checked"
related: ["[[RULE-001]]"]
tags: ["spec/rule"]
---

# RULE-093 — Body self link

Decision: approved
Rule: a rule whose body Related line links to itself.
Related: [[RULE-093]], [[RULE-001]]
""",
        )
        result = self.run_validator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Self-link", result.stdout + result.stderr)

    def test_body_related_legitimate_links_pass(self):
        self.write(
            "rules/RULE-094.md",
            """---
id: "RULE-094"
title: "Legitimate body links"
type: "rule"
decision: "approved"
delivery: "not checked"
related: ["[[RULE-001]]"]
tags: ["spec/rule"]
---

# RULE-094 — Legitimate body links

Decision: approved
Rule: a rule whose body Related line links elsewhere, with an alias mentioning this note's ID.
Related: [[RULE-001|RULE-094 display]], [[RULE-001#RULE-094 anchor]], [[TERM-001]]
""",
        )
        self.index("rules.md", "RULE-094")
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_historical_pending_prose_passes(self):
        self.write(
            "rules/RULE-092.md",
            """---
id: "RULE-092"
title: "Approved owner"
type: "rule"
decision: "approved"
delivery: "not checked"
tags: ["spec/rule"]
---

# RULE-092 — Approved owner

Decision: approved
Rule: sample rule text.
""",
        )
        self.index("rules.md", "RULE-092")
        self.write(
            "values.yaml",
            "grace_period_minutes: 15   # supersedes the pending approach from RULE-092 (now approved)\n",
        )
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_pending_marker_names_unknown_rule_fails(self):
        self.write(
            "values.yaml",
            "grace_period_minutes: 15   # owning rule RULE-999 pending confirmation\n",
        )
        result = self.run_validator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unknown rule ID", result.stdout + result.stderr)

    def test_illegal_question_status_fails(self):
        self.write(
            "questions/Q-096.md",
            """---
id: "Q-096"
title: "Illegal status"
type: "question"
status: "superseded"
tags: ["spec/question"]
---

# Q-096 — Illegal status

Question: sample question text.
Status: superseded
""",
        )
        result = self.run_validator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Invalid status", result.stdout + result.stderr)
        self.assertIn("Q-096", result.stdout + result.stderr)

    def test_self_link_in_related_fails(self):
        self.write(
            "rules/RULE-092.md",
            """---
id: "RULE-092"
title: "Self link"
type: "rule"
decision: "approved"
delivery: "not checked"
related: ["[[RULE-092]]", "[[RULE-001]]"]
tags: ["spec/rule"]
---

# RULE-092 — Self link

Decision: approved
Rule: a rule that links to itself in Related.
""",
        )
        result = self.run_validator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Self-link", result.stdout + result.stderr)
        self.assertIn("RULE-092", result.stdout + result.stderr)

    def test_rule_decision_mismatch_fails(self):
        self.write(
            "rules/RULE-091.md",
            RULE.format(rid="RULE-091", fm_decision="approved", body_decision="proposed"),
        )
        result = self.run_validator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("RULE-091", result.stdout + result.stderr)
        self.assertIn("status mismatch", (result.stdout + result.stderr).lower())

    def test_transition_arrow_line_tolerated(self):
        self.write(
            "questions/Q-092.md",
            """---
id: "Q-092"
title: "Transition line"
type: "question"
status: "resolved"
tags: ["spec/question"]
---

# Q-092 — Transition line

Question: sample question text.
Status: open -> resolved
""",
        )
        self.index("rules.md", "Q-092")
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
