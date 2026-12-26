# BA PO ProMax

A reusable product-contract workspace: an AI agent interviews you like an experienced business analyst, verifies shared understanding before recording anything, and keeps every confirmed decision in a linked specification a fresh agent can resume without your chat history.

The shipped skill is **bapo** — five documentation modes plus read-only help, sync and contract answers:

| Mode | Use |
|---|---|
| `bapo init` | define a new product |
| `bapo discover` | reconstruct an existing, undocumented product |
| `bapo resume` | continue with a fresh agent |
| `bapo add` | add a feature |
| `bapo update` | change agreed behavior |
| `bapo help` | show the modes and how to start — no discussion, nothing recorded |
| `bapo sync` | re-load the agent's context from the contract — restate, correct, no writes |
| `bapo ask` | ask the contract a question — cited answer from disk, read-only |

## Project-local installation

Clone BAPO once. Run the maintenance commands from that checkout. Use Python 3 and Git. The vault validator also needs Ruby with its standard YAML library.

```bash
git clone --branch develop https://github.com/phcngyn99/bapo.git
cd bapo
python3 scripts/bapo.py new ../my-product --dry-run
python3 scripts/bapo.py new ../my-product
python3 ../my-product/contract/scripts/validate.py
```

Choose a new directory or an existing project. BAPO preserves other skills and adds its instructions to the root `AGENTS.md` if needed. An existing `contract/` or `.agents/skills/bapo/` blocks provisioning. Inspect those folders first. For a project that already has BAPO, use `status`. In a git project, provisioning also installs a pre-commit hook that runs the contract validator whenever a commit touches `contract/`; a failing validation blocks the commit, and `git commit --no-verify` bypasses it. `python3 scripts/bapo.py doctor <project>` repairs the unambiguous format findings the validator reports (missing frontmatter derivable from the note's own body lines, missing index entries, status-line sync, wording like `CHECKED` → `verified`) and reports the judgment calls without touching them. `python3 scripts/bapo.py compact <project>` archives contract growth instead of letting it accumulate: handoff history behind a `CURRENT STATE` bullet moves to `contract/archive.md`, superseded notes move to `contract/archive/`, nothing is ever deleted and every link keeps resolving; `--dry-run` previews the moves. When the contract records `Compaction: compact` in Home.md, BAPO's replies also go compact (bullet-first; `bapo full` restores detail). Sessions dispatch subagents for heavy reading, implementation and verification work and keep their own context for judgment ([[RULE-011]]).

```text
workspace/
├── bapo/                          source checkout
│   └── scripts/bapo.py
└── my-product/                    open your agent here
    ├── AGENTS.md                  points to the local workflow
    ├── .agents/skills/
    │   ├── another-skill/         if already present
    │   └── bapo/
    │       ├── SKILL.md
    │       ├── manifest.json
    │       └── references/
    └── contract/
        ├── AGENTS.md
        ├── Home.md
        ├── rules/
        ├── questions/
        └── scripts/validate.py
```

The skill belongs to this project. No global installation is required. Open `my-product` and tell your agent which task to start.

- New idea — “Read contract/AGENTS.md and .agents/skills/bapo/SKILL.md. bapo init. I want to build a pickup service.”
- Existing app — “bapo discover. Inspect the current pickup flow. Separate what you observe from what we have approved.”
- Returning team — “bapo resume. Continue from the handoff in Home.md.”

[Try the pickup project](examples/pickup/README.md) to follow a requirement from discovery through implementation, a changed decision and a fresh session.

## Update a project skill

Use a clean BAPO checkout at the revision you want. Run these commands only for a trusted project. An update runs the project's own Python validator when present.

```bash
python3 scripts/bapo.py status ../my-product
python3 scripts/bapo.py update ../my-product --check
python3 scripts/bapo.py update ../my-product
```

1. `status` compares the installed files, their original SHA-256 checksums and the source checkout. It reports versions, revisions, differing paths and backup availability.
2. `update --check` applies the same preflight checks without writing files or running the validator. A refusal exits nonzero. Review local changes before proceeding.
3. `update` replaces the whole skill folder, including obsolete files. It leaves the project's contract and root instructions in place. An unchanged installation keeps its existing backup.

A legacy copy without a manifest can adopt one when its files match the source. For a divergent legacy copy, a damaged manifest or local edits, save your changes elsewhere and compare them with the source. Stop other writers first. Only use `update ../my-product --force` after inspection. This permits replacing local work and installing uncommitted source changes.

The installer stores a checksum next to the backup in `.agents/skills/.bapo-prev.sha256`. For a changed or legacy backup, move the backup and any matching checksum outside the project before updating. Restore a missing `SKILL.md` from version control first. Even `--force` preserves these safeguards.

**Recovery.** A failed post-update validator returns a nonzero exit code. If the update installed new files, they remain installed. Inspect the error before deciding whether to restore the previous skill.

```bash
python3 scripts/bapo.py rollback ../my-product
python3 ../my-product/contract/scripts/validate.py
```

Rollback swaps the current skill with `.agents/skills/.bapo-prev/`. It requires a backup and an unchanged current installation with a valid manifest. Save any newer edits first. The next successful replacement rotates the single backup. Keep independent version history for project files. Rollback cannot repair errors in contract notes.

The CLI command `update` installs skill files. The conversational command `bapo update` changes a product decision.

## How a session runs

| Step | What happens |
|---|---|
| Prepare | The agent reads coverage, open questions and evidence before asking — never what is already answered |
| Ask | Ask only when needed. Ask about one decision and use a concrete scenario when available |
| Verify | Check material ambiguity. Reuse a clear decision within its approved scope |
| Record | Confirmed knowledge lands in its authoritative note with a stable ID, source and links |
| Close | An honest report: agreed, deferred, open — and the next topic for a fresh agent |

## The rules that matter

| Rule | Meaning |
|---|---|
| Approval needs an explicit decision | Silence, skipped questions and defaults are never approval |
| Observed ≠ approved | How a system works today is evidence, not a decision |
| Scoped completion | Discovery ends when the agreed scope is understood — never claims more |
| Docs ≠ code | Documentation approval never authorizes implementation |

## Check a BAPO checkout

```bash
python3 contract-template/scripts/validate.py
python3 contract/scripts/validate.py
python3 -m unittest discover -s tests
python3 -m unittest discover -s docs/examples/pickup
```

The validators check structure. The [behavioral runner](eval/runner.md) checks observable responses from an agent adapter. Read the [roadmap](roadmap.md) for release criteria.
