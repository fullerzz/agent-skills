"""Run setup and both installed templates against disposable local fixtures."""

# ruff: noqa: S603 - Only the fixture CLI, the helper and Node run in temporary directories.

import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills/setup-obsidian"
VAULT_ID = "1234567890abcdef"
RENDER = """
const fs = require("node:fs");
const [template, file, vault] = process.argv.slice(1);
const source = fs.readFileSync(template, "utf8").trim();
const target_file = {path: file, basename: require("path").basename(file, ".md")};
const tp = {config:{target_file}, app:{appId:vault, vault:{
    adapter:{getBasePath:()=>process.cwd()},
    getAbstractFileByPath:name=>fs.existsSync(name)?{extension:"md"}:null
}}};
const execute = new Function("tp","require","let tR='';\\n"+source.slice(3,-2)+"\\nreturn tR;");
fs.writeFileSync(file,execute(tp,require),{flag:"wx"});
"""


class ObsidianFixture(unittest.TestCase):
    vault_id = VAULT_ID

    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.vault = self.root / "Test Vault"
        self.settings = self.vault / ".obsidian"
        self.plugin = self.settings / "plugins/templater-obsidian"
        self.plugin.mkdir(parents=True)
        (self.settings / "core-plugins.json").write_text('{"bases": true}')
        (self.settings / "community-plugins.json").write_text('["templater-obsidian"]')
        (self.plugin / "data.json").write_text('{"templates_folder":"My Templates"}')
        self.templates = self.vault / "My Templates"
        self.templates.mkdir()
        self.baton = self.templates / "zstack/Baton.md"
        self.base = self.vault / "Zstack/Zstack.base"
        self.project = self.root / "project"
        self.project.mkdir()
        self.config = self.root / "config/zstack/obsidian.toml"
        self.config.parent.mkdir(parents=True)
        self.config.write_text(
            f'[vault]\npath="{self.vault}"\nid="{self.vault_id}"\nhandoffs="Notes"\nreviews="Notes"\n'
        )
        self.cli = self.root / "obsidian"
        self.cli.write_text("#!/bin/sh\necho 'Error: Vault not found'\n")
        self.cli.chmod(0o700)
        self.env = {**os.environ, "PATH": str(self.root), "TMPDIR": str(self.root)}
        self.env["XDG_CONFIG_HOME"] = str(self.config.parent.parent)
        self.skill = self.install_skills() / "setup-obsidian"

    @property
    def batch(self) -> Path:
        return self.config.parent / f"obsidian-{self.vault_id}/verification.json"

    def install_skills(self) -> Path:
        shutil.copytree(SKILL.parent / "obsidian", self.root / "skills/obsidian")
        shutil.copytree(SKILL, self.root / "skills/setup-obsidian")
        return self.root / "skills"

    def invoke(self, action: str, *options: str, error: str = "", live: str | None = None) -> str:
        args = [sys.executable, str(self.skill / "scripts/setup.py"), action, *options]
        if action not in ("preview", "doctor"):
            args.extend(["--live-path", str(self.vault) if live is None else live])
        result = subprocess.run(args, cwd=self.project, env=self.env, capture_output=True, text=True, check=False)
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def render(self) -> list[Path]:
        commands = self.invoke("verify").splitlines()
        outputs = [self.render_command(line) for line in commands if line.startswith("obsidian ")]
        self.assertEqual(len(outputs), 3)
        self.assertIn("Missing receipt.", outputs[1].read_text())
        self.assertIn("No flags", outputs[2].read_text())
        return outputs

    def render_command(self, line: str) -> Path:
        _, vault, command, template, output = shlex.split(line)
        self.assertEqual((vault, command), ("vault=" + self.vault_id, "templater:create-from-template"))
        name = output.removeprefix("file=")
        args = [shutil.which("node"), "-e", RENDER, template.removeprefix("template="), name]
        bad = subprocess.run([*args, "wrong"], cwd=self.vault, env=self.env, capture_output=True, check=False)
        self.assertIn(b"Invalid or expired", bad.stderr)
        subprocess.run([*args, self.vault_id], cwd=self.vault, env=self.env, check=True)
        return self.vault / name


