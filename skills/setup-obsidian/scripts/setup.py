# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Provision one explicitly bound vault. Obsidian CLI calls stay standalone."""

import argparse
import hashlib
import json
import os
import re
import secrets
import shlex
import shutil
import sys
import tempfile
import time
import tomllib
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

SKILL = Path(__file__).resolve().parents[1]
COMMAND = "templater:create-from-template"
TEMPLATES = {"handoff": "Baton.md", "run": "Run Review.md"}


def require(condition: object, message: str) -> None:
    if not condition:
        raise ValueError(message)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def inside(root: Path, name: str) -> Path:
    parts = name.split("/")
    require(all(p.strip() and p not in (".", "..") for p in parts), f"Invalid relative path: {name}")
    require(not re.search(r"[\\:\x00-\x1f]", name), "Use plain vault-relative paths")
    path = root
    for part in parts:
        path /= part
        require(not path.is_symlink(), f"Refusing symlink: {path}")
        if path.exists() and path != root / name:
            require(path.is_dir(), f"Expected directory: {path}")
    return path


def write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        out.write(json.dumps(data, indent=2).encode())
    Path(out.name).replace(path)


def binding(config: Path) -> tuple[dict[str, str], Path]:
    settings = tomllib.loads(config.read_text(encoding="utf-8"))
    matches = []
    for item in settings["workspace"]:
        root = Path(item["root"]).expanduser()
        require(root.is_absolute(), "Workspace root must be absolute")
        if Path.cwd().is_relative_to(root.resolve()):
            matches.append(item)
    require(len(matches) == 1, "Configure exactly one matching workspace root")
    item = matches[0]
    require(re.fullmatch("[a-f0-9]{16}", item["vault_id"]), "Expected a vault ID")
    vault = Path(item["vault"]).expanduser()
    require(vault.is_absolute() and vault.is_dir(), "Expected an existing absolute vault path")
    require(item["project"].strip(), "Missing project key")
    return item, vault.resolve()


def prerequisites(vault: Path) -> str:
    require(shutil.which("obsidian"), "Enable Obsidian's official CLI and add it to PATH")
    core = json.loads(inside(vault, ".obsidian/core-plugins.json").read_bytes())
    require(core.get("bases") is True, "Enable the Bases core plugin")
    plugins = json.loads(inside(vault, ".obsidian/community-plugins.json").read_bytes())
    require("templater-obsidian" in plugins, "Install and enable Templater")
    settings = json.loads(inside(vault, ".obsidian/plugins/templater-obsidian/data.json").read_bytes())
    require(not settings.get("trigger_on_file_creation"), "Check Templater new-file automation before using zstack")
    folder = settings["templates_folder"]
    require(inside(vault, folder).is_dir(), "Configure an existing Templater folder")
    require(not folder.startswith("."), "Use a visible Templater folder")
    return folder + "/zstack"


def assets(templates: str, dashboard: str) -> dict[str, bytes]:
    shared = (SKILL / "templates/request.js").read_text().rstrip()
    files = {dashboard + "/Zstack.base": (SKILL / "bases/Zstack.base").read_bytes()}
    for name in TEMPLATES.values():
        source = (SKILL / "templates" / name).read_text()
        require(source.count("// REQUEST") == 1, f"Missing request reader in {name}")
        files[templates + "/" + name] = source.replace("// REQUEST", shared).encode()
    return files


