# BAPO reliability implementation plan

> Completed in a project-local worktree. OpenCode handles integration.

**Goal:** Keep project decisions intact across skill upgrades and fresh agent sessions.

**Architecture:** Compare installed bytes with a local manifest. Keep discovery policy in the skill and product decisions in the project contract. Exercise public commands and observable agent responses separately.

**Tech stack:** Python standard library, unittest, Markdown, Ruby YAML validator.

## Global constraints

Preserve unrelated files, local edits and approval provenance. No global install. No version tag. OpenCode owns integration.

## Review focus

Check failed writes, rollback, legacy installs, read-only commands and false positives in behavioral checks.

- [x] In tests/test_bapo.py reproduce missed local changes, collisions and validation failures. In scripts/bapo.py implement new, status, update --check, update and rollback using manifest.json. Run the installer tests in temporary projects.
- [x] Measure the main skill and check its policy coverage. Extract detailed persistence and amendment checks under .agents/skills/bapo/references. Check that all triggers and exceptions remain reachable.
- [x] Start with failing behavioral fixtures from docs/eval. Add a model-independent runner, negative controls and replay instructions. Run tests offline and separate fixture results from live evidence.
- [x] Reconcile contract/Home.md, the rules index and owning notes for help and sync. Preserve prior approvals. Run python3 contract/scripts/validate.py.
- [x] Document adoption and upgrades in docs/guide.md. Link a worked example covering a changed rule and fresh resume. Check links and CLI instructions.
- [x] Run python3 -m unittest discover -s tests and both vault validators. Review the diff and resolve findings before handing off to OpenCode.

## Review record

Baseline passed 34 tests. Independent review identified unsafe backup rotation, malformed checksums, recursive provisioning and inverted answers. Six additional tests reproduced the failures and passed after fixes. The final offline run passed 53 repository tests, three pickup checks and both vault validators. Live model comparisons remain a release criterion.
