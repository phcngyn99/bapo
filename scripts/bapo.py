#!/usr/bin/env python3
"""Provision projects and manage the installed BAPO skill from this checkout.

Only new creates a contract. Update replaces the complete skill and retains
one previous copy. Rollback exchanges the installed and previous copies.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from contextlib import ExitStack
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_CONTRACT = REPO_ROOT / "contract-template"
MANIFEST = "manifest.json"
SOURCE_SKILL = REPO_ROOT / ".agents" / "skills" / "bapo"
IGNORE = shutil.ignore_patterns(".DS_Store", "__pycache__")

POINTER = """
For product definition and requirement changes, read contract/AGENTS.md
and follow the project-root skill at .agents/skills/bapo/SKILL.md.
For development or testing, read the relevant approved contract notes;
do not restart full brainstorming. Re-read the affected notes from disk
in the same turn as your first implementation edit; an earlier read in
this session does not ground the work.
"""

MARKER = "bapo/SKILL.md"

HOOK_START = "# >>> bapo contract validation (managed block; replaced wholesale by bapo.py update) >>>"
HOOK_END = "# <<< bapo contract validation <<<"
HOOK_BLOCK = f"""{HOOK_START}
if git -c core.quotepath=false diff --cached --name-only | grep -q '^contract/'; then
  if [ -f contract/scripts/validate.py ]; then
    python3 contract/scripts/validate.py || exit 1
  else
    echo "bapo: contract/scripts/validate.py not found; skipping contract validation" >&2
  fi
