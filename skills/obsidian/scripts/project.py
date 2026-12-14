"""Derive a note namespace from the caller's checkout without contacting the remote."""

import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit


def key(label: str, identity: str) -> str:
    # Keep hosts, namespaces, credentials and absolute paths out of note metadata.
    name = label if re.fullmatch(r"[\w.-]{1,80}", label) else "project"
    return f"{name}-{hashlib.sha256(os.fsencode(identity)).hexdigest()[:16]}"


def remote_key(origin: str) -> str | None:
    """Match standard SSH, scp and HTTPS clones. Preserve path case and non-default ports."""
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", origin):
        # An scp path is literal. URL parsing would discard everything after ? or #.
        scp = re.fullmatch(r"(?:[^/@:]+@)?(\[[^\]]+\]|[^/@:]+):(.+)", origin)
        if not scp:
            return None
        host = scp[1].strip("[]").lower()
        port = None
        path = scp[2] if scp[2].startswith("/") else "/" + scp[2]
    else:
        try:
            url = urlsplit(origin)
            port = url.port
        except ValueError:
            return None
        defaults = {"ssh": 22, "https": 443, "http": 80, "git": 9418}
        if url.scheme not in defaults or not url.hostname:
            return None
        host, path = url.hostname, url.path
        if url.scheme in {"ssh", "git"}:
            # Git sends the whole path, including literal ? and #, to upload-pack.
            path = "/" + origin.split("://", 1)[1].partition("/")[2]
        path = unquote(path, errors="surrogateescape")
        if port == defaults[url.scheme]:
            port = None
    path = path.rstrip("/").removesuffix(".git")
    if not path.strip("/"):
        return None
    endpoint = (host, port, path)
    return key(path.rsplit("/", 1)[-1], json.dumps(endpoint))


def current_project() -> str:
    cwd = Path.cwd()
    git = shutil.which("git")
    if git:
        common = subprocess.run(  # noqa: S603
            [git, "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, check=False
        )
        if not common.returncode:
            directory = Path(os.fsdecode(common.stdout.removesuffix(b"\n"))).resolve(strict=True)
            origin = subprocess.run(  # noqa: S603
                [git, "config", "--local", "--null", "--get-all", "remote.origin.url"], capture_output=True, check=False
            )
            if origin.returncode not in (0, 1):
                raise ValueError("Cannot read Git origin. Check the target checkout")
            if origin.stdout:
                if origin.stdout.count(b"\0") != 1:
                    raise ValueError("Ambiguous Git origin. Check the target checkout")
                if project := remote_key(os.fsdecode(origin.stdout[:-1])):
                    return project
            return key(directory.parent.name, f"git:{directory}")
    if any((p / ".git").exists() for p in (cwd, *cwd.parents)):
        raise ValueError("Cannot identify Git checkout. Check Git")
    return key(cwd.name, f"folder:{cwd}")
