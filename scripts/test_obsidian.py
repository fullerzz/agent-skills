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
        if git := shutil.which("git"):
            (self.root / "git").symlink_to(git)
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

    def test_rerouting_preserves_pending_binding_and_completed_note_checks(self) -> None:
        self.ready()
        original = self.config.read_text()
        pending = self.call("create", "--id", KEY, data=RUN)
        path = self.render_command(pending["command"])
        changed = original.replace('handoffs="Notes"', 'handoffs="Handoffs"')
        self.config.write_text(changed)
        self.invoke("apply")
        self.ready()
        self.call("verify", "--id", KEY, error="binding changed")
        self.config.write_text(original)
        self.ready()
        self.call("verify", "--id", KEY)
        self.config.write_text(changed)
        self.ready()
        path.write_text(path.read_text() + "My edit")
        self.call("verify", "--id", KEY, error="edited")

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

    def link_project(self) -> Path:
        self.ready()
        key = self.call("ready")["project"]
        with self.config.open("a") as config:
            config.write(f'[project_notes]\n"{key}"="Project A.md"\n')
        project = self.vault / "Project A.md"
        project.write_text("Project A")
        return project

    def test_optional_link_is_project_scoped_and_excluded_from_setup(self) -> None:
        project = self.link_project()
        outputs = self.render()
        for path in outputs:
            self.assertNotIn("[[Project A]]", path.read_text())
        self.invoke("cleanup")
        self.ready()
        self.call("ready")
        project.unlink()
        self.call("ready", error="project_note")
        self.assertIn("Live verification passed", self.invoke("doctor"))
        project.symlink_to(self.config)
        self.call("ready", error="symlink")
        self.project = self.root / "other"
        self.project.mkdir()
        self.call("ready")
        pending = self.call("create", "--id", KEY, data=RUN)
        self.assertNotIn("[[Project A]]", self.render_command(pending["command"]).read_text())

    def test_abandon_after_project_note_rename(self) -> None:
        project = self.link_project()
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
        self.link_project()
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

    @unittest.skipUnless(shutil.which("git"), "Git required")
    def test_one_setup_for_clones_worktrees_and_distinct_same_named_projects(self) -> None:
        self.ready()
        original = self.config.read_bytes()
        receipt = self.batch.with_name("verified.json").read_bytes()
        git = shutil.which("git")
        checkout = self.project
        subprocess.run([git, "init", "-q", str(checkout)], check=True)
        local = self.call("ready")["project"]
        self.project = self.root / "linked"
        subprocess.run(
            [git, "-C", str(checkout), "worktree", "add", "--orphan", "-b", "linked", str(self.project)],
            check=True,
            capture_output=True,
        )
        self.project = self.project / "nested"
        self.project.mkdir()
        self.assertEqual(self.call("ready")["project"], local)
        subprocess.run(
            [git, "-C", str(checkout), "remote", "add", "origin", "git@example.org:org/parser.git"], check=True
        )
        first = self.call("ready")
        self.assertNotEqual(first["project"], local)
        self.assertTrue(first["project"].startswith("parser-"))
        pending = self.call("create", "--id", KEY, data=RUN)
        self.project = self.root / "sibling" / checkout.name
        self.project.mkdir(parents=True)
        subprocess.run([git, "init", "-q", str(self.project)], check=True)
        self.assertNotEqual(self.call("ready")["project"], local)

        def origin(url: str) -> None:
            subprocess.run([git, "-C", str(self.project), "config", "remote.origin.url", url], check=True)

        for url in (
            "https://example.org/fork/parser.git",
            "ssh://host/org/parser",
            "ssh://example.org:2222/org/parser",
        ):
            origin(url)
            self.assertNotEqual(self.call("ready")["project"], first["project"])
            self.call("verify", "--id", KEY, error="different project")
            self.call("abandon", "--id", KEY, error="different project")
            self.call("create", "--id", KEY, data=RUN, error="different project")
        origin("https://user:secret@EXAMPLE.ORG/org/parser.git?token=private")
        self.assertEqual(self.call("ready"), first)
        note = self.render_command(pending["command"])
        self.call("verify", "--id", KEY)
        self.assertIn(first["project"], note.read_text())
        for private in ("secret", "example.org", "private", str(self.root)):
            self.assertNotIn(private, note.read_text())
        self.project = checkout
        self.assertEqual(self.call("read", "--id", KEY)["verification"], "verified")
        origin("https://example.org/fork/parser")
        self.call("read", "--id", KEY, error="different project")
        self.call("create", "--id", "c" * 32, data={**HANDOFF, "review_id": KEY}, error="different project")
        self.assertEqual(receipt, self.batch.with_name("verified.json").read_bytes())
        self.assertEqual(original, self.config.read_bytes())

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