fi
{HOOK_END}
"""
HOOK_START_B = HOOK_START.encode("utf-8")
HOOK_END_B = HOOK_END.encode("utf-8")
HOOK_BLOCK_B = HOOK_BLOCK.encode("utf-8")


def hook_target(project):
    """Resolve the pre-commit hook path, or (None, reason) when provisioning must skip."""
    dot_git = project / ".git"
    if dot_git.is_symlink():
        return None, "refusing a symbolic .git"
    if dot_git.is_dir():
        return dot_git / "hooks" / "pre-commit", None
    if dot_git.is_file():
        pointer = dot_git.read_text(encoding="utf-8", errors="replace").strip()
        if not pointer.startswith("gitdir:"):
            return None, "unrecognized .git file"
        target = Path(pointer[len("gitdir:"):].strip())
        resolved = target if target.is_absolute() else (project / target)
        if not resolved.is_dir():
            return None, f"git directory {resolved} not found"
        return resolved / "hooks" / "pre-commit", None
    return None, "no git repository"


def provision_hook(project, dry_run=False):
    hook, reason = hook_target(project)
    configured = subprocess.run(["git", "-C", str(project), "config", "core.hooksPath"],
                                capture_output=True, text=True)
    if configured.returncode == 0 and configured.stdout.strip():
        print(f"core.hooksPath is set to '{configured.stdout.strip()}'; pre-commit hook not installed.")
        return
    if hook is None:
        print(f"Pre-commit hook not installed: {reason}.")
        return
    if dry_run:
        print(f"Would install the pre-commit contract-validation hook at {hook}.")
        return
    try:
        hook.parent.mkdir(parents=True, exist_ok=True)
        if hook.is_symlink():
            print(f"Refusing a symbolic link at {hook}; pre-commit hook not installed.")
            return
        if hook.exists():
            data = hook.read_bytes()
            start = data.find(HOOK_START_B)
            if start >= 0:
                end = data.find(HOOK_END_B, start)
                if end < 0:
                    print("Existing hook has an unterminated BAPO block; left untouched.")
                    return
                rest = data[end + len(HOOK_END_B):]
                if rest.startswith(b"\n"):
                    rest = rest[1:]  # exactly one separator; user blank lines are preserved
                hook.write_bytes(data[:start] + HOOK_BLOCK_B + rest)
            else:
                last = data.decode("utf-8", errors="replace").rstrip("\n").rsplit("\n", 1)[-1].strip()
                idx = data.rfind(b"exit 0")
                if last == "exit 0" and idx >= 0 and data[idx:].strip() == b"exit 0":
                    # Slice at the actual offset: endings without a trailing newline,
                    # with trailing blank lines or CRLF endings must survive untouched.
                    hook.write_bytes(data[:idx] + HOOK_BLOCK_B + data[idx:])
                else:
                    if last.startswith("exit "):
                        print(f"The hook ends with an unconditional '{last}'; the BAPO block is appended after it and may never run.")
                    hook.write_bytes(data.rstrip(b"\n") + b"\n" + HOOK_BLOCK_B)
        else:
            hook.write_bytes(b"#!/bin/sh\n" + HOOK_BLOCK_B)
            hook.chmod(0o755)
    except OSError as error:
        print(f"Pre-commit hook not installed: {error}")
        return
    print(f"Pre-commit hook installed at {hook}.")


def refuse(reason: str) -> None:
    print(f"Refusing: {reason}", file=sys.stderr)
    print("Nothing was changed.", file=sys.stderr)
    sys.exit(1)


def git(*args):
    try:
        result = subprocess.run(["git", "--no-optional-locks", "-C", str(REPO_ROOT), *args],
                                capture_output=True, text=True)
    except FileNotFoundError:
        return ""
    return result.stdout.strip() if result.returncode == 0 else ""


def checked_path(root, relative):
    path = root
    for name in Path(relative).parts:
        path = path / name
        if path.is_symlink():
            refuse(f"symbolic link at {path}")
    return path


def files(root):
    for entry in sorted(root.iterdir()):
        if entry.is_symlink():
            refuse(f"symbolic link at {entry}")
        if entry.is_dir():
            yield from files(entry)
        elif entry.is_file():
            yield entry
        else:
            refuse(f"unsupported file at {entry}")


def checksums(root):
    return {path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in files(root) if path != root / MANIFEST and path.name != ".DS_Store"}


def source_manifest():
    checked_path(REPO_ROOT, SOURCE_SKILL.relative_to(REPO_ROOT))
    if not (SOURCE_SKILL / "SKILL.md").is_file() or (SOURCE_SKILL / MANIFEST).exists():
        refuse(f"expected SKILL.md and no installed manifest at {SOURCE_SKILL}")
    revision = git("rev-parse", "HEAD")
    version = git("describe", "--tags") or (f"untagged {revision[:7]}" if revision else "unknown")
    revision = revision or "unknown"
    if git("status", "--porcelain", "--", str(SOURCE_SKILL.relative_to(REPO_ROOT))):
        revision += "-dirty"
    return {"version": version, "source_revision": revision,
            "checksums": checksums(SOURCE_SKILL)}


def read_manifest(skill):
    path = skill / MANIFEST
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return None
    if (isinstance(data, dict) and isinstance(data.get("checksums"), dict)
            and "SKILL.md" in data["checksums"]
            and all(key and not key.startswith("/") and ".." not in key.split("/")
                    and isinstance(value, str) and re.fullmatch("[a-f0-9]{64}", value)
                    for key, value in data["checksums"].items())
            and all(isinstance(data.get(key), str) for key in ("version", "source_revision"))):
        return data
    return None


def stage_skill(destination, manifest):
    shutil.copytree(SOURCE_SKILL, destination, symlinks=True, ignore=IGNORE)
    if checksums(destination) != manifest["checksums"]:
        refuse("source files changed while copying")
    (destination / MANIFEST).write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                                        encoding="utf-8")


def move(stack, source, destination):
    source.rename(destination)
    stack.callback(destination.rename, source)


def cmd_new(args):
    project = args.project
    skill = args.skill
    contract = checked_path(project, "contract")
    pointer = checked_path(project, "AGENTS.md")
    for path in (contract, skill):
        if path.exists():
            refuse(f"{path} already exists")
    for path in (project, skill.parent.parent, skill.parent):
        if path.exists() and not path.is_dir():
            refuse(f"{path} exists and is not a directory")
    if pointer.exists() and not pointer.is_file():
        refuse(f"{pointer} is not a regular file")
    existing = pointer.read_bytes() if pointer.exists() else b""
    append = MARKER.encode() not in existing
    manifest = source_manifest()
    if args.dry_run:
        print(f"Would create {contract} and {skill} ({manifest['version']})")
        print(f"Would update {pointer}" if append else f"Pointer already present in {pointer}")
        provision_hook(project, dry_run=True)
        return

    project.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=project) as tmp, ExitStack() as undo:
        stage = Path(tmp)
        shutil.copytree(TEMPLATE_CONTRACT, stage / "contract", ignore=IGNORE)
        stage_skill(stage / "skill", manifest)
        for path in (skill.parent.parent, skill.parent):
            if not path.exists():
                path.mkdir()
                undo.callback(path.rmdir)
        move(undo, stage / "contract", contract)
        move(undo, stage / "skill", skill)
        if append:
            replacement = stage / "AGENTS.md"
            replacement.write_bytes(existing + (POINTER if existing else POINTER.lstrip()).encode())
            if pointer.exists():
                shutil.copymode(pointer, replacement)
            replacement.replace(pointer)
        undo.pop_all()
    provision_hook(project)
    print(f"Created {contract} and {skill} ({manifest['version']}).")
    print("Next: validate with  python3 contract/scripts/validate.py")


def differences(before, after):
    return sorted(key for key in before.keys() | after.keys() if before.get(key) != after.get(key))


def fingerprint(root):
    # Include the manifest itself and any customizations saved by a forced update.
    hashes = {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in files(root) if p.name != ".DS_Store"}
    return hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()


def exchange(skill, backup, stamp, replacement=None):
    with tempfile.TemporaryDirectory(dir=skill.parent) as tmp, ExitStack() as undo:
        stage = Path(tmp)
        if replacement is not None:
            stage_skill(stage / "next", replacement)
        (stage / "stamp").write_text(fingerprint(skill), encoding="ascii")
        if backup.exists():
            move(undo, backup, stage / "previous")
            move(undo, stamp, stage / "old-stamp")
        move(undo, stage / "stamp", stamp)
        move(undo, skill, backup)
        move(undo, stage / ("previous" if replacement is None else "next"), skill)
        undo.pop_all()


def validate(validator, changed):
    if validator.is_file():
        result = subprocess.run([sys.executable, str(validator)], cwd=validator.parent.parent)
        if result.returncode:
            state = ("Updated skill remains installed. Use rollback TARGET to restore the backup."
                     if changed else "Skill unchanged.")
            print(f"Contract validation failed. {state}", file=sys.stderr)
            sys.exit(result.returncode)


def cmd_doctor(args):
    validator = checked_path(args.project, "contract/scripts/validate.py")
    if not validator.is_file():
        refuse(f"no contract validator at {validator} — doctor has nothing to check against")
    result = subprocess.run([sys.executable, str(validator)], cwd=validator.parent.parent,
                            capture_output=True, text=True)
    if result.returncode == 0:
        print("Contract format is valid.")
        return
    print(result.stdout + result.stderr, file=sys.stderr)
    sys.exit(1)


def manage(args):
    skill = args.skill
    backup = skill.with_name(".bapo-prev")
    if not skill.is_dir():
        refuse(f"{skill} does not exist — provision first with: bapo.py new {args.target}")
    actual = checksums(skill)
    installed = read_manifest(skill)
    if backup.is_symlink() or (backup.exists() and not backup.is_dir()):
        refuse(f"unsafe backup at {backup}")
    stamp = checked_path(skill.parent, ".bapo-prev.sha256")
    trusted = (backup.exists() and (backup / "SKILL.md").is_file() and stamp.is_file()
               and stamp.read_bytes() == fingerprint(backup).encode("ascii"))
    if not trusted and (backup.exists() or stamp.exists()):
        print("Backup missing, changed or unrecognized:", backup)
        if args.command != "status":
            refuse("preserve the previous backup and its checksum elsewhere before proceeding")
    else:
        print("Backup:", backup if trusted else "none")
    if args.command != "status" and "SKILL.md" not in actual:
        refuse("restore the missing SKILL.md before replacing this installation")
    if installed:
        print(f"Installed version: {installed['version']} ({installed['source_revision']})")
    else:
        print("Installed version: unknown (legacy or invalid manifest)")
    if args.command == "rollback":
        if not backup.exists():
            refuse("no previous skill copy")
        if not installed or installed["checksums"] != actual:
            refuse("save local edits and restore the installed skill before rollback")
        exchange(skill, backup, stamp)
        print(f"Restored {skill}. Previous installation is now at {backup}.")
        return

    source = source_manifest()
    print(f"Source version: {source['version']} ({source['source_revision']})")
    dirty = bool(git("status", "--porcelain"))
    if dirty:
        print("Source has uncommitted changes.")
    changes = differences(actual, source["checksums"])
    edits = differences(actual, installed["checksums"]) if installed else changes
    invalid = installed is None and (skill / MANIFEST).exists()
    if invalid:
        edits.append(MANIFEST)
    if edits:
        print("Local changes or unknown origin:", ", ".join(edits))
    if changes:
        print("Files to replace, add or remove:", ", ".join(changes))
    changed = bool(changes or installed != source)
    print("Update available." if changed else "Already up to date.")
    if args.command == "status":
        return
    if not args.force:
        if dirty:
            refuse("source repository has uncommitted changes; review before using --force")
        if edits:
            recent = any(path.is_file() and time.time() - path.stat().st_mtime < 300
                         for path in files(skill) if path.relative_to(skill).as_posix() in edits)
            warning = " An agent may be mid-edit." if recent else ""
            refuse(f"local changes or unknown baseline.{warning} Review before using --force")
    validator = checked_path(args.project, "contract/scripts/validate.py")
    if args.check:
        print("Check only. Nothing was changed.")
        return
    if args.command == "update":
        provision_hook(args.project)
    if changed:
        exchange(skill, backup, stamp, source)
        print(f"Updated {skill}. Previous installation is now at {backup}.")
    validate(validator, changed)


def main():
    parser = argparse.ArgumentParser(description=__doc__.strip())
    commands = parser.add_subparsers(dest="command", required=True)
    for command, description in (
        ("new", "Provision a project"),
        ("status", "Show versions, file changes and backup availability"),
        ("update", "Refresh an installed skill"),
        ("rollback", "Swap the installed skill with the last backup"),
        ("doctor", "Repair mechanical contract-format defects"),
    ):
        sub = commands.add_parser(command, help=description)
        sub.add_argument("target", help="Project directory")
        if command == "new":
            sub.add_argument("--dry-run", action="store_true", help="Show plan only")
        if command == "update":
            sub.add_argument("--check", action="store_true", help="Check without writing")
            sub.add_argument("--force", action="store_true", help="Allow dirty source or local edits")
    args = parser.parse_args()
    try:
        if Path(args.target).is_symlink():
            refuse("target is a symbolic link")
        args.project = Path(args.target).resolve()
        for source in (SOURCE_SKILL, TEMPLATE_CONTRACT):
            if source == args.project or source in args.project.parents:
                refuse("target cannot be inside the source skill or template")
        args.skill = checked_path(args.project, ".agents/skills/bapo")
        if args.command in ("update", "rollback") and args.skill == SOURCE_SKILL:
            refuse("cannot replace the source skill")
        if args.command == "new":
            cmd_new(args)
        elif args.command == "doctor":
            cmd_doctor(args)
        else:
            manage(args)
    except OSError as error:
        sys.exit(f"Installation error: {error}")


if __name__ == "__main__":
    main()
