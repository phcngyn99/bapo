---
id: "RULE-002"
title: "Decision questions follow a three-part reply format"
type: "rule"
decision: "approved"
delivery: "implemented"
tags: ["spec/rule"]
---

# RULE-002 — Decision questions follow a three-part reply format

Decision: approved
Delivery: implemented — the "Question reply format" section shipped in `.agents/skills/bapo/references/elicitation.md` on the feature branch of 2026-12-11.
Source / rationale: Owner decision 2026-12-11 (Captain, this session): the owner specified the format `<question> <table of steps> <explanation clear in ASD style, readable in 30s>` and confirmed the recorded text. Purpose: make every BAPO question scannable — decision first, concrete steps, then a plain-words explanation a reader can finish in about 30 seconds.
Related: [[RULE-001]]

Rule: When BAPO asks the human a decision question, the reply has three parts in this order: (1) the question — the decision in one stem; (2) the step table — the concrete scenario as a numbered table (step, actor, action, state) ending at the decision point, omitted when the question needs no scenario; (3) the explanation — what the question asks and why the answer matters, in ASD-STE100 style: short sentences, one idea each, conditions and scope preserved, readable in about 30 seconds (roughly 100 words).
Exceptions: The format orders the reply; it does not change what may be asked. The table uses all four columns when each carries information; a column is merged or dropped when it would only repeat or stay empty, and cell text stays a few words. The table is also omitted when no recorded scenario exists to table — steps are never invented to fill the format; when the question is about behavior and the table is absent, the reply states in one line why. The one-decision rule, preserved negation, and terminology rules apply to every part. The explanation introduces no new decision; a second decision is parked for the next turn.

Acceptance examples:
- Given a decision question that needs a scenario, when BAPO asks it, then the reply shows the question first, then a numbered step table ending at the decision point, then an explanation of about 100 words or fewer that adds no new decision.
- Given a decision question that needs no scenario, when BAPO asks it, then the reply shows the question and the explanation, and omits the step table.

Evidence: Behavioral — eval cycle 24 (`docs/eval/2026-12-11-bapo-question-format-cycle.md`). Acceptance examples have not been executed as automated tests.
