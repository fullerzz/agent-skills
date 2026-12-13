"""The shared setup and production boundary to Templater."""

import json
import re
import shlex
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from vault import COMMAND, TEMPLATES, Layout, digest, inside, require, require_note_link, write_json

type Record = dict[str, Any]

SECTIONS = {
    "handoff": {
        "next": "First action",
        "goal": "Goal",
        "landing": "Landing restrictions",
        "decisions": "Decisions and constraints",
        "repository": "Repository",
        "base": "Base",
        "pushed": "Push state",
        "pr": "Pull request and checks",
        "dirty": "Tracked and untracked work",
        "evidence": "Evidence and local state",
        "source": "Source and coverage",
        "review_id": "Run review ID",
        "blockers": "Blockers",
        "authority": "Authority to recheck",
    },
    "run": {
        "flags": "Attention",
        "coverage": "Review coverage",
        "outcome": "Outcome",
        "next": "Next action",
        "decisions": "Decisions",
        "reversals": "Reversals",
        "evidence": "Evidence",
        "trail": "Audited trail",
        "review_id": "Supersedes review",
    },
}
REQUIRED = {"handoff": {"goal", "next", "authority"}, "run": {"coverage", "outcome"}}
TRAIL_LISTS = {"flags", "decisions", "reversals", "evidence"}
STATUSES = {"handoff": {"open", "blocked", "resumed", "superseded"}, "run": {"complete", "paused", "blocked", "failed"}}
PROPERTIES = ("kind", "id", "project", "created", "status", "branch", "head", "attention")


def valid_id(key: str) -> None:
    require(re.fullmatch("[0-9a-f]{32}", key), "Use a stable random 32-character lowercase hex ID")


def validate(fields: Record) -> None:
    require(isinstance(fields, dict), "Expected a JSON object")
    kind = fields.get("kind")
    require(kind in SECTIONS, "Expected handoff or run")
    required = {"kind", "status", "attention", "title", "evidence", "decisions"} | REQUIRED[kind]
    allowed = required | set(SECTIONS[kind]) | {"head", "branch", "related"}
    require(required <= fields.keys() <= allowed, "Missing or unexpected note fields")
    require(isinstance(fields["attention"], bool), "Expected boolean attention")
    for key, value in fields.items():
        if key != "attention":
            require(isinstance(value, str) and value.strip() and len(value) <= 16384, "Invalid or oversized text field")
            require(
                not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\u2028\u2029\u0085]", value), "Invalid control character"
            )
    require(fields["status"] in STATUSES[kind], "Invalid note status")
    require(fields["title"].isprintable() and len(fields["title"]) <= 160, "Invalid title")
    if kind == "run":
        require(fields["attention"] == ("flags" in fields), "Supply flags exactly when attention is true")
        if "trail" in fields:
            for field in TRAIL_LISTS.intersection(fields):
                require(all(item.strip() for item in fields[field].split("\n")), f"Blank list item in {field}")
    if "review_id" in fields:
        valid_id(fields["review_id"])
        require("related" not in fields, "Use the review ID alone")


def make_job(layout: Layout, key: str, fields: Record, *, fixture: bool = False) -> Record:
    valid_id(key)
    validate(fields)
    vault = layout.vault
    kind = fields["kind"]
    slug = re.sub(r"[^\w -]+", " ", fields["title"])[:48].strip()
    title = "Zstack" if fixture else (" ".join(slug.split()) or kind.title())
    # Bound UTF-8 filename length even with four-byte characters.
    name = f"{layout.folders[kind]}/{title} {key}.md"
    require(not inside(vault.root, name).exists(), "Output path already exists")
    data = dict(
        fields,
        id=key,
        schema=1,
        project="Zstack verification" if fixture else vault.item["project"],
        vault=vault.id,
        root=str(vault.root),
        file=name,
        expires=int(time.time() + 600) * 1000,
        created=datetime.now(UTC).isoformat(timespec="seconds"),
    )
    if not fixture and "project_note" in vault.item:
        data["projectNote"] = vault.item["project_note"]
    if "related" in data:
        require_note_link(vault.root, data["related"], "related")
    return data


