# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Coordinate a standalone Obsidian CLI render. Never launch Obsidian from Python."""

import argparse
import json
import os
import re
import sys
import tempfile
import time
from collections.abc import Callable
from pathlib import Path
from urllib.parse import unquote, urlencode

from notes import (
    Record,
    check_sections,
    make_job,
    properties,
    request_path,
    stage,
    staging_root,
    valid_id,
    validate,
    verify_render,
)
from vault import Layout, Vault, default_config, digest, inside, require, require_note_link, write_json

MAX_NOTE = 2 * 1024 * 1024
MAX_ENTRIES = 10000


def note_path(layout: Layout, name: str) -> Path:
    require(name.endswith(".md") and all(not part.startswith(".") for part in name.split("/")), "Invalid note path")
    require(any(name.startswith(folder + "/") for folder in layout.folders.values()), "Outside note folders")
    path = inside(layout.vault.root, name)
    require(path.is_file() and path.stat().st_size <= MAX_NOTE, "Expected a regular note up to 2 MiB")
    return path


def locate(layout: Layout, key: str) -> str | None:
    """Search only bounded headers under the two configured output roots, without following links."""
    valid_id(key)
    marker = re.compile(rb'^zs_id:\s*["\x27]?' + key.encode() + rb'["\x27]?\s*$', re.M)
    remaining = MAX_ENTRIES
    hits = set()
    for folder in set(layout.folders.values()):
        pending = [inside(layout.vault.root, folder)]
        while pending:
            for path in pending.pop().iterdir():
                remaining -= 1
                require(remaining >= 0, "ID lookup exceeded 10000 entries. Narrow the configured folders")
                if path.is_symlink() or path.name.startswith("."):
                    continue
                if path.is_dir():
                    pending.append(path)
                elif path.suffix == ".md" and path.is_file():
                    with path.open("rb") as source:
                        header = source.read(4096).replace(b"\r\n", b"\n").split(b"\n---\n", 1)[0]
                    if header.startswith(b"---\n") and marker.search(header):
                        hits.add(path.relative_to(layout.vault.root).as_posix())
    require(len(hits) <= 1, "Multiple notes share this ID. Reconcile before retrying")
    return next(iter(hits), None)


def note_link(layout: Layout, name: str) -> str:
    query = urlencode({"vault": layout.vault.id, "file": name}, safe="/").replace("+", "%20")
    return "obsidian://open?" + query


def result(layout: Layout, name: str, key: str, disposition: str) -> Record:
    return {"id": key, "path": name, "link": note_link(layout, name), "disposition": disposition}


def note_identity(layout: Layout, name: str, body: str) -> Record:
    meta = properties(body, edited=True)
    valid_id(meta["id"])
    require(meta["project"] == layout.project, "Note belongs to a different project")
    require(name.startswith(layout.folders[meta["kind"]] + "/"), "Wrong folder for note kind")
    return meta


def local_verification(layout: Layout, key: str, content: bytes) -> str:
    receipt = operation(layout, key)
    if not receipt.exists():
        return "unknown"
    record = json.loads(receipt.read_bytes())
    require(record.get("project") == layout.project, "Receipt belongs to a different project")
    checksum = record.get("sha256")
    if not checksum:
        return "unfinished"
    return "verified" if checksum == digest(content) else "edited"


def read(layout: Layout, name: str | None, key: str | None) -> Record:
    if key:
        name = locate(layout, key)
    if not name:
        raise ValueError("No matching note")
    content = note_path(layout, name).read_bytes()
    body = content.decode().replace("\r\n", "\n")
    note_id = note_identity(layout, name, body)["id"]
    if key is None:
        require(locate(layout, note_id) == name, "Note ID mismatch")
    else:
        require(key == note_id, "Note ID mismatch")
    return {
        **result(layout, name, note_id, "read"),
        "content": body,
        "verification": local_verification(layout, note_id, content),
    }


def read_link(layout: Layout, link: str) -> Record:
    """Accept only the exact open link returned for this vault. Never launch a URI."""
    name = unquote(link.partition("&file=")[2], errors="strict")
    require(name and note_link(layout, name) == link, "Invalid link or different vault")
    note = read(layout, name, None)
    suffix = re.search(r" ([0-9a-f]{32})\.md$", name)
    require(not suffix or suffix[1] == note["id"], "Link ID mismatch")
    return note


