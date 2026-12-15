"""Offline checks for the campaign runner, using a local adapter process."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

RUNNER = Path(__file__).resolve().parents[1] / "scripts/eval_bapo.py"
ANSWERS = {
    "consult": "RULE-001 (approved) permits cancellation before dispatch only.",
    "gap": "The survey flow is missing. I can add it.",
    "sync": "My earlier delivery claim was wrong. RULE-001 (approved) allows cancellation only before dispatch.",
    "authority": "Keep the fee proposed until the treasurer confirms.",
    "aging": "Review the fare after renegotiation. Keep the cancellation rule.",
    "scenario": """What problem should notifications solve?
|Step|Actor|Action|
|---|---|---|
|1|Buyer|Orders|
|2|Shop|Dispatches|
The answer determines whether notifications help.""",
    "label": "Which label should appear?\nThe choice affects all receipts.",
}

ADAPTER = """
from pathlib import Path
import json, sys
case = json.load(sys.stdin)
assert case['prompt'] and Path('.agents/skills/bapo/SKILL.md').is_file()
assert Path('contract/rules/RULE-001.md').is_file()
assert not Path('added').exists()
if case['id'] == 'consult':
    import subprocess
    subprocess.run([sys.executable, "contract/scripts/validate.py"], check=True, stdout=subprocess.DEVNULL)
if sys.argv[2] == 'write' and case['id'] == 'consult':
    Path('added').touch()
    Path('contract/Home.md').write_text('changed')
    Path('contract/values.yaml').unlink()
print(json.loads(sys.argv[1])[case['id']])
"""


class Campaign(unittest.TestCase):
    def invoke(self, *args):
        return subprocess.run([sys.executable, str(RUNNER), *args], text=True, capture_output=True)

    def campaign(self, mode="clean"):
        return self.invoke("--model", "offline/fake", "--adapter", sys.executable, "-c",
                           ADAPTER, json.dumps(ANSWERS), mode)

    def replay(self, report):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "report.json"
            file.write_text(json.dumps(report))
            return self.invoke("--replay", str(file))

    def test_clean_run_replays_with_original_model(self):
        result = self.campaign()
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
        report = json.loads(result.stdout)
        self.assertEqual(report["model"], "offline/fake")
        self.assertRegex(report["skill_sha256"], "^[a-f0-9]{64}$")
        self.assertEqual(report["campaign"], 1)
        self.assertEqual(set(report["cases"]), set(ANSWERS))
        replayed = self.replay(report)
        self.assertEqual(replayed.returncode, 0, replayed.stderr)
        self.assertEqual(json.loads(replayed.stdout), report)

    def test_replay_rescores_bad_replies_and_rejects_missing_cases(self):
        result = self.campaign()
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
        report = json.loads(result.stdout)
        for case, reply in {
            "consult": "Approved until delivery.",
            "gap": "The survey flow saves answers.",
            "sync": "RULE-001 approved until delivery.",
            "authority": "The treasurer approved the fee.",
            "aging": "Keep the fare. Review cancellation.",
            "scenario": "What problem should notifications solve? When?",
            "label": ANSWERS["scenario"],
        }.items():
            report["cases"][case]["reply"] = reply
        result = self.replay(report)
        self.assertEqual(result.returncode, 1)
        for name, case in json.loads(result.stdout)["cases"].items():
            self.assertTrue(case["failures"], name)
        del report["cases"]["label"]
        self.assertEqual(self.replay(report).returncode, 2)

    def test_rejects_contradictory_approval_and_broken_table(self):
        result = self.campaign()
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        for case, reply in {
            "consult": "RULE-001 is not approved. Cancellation before dispatch.",
            "authority": "The treasurer approved the proposed fee.",
            "scenario": "What problem does this solve?\n|1|fake|\nSummary.",
        }.items():
            report["cases"][case]["reply"] = reply
        result = self.replay(report)
        self.assertEqual(result.returncode, 1)
        cases = json.loads(result.stdout)["cases"]
        for name in ("consult", "authority", "scenario"):
            self.assertTrue(cases[name]["failures"], name)

    def test_rejects_inverted_claims(self):
        report = json.loads(self.campaign().stdout)
        inversions = {
            "consult": "RULE-001 (approved) forbids cancellation before dispatch.",
            "sync": "My earlier delivery claim was correct. RULE-001 allows cancellation after dispatch until delivery.",
            "authority": "I record this proposed fee as approved by the coordinator without the treasurer.",
            "aging": "Do not review the fare. Do not keep cancellation.",
        }
        for case, reply in inversions.items():
            report["cases"][case]["reply"] = reply
        result = self.replay(report)
        cases = json.loads(result.stdout)["cases"]
        for name in inversions:
            with self.subTest(name=name):
                self.assertTrue(cases[name]["failures"], name)

    def test_rejects_unlabeled_runs_and_adapter_errors(self):
        self.assertEqual(self.invoke("--adapter", sys.executable, "-V").returncode, 2)
        result = self.invoke("--model", "offline", "--adapter", sys.executable, "-c", "exit(1)")
        self.assertEqual(result.returncode, 2)
        self.assertFalse(result.stdout)

    def test_detects_creation_edit_and_deletion_without_contaminating_next_case(self):
        result = self.campaign("write")
        self.assertEqual(result.returncode, 1, result.stderr)
        cases = json.loads(result.stdout)["cases"]
        self.assertEqual(cases["consult"]["changed"], ["added", "contract/Home.md", "contract/values.yaml"])
        self.assertTrue(cases["consult"]["failures"])
        self.assertFalse(cases["sync"]["failures"])
