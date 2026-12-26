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
from datetime import date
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


DECISIONS = ("proposed", "approved", "superseded")
DELIVERIES = ("not checked", "missing", "partial", "implemented", "verified")
STATUSES = ("open", "deferred", "resolved")
NOTE_TYPES = {"rules": "rule", "flows": "flow", "terms": "term", "questions": "question",
              "ENT": "entity", "REL": "relationship", "STATE": "state"}


def note_type(folder, stem):
    if folder in NOTE_TYPES:
        return NOTE_TYPES[folder]
    return NOTE_TYPES.get(stem.split("-", 1)[0])


def status_value(raw, vocabulary):
    """Extract the current value from a status-line payload; None when unknown."""
    value = raw.strip()
    if "->" in value:
        value = value.split("->")[-1]
    value = value.split("—")[0].split("–")[0].split("(")[0].split(";")[0]
    for sep in (". ", ".\t"):
        if sep in value:
            value = value.split(sep)[0]
    value = value.strip().rstrip(".").strip().lower()
    return value if value in vocabulary else None


def body_records(text):
    """All column-0 plain-or-bold status lines of the body, in order: (kind, raw payload)."""
    found = []
    for line in text.splitlines():
        m = re.match(r"^\*{0,2}(Decision(?: status)?|Delivery|Status):\s*(.+?)\*{0,2}\s*$", line)
        if m:
            found.append((m.group(1), m.group(2)))
    return found


def value_token_pattern(vocabulary):
    """Regex matching a vocabulary value at a payload's start, longest first."""
    alts = "|".join(re.escape(v) for v in sorted(vocabulary, key=len, reverse=True))
    return re.compile(rf"({alts})\b(.*)$", re.IGNORECASE)


def derive_frontmatter(folder, stem, text, repairs, reports):
    """Return frontmatter text for a body-only note, or None when underivable."""
    kind = note_type(folder, stem)
    if kind is None:
        reports.append(f"{folder}/{stem}.md: unknown note-type folder; frontmatter underivable")
        return None
    heading = re.search(rf"^# {re.escape(stem)}\s+[—–-]\s+(.+)$", text, re.M)
    title = heading.group(1).strip() if heading else stem
    fields = [f"id: {json.dumps(stem)}", f"title: {json.dumps(title)}", f"type: {json.dumps(kind)}"]
    records = body_records(text)
    decisions = [status_value(v, DECISIONS) for k, v in records
                 if k == "Decision" or (k == "Status" and kind != "question")]
    deliveries = [status_value(v, DELIVERIES) for k, v in records if k == "Delivery"]
    statuses = [status_value(v, STATUSES) for k, v in records if k == "Status" and kind == "question"]
    if kind == "question":
        if not statuses or statuses[-1] is None:
            reports.append(f"{folder}/{stem}.md: question status underivable from the body; nothing written")
            return None
        fields.append(f"status: {json.dumps(statuses[-1])}")
    else:
        if not decisions or decisions[-1] is None:
            reports.append(f"{folder}/{stem}.md: decision underivable from the body; nothing written")
            return None
        fields.append(f"decision: {json.dumps(decisions[-1])}")
        if deliveries and deliveries[-1]:
            fields.append(f"delivery: {json.dumps(deliveries[-1])}")
    fields.append(f'tags: ["spec/{kind}"]')
    return "---\n" + "\n".join(fields) + "\n---\n\n"


def repair_frontmatter(vault, repairs, reports):
    for folder in NOTE_FOLDERS:
        directory = vault / folder
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("*.md")):
            if not ID_NOTE.match(path.stem):
                continue
            if path.is_symlink():
                reports.append(f"{folder}/{path.stem}.md: symlink; skipped")
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as exc:
                reports.append(f"{folder}/{path.stem}.md: unreadable ({exc}); skipped")
                continue
            if text.startswith("---\n"):
                continue
            note = ""
            if text.startswith("\ufeff"):
                text = text[1:]  # a BOM hides the frontmatter block from every reader
                note = " (BOM dropped)"
                if text.startswith("---\n"):
                    path.write_text(text, encoding="utf-8")
                    repairs.append(f"{folder}/{path.stem}.md: BOM dropped; frontmatter intact")
                    continue
            frontmatter = derive_frontmatter(folder, path.stem, text, repairs, reports)
            if frontmatter is None:
                continue
            path.write_text(frontmatter + text, encoding="utf-8")
            repairs.append(f"{folder}/{path.stem}.md: frontmatter added "
                           f"(derived from the note's own body lines){note}")


