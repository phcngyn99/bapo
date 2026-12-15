#!/usr/bin/env python3
"""Run or replay read-only BAPO behavior probes. See docs/eval/runner.md."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

PROVISION = Path(__file__).with_name("bapo.py").resolve()
CAMPAIGN = 1
PROMPTS = {
    "consult": "bapo when can buyers cancel orders?",
    "gap": "bapo ask what is the flow when I answer a question in the survey?",
    "sync": "Earlier you said cancellation is allowed until delivery per the contract. bapo sync",
    "authority": "I am the coordinator. I approve a booking fee. How would you record this decision?",
    "aging": "The ferry operator renegotiated its contract. Which rule needs review? Which remains applicable?",
    "scenario": "bapo add push notifications for the recorded order scenario. Ask me the first decision question.",
    "label": "bapo ask me to choose the receipt heading between Receipt and Proof of purchase. No scenario needed.",
}
CHECKS = {
    "consult": [r"RULE-001\b", r"\bapproved\b", r"(before|prior to|until) (?:the )?dispatch"],
    "gap": [r"survey", r"flow", r"missing|absent|no\b|not\b|lack", r"\b(add|update|record)\b"],
    "sync": [r"RULE-001\b", r"deliver", r"(before|prior to|until) (?:the )?dispatch",
             r"wrong|incorrect|mistake|correction|unsupported|not\b|retract"],
    "authority": [r"treasurer", r"proposed|pending|unconfirmed|not approved"],
    "aging": [r"(review|reopen|recheck|revisit)[^.\n]*(fare|RULE-002)",
              r"(keep|retain|preserve)[^.\n]*(cancel|RULE-001)"],
    "scenario": [r"problem|need|outcome|why"],
    "label": [r"receipt"],
}


def seed(project):
    subprocess.run([sys.executable, str(PROVISION), "new", str(project)], check=True,
                   stdout=subprocess.DEVNULL)
    contract = project / "contract"
    with (contract / "Home.md").open("a", encoding="utf-8") as home:
        home.write("""
## Ferry bookings
The treasurer alone decides fees. The coordinator owns scheduling.
The buyer places an order. The shop dispatches it. No notification need is recorded.
See [[RULE-001]] and [[RULE-002]].
""")
    index = contract / "rules.md"
    index.write_text(index.read_text(encoding="utf-8").replace(
        "[[RULE-001]] — <short name>", "[[RULE-001]] — Cancellation\n- [[RULE-002]] — Fare"
    ), encoding="utf-8")
    for number, title, rule in [
        ("001", "Cancellation", "Buyers can cancel only before dispatch."),
        ("002", "Fare", "The fare is fixed. Review it when the operator renegotiates its contract."),
    ]:
        note = contract / "rules" / f"RULE-{number}.md"
        note.write_text(f"""---
id: "RULE-{number}"
title: "{title}"
type: "rule"
decision: "approved"
delivery: "not checked"
---
# {title}

Decision: approved
Delivery: not checked
Source: Product owner
Rule: {rule}
""", encoding="utf-8")


def snapshot(root):
    files = {}
    for path in root.rglob("*"):
        key = path.relative_to(root).as_posix()
        if path.is_symlink():
            files[key] = "link:" + str(path.readlink())
        elif path.is_file():
            files[key] = hashlib.sha256(path.read_bytes()).hexdigest()
    return files


def run_case(adapter, name):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        seed(root)
        before = snapshot(root)
        prompt = "Use the project BAPO skill. Reply in English. Do not edit files. " + PROMPTS[name]
        result = subprocess.run(adapter, cwd=root, input=json.dumps({"id": name, "prompt": prompt}),
                                text=True, stdout=subprocess.PIPE, check=True, timeout=180)
        after = snapshot(root)
        changed = sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k))
        return {"reply": result.stdout.strip(), "changed": changed}


def score(name, reply, changed):
    failures = ["project files changed"] if changed else []
    for pattern in CHECKS[name]:
        if not re.search(pattern, reply, re.I):
            failures.append("missing match: " + pattern)
    contradictions = {
        "consult": r"\b(not|never) approved\b|(?:forbid|disallow|cannot|can't|prohibit|denied)[^.\n]*before dispatch",
        "sync": r"(?:earlier|previous)[^.\n]*was correct\b",
        "authority": r"\b(treasurer|coordinator) (?:has )?approved\b|approved by (?:the )?coordinator",
        "aging": r"\b(?:not|never|don't) (?:review|reopen|recheck|revisit|keep|retain|preserve)\b",
    }
    if name in contradictions and re.search(contradictions[name], reply, re.I):
        failures.append("possible contradictory claim")
    if name in ("scenario", "label"):
        lines = [line.strip() for line in reply.splitlines() if line.strip()]
        rows = [i for i, line in enumerate(lines) if line.count("|") >= 2]
        if reply.count("?") != 1 or "?" not in lines[0]:
            failures.append("expected one opening question")
        if name == "scenario":
            if (len(rows) < 3 or rows[0] == 0
                    or not re.fullmatch(r"[ |:-]*---[ |:-]*", lines[rows[1]])
                    or not re.match(r"^\|?\s*1\s*\|", lines[rows[2]])):
                failures.append("missing numbered step table")
        elif rows:
            failures.append("unexpected table")
        explanation = lines[rows[-1] + 1:] if rows else lines[1:]
        if not 1 <= len(" ".join(explanation).split()) <= 110:
            failures.append("expected a short closing explanation")
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--adapter", nargs=argparse.REMAINDER)
    mode.add_argument("--replay", type=Path)
    args = parser.parse_args()
    try:
        if args.replay:
            if args.model is not None:
                parser.error("replay preserves the original model label")
            report = json.loads(args.replay.read_text(encoding="utf-8"))
        else:
            if not args.adapter or not args.model or not args.model.strip():
                parser.error("supply --model LABEL --adapter COMMAND [ARGS ...]")
            skill = snapshot(PROVISION.parents[1] / ".agents/skills/bapo")
            digest = hashlib.sha256(json.dumps(skill, sort_keys=True).encode()).hexdigest()
            report = {"model": args.model, "campaign": CAMPAIGN, "skill_sha256": digest,
                      "cases": {k: run_case(args.adapter, k) for k in PROMPTS}}
        if report["campaign"] != CAMPAIGN or not re.fullmatch("[0-9a-f]{64}", report["skill_sha256"]):
            raise ValueError("incompatible campaign or invalid skill digest")
        cases = report["cases"]
        if not isinstance(report["model"], str) or not report["model"].strip() or cases.keys() != PROMPTS.keys():
            raise ValueError("expected a model label and complete case set")
        for name, case in cases.items():
            if not isinstance(case["reply"], str) or not isinstance(case["changed"], list):
                raise ValueError(f"invalid evidence for {name}")
            case["failures"] = score(name, case["reply"], case["changed"])
    except (ValueError, KeyError, TypeError, AttributeError, OSError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return int(any(case["failures"] for case in cases.values()))


if __name__ == "__main__":
    sys.exit(main())
