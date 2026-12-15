---
id: "FLOW-007"
title: "Install BAPO in a project"
type: "flow"
decision: "proposed"
tags: ["spec/flow"]
related: ["[[RULE-008]]", "[[FLOW-002]]", "[[FLOW-003]]", "[[FLOW-004]]"]
---

# FLOW-007 — Install BAPO in a project

Decision: proposed — observed in [the installer](../../scripts/bapo.py) at d337e59.

1. From the BAPO checkout, the maintainer previews `python3 scripts/bapo.py new TARGET --dry-run`. Check the target and proposed changes under [[RULE-008]].
2. If the target is suitable, run `python3 scripts/bapo.py new TARGET`. Inspect the project instructions, local skill, manifest and contract.
3. From the target project, run `python3 contract/scripts/validate.py`. Resolve structural errors before relying on the notes.
4. Open the target in an agent. Choose [[FLOW-003]] for a new product or [[FLOW-004]] for an existing product with incomplete documentation.

## Acceptance examples

- The target already has a different skill. BAPO installs alongside it and the original files remain intact.
- The target already has BAPO. Provisioning stops. Inspect its status and follow [[FLOW-002]] for updates.
- The target has a contract without a BAPO skill. Preserve the contract and inspect it before planning adoption.