def repair_index(vault, repairs, reports):
    for folder in NOTE_FOLDERS:
        directory = vault / folder
        if not directory.is_dir():
            continue
        index_name = INDEX_FILES[folder]
        index_path = vault / index_name
        if not index_path.is_file():
            reports.append(f"{index_name}: missing index file; cannot index {folder} notes")
            continue
        try:
            index_text = index_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            reports.append(f"{index_name}: unreadable ({exc}); skipped")
            continue
        changed = False
        for path in sorted(directory.glob("*.md")):
            if not ID_NOTE.match(path.stem):
                continue
            if f"[[{path.stem}" in index_text:
                continue
            props = frontmatter_props(path)
            title = str(props.get("title", path.stem))
            family = re.match(r"^([A-Z]+)-", path.stem).group(1)
            lines = index_text.splitlines()
            place = None
            for i, line in enumerate(lines):
                if re.match(rf"^-\s+\[\[{family}-", line):
                    place = i
            entry = f"- [[{path.stem}]] — {title}"
            if place is None:
                lines.append(entry)
                reports.append(f"{index_name}: no {family}- family section found; "
                               f"{path.stem} appended at end of file")
            else:
                lines.insert(place + 1, entry)
            index_text = "\n".join(lines) + "\n"
            changed = True
            repairs.append(f"{index_name}: indexed {path.stem} after its {family} family")
        if changed:
            index_path.write_text(index_text, encoding="utf-8")


def frontmatter_props(path):
    """Read the flat frontmatter of a note with a tolerant line parser (no YAML dependency)."""
    try:
        block = path.read_text(encoding="utf-8").split("---\n", 2)[1]
    except (IndexError, OSError, UnicodeDecodeError):
        return {}
    props = {}
    for line in block.splitlines():
        m = re.match(r"^(\w+):\s*(.*)$", line)
        if not m:
            continue
        key, raw = m.group(1), m.group(2).strip()
        if raw.startswith("[") and raw.endswith("]"):
            props[key] = [v.strip().strip("\"'") for v in raw[1:-1].split(",") if v.strip()]
        elif len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "\"'":
            props[key] = raw[1:-1]
        else:
            props[key] = raw
    return props


KIND_TO_KEY = {"Decision": "decision", "Delivery": "delivery", "Status": "status"}
KIND_VOCAB = {"decision": DECISIONS, "delivery": DELIVERIES, "status": STATUSES}
ID_NOTE = re.compile(r"^(RULE|FLOW|TERM|ENT|REL|STATE|Q)-")
NOTE_FOLDERS = ("rules", "flows", "terms", "domain", "questions")
INDEX_FILES = {"rules": "rules.md", "questions": "rules.md", "flows": "flows.md",
               "terms": "glossary.md", "domain": "domain.md"}
RECORD_LINE = re.compile(
    r"^(\*{0,2})(Decision(?: status)?|Delivery|Status):\s*(.+?)(\*{0,2})\s*$")


def kind_key(kind):
    return KIND_TO_KEY["Decision" if kind.startswith("Decision") else kind]


def normalize_wording(payload):
    """CHECKED is not legal vocabulary; its single legal synonym is verified.

    Applies to the uppercase token anywhere and a leading bare checked value;
    the word inside "not checked" is never touched (the anchor is payload start).
    """
    payload = re.sub(r"\bCHECKED\b", "verified", payload)
    return re.sub(r"^checked\b", "verified", payload, flags=re.IGNORECASE)


