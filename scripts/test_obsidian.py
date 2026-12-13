"""Exercise the installed command boundary without touching personal vaults."""

# ruff: noqa: S603 - Run only our helper and fixed test binaries in temporary workspaces.
import json
import shutil
import subprocess
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from package_plugin import package
from test_package_plugin import track
from test_setup_obsidian import SKILL, VAULT_ID, ObsidianFixture

KEY = "a" * 32
RUN = {
    "kind": "run",
    "title": "Triage café 中文",
    "status": "complete",
    "attention": True,
    "flags": "Not tested",
    "coverage": "Parent-only",
    "outcome": "Recovered",
    "branch": "feat/a_b",
    "decisions": "Preserve human edits",
    "evidence": "Local fixture",
}
HANDOFF = {
    "kind": "handoff",
    "title": "Continue triage",
    "status": "open",
    "attention": False,
    "next": "Check tests",
    "goal": "Resume",
    "decisions": "Preserve changes",
    "evidence": "See the review",
    "authority": "None",
}


class RuntimeFixture(ObsidianFixture):
    def setUp(self) -> None:
        super().setUp()
        self.runtime = self.skill.parent / "obsidian/scripts/runtime.py"
        self.invoke("apply")

    def ready(self) -> None:
        handoff, review, _ = self.render()
        self.invoke("check")
        self.invoke(
            "cleanup",
            "--open-handoff",
            str(handoff.relative_to(self.vault)),
            "--needs-review",
            str(review.relative_to(self.vault)),
        )

    def call(
        self,
        *args: str,
        data: dict | None = None,
        live: Path | None = None,
        error: str = "",
        script: Path | None = None,
    ) -> dict[str, Any]:
        result = subprocess.run(
            [
                sys.executable,
                str(script or self.runtime),
                "--config",
                str(self.config),
                "--live-path",
                str(live or self.vault),
                *args,
            ],
            env=self.env,
            cwd=self.project,
            capture_output=True,
            text=True,
            input=json.dumps(data),
            check=False,
        )
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)
            self.assertEqual(result.stdout, "")
            self.assertNotIn("private payload", result.stderr)
            return {}
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)


