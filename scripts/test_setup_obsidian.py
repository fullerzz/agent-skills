"""Run setup and both installed templates against disposable local fixtures."""

# ruff: noqa: S603 - Only the fixture CLI, the helper and Node run in temporary directories.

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
const tp = {config:{target_file}, app:{appId:vault, vault:{adapter:{getBasePath:()=>process.cwd()}}}};
const execute = new Function("tp","require","let tR='';\\n"+source.slice(3,-2)+"\\nreturn tR;");
fs.writeFileSync(file,execute(tp,require),{flag:"wx"});
"""


class SetupObsidianTests(unittest.TestCase):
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
        self.config = self.root / "obsidian.toml"
        self.config.write_text(
            f'[[workspace]]\nroot="{self.project}"\nvault="{self.vault}"\n'
            f'vault_id="{VAULT_ID}"\nproject="test"\nhandoffs="Notes"\nreviews="Notes"\n'
        )
        self.cli = self.root / "obsidian"
        self.cli.write_text("#!/bin/sh\necho 'Error: Vault not found'\n")
        self.cli.chmod(0o700)
        self.env = {**os.environ, "PATH": str(self.root), "TMPDIR": str(self.root)}
        self.skill = self.root / "skill"
        shutil.copytree(SKILL, self.skill)
        self.batch = self.root / f"obsidian-{VAULT_ID}/verification.json"

    def invoke(self, action: str, *, error: str = "", live: str | None = None) -> str:
        args = [sys.executable, str(self.skill / "scripts/setup.py"), action, "--config", str(self.config)]
        if action not in ("preview", "doctor"):
            args.extend(["--live-path", str(self.vault) if live is None else live])
        result = subprocess.run(args, cwd=self.project, env=self.env, capture_output=True, text=True, check=False)
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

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

    def test_reject_ambiguous_workspace_wrong_vault_and_cli_error_with_success_status(self) -> None:
        output = subprocess.check_output([self.cli], text=True)
        self.invoke("apply", live=output.strip(), error="mismatch")
        self.invoke("apply", live=str(self.project), error="mismatch")
        self.config.write_text(self.config.read_text() * 2)
        self.invoke("apply", error="exactly one")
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

    @unittest.skipUnless(shutil.which("node"), "Node required for Templater fixture")
    def test_installed_templates_and_safe_cleanup(self) -> None:
        self.invoke("apply")
        commands = self.invoke("verify").splitlines()
        outputs = []
        for line in commands:
            if not line.startswith("obsidian "):
                continue
            _, vault, command, template, output = shlex.split(line)
            self.assertEqual((vault, command), ("vault=" + VAULT_ID, "templater:create-from-template"))
            name = output.removeprefix("file=")
            args = [shutil.which("node"), "-e", RENDER, template.removeprefix("template="), name]
            bad = subprocess.run([*args, "wrong"], cwd=self.vault, env=self.env, capture_output=True, check=False)
            self.assertIn(b"Invalid or expired", bad.stderr)
            subprocess.run([*args, VAULT_ID], cwd=self.vault, env=self.env, check=True)
            outputs.append(self.vault / name)
        self.assertEqual(len(outputs), 3)
        self.assertIn("Missing receipt.", outputs[1].read_text())
        self.assertIn("No flags", outputs[2].read_text())
        self.invoke("check")
        original = outputs[2].read_bytes()
        outputs[2].write_bytes(original + b"my annotation")
        self.invoke("cleanup", error="human edits")
        self.assertTrue(all(path.exists() for path in outputs))
        outputs[2].write_bytes(original)
        self.invoke("cleanup")
        self.assertFalse(any(path.exists() for path in outputs))
        self.assertTrue(self.baton.exists())
