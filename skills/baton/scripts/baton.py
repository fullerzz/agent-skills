# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Prepare one Baton handoff or inspect it from a fresh checkout. Never execute note content."""

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "obsidian/scripts"))
from notes import SECTIONS, Record, properties
from runtime import create, operation, read, read_link, run_cli, snapshot_input
from vault import Layout, Vault, default_config, require

LANDING = {
    "standard": "Recheck each grant at its source before acting.",
    "operator": (
        "autopilot-stack.md — Operator lands. No merge or auto-merge. No push after handoff without operator approval."
    ),
}
REQUIRED = {"repository", "base", "pr", "pushed", "dirty", "source", "landing"}
PRIVATE = re.compile(
    r"(?i)(?:/(?:Users|home|private|tmp|var|root)/|~/|[a-z]:[\\/]Users[\\/]|"
    r"session_start\.py|--session-id=|(?:https?|ssh)://[^/\s]+@|(?:localhost|127\.0\.0\.1):\d+)"
)


def checkout() -> Record:
    """Only fixed read-only Git operations. Keep filenames, remotes and checkout paths local."""
    git = shutil.which("git")
    if not git:
        return {}
    result = subprocess.run(  # noqa: S603
        [git, "--no-optional-locks", "status", "--porcelain=v2", "--branch", "--no-renames", "-z", "-uall"],
        capture_output=True,
        check=False,
    )
    if result.returncode:
        return {}
    rows = result.stdout.split(b"\0")
    live: Record = {
        "tracked": sum(row.startswith((b"1 ", b"u ")) for row in rows),
        "untracked": sum(row.startswith(b"? ") for row in rows),
    }
    for row in rows:
        if row.startswith(b"# branch.oid ") and not row.endswith(b"(initial)"):
            live["head"] = row.removeprefix(b"# branch.oid ").decode()
        if row.startswith(b"# branch.head ") and not row.endswith(b"(detached)"):
            live["branch"] = row.removeprefix(b"# branch.head ").decode()
    return live


def prepare(layout: Layout, key: str, fields: Record) -> Record:
    require(fields.keys() >= REQUIRED, "Missing Baton snapshot fields. Check the pass instructions")
    require(not {"branch", "head", "related", "kind"} & fields.keys(), "Use live Git and an optional review_id")
    require(fields.get("status") in ("open", "blocked"), "Pass an open or blocked handoff")
    require(fields["landing"] in LANDING, "Choose standard or operator landing")
    require(fields["pushed"] in ("yes", "no", "unknown"), "Invalid push state")
    require(fields["dirty"].strip(), "Summarize tracked and untracked work")
    require(fields["status"] != "blocked" or fields.get("blockers"), "Explain the blocker")
    require(re.fullmatch(r"[\w.-]+(?:/[\w.-]+)*", fields["repository"]), "Use a public-safe repository key")
    fields["kind"] = "handoff"
    fields["landing"] = LANDING[fields["landing"]]
    live = checkout()
    for field in ("head", "branch"):
        if field in live:
            fields[field] = live[field]
    if live:
        fields["dirty"] = f"Files ({live['tracked']} tracked, {live['untracked']} untracked). " + fields["dirty"]
    else:
        fields["dirty"] = "Git unavailable. " + fields["dirty"]
    require(
        not any(PRIVATE.search(value) for value in fields.values() if isinstance(value, str)),
        "Remove private paths, endpoints, credentials and controls before passing",
    )
    return create(layout, key, fields)


def pickup(layout: Layout, note: Record) -> Record:
    meta = properties(note["content"], edited=True)
    require(meta["kind"] == "handoff", "Expected a handoff")
    # Receipts are machine-local. A known unfinished pass needs reconciliation, even if a file appeared.
    receipt = operation(layout, note["id"])
    if receipt.exists():
        require(json.loads(receipt.read_bytes()).get("sha256"), "Unverified local pass. Reconcile the ID before pickup")
    require(meta["status"] in ("open", "blocked", "resumed", "superseded"), "Invalid handoff status")
    body = note["content"].split("\n---\n", 1)[1]
    for field in ("next", "goal", "decisions", "evidence", "authority"):
        heading = SECTIONS["handoff"][field]
        parts = body.split(f"\n## {heading}\n")
        require(len(parts) == 2 and parts[1].split("\n## ", 1)[0].strip(), "Incomplete or ambiguous handoff")
    try:
        cutoff = datetime.fromisoformat(meta["created"])
    except (KeyError, TypeError, ValueError):
        raise ValueError("Missing or invalid handoff cutoff") from None
    require(cutoff.utcoffset() == timedelta(0) and cutoff <= datetime.now(UTC), "Check UTC cutoff and clock")
    live = checkout()
    comparison = {}
    for field in ("branch", "head"):
        if not live.get(field) or not meta.get(field):
            comparison[field] = "unverified"
        else:
            comparison[field] = "verified" if live[field] == meta[field] else "contradicted"
    return {
        **note,
        "project": layout.vault.item["project"],
        "cutoff": meta["created"],
        "status": meta["status"],
        "live": live,
        "comparison": comparison,
        "authority": "unverified",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=default_config())
    parser.add_argument("--live-path", required=True)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("pass").add_argument("--id", required=True)
    locator = actions.add_parser("catch").add_mutually_exclusive_group(required=True)
    locator.add_argument("--id")
    locator.add_argument("--link")
    args = parser.parse_args()
    layout = Layout.inspect(Vault.resolve(args.config, args.live_path))
    layout.ready()
    if args.action == "pass":
        response = prepare(layout, args.id, snapshot_input())
    else:
        note = read_link(layout, args.link) if args.link else read(layout, None, args.id)
        response = pickup(layout, note)
    print(json.dumps(response, ensure_ascii=False))


if __name__ == "__main__":
    run_cli(main)
