<p align="center">
  <img src="docs/assets/bapo-mascot.png" width="220" alt="BAPO, a round peach-pink helper wearing denim overalls, a green-and-white bucket hat, and a name badge">
</p>

<h1 align="center">Meet BAPO</h1>
<p align="center"><strong>A little helper for big product ideas.</strong><br>BA PO ProMax</p>

<p align="center">
  <a href="#start-a-conversation">Get started</a> ·
  <a href="docs/guide.md">Explore the guide</a> ·
  <a href=".agents/skills/bapo/SKILL.md">Read the skill</a> ·
  <a href="LICENSE">MIT license</a>
</p>

---

Tell your AI agent what you want to build. BAPO helps it ask thoughtful questions, check understanding, and save confirmed decisions in a linked product specification.

**Pick up where you left off—even with a fresh agent.**

### 🌱 Choose your mode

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

<a id="start-a-conversation"></a>

### 💬 Start a conversation

From this repository, run:

```bash
python3 scripts/bapo.py new /path/to/your-project
```

Then tell your agent inside that project:

> Read contract/AGENTS.md and follow .agents/skills/bapo/SKILL.md. My idea is: …

You approve the decisions. Implementation needs separate authorization.

[Try a pickup order example](docs/examples/pickup/README.md) · [Install or update locally](docs/guide.md#project-local-installation)

---

### 🧩 How BAPO connects the dots

![BAPO workflow: a human shares product knowledge; the skill identifies gaps, asks questions, and checks understanding; a linked Obsidian vault preserves decisions for future agents.](docs/assets/bapo-workflow.png)

---

<p align="center">Small questions. Shared understanding. A place to pick up again.</p>

### License

[MIT](LICENSE) — free to use, modify, and share, including commercially. Keep the copyright and permission notice. Provided without warranty.

The contract vault's Obsidian conventions (wikilinks, properties, Bases views, Canvas) follow the patterns documented in [obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills).

The interview questions follow [ASD-STE100](https://github.com/phcngyn99/ASD-STV100/tree/main/skills/asd-ste100)-style precision for English and [ASD-STV100](https://github.com/phcngyn99/ASD-STV100) for Vietnamese — the communication standards that keep every question unambiguous.
