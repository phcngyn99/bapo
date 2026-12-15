# BAPO roadmap

These are proposed release criteria. The [changelog](../CHANGELOG.md) identifies released versions.

| Milestone | Evidence to collect |
|---|---|
| 0.5 · Reliable updates | Exercise a tagged installation, local edits, legacy adoption, failed validation and recovery. Compare project files before and after. |
| 0.6 · Smaller skill and behavioral checks | Compare the [same cases](eval/runner.md) across agent models. Review incorrect answers and false alarms against the original campaign transcripts. |
| 0.7 · Existing projects | Try [the pickup example](examples/pickup/README.md) and a real project with existing skills. Confirm that a fresh agent resumes the unresolved decision and preserves unrelated files. |
| 1.0 · Stable format | Publish supported contract and manifest versions, migration instructions and recovery limits. Demonstrate compatibility across releases and repeated changes in long-running projects. |

For each change, record the source revision, agent model, affected IDs, unnecessary repeat questions, missed contradictions and any unintended file changes. Compare the fresh agent's answer with an owner-reviewed answer. Track regressions separately from improvements in response length.

Keep the workflow file-based. Revisit MCP only if real project evidence identifies a recurring problem that local files and scripts cannot solve.
