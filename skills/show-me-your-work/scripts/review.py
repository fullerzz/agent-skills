# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Select a run without copying TSV cells into Obsidian. Publish only the reviewed digest."""

import argparse
import json
import re
import secrets
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "obsidian/scripts"))
from notes import Record, request_path, staging_root, validate
from project import current_project
from runtime import create, fingerprint, locate, operation, reserve, run_cli, snapshot_input, verify
from vault import Layout, Vault, default_config, digest, inside, require, write_json

SKILL = Path(__file__).resolve().parents[1]
HEADER = (SKILL / "references/decision-log-template.tsv").read_text().rstrip("\n")


@dataclass
class Trail:
    source: str
    raw: bytes
    starts: list[int]
    rows: list[int]
    missing: list[int]
    boundaries: set[int]
    scope: str

    def snapshot(self, project: str) -> str:
        return fingerprint({"log": digest(self.raw), "scope": self.scope, "project": project})

    def inspect(self) -> Record:
        project = current_project()
        return {
            "project": project,
            "source": self.source,
            "snapshot": self.snapshot(project),
            "starts": self.starts,
            "rows": self.rows,
            "missing": self.missing,
        }


def select(path: Path, first: bool, start: int | None) -> Trail:
    """An unmarked initial stretch has no inferable owner. Require explicit attribution."""
    require(first or start is not None, "Identify the initial stretch with --first or supply an owned --start line")
    raw = path.read_bytes()
    require(raw.endswith(b"\n"), "Incomplete trailing row. Wait for the writer and reconcile the log")
    lines = raw.decode().replace("\r\n", "\n").split("\n")[:-1]
    require(lines[0] == HEADER, "Unexpected decision log header")
    records = {}
    boundaries = {}
    for number, line in enumerate(lines[1:], 2):
        cells = line.split("\t")
        require(len(cells) == 6 and "\r" not in line and cells[1].strip(), f"Malformed row {number}")
        try:
            datetime.fromisoformat(cells[0])
        except ValueError:
            raise ValueError(f"Invalid timestamp at row {number}") from None
        records[number] = cells
        if cells[1] == "start":
            require(cells[4].strip(), f"Missing run identity at row {number}")
            boundaries[number] = cells[4]
    require(not first or 2 not in boundaries, "Use --start for a marked first stretch")
    require(start is None or start in boundaries, "Expected the physical line of a start row")
    owner = boundaries.get(start)
    starts = [2] if first else []
    rows = []
    selected = {}
    active = first
    for number, cells in records.items():
        if number in boundaries:
            active = boundaries[number] == owner
            if active:
                starts.append(number)
        elif active:
            rows.append(number)
        if active:
            selected[number] = cells
    require(rows, "No decisions in the selected run")
    source = digest(str(path.resolve()).encode())[:24]
    scope = fingerprint({"source": source, "starts": starts, "selected": selected})
    missing = [n for n in rows if not records[n][4].strip()]
    return Trail(source, raw, starts, rows, missing, set(boundaries), scope)


def prose(value: str) -> str:
    require(isinstance(value, str) and value.strip() and value.isprintable(), "Use nonblank single-line summaries")
    require(
        not re.search(
            r"(?i)(?:/(Users|home|tmp|private|var|root)/|~/|\b[a-z]:[\\/]|://[^/\s]+@|session_start\.py|--session-id\b)",
            value,
        ),
        "Remove private paths, credentials and session controls",
    )
    return value.strip()


def summarize(trail: Trail, audit: Record, project: str) -> Record:
    required = {"snapshot", "title", "status", "basis", "reviewer", "outcome", "next", "entries"}
    require(required <= audit.keys() <= required | {"branch", "head"}, "Check the audit fields")
    require(audit["snapshot"] == trail.snapshot(project), "Log, project or selection changed. Inspect and audit again")
    require(audit["basis"] in ("transcript", "digest"), "Specify transcript or digest coverage")
    fields = {k: prose(audit[k]) for k in ("title", "status", "outcome", "next", "branch", "head") if k in audit}
    basis = "Transcript checked" if audit["basis"] == "transcript" else "Digest only, transcript unverified"
    fields.update(kind="run", coverage=f"{prose(audit['reviewer'])}. {basis}.")
    decisions, evidence, reversals, flags, covered = [], [], [], [], []
    corrected = set()
    missing = set(trail.missing)
    selected = set(trail.rows)
    require(isinstance(audit["entries"], list), "Supply a list of audited decisions")
    for entry in audit["entries"]:
        if "supersedes" in entry:
            corrected.add(entry["supersedes"])
    for entry in audit["entries"]:
        keys = {"rows", "decision", "why", "result", "scope", "evidence"}
        require(keys <= entry.keys() <= keys | {"flag", "supersedes", "reversal"}, "Check the decision fields")
        rows = entry["rows"]
        require(isinstance(rows, list) and rows and all(type(n) is int for n in rows), "Supply physical row numbers")
        covered.extend(rows)
        label = ("Row " if len(rows) == 1 else "Rows ") + ", ".join(map(str, rows))
        if "supersedes" in entry:
            prior = entry["supersedes"]
            require(type(prior) is int and 2 <= prior < rows[0] and prior not in trail.boundaries, "Invalid correction")
            origin = "" if prior in selected else " from another run"
            label += f" (corrects row {prior}{origin})"
        decision, why, result = (prose(entry[key]) for key in ("decision", "why", "result"))
        decisions.append(f"{label}. {decision} — {why} → {result}")
        scope = entry["scope"]
        require(scope in ("local", "shared", "missing"), "Label each evidence pointer local, shared or missing")
        require(scope == "missing" or not missing.intersection(rows), "Label absent evidence missing")
        evidence.append(f"{label} ({scope}). {prose(entry['evidence'])}")
        if "reversal" in entry:
            reversals.append(f"{label}. {prose(entry['reversal'])}")
        if "flag" in entry or (scope == "missing" and not corrected.issuperset(rows)):
            flags.append(f"{label}. {prose(entry.get('flag', 'Missing evidence'))}")
    require(covered == trail.rows, "Cover every selected decision exactly once in line order")
    fields.update(
        attention=bool(flags),
        decisions="\n".join(decisions),
        evidence="\n".join(evidence),
        trail=f"Local log {trail.source}. Stretch starts {', '.join(map(str, trail.starts))}. SHA-256 {trail.scope}",
    )
    if flags:
        fields["flags"] = "\n".join(flags)
    if reversals:
        fields["reversals"] = "\n".join(reversals)
    validate(fields)
    return fields