def provision(vault: Path, receipt: Path, files: dict[str, bytes], apply: bool) -> bool:
    record = json.loads(receipt.read_bytes()) if receipt.exists() else {"schema": 1, "root": str(vault), "files": {}}
    require(record["schema"] == 1 and record["root"] == str(vault), "Receipt belongs to another vault or version")
    owned = record["files"]
    changes = {}
    conflict = False
    for name, data in files.items():
        path = inside(vault, name)
        if not path.exists():
            state = "create"
        elif path.read_bytes() == data:
            state = "unchanged"
        elif digest(path.read_bytes()) == owned.get(name):
            state = "upgrade"
        else:
            state = "conflict"
            conflict = True
        print(f"{state}: {name}")
        if state in ("create", "upgrade"):
            changes[name] = state
    require(not conflict, "Preserve conflicting assets and reconcile them before apply")
    if apply:
        for name, action in changes.items():
            path = inside(vault, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
                out.write(files[name])
            staged = Path(out.name)
            try:
                if action == "create":
                    os.link(staged, path)
                else:
                    require(digest(path.read_bytes()) == owned[name], f"Changed during apply: {name}")
                    staged.replace(path)
                owned[name] = digest(files[name])
                write_json(receipt, record)
            finally:
                staged.unlink(missing_ok=True)
    return bool(changes)


def fixtures() -> Iterator[dict[str, Any]]:
    yield {
        "kind": "handoff",
        "title": "Resume fixture",
        "status": "blocked",
        "attention": False,
        "next": "Check the fixture revision.",
        "goal": "Resume safely.",
        "blockers": "Awaiting fixture.",
        "decisions": "Keep local changes.",
        "evidence": "Local test only.",
        "authority": "No publication.",
    }
    for flagged in (True, False):
        yield {
            "kind": "run",
            "title": "Review fixture",
            "status": "complete",
            "attention": flagged,
            "flags": "Missing receipt." if flagged else "",
            "coverage": "Synthetic review.",
            "outcome": "Fixture complete.",
            "decisions": "Keep the baseline.",
            "evidence": "Fixture row 2.",
        }


def prepare(vault: Path, item: dict[str, str], templates: str, folders: dict[str, str], batch: Path) -> None:
    require(not batch.exists(), f"Unfinished verification: {batch}")
    temp = Path(tempfile.gettempdir()).resolve()
    require(not temp.is_relative_to(vault), "Staging must be outside the vault")
    jobs = []
    for sample in fixtures():
        key = secrets.token_hex(16)
        kind = sample["kind"]
        name = folders[kind] + "/Zstack " + key + ".md"
        require(not inside(vault, name).exists(), "Fixture already exists")
        jobs.append(
            dict(
                sample,
                id=key,
                schema=1,
                project="Zstack verification",
                vault=item["vault_id"],
                root=str(vault),
                file=name,
                expires=int(time.time() + 600) * 1000,
                created=datetime.now(UTC).isoformat(timespec="seconds"),
            )
        )
    batch.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with batch.open("x") as stream:
        json.dump(jobs, stream)
    for job in jobs:
        folder = temp / ("zstack-" + job["id"])
        folder.mkdir(mode=0o700)
        write_json(folder / "request.json", job)
        template = templates + "/" + TEMPLATES[job["kind"]]
        print(
            shlex.join(
                ["obsidian", "vault=" + item["vault_id"], COMMAND, "template=" + template, "file=" + job["file"]]
            )
        )


def verify_fixture(job: dict[str, Any], body: str) -> None:
    # Reject annotations before taking ownership of a synthetic note for cleanup.
    expected = ["---", "zs_schema: 1"]
    expected.extend(f"zs_{field}: {json.dumps(job[field])}" for field in ("kind", "id", "project", "created", "status"))
    expected.extend(["zs_attention: " + json.dumps(job["attention"]), "---", "# " + job["title"]])
    if job["kind"] == "handoff":
        sections = [
            ("First action", "next"),
            ("Goal", "goal"),
            ("Decisions and constraints", "decisions"),
            ("Evidence and local state", "evidence"),
            ("Blockers", "blockers"),
            ("Authority to recheck", "authority"),
        ]
    else:
        sections = [
            ("Attention", "flags"),
            ("Review coverage", "coverage"),
            ("Outcome", "outcome"),
            ("Decisions", "decisions"),
            ("Evidence", "evidence"),
        ]
    for title, field in sections:
        expected.extend(["## " + title, job[field] or "No flags"])
    require(
        [line for line in body.splitlines() if line] == expected, f"Unexpected render or human edits: {job['file']}"
    )


def finish(vault: Path, batch: Path, cleanup: bool) -> None:
    jobs = json.loads(batch.read_bytes())
    pending = []
    for job in jobs:
        key = job["id"]
        require(re.fullmatch("[a-f0-9]{32}", key) and job["root"] == str(vault), "Bad fixture binding")
        path = inside(vault, job["file"])
        require(path.name == "Zstack " + key + ".md", "Bad fixture name")
        folder = Path(tempfile.gettempdir()) / ("zstack-" + key)
        request = inside(folder.parent, folder.name + "/request.json")
        if request.exists():
            require(
                json.loads(request.read_bytes()) == {k: v for k, v in job.items() if k != "sha256"}, "Request changed"
            )
            pending.append(request)
        if not path.exists() and cleanup:
            continue
        content = path.read_bytes()
        body = content.decode()
        if cleanup:
            verify_fixture(job, body)
            require(job.get("sha256", digest(content)) == digest(content), f"Preserving edited {path}")
            pending.append(path)
            continue
        verify_fixture(job, body)
        checksum = digest(content)
        require(job.setdefault("sha256", checksum) == checksum, f"Fixture changed: {path}")
        print(f"rendered: {job['file']}")
    if not cleanup:
        write_json(batch, jobs)
    for path in pending:
        path.unlink()
        if path.name == "request.json":
            path.parent.rmdir()
    if cleanup:
        batch.unlink()


def main() -> None:
    config_home = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", nargs="?", default="preview", choices=["preview", "doctor", "apply", "verify", "check", "cleanup"]
    )
    parser.add_argument("--config", type=Path, default=config_home / "zstack/obsidian.toml")
    parser.add_argument("--live-path", help="Exact output of the standalone vault info=path check")
    args = parser.parse_args()
    item, vault = binding(args.config)
    vault_id = item["vault_id"]
    if args.live_path:
        require(
            Path(args.live_path).is_absolute() and Path(args.live_path).resolve(strict=True) == vault,
            "CLI vault path mismatch",
        )
    receipt_dir = inside(args.config.parent.resolve(), "obsidian-" + vault_id)
    batch = receipt_dir / "verification.json"
    print(f"vault={vault_id} {vault}")
    require(not receipt_dir.resolve().is_relative_to(vault), "Keep machine settings outside the vault")
    if args.action in ("apply", "verify", "cleanup", "check"):
        require(args.live_path, "Confirm --live-path with the vault-specific CLI before writing")
    if args.action in ("check", "cleanup"):
        finish(vault, batch, args.action == "cleanup")
        return
    install(args.action, item, vault, receipt_dir)


