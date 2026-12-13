"""Machine-local routing, managed resources and verification identity."""

import hashlib
import json
import os
import re
import shutil
import tempfile
import tomllib
from dataclasses import dataclass
from pathlib import Path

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


def workspace_root(item: dict[str, str]) -> Path:
    root = Path(item["root"]).expanduser()
    require(root.is_absolute(), "Workspace root must be absolute")
    return root.resolve()


def binding(config: Path, proposal: Path | None = None) -> tuple[dict[str, str], Path]:
    settings = tomllib.loads(config.read_text(encoding="utf-8")) if config.exists() else {}
    workspaces = settings.get("workspace", [])
    if proposal:
        draft = tomllib.loads(proposal.read_text(encoding="utf-8"))
        require(list(draft) == ["workspace"] and len(draft["workspace"]) == 1, "Propose one [[workspace]]")
        proposed = draft["workspace"][0]
        root = workspace_root(proposed)
        require(Path.cwd().is_relative_to(root), "Proposed root must include this checkout")
        for existing in workspaces:
            other = workspace_root(existing)
            require(not (root.is_relative_to(other) or other.is_relative_to(root)), "Workspace roots overlap")
        workspaces = [proposed]
    matches = [item for item in workspaces if Path.cwd().is_relative_to(workspace_root(item))]
    require(len(matches) == 1, "Configure exactly one matching workspace root")
    item = matches[0]
    require(re.fullmatch("[a-f0-9]{16}", item["vault_id"]), "Expected a vault ID")
    vault = Path(item["vault"]).expanduser()
    require(vault.is_absolute() and vault.is_dir(), "Expected an existing absolute vault path")
    require(item["project"].strip() and item["project"].isprintable(), "Missing or invalid project key")
    return item, vault.resolve()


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

    @property
    def id(self) -> str:
        return self.item["vault_id"]

    @property
    def batch(self) -> Path:
        return inside(self.state, "verification.json")

    @property
    def receipt(self) -> Path:
        key = digest(str(workspace_root(self.item)).encode())
        return inside(self.state, "verified-" + key + ".json")

    @classmethod
    def resolve(cls, config: Path, live_path: str | None, proposal: Path | None = None) -> "Vault":
        item, vault = binding(config, proposal)
        if live_path is not None:
            require(
                Path(live_path).is_absolute() and Path(live_path).resolve(strict=True) == vault,
                "CLI vault path mismatch",
            )
        state = inside(config.parent.resolve(), "obsidian-" + item["vault_id"])
        require(not state.resolve().is_relative_to(vault), "Keep machine settings outside the vault")
        return cls(item, vault, state)


@dataclass(frozen=True)
class Layout:
    vault: Vault
    templates: str
    folders: dict[str, str]
    dashboard: str
    files: dict[str, bytes]

    @classmethod
    def inspect(cls, vault: Vault, *, check_project_note: bool = True) -> "Layout":
        item = vault.item
        templates = prerequisites(vault.root)
        if check_project_note and "project_note" in item:
            require_note_link(vault.root, item["project_note"], "project_note")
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
        root = str(workspace_root(self.vault.item))
        hashes = {name: digest(data) for name, data in self.files.items()}
        return digest(json.dumps([root, str(self.vault.root), self.vault.item, hashes], sort_keys=True).encode())

    def verified_at(self) -> str | None:
        require(not self.vault.batch.exists(), "Finish the pending verification")
        receipt = self.vault.receipt
        proof = json.loads(receipt.read_bytes()) if receipt.exists() else {}
        return proof.get("verified_at") if proof.get("signature") == self.signature else None

    def ready(self) -> str:
        for name in self.folders.values():
            require(inside(self.vault.root, name).is_dir(), "Missing output directory. Run setup-obsidian")
        for name, data in self.files.items():
            path = inside(self.vault.root, name)
            require(path.is_file() and path.read_bytes() == data, "Asset drift. Run setup-obsidian doctor")
        verified = self.verified_at()
        if not verified:
            raise ValueError("Run setup-obsidian verify for this binding and assets")
        return verified
