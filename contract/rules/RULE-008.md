---
id: "RULE-008"
title: "Protect project files during installation and upgrades"
type: "rule"
decision: "proposed"
delivery: "implemented"
tags: ["spec/rule"]
related: ["[[FLOW-007]]", "[[FLOW-002]]", "[[RULE-006]]"]
---

# RULE-008 — Protect project files during installation and upgrades

Decision: proposed — reconstructed from [the installer](../../scripts/bapo.py) and [guide](../../docs/guide.md) at d337e59.
Delivery: implemented — see the limited compatibility evidence below.

## Project boundary

Install the skill under the target project's `.agents/skills/bapo/`. Preserve unrelated skills and existing root instructions. Refuse provisioning if the contract or BAPO skill already exists. A skill upgrade replaces only the installed skill and manages its backup. It does not migrate the contract, rewrite project instructions or update the project's validator.

## Compatibility and recovery

- Use the installed manifest to compare original file checksums with current files. Report local differences separately from source changes.
- A legacy copy without a manifest can adopt one when its files match the source. Stop on divergent legacy files, invalid manifests, local edits or dirty source unless the maintainer explicitly overrides those checks.
- Preserve local work independently before a forced replacement. Even a forced update must refuse an untrusted backup or a missing skill entry point.
- Keep the last installation available for manual recovery. A no-op preserves the backup. Rollback requires an intact backup and unchanged, recognizable current installation. A restored legacy copy may lack a manifest, so a second swap is not guaranteed.
- Follow [[RULE-006]] if the project validator fails after replacement. Only run updates against trusted projects because the installer executes their validator when present.

## Acceptance examples

- A project has a different skill and custom instructions. Installation adds BAPO while preserving both.
- A maintainer deletes a paragraph from an installed skill. A normal update refuses to overwrite it. Preview leaves the project unchanged.
- A project has an edited backup. A forced update refuses to rotate it.

## Evidence and limits

See the [historical snapshot checks](../../docs/eval/2026-12-16-contract-discovery.md). These checks establish file preservation in the tested cases. They do not establish compatibility with every historical contract schema, host or future release.
