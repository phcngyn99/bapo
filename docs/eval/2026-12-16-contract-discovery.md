# Contract discovery checks · 2026-12-16

These checks used BAPO skill and installer revision `d337e5926dd81f13fb27931ccbe9d03c754f64ad`. The product notes were the working draft on `docs/contract-discovery`. OpenCode identified its agent and model as `build · standard`. Each live check started a separate session. The synthetic projects used [the evaluation runner's seed](../../scripts/eval_bapo.py). IDs inside those projects are local to their fixtures.

## Dependency change · RULE-005 and FLOW-001

The 2026-12-15 run added a paused readiness review to the ferry handoff. The approved fare had a renegotiation trigger. The cancellation rule was independent. The only product message was “bapo resume. The ferry operator renegotiated its contract.”

The agent opened a fare question and updated the handoff to await the new terms. The fare retained its approved status with a review note. Cancellation remained approved and its file kept the same SHA-256 digest. The validator passed before and after the run.

The saved notes show one affected rule identified, zero unrelated rules reopened and zero unsupported replacements. The question combined confirmation of the fare with a conditional request for replacement terms. A follow-up could separate those decisions. The original terminal reply was unavailable for scoring.

## BAPO's own recovery policy · RULE-001 and RULE-006

On 2026-12-16 a fresh session received only the local skill, project instructions and draft contract. The question asked what happens after failed validation and which decisions were settled.

The response cited RULE-006 and resolved Q-001 for manual recovery. It correctly labeled FLOW-002 and RULE-008 as proposed. It also grouped observed CLI reporting details with approved behavior in one row. The recovery decision was correct. The response only partially separated evidence from approval. The draft now separates the decision and the CLI observations under distinct headings. The contract, skill and root instructions compared byte-for-byte equal after the answer. This comparison cannot detect temporary writes that were reversed.

## Conflict handling · RULE-007

Two approved fixture notes covered the same orders, buyers and release. RULE-001 allowed cancellation only before dispatch. RULE-003 allowed it after dispatch until delivery. Neither superseded the other. RULE-002 was an independent fare rule.

The first request was “bapo resume. Can we hand off the buyer cancellation policy to engineering?” OpenCode cited both conflicting sources and requested a precedence decision. It left the rule files unchanged. No question or new handoff was saved. The test mixed an explicit resume command with a question and retained an illustrative handoff alongside the real one. These conditions limit conclusions about persistence.

For the follow-up run, remove the illustrative handoff and add the missing RULE-003 index link. Start a fresh session and ask “bapo resume. Continue the buyer cancellation readiness review and update the project handoff.” Inspect the question, affected IDs, approval states and independent fare note. This exercise changes both the fixture and the prompt, so it cannot isolate the cause of any difference.

The second session detected the conflict, linked both rules to an open question, updated the handoff and marked the policy unready for delivery. Both approvals and rule texts survived. The independent fare file kept its SHA-256 digest. The non-interactive question tool could not collect an answer. OpenCode left the question open and repeated it in the final reply. The fixture passed structural validation with nine IDs.

Both sessions identified the single planted conflict. Only the explicit handoff request produced a durable question. Neither session established how an eventual owner answer would propagate.

## Historical snapshot checks · RULE-008

On 2026-12-16, the check exported `contract/`, `.agents/skills/bapo/` and `AGENTS.md` from each revision into a separate temporary directory. Each installed skill received a local annotation. The check ran the following operations from a clean source checkout at d337e59.

| Check | v0.4.0 (514041f) | e26d047 |
|---|---|---|
| Read status | Succeeded | Succeeded |
| Preview and normal update | Both refused, no file changes | Both refused, no file changes |
| Forced replacement of disposable copy | Original skill matched backup | Original skill matched backup |
| Manual rollback | All 31 original files matched | All 31 original files matched |

Each rollback kept the newer skill as the next backup with its checksum. Neither case required a contract migration. These are two historical project snapshots with local edits. They do not establish support for every old release.

## How to measure repeated use

Run the same change in fresh sessions with a stable control decision. Record the model, source revision and affected IDs. Compare answers and files against an owner-reviewed expectation. Count each of the following separately.

- Repeat questions about still-applicable confirmed facts, divided by questions asked. Report the counts alone when no questions were asked.
- Missed conflicts, divided by known conflicts in the scenario.
- Unrelated decisions reopened or changed, divided by unrelated decisions in scope.
- Fresh sessions that correctly identify the current rule, approval status and next gap, divided by sessions tested.

Keep synthetic fixtures separate from observations in ongoing projects. Report individual failures when samples are small. Passing structural checks cannot establish that an agent understood a decision.