def receipt(path: Path) -> Record:
    return json.loads(path.read_bytes()) if path.exists() else {}


def handback(layout: Layout, args: argparse.Namespace, trail: Trail) -> Record:
    """Keep one pending operation per run. Publish its pointer only after shared verification."""
    series = fingerprint({"source": trail.source, "start": trail.starts[0], "project": layout.project})
    root = inside(layout.vault.state, "reviews/" + series)
    pending = inside(root, "pending.json")
    latest = inside(root, "latest.json")
    last = receipt(latest)
    job = receipt(pending)
    if args.action == "release":
        require(job.get("id") == args.id, "Check the run selection and pending review ID")
        require(not operation(layout, args.id).exists(), "Runtime operation exists. Verify or abandon it instead")
        temp = staging_root(layout)
        require(job["staging_root"] == str(temp), "Restore the original staging root")
        require(not request_path(temp, args.id).parent.exists(), "Staged request exists. Reconcile first")
        require(locate(layout, args.id) is None, "Review exists. Reconcile first")
        pending.unlink()
        return {"id": args.id, "disposition": "released"}
    if args.action == "verify":
        current = job or last
        require(current.get("id") == args.id, "Check the run selection and pending review ID")
        result = verify(layout, args.id, args.wait)
        if job:
            write_json(latest, job)
            pending.unlink()
        require(
            current["scope"] == trail.scope
            and args.log.read_bytes() == trail.raw
            and current["prefix"] == digest(trail.raw),
            "Snapshot rendered but log changed. Reinspect and audit before handback",
        )
        return result

    fields = summarize(trail, snapshot_input(), layout.project)
    payload = fingerprint(fields)
    if job:
        op = receipt(operation(layout, job["id"]))
        require(op, f"Interrupted preparation {job['id']}. Confirm no dispatch before release")
        require(op.get("abandoned"), f"Reconcile pending review {job['id']} with verify before another export")
        pending.unlink()
    if last:
        require(digest(trail.raw[: last["length"]]) == last["prefix"], "Log history changed. Reconcile the source")
        require(trail.starts[: len(last["starts"])] == last["starts"], "Missing prior run boundaries")
        if last["payload"] == payload:
            result = verify(layout, last["id"], 0)
            require(args.log.read_bytes() == trail.raw, "Log changed during retry. Audit again")
            if len(trail.raw) != last["length"]:
                # A fresh audit reconciled another run's appends without changing this note.
                write_json(latest, {**last, "length": len(trail.raw), "prefix": digest(trail.raw)})
            return result
        fields["review_id"] = last["id"]
    key = secrets.token_hex(16)
    require(args.log.read_bytes() == trail.raw, "Log changed during preparation. Audit again")
    reserve(
        pending,
        {
            "id": key,
            "scope": trail.scope,
            "starts": trail.starts,
            "payload": payload,
            "length": len(trail.raw),
            "prefix": digest(trail.raw),
            "staging_root": str(staging_root(layout)),
        },
    )
    try:
        return create(layout, key, fields)
    except Exception:
        if not operation(layout, key).exists():
            pending.unlink(missing_ok=True)
        raise


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=default_config())
    parser.add_argument("--live-path")
    parser.add_argument("--log", type=Path, required=True)
    parser.add_argument("--first", action="store_true")
    parser.add_argument("--start", type=int)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("inspect")
    actions.add_parser("prepare")
    release = actions.add_parser("release", help="Release a confirmed undispatched reservation")
    release.add_argument("--id", required=True)
    check = actions.add_parser("verify")
    check.add_argument("--id", required=True)
    check.add_argument("--wait", type=int, choices=range(16), default=15)
    args = parser.parse_args()
    trail = select(args.log, args.first, args.start)
    if args.action == "inspect":
        result = trail.inspect()
    else:
        require(args.live_path, "Confirm the live vault path")
        layout = Layout.inspect(Vault.resolve(args.config, args.live_path))
        layout.ready()
        result = handback(layout, args, trail)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    run_cli(main)