def install(action: str, item: dict[str, str], vault: Path, receipt_dir: Path) -> None:
    batch = receipt_dir / "verification.json"
    templates = prerequisites(vault)
    folders = {"handoff": item.get("handoffs", "Zstack/Handoffs"), "run": item.get("reviews", "Zstack/Run Reviews")}
    dashboard = item.get("bases", "Zstack")
    for name in [*folders.values(), dashboard]:
        path = inside(vault, name)
        require(not path.exists() or path.is_dir(), f"Expected directory: {name}")
        require(not any(p.startswith(".") for p in name.split("/")), "Choose visible folders")
        require(not path.is_relative_to(vault / templates), "Keep output outside managed templates")
        if not path.exists():
            print(f"create folder: {name}")
    files = assets(templates, dashboard)
    for name in folders.values():
        require(not Path(name).is_relative_to(dashboard + "/Zstack.base"), "Folder collides with the Base file")
    changed = provision(vault, receipt_dir / "assets.json", files, action == "apply")
    for name in folders.values():
        if action == "apply":
            inside(vault, name).mkdir(parents=True, exist_ok=True)
        if action in ("doctor", "verify"):
            require(not changed and inside(vault, name).is_dir(), "Run setup-obsidian apply")
    if action == "verify":
        prepare(vault, item, templates, folders, batch)
    elif action == "doctor":
        require(not batch.exists(), "Finish the pending verification")
        print("Local assets match. Check live commands and render evidence separately.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        sys.exit(f"Setup incomplete: {error}")
