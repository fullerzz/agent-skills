"""Machine-local routing, managed resources and verification identity."""

import hashlib
import json
import os
import re
import shutil
import tempfile
import tomllib
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

from project import current_project

SKILL = Path(__file__).resolve().parents[2] / "setup-obsidian"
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


def require_note_link(root: Path, link: str, field: str) -> None:
    require(
        isinstance(link, str) and re.fullmatch(r"[\w /-]+\.md", link) and inside(root, link).is_file(),
        f"Invalid {field}. Use an existing vault-relative Markdown note",
    )


def write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        out.write(json.dumps(data, indent=2).encode())
    Path(out.name).replace(path)


def binding(config: Path) -> tuple[dict[str, str], dict[str, str]]:
    settings = tomllib.loads(config.read_text(encoding="utf-8")) if config.exists() else {}
    require("workspace" not in settings, "Legacy [[workspace]] config. Use setup-obsidian to migrate to one [vault]")
    item = settings.get("vault")
    require(
        isinstance(item, dict) and settings.keys() <= {"vault", "project_notes"}, "Configure one [vault] per machine"
    )
    require({"id", "path"} <= item.keys() <= {"id", "path", "handoffs", "reviews", "bases"}, "Check [vault] fields")
    require(all(isinstance(value, str) for value in item.values()), "Expected text in [vault]")
    require(re.fullmatch("[a-f0-9]{16}", item["id"]), "Expected a vault ID")
    links = settings.get("project_notes", {})
    require(isinstance(links, dict) and all(isinstance(v, str) for v in links.values()), "Check [project_notes]")
    return item, links


def prerequisites(vault: Path) -> str:
    def setting(name: str, repair: str) -> object:
        path = inside(vault, ".obsidian/" + name)
        require(path.is_file(), repair)
        return json.loads(path.read_bytes())

    require(shutil.which("obsidian"), "Enable Obsidian's official CLI and add it to PATH")
    core = setting("core-plugins.json", "Open this vault in Desktop and enable Bases")
    require(isinstance(core, dict) and core.get("bases") is True, "Enable the Bases core plugin")
    plugins = setting("community-plugins.json", "Install and enable Templater")
    require(isinstance(plugins, list) and "templater-obsidian" in plugins, "Install and enable Templater")
    settings = setting("plugins/templater-obsidian/data.json", "Configure a Templater template folder")
    if not isinstance(settings, dict):
        raise ValueError("Check Templater settings")
    require(not settings.get("trigger_on_file_creation"), "Check Templater new-file automation before using zstack")
    folder = settings.get("templates_folder")
    if not isinstance(folder, str) or not folder.strip():
        raise ValueError("Configure a Templater template folder")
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


def default_config() -> Path:
    return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "zstack/obsidian.toml"


@dataclass(frozen=True)
class Vault:
    item: dict[str, str]
    root: Path
    state: Path
    project_notes: dict[str, str]

    @property
    def id(self) -> str:
        return self.item["id"]

    @property
    def batch(self) -> Path:
        return inside(self.state, "verification.json")

    @property
    def receipt(self) -> Path:
        return inside(self.state, "verified.json")

    @classmethod
    def resolve(cls, config: Path, live_path: str | None, proposal: Path | None = None) -> "Vault":
        item, links = binding(proposal or config)
        path = Path(item["path"]).expanduser()
        require(path.is_absolute() and path.is_dir(), "Expected an existing absolute vault path")
        vault = path.resolve()
        if live_path is not None:
            require(
                Path(live_path).is_absolute() and Path(live_path).resolve(strict=True) == vault,
                "CLI vault path mismatch",
            )
        state = inside(config.parent.resolve(), "obsidian-" + item["id"])
        require(not state.resolve().is_relative_to(vault), "Keep machine settings outside the vault")
        return cls(item, vault, state, links)


@dataclass(frozen=True)
class Layout:
    vault: Vault
    templates: str
    folders: dict[str, str]
    dashboard: str
    files: dict[str, bytes]

    @classmethod
    def inspect(cls, vault: Vault) -> "Layout":
        item = vault.item
        templates = prerequisites(vault.root)
        folders = {"handoff": item.get("handoffs", "Zstack/Handoffs"), "run": item.get("reviews", "Zstack/Run Reviews")}
        dashboard = item.get("bases", "Zstack")
        for name in [*folders.values(), dashboard]:
            path = inside(vault.root, name)
            require(not path.exists() or path.is_dir(), f"Expected directory: {name}")
            require(not any(p.startswith(".") for p in name.split("/")), "Choose visible folders")
            require(not path.is_relative_to(vault.root / templates), "Keep output outside managed templates")
            require(not Path(name).is_relative_to(dashboard + "/Zstack.base"), "Folder collides with the Base file")
        return cls(vault, templates, folders, dashboard, assets(templates, dashboard))

    @property
    def signature(self) -> str:
        hashes = {name: digest(data) for name, data in self.files.items()}
        return digest(json.dumps([str(self.vault.root), self.vault.id, self.folders, hashes], sort_keys=True).encode())

    @cached_property
    def project(self) -> str:
        return current_project()

    @property
    def project_note(self) -> str | None:
        return self.vault.project_notes.get(self.project)

    def verified_at(self) -> str | None:
        require(not self.vault.batch.exists(), "Finish the pending verification")
        receipt = self.vault.receipt
        proof = json.loads(receipt.read_bytes()) if receipt.exists() else {}
        return proof.get("verified_at") if proof.get("signature") == self.signature else None

    def ready(self, *, check_project_note: bool = True) -> str:
        for name in self.folders.values():
            require(inside(self.vault.root, name).is_dir(), "Missing output directory. Run setup-obsidian")
        for name, data in self.files.items():
            path = inside(self.vault.root, name)
            require(path.is_file() and path.read_bytes() == data, "Asset drift. Run setup-obsidian doctor")
        verified = self.verified_at()
        if not verified:
            raise ValueError("Run setup-obsidian verify for this binding and assets")
        if check_project_note and self.project_note is not None:
            require_note_link(self.vault.root, self.project_note, "project_note")
        return verified