def staging_root(layout: Layout) -> Path:
    temp = Path(tempfile.gettempdir()).resolve()
    require(not temp.is_relative_to(layout.vault.root), "Staging must be outside the vault")
    return temp


def request_path(temp: Path, key: str) -> Path:
    valid_id(key)
    return inside(temp, "zstack-" + key + "/request.json")


def stage(layout: Layout, data: Record) -> str:
    request = request_path(staging_root(layout), data["id"])
    request.parent.mkdir(mode=0o700)
    write_json(request, data)
    template = layout.templates + "/" + TEMPLATES[data["kind"]]
    return shlex.join(["obsidian", "vault=" + layout.vault.id, COMMAND, "template=" + template, "file=" + data["file"]])


def properties(body: str, *, edited: bool = False) -> Record:
    lines = body.split("\n---\n", 1)
    require(len(lines) == 2 and lines[0].startswith("---\n"), "Missing note properties")
    values = {}
    for line in lines[0].splitlines()[1:]:
        name, sep, value = line.partition(": ")
        require(edited or name.startswith("zs_"), "Unexpected property in render")
        if name.startswith("zs_"):
            require(sep and name[3:] not in values, "Invalid note properties")
            key = name[3:]
            # Obsidian saves ordinary strings as plain YAML after a property edit.
            if edited and key in PROPERTIES and key != "attention" and not value.startswith('"'):
                if value.startswith("'"):
                    require(len(value) > 1 and value.endswith("'"), "Invalid quoted note field")
                    value = value[1:-1].replace("''", "'")
                values[key] = value
            else:
                values[key] = json.loads(value)
    require(type(values.get("schema")) is int and values["schema"] == 1, "Unsupported note schema")
    return values


def check_sections(body: str, kind: str, extra: set[str]) -> None:
    """Validate the required sections independently of machine-local render receipts."""
    sections = re.split(r"(?m)^##[ \t]+", body.split("\n---\n", 1)[1])[1:]
    entries = [part.partition("\n") for part in sections]
    needed = REQUIRED[kind] | {"decisions", "evidence"} | extra
    for field, heading in SECTIONS[kind].items():
        values = [value.strip() for title, _, value in entries if title.strip() == heading]
        if values or field in needed:
            require(len(values) == 1 and values[0], f"Incomplete or ambiguous {kind} section: {heading}")


def literal(value: str) -> str:
    """Require the exact decimal escapes used by request.js, including inert embeds."""
    single_line = re.sub(r"[\r\n]+", " ", value)
    return re.sub(r"[&<>\[\]\x60*_\\|~$%#]", lambda match: f"&#{ord(match[0])};", single_line)


def verify_render(data: Record, content: bytes) -> str:
    """Check the emitted fields and order, without executing or re-rendering template code."""
    body = content.decode().replace("\r\n", "\n")
    metadata = properties(body)
    expected = {key: data[key] for key in PROPERTIES if key in data}
    require(
        metadata == {"schema": 1, **expected} and isinstance(metadata.get("attention"), bool),
        "Unexpected render or human edits in properties",
    )
    lines = ["# " + literal(data["title"])]
    lines.extend("[[" + data[k][:-3] + "]]" for k in ("projectNote", "related") if k in data)
    for field, heading in SECTIONS[data["kind"]].items():
        value = data.get(field)
        # Older setup batches stored an empty string. Match Templater's fallback for both forms.
        if field == "flags" and not value:
            value = "No flags"
        if value:
            lines.append("## " + heading)
            if "trail" in data and field in TRAIL_LISTS:
                lines.extend("- " + literal(item) for item in value.split("\n"))
            else:
                lines.append(literal(value))
    actual = body.split("\n---\n", 1)[1]
    require(
        [line for line in actual.split("\n") if line] == lines,
        "Unexpected render or human edits in sections",
    )
    return digest(content)