@unittest.skipUnless(shutil.which("node"), "Node required for Templater fixture")
class RuntimeTests(RuntimeFixture):
    def test_verified_binding_and_asset_drift(self) -> None:
        self.call("ready", error="setup-obsidian verify")
        self.ready()
        self.assertEqual(self.call("ready")["vault"], VAULT_ID)
        self.call("create", "--id", KEY, data=RUN, live=self.project, error="mismatch")
        self.invoke("verify")
        self.call("ready", error="pending")
        self.invoke("cleanup")
        self.baton.write_text("local edit")
        self.call("create", "--id", KEY, data=RUN, error="Asset drift")
        self.assertFalse(list(self.root.glob("zstack-*")))

    def test_delayed_completion_retry_move_and_edits(self) -> None:
        self.ready()
        pending = self.call("create", "--id", KEY, data=RUN)
        self.assertNotIn(RUN["decisions"], pending["command"])
        self.call("verify", "--id", KEY, "--wait", "0", error="incomplete")
        self.call("create", "--id", KEY, data=RUN, error="incomplete")
        with ThreadPoolExecutor() as pool:
            verify = pool.submit(self.call, "verify", "--id", KEY, "--wait", "3")
            path = self.render_command(pending["command"])
            self.assertEqual(verify.result()["disposition"], "created")
        self.assertFalse((self.root / ("zstack-" + KEY)).exists())
        archived = path.parent / "Moved"
        archived.mkdir()
        moved = path.rename(archived / "Another name.md")
        retry = self.call("create", "--id", KEY, data=RUN)
        self.assertEqual(retry["disposition"], "already-present")
        self.assertIn("Another%20name.md", retry["link"])
        self.assertEqual(self.call("read", "--path", retry["path"]), self.call("read", "--id", KEY))
        self.call("create", "--id", KEY, data={**RUN, "title": "Other"}, error="another payload")
        shutil.copyfile(moved, path)
        self.call("read", "--id", KEY, error="Multiple")
        path.unlink()
        moved.write_text(moved.read_text() + "user annotation")
        self.call("create", "--id", KEY, data=RUN, error="edited")
        self.assertIn("user annotation", self.call("read", "--id", KEY)["content"])
        moved.write_text(moved.read_text().replace('"', ""))
        self.assertIn("zs_kind: run", self.call("read", "--id", KEY)["content"])

    def test_retry_and_read_reject_move_into_other_kind_folder(self) -> None:
        self.config.write_text(self.config.read_text().split("handoffs=")[0])
        self.invoke("apply")
        self.ready()
        pending = self.call("create", "--id", KEY, data=RUN)
        path = self.render_command(pending["command"])
        self.call("verify", "--id", KEY)
        moved = path.rename(self.vault / "Zstack/Handoffs" / path.name)
        for action in ("read", "verify", "create"):
            self.call(action, "--id", KEY, data=RUN, error="Wrong folder")
        self.assertTrue(moved.exists())
        self.assertFalse(path.exists())

    def test_project_note_required_when_configured_but_excluded_from_fixtures(self) -> None:
        with self.config.open("a") as config:
            config.write('project_note="Project A.md"\n')
        project = self.vault / "Project A.md"
        project.write_text("Project A")
        outputs = self.render()
        for path in outputs:
            self.assertNotIn("[[Project A]]", path.read_text())
        self.invoke("cleanup")
        self.ready()
        self.call("ready")
        project.unlink()
        self.call("ready", error="project_note")
        for action in ("preview", "apply", "doctor", "verify"):
            self.invoke(action, error="project_note")
        self.assertFalse(self.batch.exists())
        project.symlink_to(self.config)
        self.call("ready", error="symlink")

    def test_abandon_after_project_note_rename(self) -> None:
        with self.config.open("a") as config:
            config.write('project_note="Project A.md"\n')
        project = self.vault / "Project A.md"
        project.write_text("Project A")
        self.ready()
        pending = self.call("create", "--id", KEY, data=RUN)
        renamed = project.rename(self.vault / "Renamed.md")
        self.call("ready", error="project_note")
        request = self.root / ("zstack-" + KEY) / "request.json"
        original = request.read_bytes()
        request.write_text("{}")
        self.call("abandon", "--id", KEY, error="Request changed")
        request.write_bytes(original)
        output = self.vault / pending["path"]
        output.write_text("Partial render")
        self.call("abandon", "--id", KEY, error="note exists")
        self.assertTrue(request.exists())
        output.unlink()
        self.assertEqual(self.call("abandon", "--id", KEY)["disposition"], "abandoned")
        self.assertFalse(request.parent.exists())
        self.assertEqual(renamed.read_text(), "Project A")
        self.call("ready", error="project_note")

    def test_structure_links_and_inert_text(self) -> None:
        with self.config.open("a") as config:
            config.write('project_note="Project A.md"\n')
        (self.vault / "Project A.md").write_text("Project A")
        self.ready()
        for invalid in (
            {"title": "private payload", "file": "../bad"},
            {"kind": "unknown"},
            {"attention": 0},
            {"attention": False},
            {"evidence": ""},
            {"related": "../outside.md"},
        ):
            self.call("create", "--id", KEY, data={**RUN, **invalid}, error="Incomplete")
        bad = "<%* throw Error() %>\r\n![[Private]] C:\\notes\\test\n---"
        run = self.call("create", "--id", KEY, data={**RUN, "evidence": bad})
        path = self.render_command(run["command"])
        rendered = path.read_text()
        path.write_text(rendered.replace("&#91;", "[").replace("&#93;", "]"))
        self.call("verify", "--id", KEY, "--wait", "0", error="incomplete")
        path.write_text(rendered)
        self.call("verify", "--id", KEY)
        self.assertNotIn("<%", path.read_text())
        self.assertNotIn("[[Private]]", path.read_text())
        self.assertIn("[[Project A]]", path.read_text())
        handoff = self.call("create", "--id", "b" * 32, data={**HANDOFF, "related": run["path"]})
        note = self.render_command(handoff["command"])
        self.call("verify", "--id", "b" * 32)
        self.assertIn("[[" + run["path"][:-3] + "]]", note.read_text())

    def test_concurrent_writers_tamper_and_abandon(self) -> None:
        self.ready()
        with ThreadPoolExecutor() as pool:
            writers = [pool.submit(self.call, "create", "--id", KEY, data=RUN) for _ in range(2)]
        winners = [writer.result() for writer in writers if not writer.exception()]
        self.assertEqual(len(winners), 1)
        self.assertEqual(winners[0]["disposition"], "pending")
        self.assertIn("Incomplete", str(next(writer.exception() for writer in writers if writer.exception())))
        request = self.root / ("zstack-" + KEY) / "request.json"
        original = request.read_bytes()
        request.write_text("{}")
        self.call("abandon", "--id", KEY, error="Request changed")
        request.write_bytes(original)
        self.call("abandon", "--id", KEY)
        self.assertFalse(request.exists())
        self.call("create", "--id", KEY, data=RUN, error="abandoned")

    def test_different_same_named_checkout_and_explicit_worktree(self) -> None:
        self.ready()
        other = self.root / "sibling" / self.project.name
        other.mkdir(parents=True)
        other_vault = self.root / "other vault"
        shutil.copytree(self.vault, other_vault)
        with self.config.open("a") as stream:
            stream.write(
                f'[[workspace]]\nroot="{other}"\nvault="{other_vault}"\nproject="second"\nvault_id="2222222222222222"\n'
                'handoffs="Notes"\nreviews="Notes"\n'
            )
        self.project = other
        self.call("ready", error="mismatch")
        self.call("ready", live=other_vault, error="setup-obsidian verify")
        self.project = self.root / "linked"
        git = shutil.which("git")
        subprocess.run([git, "init", "-q", str(other)], check=True)
        subprocess.run(
            [git, "-C", str(other), "worktree", "add", "--orphan", "-b", "linked", str(self.project)],
            check=True,
            capture_output=True,
        )
        self.call("ready", error="exactly one")
        with self.config.open("a") as stream:
            stream.write(
                f'[[workspace]]\nroot="{self.project}"\nvault="{self.vault}"\nproject="test"\nvault_id="{VAULT_ID}"\nhandoffs="Notes"\nreviews="Notes"\n'
            )
        self.call("ready", error="setup-obsidian verify")
        self.ready()
        self.assertEqual(self.call("ready")["vault"], VAULT_ID)

    def test_linked_and_packaged_from_project_cwd(self) -> None:
        self.ready()
        repo = self.skill.parent.parent
        source = SKILL.parents[1]
        for name in (".codex-plugin/plugin.json", "LICENSE", "hooks/codex.json"):
            (repo / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, repo / name)
        shutil.copytree(source / "agents", repo / "agents")
        # Only index a fresh package fixture, never the workspace or vault.
        checkout = self.root / "package"
        checkout.mkdir()
        for name in ("skills", "hooks", "agents", ".codex-plugin"):
            shutil.copytree(repo / name, checkout / name, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copyfile(repo / "LICENSE", checkout / "LICENSE")
        track(checkout)
        staged = package(checkout)
        link = self.root / "linked"
        link.symlink_to(self.runtime.parents[1], target_is_directory=True)
        self.runtime = link / "scripts/runtime.py"
        result = self.call("create", "--id", KEY, data=RUN)
        self.render_command(result["command"])
        self.runtime = staged / "skills/obsidian/scripts/runtime.py"
        self.assertEqual(self.call("verify", "--id", KEY)["disposition"], "created")
        self.assertIn(RUN["title"], self.call("read", "--id", KEY)["content"])

    def test_scope_symlinks_and_incomplete_note(self) -> None:
        self.ready()
        (self.vault / "Notes" / "escape").symlink_to(self.root, target_is_directory=True)
        self.call("read", "--path", "Notes/escape/external.md", error="symlink")
        self.call("read", "--path", "Other/note.md", error="Outside")
        pending = self.call("create", "--id", KEY, data=RUN)
        path = self.render_command(pending["command"])
        path.write_text(path.read_text().split("## Evidence")[0])
        self.call("verify", "--id", KEY, "--wait", "0", error="incomplete")
        self.call("abandon", "--id", KEY, error="note exists")