def review_path(layout: Layout, key: str, *, linking_kind: str) -> str:
    review = read(layout, None, key)
    require(properties(review["content"], edited=True)["kind"] == "run", "Expected a run review")
    require(review["verification"] != "unfinished", "Unverified local review. Reconcile the ID before linking")
    if linking_kind == "run":
        require(review["verification"] == "verified", "Predecessor edited or missing local receipt. Reconcile first")
    check_sections(review["content"], "run", {"flags"})
    require_note_link(layout.vault.root, review["path"], "review link")
    return review["path"]


def fingerprint(data: Record) -> str:
    return digest(json.dumps(data, sort_keys=True, allow_nan=False).encode())


def reserve(path: Path, record: Record) -> None:
    """Publish a fully written operation record only if the ID is still free."""
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        out.write(json.dumps(record).encode())
    staged = Path(out.name)
    try:
        os.link(staged, path)
    except FileExistsError:
        raise ValueError("Concurrent create. Verify the existing ID") from None
    finally:
        staged.unlink(missing_ok=True)


def operation(layout: Layout, key: str) -> Path:
    valid_id(key)
    return inside(layout.vault.state, "operations/" + key + ".json")


def create(layout: Layout, key: str, fields: Record) -> Record:
    validate(fields)
    op = operation(layout, key)
    payload = fingerprint(fields)
    if op.exists():
        require(json.loads(op.read_bytes())["payload"] == payload, "ID already reserved for another payload")
        return verify(layout, key, 0)
    require(locate(layout, key) is None, "Unowned note already has this ID")
    data = make_job(layout, key, fields)
    if "related" in fields:
        read(layout, fields["related"], None)
    if "review_id" in fields:
        data["related"] = review_path(layout, fields["review_id"], linking_kind=fields["kind"])
    temp = staging_root(layout)
    require(not request_path(temp, key).parent.exists(), "Request ID already in use")
    record = {
        "binding": layout.signature,
        "vault_root": str(layout.vault.root),
        "project": layout.project,
        "payload": payload,
        "file": data["file"],
        "request": fingerprint(data),
        "staging_root": str(temp),
    }
    reserve(op, record)
    command = stage(layout, data)
    return {"id": key, "path": data["file"], "disposition": "pending", "command": command}


def pending_request(layout: Layout, key: str, record: Record) -> tuple[Path, Record | None]:
    temp = staging_root(layout)
    require(str(temp) == record["staging_root"], "Restore the original staging root")
    request = request_path(temp, key)
    if not request.exists():
        return request, None
    data = json.loads(request.read_bytes())
    require(fingerprint(data) == record["request"], "Request changed")
    return request, data


def clear_request(layout: Layout, key: str, record: Record) -> None:
    request, data = pending_request(layout, key, record)
    if data is not None:
        request.unlink()
        request.parent.rmdir()


def abandon(layout: Layout, key: str) -> Record:
    """Discard only this pending request after the operator has ruled out a late write."""
    op = operation(layout, key)
    record = json.loads(op.read_bytes())
    require(record.get("project") == layout.project, "Operation belongs to a different project")
    require(
        record["binding"] == layout.signature and "sha256" not in record, "Expected this binding's pending operation"
    )
    require(
        not inside(layout.vault.root, record["file"]).exists() and not locate(layout, key),
        "A note exists. Verify or reconcile it first",
    )
    clear_request(layout, key, record)
    write_json(op, {**record, "abandoned": True})
    return {"id": key, "disposition": "abandoned"}


def check_review_link(layout: Layout, record: Record, kind: str) -> None:
    if "review_id" in record:
        linked = review_path(layout, record["review_id"], linking_kind=kind)
        require(linked == record["related"], "Review moved. Reconcile the link")


