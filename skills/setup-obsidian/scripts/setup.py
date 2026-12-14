# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Provision one explicitly bound vault. Obsidian CLI calls stay standalone."""

import argparse
import json
import os
import secrets
import sys
import tempfile
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "obsidian/scripts"))
from notes import make_job, request_path, stage, staging_root, verify_render
from vault import Layout, Vault, default_config, digest, inside, require, write_json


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
        "repository": "example/fixture",
        "base": "main",
        "pushed": "unknown",
        "pr": "none",
        "dirty": "No tracked or untracked changes.",
        "source": "Synthetic fixture only.",
        "landing": "Operator lands.",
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
            **({"flags": "Missing receipt."} if flagged else {}),
            "coverage": "Synthetic review.",
            "outcome": "Fixture complete.",
            "next": "Check the missing receipt." if flagged else "None.",
            "decisions": "Row 2. Keep the baseline because the probe passed.",
            "evidence": "Row 2. Local fixture.",
            "trail": "Synthetic log, row 2.",
        }


def prepare(layout: Layout) -> None:
    batch = layout.vault.batch
    require(not batch.exists(), f"Unfinished verification: {batch}")
    temp = staging_root(layout)
    jobs = [make_job(layout, secrets.token_hex(16), sample, fixture=True) for sample in fixtures()]
    batch.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with batch.open("x") as stream:
        json.dump({"staging_root": str(temp), "signature": layout.signature, "jobs": jobs}, stream)
    layout.vault.receipt.unlink(missing_ok=True)
    for data in jobs:
        print(stage(layout, data))


def finish(vault: Path, batch: Path, cleanup: bool, views: tuple[str, str] | None = None) -> None:
    state = json.loads(batch.read_bytes())
    temp = Path(tempfile.gettempdir()).resolve()
    require(state["staging_root"] == str(temp), "Restore the original TMPDIR (staging root changed)")
    jobs = state["jobs"]
    require(len(jobs) == 3, "Incomplete fixture batch")
    if views:
        require(all("sha256" in job for job in jobs), "Run check first")
        require(views == (jobs[0]["file"], jobs[1]["file"]), "Unexpected Base results")
    pending = []
    for job in jobs:
        key = job["id"]
        require(job["root"] == str(vault), "Bad fixture binding")
        path = inside(vault, job["file"])
        require(path.name == "Zstack " + key + ".md", "Bad fixture name")
        request = request_path(temp, key)
        if request.exists():
            require(
                json.loads(request.read_bytes()) == {k: v for k, v in job.items() if k != "sha256"}, "Request changed"
            )
            pending.append(request)
        if not path.exists() and cleanup and not views:
            continue
        content = path.read_bytes()
        checksum = verify_render(job, content)
        if cleanup:
            require(job.get("sha256", checksum) == checksum, f"Preserving edited {path}")
            pending.append(path)
            continue
        require(job.setdefault("sha256", checksum) == checksum, f"Fixture changed: {path}")
        print(f"rendered: {job['file']}")
    if not cleanup:
        write_json(batch, state)
    for path in pending:
        path.unlink()
        if path.name == "request.json":
            path.parent.rmdir()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", nargs="?", default="preview", choices=["preview", "doctor", "apply", "verify", "check", "cleanup"]
    )
    parser.add_argument("--config", type=Path, default=default_config())
    parser.add_argument(
        "--proposal", type=Path, help="Preview a complete machine configuration without changing the active file"
    )
    parser.add_argument("--open-handoff", help="Verified fixture path in Open handoffs")
    parser.add_argument("--needs-review", help="Verified fixture path in Needs review")
    parser.add_argument("--live-path", help="Exact output of the standalone vault info=path check")
    args = parser.parse_args()
    require(not args.proposal or args.action == "preview", "--proposal is preview-only")
    views = None
    if args.open_handoff is not None or args.needs_review is not None:
        require(args.action == "cleanup" and args.open_handoff and args.needs_review, "Supply both views on cleanup")
        views = (args.open_handoff, args.needs_review)
    vault = Vault.resolve(args.config, args.live_path, args.proposal)
    print(f"vault={vault.id} {vault.root}")
    if args.action in ("apply", "verify", "cleanup", "check"):
        require(args.live_path, "Confirm --live-path with the vault-specific CLI before writing")
    if args.action == "check" or (args.action == "cleanup" and not views):
        finish(vault.root, vault.batch, args.action == "cleanup")
        if args.action == "cleanup":
            vault.batch.unlink()
        return
    install(args.action, Layout.inspect(vault), views)


def install(action: str, layout: Layout, views: tuple[str, str] | None) -> None:
    vault = layout.vault
    for name in [*layout.folders.values(), layout.dashboard]:
        if not inside(vault.root, name).exists():
            print(f"create folder: {name}")
    changed = provision(vault.root, inside(vault.state, "assets.json"), layout.files, action == "apply")
    for name in layout.folders.values():
        if action == "apply":
            inside(vault.root, name).mkdir(parents=True, exist_ok=True)
        if action in ("doctor", "verify", "cleanup"):
            require(not changed and inside(vault.root, name).is_dir(), "Run setup-obsidian apply")
    if action == "verify":
        prepare(layout)
    elif action == "cleanup":
        require(
            json.loads(vault.batch.read_bytes())["signature"] == layout.signature,
            "Binding or assets changed since verify",
        )
        finish(vault.root, vault.batch, True, views)
        write_json(
            vault.receipt, {"signature": layout.signature, "verified_at": datetime.now(UTC).isoformat(), "views": views}
        )
        vault.batch.unlink()
    elif action == "doctor":
        if verified := layout.verified_at():
            print(f"Live verification passed at {verified} for this binding and asset set")
        else:
            print("Local assets match. Live rendering not verified for this binding and asset set.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        sys.exit(f"Setup incomplete: {error}")
