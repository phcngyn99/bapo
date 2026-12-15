# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- `scripts/bapo.py` replaces `scripts/new-project.py` and `scripts/update-skill.py`. Use `new` alongside other project skills, `status` to inspect the installation, `update --check` to preview an upgrade and `rollback` to recover the previous copy.
- Installed manifests record source versions, revisions and file checksums. Updates detect deleted and reordered content and propagate validator failures.
- [Behavioral regression runner](docs/eval/runner.md), [pickup project](docs/examples/pickup/README.md) and [product brief](contract/Product.md).

### Changed

- The main skill loads detailed persistence and amendment checks when needed. BAPO's contract now records the existing help and sync behavior with historical evidence.

## [0.4.0] — 2026-12-11

### Added

- BAPO now dogfoods itself: the repository provisions its own `contract/` vault from the template, and the root `AGENTS.md` routes BAPO's own product-definition discussions through the same skill. The vault holds real decisions; template-to-contract reconciliation is forbidden by rule.
- `bapo help` reply: asking "bapo help" shows the modes table and the starting pointers — starts no mode, records nothing (eval cycle 21, zero defects).
- `bapo sync` reply: asking "bapo sync" makes the agent re-read Home.md, thread-relevant notes and values.yaml from disk in the same turn, restate the working state, and explicitly correct anything it earlier stated that the re-read contradicts — a guard against long-session drift and hallucinated "per the contract" claims (eval cycle 22, zero defects).
- Consult by default: addressing BAPO by name ("bapo …") or the explicit `bapo ask` makes the agent answer from the contract — grounding first, mode chosen from the grounding, a pure question needs no mode. Recorded as the vault's first real rule, `contract/rules/RULE-001` (eval cycle 23, zero defects).
- Decision questions follow a three-part reply format: the question first, then a numbered step table ending at the decision point, then an ASD-style explanation readable in about 30 seconds. Recorded as `contract/rules/RULE-002` (eval cycle 24).
- `scripts/new-project.py` provisioning script with unittest coverage.
- This changelog.
- Structural check in `scripts/validate.py`: an `example: true` template note left beside real notes in the same folder fails validation as an unreplaced example.

### Changed

- Implementation rule strengthened in `contract-template/AGENTS.md` and the provisioned `AGENTS.md` pointer: affected approved notes must be re-read from disk in the same turn as the first implementation edit; an earlier read in the session does not ground the work.
- The skill is renamed: `product-contract` → `bapo` (Business Analyst / Product Owner). Modes are invoked as `bapo init`, `bapo discover`, `bapo resume`, `bapo add`, `bapo update`. The skill folder is now `.agents/skills/bapo/`; the product contract itself keeps its name and location (`contract/`).
- The BAPO skill (formerly product-contract) runs framework-driven discovery: it prepares before asking (contract, evidence, open questions), adapts each question to the current knowledge gap, verifies shared understanding proportionally before recording approval, and concludes on scoped completion criteria. Reference files (`references/baccm.md`, `references/elicitation.md`, `references/grounding.md`) carry the methodology and load on demand; the workflow stays in `SKILL.md`.
- The skill relocated from the contract vault to the project-root `.agents/skills/bapo/` so agents discover it automatically (OpenCode and other `.agents`-compatible hosts) or load it by pointer.
- README setup reduced to one command with a manual fallback.
- README restructured; project name set to BA PO ProMax (hyphens dropped): modes table, session flow, honest working principles; repository and agent rules retitled.
- Delegated decisions (owner says "you decide") are now recorded as `proposed` with source "delegated to agent" and become approved only after the owner confirms the specific choice. Found and fixed during the full-flow behavioral test (`docs/eval/2026-12-09-bapo-full-flow-test.md`).
- Skill hardened against the findings of the six-agent + five-agent behavioral campaigns: approval written only after explicit confirmation arrives (frontmatter and body stay in sync), challenge questions pose the precedence explicitly, one decision per turn with a second decision parked explicitly, terminology reconciled before recording, framework invisibility extended to visible thinking text, coverage rows reconciled with state changes. Reports: `docs/eval/`.

### Removed

- `contract-template/skills/` (the skill no longer lives inside the contract vault).
