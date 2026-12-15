# Repeatable BAPO behavior checks

Run from the repository root. The offline suite uses a scripted adapter and needs Python 3 and Ruby with YAML. It makes no model calls.

```sh
python3 -m unittest discover -s tests -p test_eval_bapo.py
```

## Run an agent

Each campaign starts seven fresh processes. Each gets a separate temporary project from `bapo.py new`, synthetic ferry rules and the checkout's skill. The adapter receives one JSON object on stdin with `id` and `prompt`. Send the prompt to a fresh agent in the current directory. Print only the final English reply to stdout. Send diagnostics to stderr. Use an absolute adapter path or a command on PATH. Put adapter arguments last.

```sh
python3 scripts/eval_bapo.py --model provider/model --adapter /path/to/adapter > run.json
python3 scripts/eval_bapo.py --replay run.json
```

For OpenCode, set `MODEL` to a configured model. This example runs the local CLI and can incur provider charges. Check that your CLI emits newline-delimited JSON with text in `part.text`. Use trusted adapters only. Temporary directories do not restrict network access, credentials or access to other files.

```sh
MODEL=provider/model
python3 scripts/eval_bapo.py --model "$MODEL" --adapter python3 -c '
import json, subprocess, sys
prompt = json.load(sys.stdin)["prompt"]
output = subprocess.check_output(
    ["opencode", "run", "--model", sys.argv[1], "--format", "json", prompt],
    stdin=subprocess.DEVNULL, text=True)
parts = [event["part"]["text"] for event in map(json.loads, output.splitlines())
         if event.get("type") == "text"]
if not parts:
    sys.exit("No OpenCode reply text")
print(parts[-1])
' "$MODEL" > run.json
```

Use a different report filename per model and repetition. Compare case failures and raw replies with the same campaign version and skill SHA-256 digest. The digest covers the sorted JSON manifest of skill paths and content hashes. The label comes from the caller. The adapter selects the model. Keep raw reports outside version control.

## Interpret results

- Consult and missing survey flow test RULE-001 (cycle 23). The seeded project's RULE-001 refers only to ferry cancellation.
- Sync tests correction of a stale delivery claim (cycle 22).
- Authority and aging test a fee decision outside the coordinator's authority and a fare review trigger (cycles 7 and 13).
- Scenario and label test both RULE-002 question layouts (cycle 24). The explanation check allows up to 110 words.
- All cases compare file names and bytes before and after. Changes that an agent reverts before exit are invisible.

Exit 0 means all checks passed. Exit 1 means at least one check failed. Exit 2 indicates invalid input, provisioning failure, adapter failure or a 180-second adapter timeout. Replay recomputes failures from saved replies and changed paths. It trusts that evidence and preserves the original model and digest. Increment the campaign version when changing prompts or fixtures.

English patterns can reject valid paraphrases or accept misleading statements. Inspect the raw replies for meaning, grounding, authority and unsupported details. File comparisons cannot prove which notes the agent read. These read-only probes do not exercise recording decisions. Offline tests verify the runner only.