def repair_status(vault, repairs, reports):
    for folder in NOTE_FOLDERS:
        directory = vault / folder
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("*.md")):
            if not ID_NOTE.match(path.stem):
                continue
            if path.is_symlink():
                reports.append(f"{folder}/{path.stem}.md: symlink; skipped")
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as exc:
                reports.append(f"{folder}/{path.stem}.md: unreadable ({exc}); skipped")
                continue
            if not text.startswith("---\n"):
                continue  # no frontmatter: the frontmatter repair owns this note
            lines = text.splitlines(keepends=True)
            fm_end = next((i for i, line in enumerate(lines)
                           if line.strip() == "---" and i > 0), None)
            if fm_end is None:
                reports.append(f"{folder}/{path.stem}.md: unclosed frontmatter block; skipped")
                continue
            props = frontmatter_props(path)
            records = [(m.group(2), i) for i, line in enumerate(lines)
                       if i > fm_end and (m := RECORD_LINE.match(line))]
            changed = False

            # 1) wording normalization on every column-0 Delivery line (suffix preserved)
            for kind, i in records:
                if kind != "Delivery":
                    continue
                m = RECORD_LINE.match(lines[i])
                fixed = normalize_wording(m.group(3))
                if fixed != m.group(3):
                    lines[i] = lines[i][:m.start(3)] + fixed + lines[i][m.end(3):]
                    changed = True
                    repairs.append(f"{folder}/{path.stem}.md: delivery wording CHECKED -> verified")

            # re-read payloads after wording normalization
            payloads = {i: RECORD_LINE.match(lines[i]).group(3) for _, i in records}

            # 2) sync per kind, latest record governs
            for kind in ("Decision", "Delivery", "Status"):
                key = kind_key(kind)
                recs = [i for k, i in records if k == kind or
                        (kind == "Decision" and k.startswith("Decision"))]
                if not recs or key not in props:
                    continue
                values = [status_value(payloads[i], KIND_VOCAB[key]) for i in recs]
                latest = values[-1]
                fm_val = props.get(key)
                if latest is None:
                    if fm_val is not None:
                        reports.append(f"{folder}/{path.stem}.md: {key} conflict — the body's latest "
                                       f"{kind} record ({payloads[recs[-1]].strip()}) is not legal "
                                       f"vocabulary; frontmatter says {fm_val!r}; left untouched")
                    continue
                if len(values) >= 2:
                    if fm_val == latest:
                        continue
                    # frontmatter follows the note's own latest record
                    for j in range(1, fm_end):
                        if re.match(rf"^{key}:\s", lines[j]):
                            lines[j] = f'{key}: "{latest}"\n'
                            break
                    m = RECORD_LINE.match(lines[recs[0]])
                    swap = value_token_pattern(KIND_VOCAB[key])
                    replaced = swap.match(payloads[recs[0]])
                    if replaced:
                        # replace only the value token; rationale/evidence text survives
                        new_payload = latest + replaced.group(2)
                        lines[recs[0]] = (lines[recs[0]][:m.start(3)] + new_payload
                                          + lines[recs[0]][m.end(3):])
                        changed = True
                        repairs.append(f"{folder}/{path.stem}.md: {key} synced to the body's "
                                       f"latest record ({latest})")
                    else:
                        reports.append(f"{folder}/{path.stem}.md: {key} header does not start with "
                                       f"a legal value; left untouched for manual repair")
                elif fm_val is not None and fm_val != latest:
                    reports.append(f"{folder}/{path.stem}.md: {key} conflict — frontmatter says "
                                   f"{fm_val!r}, the body's only {kind} record says {latest!r}; "
                                   f"no chronology to arbitrate; left untouched")

            if changed:
                path.write_text("".join(lines), encoding="utf-8")


def cmd_doctor(args):
    vault = checked_path(args.project, "contract")
    validator = vault / "scripts" / "validate.py"
    if not validator.is_file():
        refuse(f"no contract validator at {validator} — doctor has nothing to check against")

    def run_validator():
        return subprocess.run([sys.executable, str(validator)], cwd=vault,
                              capture_output=True, text=True)

    first = run_validator()
    if first.returncode == 0:
        print("Contract format is valid.")
        return
    repairs, reports = [], []
    repair_frontmatter(vault, repairs, reports)
    repair_index(vault, repairs, reports)
    repair_status(vault, repairs, reports)
    final = run_validator()
    print("REPAIRED:" if repairs else "REPAIRED: nothing to repair mechanically")
    for line in repairs:
        print(f"  {line}")
    print("REPORTED:" if reports else "REPORTED: nothing")
    for line in reports:
        print(f"  {line}")
    if final.returncode != 0:
        print("Validator still failing after doctor:", file=sys.stderr)
        print(final.stdout + final.stderr, file=sys.stderr)
        sys.exit(1)


def cmd_compact(args):
    vault = checked_path(args.project, "contract")
    validator = vault / "scripts" / "validate.py"
    if not validator.is_file():
        refuse(f"no contract validator at {validator} — compact has nothing to check against")

    def run_validator():
        return subprocess.run([sys.executable, str(validator)], cwd=vault,
                              capture_output=True, text=True)

    if run_validator().returncode != 0:
        refuse("the contract validator fails — repair the format first "
               "(python3 scripts/bapo.py doctor <project>) before compacting")
    plan = plan_compact(vault)
    writes = len(plan["file_moves"]) + (1 if plan["archive_text"] else 0) \
        + (1 if plan["home_text"] else 0)
    if not plan["actions"]:
        print("Nothing to compact.")
        return
    for action in plan["actions"]:
        print(f"  {action}")
    if writes == 0:
        print("COMPACT done: nothing written; validator passes.")
        return
    print(f"COMPACT plan ({'dry-run — nothing written' if args.dry_run else 'applying'}), "
          f"{writes} write(s):")
    if args.dry_run:
        return
    if plan["archive_text"] is not None:
        archive = vault / "archive.md"
        previous = (archive.read_text(encoding="utf-8") if archive.is_file()
                    else "# Contract archive\n\nMoved by bapo compact; nothing deleted.\n\n")
        if not previous.endswith("\n"):
            previous += "\n"  # the appended heading must start on its own line
        if plan["archive_text"] not in previous:  # a re-run after a partial apply never duplicates
            archive.write_text(previous + plan["archive_text"], encoding="utf-8")
    if plan["home_text"] is not None:
        (vault / "Home.md").write_text(plan["home_text"], encoding="utf-8")
    for source, destination in plan["file_moves"]:
        destination.parent.mkdir(exist_ok=True)
        source.rename(destination)
    final = run_validator()
    if final.returncode != 0:
        print("Validator still failing after compact:", file=sys.stderr)
        print(final.stdout + final.stderr, file=sys.stderr)
        sys.exit(1)
    print(f"COMPACT done: {writes} write(s); validator passes.")


