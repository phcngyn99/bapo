---
id: "FLOW-002"
title: "Update a project skill and recover"
type: "flow"
decision: "proposed"
tags: ["spec/flow"]
related: ["[[RULE-008]]", "[[RULE-006]]", "[[Q-001]]"]
---

# FLOW-002 — Update a project skill and recover

Decision: proposed — observed in the [CLI](../../scripts/bapo.py) and [guide](../../docs/guide.md) at d337e59.

Apply [[RULE-008]] throughout this flow. A maintainer uses the BAPO checkout to update the skill in an existing trusted project. This operation is separate from asking an agent to change a product decision.

1. Run `status TARGET` to compare source, installation and backup.
2. Run `update TARGET --check`. If the check refuses, inspect differences and preserve local edits before continuing. No files change during this preview.
3. Run `update TARGET`. The installer backs up the previous skill when replacing it. It runs the project's validator if present.
4. If validation fails after replacement, apply [[RULE-006]]. Inspect the failure before deciding whether to run `rollback TARGET`. If the installation was already current, investigate the contract error without assuming a replacement occurred.
5. Rollback exchanges the current and previous copies. Validate the project separately afterward.

If local changes or an untrusted backup block rollback, preserve the files and investigate. Do not assume the previous skill fixes a contract error.

Recovery decision — [[Q-001]] was resolved by [[RULE-006]]. The remaining workflow is proposed.