class SetupObsidianTests(ObsidianFixture):
    def test_preview_new_binding_with_and_without_existing_config(self) -> None:
        proposal = self.project / "draft.toml"
        self.config.rename(proposal)
        self.assertEqual(self.invoke("preview", "--proposal", str(proposal)).count("create:"), 3)
        self.assertFalse(self.config.exists())
        self.assertFalse(self.base.exists())
        self.config.write_text("[[workspace]]\n")
        self.invoke("preview", "--proposal", str(proposal))
        self.assertEqual(self.config.read_text(), "[[workspace]]\n")
        self.config.write_text(proposal.read_text())
        self.invoke("apply")
        other = proposal.read_text().replace(self.vault_id, "2" * 16)
        self.config.write_text(other)
        source = self.skill / "templates/Baton.md"
        source.write_text(source.read_text() + "\n")
        self.assertIn("upgrade:", self.invoke("preview", "--proposal", str(proposal)))
        self.baton.write_text("custom")
        self.assertIn("conflict:", self.invoke("preview", "--proposal", str(proposal), error="conflicting"))
        self.assertEqual(self.baton.read_text(), "custom")
        self.assertEqual(self.config.read_text(), other)

    def test_default_layout_coexists_with_existing_vault(self) -> None:
        self.config.write_text(self.config.read_text().split("handoffs=")[0])
        notes = self.vault / "Notes"
        notes.mkdir()
        existing = [notes / "Journal.md", self.templates / "Baton.md", self.templates / "Run Review.md"]
        for path in existing:
            path.write_text("My original")
        settings = (self.plugin / "data.json").read_bytes()
        self.invoke("apply")
        for folder in ("Zstack/Handoffs", "Zstack/Run Reviews"):
            self.assertTrue((self.vault / folder).is_dir())
        self.assertTrue(self.base.is_file())
        self.assertTrue(self.baton.is_file())
        self.assertEqual((self.plugin / "data.json").read_bytes(), settings)
        for path in existing:
            self.assertEqual(path.read_text(), "My original")

    def test_preview_apply_repeat_and_upgrade(self) -> None:
        self.assertEqual(self.invoke("preview").count("create:"), 3)
        self.assertFalse(self.base.exists())
        self.invoke("apply")
        self.invoke("doctor")
        before = self.baton.stat().st_ino
        self.assertEqual(self.invoke("apply").count("unchanged:"), 3)
        self.assertEqual(before, self.baton.stat().st_ino)
        source = self.skill / "templates/Baton.md"
        source.write_text(source.read_text() + "\n")
        self.assertIn("upgrade:", self.invoke("apply"))
        self.assertNotEqual(before, self.baton.stat().st_ino)
        self.baton.write_text("my edits")
        self.base.unlink()
        self.invoke("apply", error="conflicting")
        self.assertFalse(self.base.exists())
        self.assertEqual(self.baton.read_text(), "my edits")

    def test_reject_legacy_or_ambiguous_config_wrong_vault_and_cli_error_with_success_status(self) -> None:
        output = subprocess.check_output([self.cli], text=True)
        self.invoke("apply", live=output.strip(), error="mismatch")
        self.invoke("apply", live=str(self.project), error="mismatch")
        valid = self.config.read_text()
        for config, error in (
            ("[[workspace]]\n", "migrate"),
            (valid + "[[workspace]]\n", "migrate"),
            (valid.replace("[vault]", "[[vault]]"), "one [vault]"),
            (valid + 'project="my-project"\n', "fields"),
            ("", "one [vault]"),
        ):
            self.config.write_text(config)
            self.invoke("apply", error=error)
        self.assertFalse(self.base.exists())

    def test_missing_dependencies(self) -> None:
        self.cli.unlink()
        self.invoke("doctor", error="official CLI")
        self.cli.touch(mode=0o700)
        (self.settings / "core-plugins.json").write_text('{"bases":false}')
        self.invoke("doctor", error="Bases")
        (self.settings / "core-plugins.json").write_text('{"bases":true}')
        (self.settings / "community-plugins.json").write_text("[]")
        self.invoke("doctor", error="Templater")

    def test_fresh_vault_names_the_next_setup_step_without_writing_settings(self) -> None:
        for path, message in (
            (self.settings / "core-plugins.json", "Bases"),
            (self.settings / "community-plugins.json", "Templater"),
            (self.plugin / "data.json", "Templater template folder"),
        ):
            original = path.read_bytes()
            path.unlink()
            self.invoke("doctor", error=message)
            self.assertFalse(path.exists())
            path.write_bytes(original)
        (self.plugin / "data.json").write_text("{}")
        self.invoke("apply", error="Templater template folder")
        self.assertFalse(self.base.exists())

    def test_no_traversal_or_symlink(self) -> None:
        self.templates.joinpath("zstack").symlink_to(self.project, target_is_directory=True)
        self.invoke("apply", error="symlink")
        with self.config.open("a") as stream:
            stream.write('bases="../escape"\n')
        self.invoke("apply", error="Invalid relative")
        self.assertFalse(self.base.exists())
        self.assertEqual(list(self.project.iterdir()), [])

    def test_interrupted_verification(self) -> None:
        self.invoke("apply")
        self.invoke("verify")
        self.invoke("verify", error="Unfinished")
        self.invoke("check", error="No such file")
        self.invoke("cleanup")
        self.assertFalse(self.batch.exists())
        self.assertFalse(list(self.root.glob("zstack-*")))

    def test_changed_temp_directory_retains_recoverable_batch(self) -> None:
        self.invoke("apply")
        self.invoke("verify")
        self.env["TMPDIR"] = str(self.project)
        for action in ("check", "cleanup"):
            self.invoke(action, error="staging root")
            self.assertTrue(self.batch.exists())
            self.assertEqual(len(list(self.root.glob("zstack-*/request.json"))), 3)
        self.env["TMPDIR"] = str(self.root)
        self.invoke("cleanup")
        self.assertFalse(list(self.root.glob("zstack-*")))

    @unittest.skipUnless(shutil.which("node"), "Node required for Templater fixture")
    def test_cleanup_checked_batch_with_legacy_empty_flags(self) -> None:
        self.invoke("apply")
        outputs = self.render()
        self.invoke("check")
        state = json.loads(self.batch.read_bytes())
        state["jobs"][2]["flags"] = ""
        self.batch.write_text(json.dumps(state))
        source = self.skill / "templates/request.js"
        source.write_text(source.read_text() + "\n// upgrade\n")
        self.invoke("apply")
        clean = outputs[2]
        original = clean.read_bytes()
        clean.write_bytes(original + b"\n")
        self.invoke("cleanup", error="Preserving edited")
        self.assertTrue(all(path.exists() for path in outputs))
        clean.write_bytes(original)
        self.invoke("cleanup")
        self.assertFalse(self.batch.exists())
        self.assertFalse(any(path.exists() for path in outputs))
        self.invoke("doctor")
        self.invoke("verify")
        self.invoke("cleanup")

    @unittest.skipUnless(shutil.which("node"), "Node required for Templater fixture")
    def test_installed_templates_and_safe_cleanup(self) -> None:
        self.invoke("apply")
        outputs = self.render()
        self.invoke("check")
        original = outputs[2].read_bytes()
        outputs[2].write_bytes(original + b"my annotation")
        self.invoke("cleanup", error="human edits")
        self.assertTrue(all(path.exists() for path in outputs))
        outputs[2].write_bytes(original)
        self.invoke("cleanup")
        self.assertFalse(any(path.exists() for path in outputs))
        self.assertTrue(self.baton.exists())

    @unittest.skipUnless(shutil.which("node"), "Node required for Templater fixture")
    def test_verification_requires_render_views_and_cleanup_for_current_binding(self) -> None:
        self.invoke("apply")
        self.assertIn("not verified", self.invoke("doctor"))
        handoff, review, clean = self.render()
        views = [
            "--open-handoff",
            str(handoff.relative_to(self.vault)),
            "--needs-review",
            str(review.relative_to(self.vault)),
        ]
        self.invoke("cleanup", *views, error="check first")
        self.invoke("check")
        self.invoke("cleanup", *views[:-1], str(clean.relative_to(self.vault)), error="Base results")
        self.invoke("doctor", error="pending verification")
        self.invoke("cleanup", *views)
        self.assertIn("Live verification passed", self.invoke("doctor"))
        original = self.config.read_text()
        self.config.write_text(original.replace('handoffs="Notes"', 'handoffs="My Templates"'))
        self.assertIn("not verified", self.invoke("doctor"))
        self.config.write_text(original)
        source = self.skill / "bases/Zstack.base"
        old_base = source.read_bytes()
        source.write_bytes(old_base + b"\n")
        self.invoke("apply")
        self.assertIn("not verified", self.invoke("doctor"))
        source.write_bytes(old_base)
        self.invoke("apply")
        self.invoke("verify")
        self.invoke("cleanup")
        self.assertIn("not verified", self.invoke("doctor"))
        self.render()
        self.invoke("check")
        self.invoke("cleanup")
        self.assertIn("not verified", self.invoke("doctor"))