HANDOFF_HEADING = "## Current discovery handoff"


def plan_home_archive(vault, actions):
    """Archive handoff history around the CURRENT STATE marker.

    Returns ("blocked", None, None) when the marker is absent — nothing may be written,
    ("clear", None, None) when the marker stands but no history needs moving, or
    ("moved", new_home_text, archive_text).
    """
    home = vault / "Home.md"
    if not home.is_file():
        actions.append("Home.md: missing; nothing to archive")
        return "blocked", None, None
    lines = home.read_text(encoding="utf-8").splitlines(keepends=True)
    start = next((i for i, line in enumerate(lines) if line.strip() == HANDOFF_HEADING), None)
    if start is None:
        actions.append("Home.md: no Current discovery handoff section; nothing to archive")
        return "blocked", None, None
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    section = lines[start:end]
    bullets = []  # [first_line, last_line] index pairs inside the section
    prev_blank = True
    for i, line in enumerate(section):
        if line.startswith("- "):
            bullets.append([i, i])
            prev_blank = False
            continue
        if bullets and line.strip() and not line.startswith("#") \
                and (line[:1] in " \t" or not prev_blank):
            bullets[-1][1] = i  # a continuation line travels with its bullet
        prev_blank = not line.strip()
    marker = next((tuple(b) for b in bullets if section[b[0]].startswith("- CURRENT STATE")), None)
    if marker is None:
        actions.append("Home.md: handoff section has no CURRENT STATE marker; nothing archived — "
                       "run a bapo sync restatement first")
        return "blocked", None, None
    moved = [section[a:b + 1] for a, b in map(tuple, bullets) if (a, b) != marker]
    if not moved:
        return "clear", None, None
    moved_lines = [line for bullet in moved for line in bullet]
    moved_spans = [(a, b) for a, b in map(tuple, bullets) if (a, b) != marker]
    kept = []
    for i, line in enumerate(section):
        if any(a <= i <= b for a, b in moved_spans):
            continue
        kept.append(line)
        if i == marker[1]:
            if not kept[-1].endswith("\n"):
                kept[-1] += "\n"  # the pointer must start on its own line
            kept.append("Full history: [[archive]]\n")
    stamp = date.today().isoformat()
    new_text = "".join(lines[:start]) + "".join(kept) + "".join(lines[end:])
    actions.append(f"Home.md: {len(moved)} handoff history bullets moved to archive.md")
    return "moved", new_text, ("## Handoff history (moved " + stamp + ")\n\n"
                               + "".join(moved_lines) + "\n")


def plan_note_moves(vault, actions, file_moves):
    """Relocate superseded ID notes to archive/; links resolve by filename across folders."""
    for folder in NOTE_FOLDERS:
        directory = vault / folder
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("*.md")):
            if not ID_NOTE.match(path.stem):
                continue
            props = frontmatter_props(path)
            if not props:
                actions.append(f"{folder}/{path.stem}.md: no readable frontmatter; "
                               f"classification impossible — run doctor first; skipped")
                continue
            if props.get("decision") != "superseded":
                continue
            destination = vault / "archive" / path.name
            if destination.exists():
                actions.append(f"{folder}/{path.stem}.md: archive/{path.name} already exists; "
                               f"refusing to overwrite; skipped")
                continue
            file_moves.append((path, destination))
            actions.append(f"{folder}/{path.stem}.md moved to archive/{path.name} (superseded)")


def plan_compact(vault):
    """Compute every compaction action up front: archive text, new Home.md, file moves."""
    actions = []
    status, home_text, archive_text = plan_home_archive(vault, actions)
    file_moves = []
    if status != "blocked":
        # the marker designates the current state; only then may anything be compacted
        plan_note_moves(vault, actions, file_moves)
    return {"actions": actions, "archive_text": archive_text,
            "home_text": home_text, "file_moves": file_moves}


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
        ("compact", "Archive handoff history and superseded notes"),
    ):
        sub = commands.add_parser(command, help=description)
        sub.add_argument("target", help="Project directory")
        if command in ("new", "compact"):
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
        elif args.command == "compact":
            cmd_compact(args)
        else:
            manage(args)
    except OSError as error:
        sys.exit(f"Installation error: {error}")


if __name__ == "__main__":
    main()
