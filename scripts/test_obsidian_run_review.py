"""Exercise the real append-only logger, installed template, shared runtime and Baton."""

# ruff: noqa: S603 - Controlled binaries and data inside the disposable fixture.
import os
import shutil
import subprocess
import unittest

from test_obsidian import KEY, RUN, RuntimeFixture
from test_obsidian_baton import PASS
from test_setup_obsidian import SKILL


def decision(row: int, **overrides: object) -> dict:
    return {
        "rows": [row],
        "decision": "Check parser",
        "why": "Protect CSV imports",
        "evidence": "Fixture 7",
        "scope": "local",
        "result": "Passed",
        **overrides,
    }


@unittest.skipUnless(shutil.which("node") and shutil.which("bash"), "Node and Bash required")
class RunReviewTests(RuntimeFixture):
    def setUp(self) -> None:
        super().setUp()
        for name in ("show-me-your-work", "baton"):
            shutil.copytree(SKILL.parent / name, self.skill.parent / name)
        linked = self.root / "linked review"
        linked.symlink_to(self.skill.parent / "show-me-your-work", target_is_directory=True)
        self.helper = linked / "scripts/review.py"
        self.log = self.project / "private trail.tsv"
        self.selection = ["--first"]
        self.ready()
        # Give every real log.sh call the same clock value.
        clock = self.root / "date"
        clock.write_text("#!/bin/sh\necho 2026-01-02T03:04:05Z\n")
        clock.chmod(0o700)
        self.append()
        header = (linked / "references/decision-log-template.tsv").read_bytes()
        self.assertEqual(self.log.read_bytes().splitlines()[0], header.strip())

    def append(self, phase: str = "test", evidence: str = "local receipt") -> None:
        subprocess.run(
            [
                shutil.which("bash"),
                self.helper.with_name("log.sh"),
                self.log,
                phase,
                "private payload",
                "unpublished reason",
                evidence,
                "historical result",
            ],
            cwd=self.project,
            env={**os.environ, "PATH": str(self.root) + os.pathsep + os.environ["PATH"]},
            check=True,
        )

    def review(self, *args: str, data: dict | None = None, error: str = "") -> dict:
        return self.call("--log", str(self.log), *self.selection, *args, data=data, error=error, script=self.helper)

    def audit(self, *entries: dict) -> dict:
        return {
            "snapshot": self.review("inspect")["snapshot"],
            "title": "CSV import",
            "status": "complete",
            "reviewer": "parent-only",
            "basis": "digest",
            "outcome": "Recovered",
            "next": "None",
            "entries": list(entries),
        }

    def render_review(self, audit: dict) -> tuple:
        staged = self.review("prepare", data=audit)
        self.assertEqual(staged["disposition"], "pending")
        self.assertNotIn(audit["outcome"], staged["command"])
        note = self.render_command(staged["command"])
        verified = self.review("verify", "--id", staged["id"])
        self.assertEqual(verified["disposition"], "created")
        self.assertEqual(verified["path"], staged["path"])
        return note, verified

    def test_interleaved_duplicate_times_corrections_and_missing_evidence(self) -> None:
        self.append("start", "agent-B")
        self.append("foreign", "other secret")
        self.append("start", "agent-A")
        self.append("correction")
        self.append("rejected", "")
        self.append("start", "agent-B")
        self.append("foreign")
        self.append("start", "agent-A")
        self.append("correction")
        before = self.log.read_bytes()
        self.assertEqual(len({line.split(b"\t")[0] for line in before.splitlines()[1:]}), 1)
        self.selection = ["--start", "3"]
        self.assertEqual(self.review("inspect")["rows"], [4, 9])
        self.selection = ["--first", "--start", "10"]
        scope = self.review("inspect")
        self.assertEqual(scope["starts"], [2, 5, 10])
        self.assertEqual(scope["rows"], [2, 6, 7, 11])
        self.assertEqual(scope["missing"], [7])
        self.assertNotIn("private payload", str(scope))
        audit = self.audit(
            decision(2, result="Originally reported green"),
            decision(6, supersedes=2, result="Failed", reversal="Probe was stale"),
            decision(7, scope="missing", evidence="Trace lost", result="Rejected", reversal="Slower than baseline"),
            decision(11, supersedes=4, decision="Correct baseline", scope="shared", evidence="commit 123abcd"),
        )
        audit.update(reviewer="Reviewer A", basis="transcript", next="Recover trace")
        note, _ = self.render_review(audit)
        body = note.read_text()
        for text in (
            "zs_attention: true",
            "Row 7. Missing evidence",
            "Reviewer A. Transcript checked",
            "corrects row 2",
            "corrects row 4 from another run",
            "Protect CSV imports",
            "Probe was stale",
            "Slower than baseline",
            "Rejected",
            "Row 2 (local)",
            scope["source"],
        ):
            self.assertIn(text, body)
        for text in ("agent-A", "agent-B", "other secret", "private payload", "unpublished reason", str(self.root)):
            self.assertNotIn(text, body)
        headings = ["Attention", "Review coverage", "Outcome", "Next action", "Decisions", "Reversals", "Evidence"]
        self.assertEqual([line[3:] for line in body.splitlines() if line.startswith("## ")][:7], headings)
        self.assertEqual(self.log.read_bytes(), before)

    def test_review_snapshot_and_pending_series_are_project_scoped(self) -> None:
        sender = self.project
        audit = self.audit(decision(2))
        pending = self.review("prepare", data=audit)
        self.project = self.root / "other" / sender.name
        self.project.mkdir(parents=True)
        self.review("prepare", data=audit, error="project or selection changed")
        self.review("verify", "--id", pending["id"], error="selection")
        self.review("release", "--id", pending["id"], error="selection")
        _, second = self.render_review(self.audit(decision(2)))
        self.assertNotEqual(second["id"], pending["id"])
        self.project = sender
        self.render_command(pending["command"])
        self.review("verify", "--id", pending["id"])
        self.assertEqual(self.review("prepare", data=audit)["id"], pending["id"])

    def test_completed_review_survives_handoff_rerouting(self) -> None:
        audit = self.audit(decision(2))
        note, first = self.render_review(audit)
        original = note.read_bytes()
        self.config.write_text(self.config.read_text().replace('handoffs="Notes"', 'handoffs="Handoffs"'))
        self.invoke("apply")
        self.review("prepare", data=audit, error="setup-obsidian verify")
        self.ready()
        self.assertEqual(self.review("verify", "--id", first["id"])["disposition"], "already-present")
        self.assertEqual(self.review("prepare", data=audit)["id"], first["id"])
        self.assertEqual(list(note.parent.iterdir()), [note])
        self.append()
        successor, _ = self.render_review(self.audit(decision(2), decision(3)))
        self.assertIn("[[" + first["path"][:-3] + "]]", successor.read_text())
        self.assertEqual(note.read_bytes(), original)

    def test_clean_review_retry_later_turn_and_baton(self) -> None:
        audit = self.audit(decision(2))
        note, first = self.render_review(audit)
        original = note.read_text()
        for text in ("No flags", "parent-only. Digest only", "zs_attention: false"):
            self.assertIn(text, original)
        self.assertNotIn("## Reversals", original)
        self.assertEqual(self.review("prepare", data=audit)["id"], first["id"])
        self.append("start", "agent-B")
        self.append("foreign")
        self.review("prepare", data=audit, error="changed")
        self.review("verify", "--id", first["id"], error="log changed")
        retry = self.review("prepare", data=self.audit(decision(2)))
        self.assertEqual(retry["disposition"], "already-present")
        self.assertEqual(retry["id"], first["id"])
        self.assertEqual(self.review("verify", "--id", first["id"])["id"], first["id"])
        self.append("start", "agent-A")
        self.append()
        self.selection += ["--start", "5"]
        later = self.audit(decision(2), decision(6, flag="Retest encoding"))
        new, second = self.render_review(later)
        self.assertNotEqual(first["id"], second["id"])
        self.assertIn("[[" + first["path"][:-3] + "]]", new.read_text())
        self.assertIn(first["id"], new.read_text())
        self.assertEqual(note.read_text(), original)
        self.assertEqual(len(list(note.parent.iterdir())), 2)
        baton = self.skill.parent / "baton/scripts/baton.py"
        pending = self.call("pass", "--id", KEY, script=baton, data={**PASS, "review_id": second["id"]})
        handoff = self.render_command(pending["command"])
        self.call("verify", "--id", KEY)
        self.assertIn("[[" + second["path"][:-3] + "]]", handoff.read_text())
        self.assertIn(second["id"], handoff.read_text())

    def test_late_append_pending_retry_and_changed_findings(self) -> None:
        audit = self.audit(decision(2))
        staged = self.review("prepare", data=audit)
        self.review("prepare", data=audit, error="pending review")
        self.review("verify", "--id", staged["id"], "--wait", "0", error="incomplete")
        self.render_command(staged["command"])
        self.append()
        self.review("verify", "--id", staged["id"], error="log changed")
        note, newer = self.render_review(self.audit(decision(2), decision(3)))
        self.assertIn(staged["id"], note.read_text())
        changed = self.audit(decision(2), decision(3, flag="Weak claim"))
        updated, _ = self.render_review(changed)
        self.assertIn(newer["id"], updated.read_text())
        self.assertIn("Weak claim", updated.read_text())
        updated.write_text(updated.read_text() + "my annotation")
        self.review("prepare", data=changed, error="edited")

    def test_predecessor_edits_block_successors_and_retries(self) -> None:
        note, first = self.render_review(self.audit(decision(2, flag="Check receipt")))
        original = note.read_text()
        edited = original.replace("Check receipt", "Receipt missing")
        self.assertNotEqual(original, edited)
        self.append()
        audit = self.audit(decision(2), decision(3))
        note.write_text(edited)
        self.review("prepare", data=audit, error="edited")
        self.assertEqual(note.read_text(), edited)
        note.write_text(original)
        staged = self.review("prepare", data=audit)
        note.write_text(edited)
        successor = self.render_command(staged["command"])
        self.review("verify", "--id", staged["id"], error="edited")
        self.assertEqual(self.call("read", "--id", staged["id"])["verification"], "unfinished")
        self.assertEqual(note.read_text(), edited)
        note.write_text(original)
        self.review("verify", "--id", staged["id"])
        self.assertIn(first["id"], successor.read_text())
        note.write_text(edited)
        self.review("prepare", data=audit, error="edited")
        self.assertEqual(note.read_text(), edited)

    def test_release_only_interrupted_preparation_before_runtime_reservation(self) -> None:
        staged = self.review("prepare", data=self.audit(decision(2)))
        key = staged["id"]
        self.append()
        self.review("release", "--id", key, error="operation")
        # Reconstruct the narrow window between reserving the series and the runtime ID.
        (self.batch.parent / "operations" / f"{key}.json").unlink()
        self.review("release", "--id", key, error="request")
        shutil.rmtree(self.root / ("zstack-" + key))
        self.review("release", "--id", KEY, error="pending")
        audit = self.audit(decision(2), decision(3))
        self.review("prepare", data=audit, error=key)
        self.assertEqual(self.review("release", "--id", key)["disposition"], "released")
        _, verified = self.render_review(audit)
        self.assertNotEqual(verified["id"], key)

    def test_only_baton_can_reference_a_review_without_a_local_receipt(self) -> None:
        _, first = self.render_review(self.audit(decision(2)))
        (self.batch.parent / "operations" / (first["id"] + ".json")).unlink()
        self.append()
        self.review("prepare", data=self.audit(decision(2), decision(3)), error="missing local receipt")
        baton = self.skill.parent / "baton/scripts/baton.py"
        pending = self.call("pass", "--id", KEY, script=baton, data={**PASS, "review_id": first["id"]})
        self.render_command(pending["command"])
        self.assertEqual(self.call("verify", "--id", KEY)["disposition"], "created")
        self.assertEqual(self.call("verify", "--id", KEY)["disposition"], "already-present")

    def test_empty_list_items_are_rejected_before_runtime_reservation(self) -> None:
        for field in ("decisions", "flags", "reversals", "evidence"):
            data = {**RUN, "trail": "Synthetic", field: "A\n  \nB"}
            self.call("create", "--id", KEY, data=data, error="Blank list item")
        self.assertEqual(self.call("create", "--id", KEY, data=RUN)["disposition"], "pending")

    def test_abandoned_request_and_invalid_inputs(self) -> None:
        self.append("start", "agent-B")
        self.append("foreign")
        for entries in (
            [],
            [decision(4)],
            [decision(2), decision(2)],
            [decision(2, supersedes=4)],
            [decision(2, scope="invalid")],
            [decision(2, evidence="/Users/private/file")],
            [decision(2, evidence="--session-id=sample-session")],
            [decision(2, result="--session-id sample-session")],
        ):
            self.review("prepare", data=self.audit(*entries), error="Incomplete")
        audit = self.audit(decision(2))
        first = self.review("prepare", data=audit)
        self.call("abandon", "--id", first["id"])
        _, verified = self.render_review(audit)
        self.assertNotEqual(verified["id"], first["id"])
        with self.log.open("ab") as stream:
            stream.write(b"2026-01-02T03:04:05Z\ttest\tpartial")
        before = self.log.read_bytes()
        self.review("inspect", error="Incomplete trailing row")
        self.review("prepare", data=audit, error="Incomplete trailing row")
        self.assertEqual(before, self.log.read_bytes())

    def test_wrong_boundary_malformed_row_and_rewritten_history(self) -> None:
        self.selection = []
        self.review("inspect", error="Identify")
        self.selection = ["--start", "2"]
        self.review("inspect", error="start row")
        self.selection = ["--first"]
        self.render_review(self.audit(decision(2)))
        self.log.write_text(self.log.read_text().replace("test", "edited"))
        self.review("prepare", data=self.audit(decision(2)), error="history changed")
        with self.log.open("a") as stream:
            stream.write("broken\tshort\n")
        self.review("inspect", error="Malformed row")
