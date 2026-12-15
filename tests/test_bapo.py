"""Tests for scripts/bapo.py (installation lifecycle). Run from the repo root:
python3 -m unittest discover -s tests -v
"""
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "bapo.py"
SOURCE_SKILL = REPO_ROOT / ".agents" / "skills" / "bapo"
MARKER = ".agents/skills/bapo/SKILL.md"


def run_bapo(*args, cwd=REPO_ROOT):
    return subprocess.run(
        [sys.executable, "scripts/bapo.py", *map(str, args)],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


class NewTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="bapo-new-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def test_creates_contract_and_skill(self):
        result = run_bapo("new", self.tmp)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.tmp / "contract" / "Home.md").is_file())
        self.assertTrue((self.tmp / ".agents" / "skills" / "bapo" / "SKILL.md").is_file())
        junk = [p.name for p in self.tmp.rglob(".DS_Store")]
        self.assertEqual(junk, [])

    def test_writes_pointer_agents_md(self):
        result = run_bapo("new", self.tmp)
        self.assertEqual(result.returncode, 0, result.stderr)
        agents_md = (self.tmp / "AGENTS.md").read_text()
        self.assertIn("contract/AGENTS.md", agents_md)
        self.assertIn(MARKER, agents_md)

    def test_appends_pointer_without_duplicates(self):
        agents_md = self.tmp / "AGENTS.md"
        agents_md.write_text("# My Project\nSome unrelated line\n")
        result = run_bapo("new", self.tmp)
        self.assertEqual(result.returncode, 0, result.stderr)
        text = agents_md.read_text()
        self.assertIn("# My Project", text)
        self.assertIn("Some unrelated line", text)
        self.assertEqual(text.count(MARKER), 1)

        tmp_b = Path(tempfile.mkdtemp(prefix="bapo-new-test-"))
        self.addCleanup(shutil.rmtree, tmp_b, ignore_errors=True)
        agents_md_b = tmp_b / "AGENTS.md"
        original = "# My Project\nSkill pointer: .agents/skills/bapo/SKILL.md\n"
        agents_md_b.write_text(original)
        result = run_bapo("new", tmp_b)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(agents_md_b.read_bytes(), original.encode())

    def test_refuses_existing_contract(self):
        contract = self.tmp / "contract"
        contract.mkdir()
        existing = contract / "Home.md"
        existing.write_text("pre-existing content\n")
        result = run_bapo("new", self.tmp)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(existing.read_text(), "pre-existing content\n")

        target_file = self.tmp / "not-a-dir"
        target_file.write_text("i am a file\n")
        result = run_bapo("new", target_file)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(target_file.read_text(), "i am a file\n")
        self.assertIn("Refusing:", result.stderr)

    def test_dry_run_changes_nothing(self):
        result = run_bapo("new", self.tmp, "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.tmp / "contract").exists())
        self.assertFalse((self.tmp / ".agents").exists())
        self.assertFalse((self.tmp / "AGENTS.md").exists())


    def test_preserves_other_skills_and_refuses_existing_bapo(self):
        other = self.tmp / ".agents/skills/other"
        other.mkdir(parents=True)
        (other / "SKILL.md").write_text("mine")
        result = run_bapo("new", self.tmp)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((other / "SKILL.md").read_text(), "mine")
        shutil.rmtree(self.tmp / "contract")
        self.assertEqual(run_bapo("new", self.tmp).returncode, 1)
        self.assertFalse((self.tmp / "contract").exists())

    def test_rejects_linked_destinations_before_writing(self):
        outside = self.tmp / "outside"
        outside.mkdir()
        for name in ("AGENTS.md", ".agents", ".agents/skills", "contract"):
            with self.subTest(name=name):
                project = self.tmp / name.replace("/", "-").replace(".", "_")
                link = project / name
                link.parent.mkdir(parents=True)
                link.symlink_to(outside / "missing" if name == "AGENTS.md" else outside)
                self.assertEqual(run_bapo("new", project).returncode, 1)
                self.assertEqual(list(outside.iterdir()), [])
                self.assertFalse((project / "contract/Home.md").exists())


class UpdateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / "source"
        self.project = Path(tmp.name) / "project"
        (self.repo / "scripts").mkdir(parents=True)
        shutil.copy2(SCRIPT, self.repo / "scripts")
        (self.repo / "contract-template").mkdir()
        (self.repo / "contract-template/Home.md").write_text("contract")
        self.source = self.repo / ".agents/skills/bapo"
        self.source.mkdir(parents=True)
        (self.source / "SKILL.md").write_bytes(b"first\nsecond\n")
        (self.source / "obsolete").write_bytes(b"old")
        self.git("init", "-q")
        self.release("v1")
        self.cli("new")
        self.skill = self.project / ".agents/skills/bapo"
        self.file = self.skill / "SKILL.md"
        self.manifest = self.skill / "manifest.json"
        self.backup = self.skill.with_name(".bapo-prev")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, text=True).strip()

    def release(self, version):
        self.git("add", "-A")
        self.git("-c", "user.email=test@example.org", "-c", "user.name=Test",
                 "commit", "--no-gpg-sign", "-qm", version)
        self.git("tag", version)

    def upgrade_source(self):
        (self.source / "obsolete").unlink()
        (self.source / "SKILL.md").write_text("next")
        (self.source / "new").write_bytes(b"\xff")
        self.release("v2")

    def cli(self, command, *args, code=0):
        result = run_bapo(command, self.project, *args, cwd=self.repo)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_manifest_and_read_only_inspection(self):
        self.assertTrue(self.manifest.exists())
        original = self.manifest.read_bytes()
        info = json.loads(original)
        self.assertEqual(info["version"], "v1")
        self.assertEqual(info["source_revision"], self.git("rev-parse", "HEAD"))
        self.assertEqual(info["checksums"]["SKILL.md"], hashlib.sha256(b"first\nsecond\n").hexdigest())
        self.upgrade_source()
        for output in (self.cli("status"), self.cli("update", "--check")):
            self.assertIn("v1", output)
            self.assertIn("Source version: v2", output)
            self.assertIn("obsolete", output)
        self.assertEqual(self.manifest.read_bytes(), original)
        self.assertFalse(self.backup.exists())
        self.assertTrue((self.skill / "obsolete").exists())

    def test_upgrade_replaces_tree_noop_preserves_backup_and_rollback_swaps(self):
        self.upgrade_source()
        self.cli("update")
        self.assertFalse((self.skill / "obsolete").exists())
        self.assertEqual((self.skill / "new").read_bytes(), b"\xff")
        self.assertEqual(self.file.read_text(), "next")
        self.cli("update")
        self.assertEqual((self.backup / "SKILL.md").read_text(), "first\nsecond\n")
        self.cli("rollback")
        self.assertEqual(self.file.read_text(), "first\nsecond\n")
        self.assertEqual(json.loads(self.manifest.read_bytes())["version"], "v1")
        self.assertEqual((self.backup / "SKILL.md").read_text(), "next")
        self.assertEqual((self.project / "contract/Home.md").read_text(), "contract")

    def test_refuses_old_reordered_truncated_deleted_and_added_files(self):
        for content in ("second\nfirst\n", "first\n", "my way"):
            self.file.write_text(content)
            old = time.time() - 3600
            os.utime(self.file, (old, old))
            self.cli("update", code=1)
            self.assertEqual(self.file.read_text(), content)
        self.file.unlink()
        self.cli("update", code=1)
        self.file.write_text("first\nsecond\n")
        (self.skill / "mine").write_text("local")
        self.assertIn("mine", self.cli("status"))
        self.cli("update", "--check", code=1)
        self.cli("update", "--force")
        self.assertFalse((self.skill / "mine").exists())
        self.assertEqual((self.backup / "mine").read_text(), "local")
        self.file.write_text("more edits")
        self.cli("rollback", code=1)
        self.assertEqual(self.file.read_text(), "more edits")

    def test_legacy_adoption_and_invalid_manifest(self):
        self.manifest.unlink(missing_ok=True)
        self.assertIn("legacy", self.cli("status").lower())
        self.cli("update")
        self.assertTrue(self.manifest.exists())
        self.manifest.unlink()
        self.file.write_text("unknown")
        self.cli("update", code=1)
        self.cli("update", "--force")
        self.assertEqual((self.backup / "SKILL.md").read_text(), "unknown")
        self.manifest.write_text("{}")
        self.cli("update", code=1)

    def test_refuses_missing_skill_or_backup(self):
        self.cli("rollback", code=1)
        shutil.rmtree(self.skill)
        self.assertIn("provision first", self.cli("update", code=1))

    def test_refuses_dirty_source(self):
        (self.repo / "dirty").write_text("uncommitted")
        self.assertIn("uncommitted", self.cli("update", code=1))
        self.cli("update", "--force")

    def test_refuses_recently_modified_target(self):
        self.file.write_text("first\n")
        self.assertIn("mid-edit", self.cli("update", code=1))
        self.cli("update", "--force")
        self.assertEqual(self.file.read_text(), "first\nsecond\n")

    def test_validation_failure_reports_installed_state_and_allows_rollback(self):
        self.upgrade_source()
        validator = self.project / "contract/scripts/validate.py"
        validator.parent.mkdir()
        validator.write_text("raise SystemExit(7)")
        output = self.cli("update", code=7)
        self.assertIn("rollback", output)
        self.assertEqual(self.file.read_text(), "next")
        self.cli("rollback")
        self.assertEqual(self.file.read_text(), "first\nsecond\n")

    def test_never_updates_source_checkout(self):
        result = run_bapo("update", self.repo, "--force", cwd=self.repo)
        self.assertEqual(result.returncode, 1)
        self.assertFalse((self.source / "manifest.json").exists())

    def test_failed_swap_restores_installation_and_previous_backup(self):
        self.upgrade_source()
        self.cli("update")
        self.file.write_text("local")
        spec = importlib.util.spec_from_file_location("bapo", self.repo / "scripts/bapo.py")
        bapo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bapo)
        rename = Path.rename

        def fail_publish(path, destination):
            if path.name == "next" and destination == self.skill.resolve():
                raise OSError("publish failed")
            return rename(path, destination)

        with patch("sys.stdout", io.StringIO()), patch.object(Path, "rename", fail_publish), patch.object(
            sys, "argv", ["bapo", "update", str(self.project), "--force"]
        ), self.assertRaisesRegex(SystemExit, "publish failed"):
            bapo.main()
        self.assertEqual(self.file.read_text(), "local")
        self.assertEqual((self.backup / "SKILL.md").read_text(), "first\nsecond\n")

    def test_records_dirty_skill_only(self):
        revision = self.git("rev-parse", "HEAD")
        (self.repo / "docs").write_text("uncommitted")
        self.cli("update", "--force")
        self.assertEqual(json.loads(self.manifest.read_bytes())["source_revision"], revision)
        (self.source / "SKILL.md").write_text("uncommitted")
        self.cli("update", "--force")
        self.assertEqual(json.loads(self.manifest.read_bytes())["source_revision"], revision + "-dirty")

    def test_preserves_unrelated_backup_directory(self):
        self.backup.mkdir()
        (self.backup / "mine").write_text("local")
        self.upgrade_source()
        self.cli("update", "--force", code=1)
        self.assertEqual((self.backup / "mine").read_text(), "local")

    def test_preserves_untracked_backup_with_skill(self):
        self.backup.mkdir()
        (self.backup / "SKILL.md").write_text("unrelated")
        self.upgrade_source()
        self.cli("update", "--force", code=1)
        self.assertEqual((self.backup / "SKILL.md").read_text(), "unrelated")

    def test_protects_modified_backup(self):
        self.upgrade_source()
        self.cli("update")
        (self.backup / "SKILL.md").write_text("edited")
        self.cli("rollback", code=1)
        (self.source / "SKILL.md").write_text("third")
        self.release("v3")
        self.cli("update", "--force", code=1)
        self.assertEqual((self.backup / "SKILL.md").read_text(), "edited")

    def test_rejects_invalid_checksum_for_missing_file(self):
        data = json.loads(self.manifest.read_text())
        data["checksums"]["obsolete"] = None
        self.manifest.write_text(json.dumps(data))
        (self.skill / "obsolete").unlink()
        self.cli("update", code=1)

    def test_missing_entrypoint_cannot_become_rollback(self):
        self.file.unlink()
        self.cli("update", "--force", code=1)
        self.assertFalse(self.backup.exists())

    def test_rejects_recursive_destination(self):
        for path in (self.source, self.repo / "contract-template"):
            result = run_bapo("new", path / "demo", "--dry-run", cwd=self.repo)
            self.assertEqual(result.returncode, 1)

    def test_refuses_empty_backup(self):
        self.backup.mkdir()
        self.cli("rollback", code=1)
        self.assertEqual(self.file.read_text(), "first\nsecond\n")

    def test_force_does_not_follow_links(self):
        outside = self.project / "outside"
        outside.mkdir()
        for link in (self.skill / "link", self.backup, self.source / "link"):
            link.symlink_to(outside)
            self.cli("update", "--force", code=1)
            self.assertTrue(link.is_symlink())
            link.unlink()


if __name__ == "__main__":
    unittest.main()