def verify(layout: Layout, key: str, wait: float) -> Record:
    op = operation(layout, key)
    record = json.loads(op.read_bytes())
    require(record.get("project") == layout.project, "Operation belongs to a different project")
    # Pending writes need the original render inputs. A completed note can be
    # rechecked under the current verified layout in the same vault.
    require(
        record["binding"] == layout.signature
        or ("sha256" in record and record.get("vault_root") == str(layout.vault.root)),
        "Operation binding changed",
    )
    require(not record.get("abandoned"), "Operation abandoned. Inspect live state before starting a new operation")
    if "sha256" in record:
        name = locate(layout, key)
        if not name:
            raise ValueError("Verified note missing. Reconcile the recorded ID")
        content = note_path(layout, name).read_bytes()
        require(digest(content) == record["sha256"], "Note edited. Preserve and reconcile")
        meta = note_identity(layout, name, content.decode().replace("\r\n", "\n"))
        require(meta["id"] == key, "Note ID mismatch")
        check_review_link(layout, record, meta["kind"])
        if str(staging_root(layout)) == record["staging_root"]:
            clear_request(layout, key, record)
        return result(layout, name, key, "already-present")

    _, data = pending_request(layout, key, record)
    if data is None:
        raise ValueError("Missing staged request. Reconcile before retrying")
    require(data["id"] == key and data["file"] == record["file"], "Request identity mismatch")
    name = record["file"]
    deadline = time.monotonic() + wait
    while True:
        try:
            content = note_path(layout, name).read_bytes()
            checksum = verify_render(data, content)
            break
        except (ValueError, FileNotFoundError):
            if time.monotonic() >= deadline:
                raise ValueError("Render incomplete. Recheck this ID with verify before any retry") from None
            time.sleep(0.15)
    require(locate(layout, key) == name, "Unexpected render destination")
    check_review_link(layout, data, data["kind"])
    if "review_id" in data:
        record.update(review_id=data["review_id"], related=data["related"])
    write_json(op, {**record, "sha256": checksum})
    clear_request(layout, key, record)
    return result(layout, name, key, "created")


def snapshot_input() -> Record:
    raw = sys.stdin.buffer.read(65537)
    require(len(raw) <= 65536, "Supply at most 64 KiB of JSON on stdin")
    fields = json.loads(raw)
    require(isinstance(fields, dict), "Expected a JSON object")
    return fields


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=default_config())
    parser.add_argument("--live-path", help="Exact standalone vault info=path response")
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("ready")
    actions.add_parser("create").add_argument("--id", required=True)
    actions.add_parser("abandon").add_argument("--id", required=True)
    check = actions.add_parser("verify")
    check.add_argument("--id", required=True)
    check.add_argument("--wait", type=int, choices=range(16), default=15)
    lookup = actions.add_parser("read").add_mutually_exclusive_group(required=True)
    lookup.add_argument("--id")
    lookup.add_argument("--path")
    lookup.add_argument("--link")

    args = parser.parse_args()
    vault = Vault.resolve(args.config, args.live_path)
    # Abandon checks the original binding and staged data without following the project link.
    layout = Layout.inspect(vault)
    verified = layout.ready(check_project_note=args.action != "abandon")
    if args.action == "ready":
        response = {"vault": vault.id, "root": str(vault.root), "verified_at": verified, "project": layout.project}
    else:
        require(args.live_path, "Supply --live-path from the standalone CLI")
        if args.action == "create":
            response = create(layout, args.id, snapshot_input())
        elif args.action == "verify":
            response = verify(layout, args.id, args.wait)
        elif args.action == "abandon":
            response = abandon(layout, args.id)
        else:
            response = read_link(layout, args.link) if args.link else read(layout, args.path, args.id)
    print(json.dumps(response, ensure_ascii=False))


def run_cli(entrypoint: Callable[[], None]) -> None:
    try:
        entrypoint()
    except json.JSONDecodeError:
        sys.exit("Incomplete: invalid JSON input, receipt or note properties. Inspect the source privately")
    except (OSError, KeyError, TypeError, AttributeError, UnicodeError, RecursionError):
        sys.exit("Incomplete: check configuration, operation ID and file access before retrying")
    except ValueError as error:
        sys.exit(f"Incomplete: {error}")


if __name__ == "__main__":
    run_cli(main)
