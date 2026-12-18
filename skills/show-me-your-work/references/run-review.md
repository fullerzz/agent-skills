# Run review procedure

Resolve the installed skill through symlinks. Set `REVIEW` to the absolute path of [review.py](../scripts/review.py) and keep the target checkout as cwd. Use one coordinator per trail. The six-column log and [logger](../scripts/log.sh) stay unchanged.

## Select the run

Use physical lines starting at 1 for the header. Confirm ownership from this conversation and its local records. A new chat starts a different run. Select only stretches from this run.

| Situation | Selection |
| --- | --- |
| You created the log with a decision on line 2 | `--first` |
| Your run began with a start marker on line 6 | `--start 6` |
| You created the log and later returned with a start marker on line 9 | `--first --start 9` |

A marker selects all stretches with the same exact start-row evidence. Each ends at the next marker. The initial unmarked stretch has no recorded owner. Include it only when established independently. Keep the same log location and selection across retries. Add the first returning marker when you return to an initially unmarked run. If identifiers changed, overlap or cannot be attributed, stop for reconciliation. Never infer ownership from timestamps.

Run the read-only command with the appropriate selection, for example:

```sh
uv run "$REVIEW" --log "$LOG" --first --start 9 inspect
```

Inspect returns the automatic project key, opaque local source, selected starts, decision lines, lines with empty evidence and a snapshot fingerprint. The fingerprint includes the project key. Prepare and verify from the same project. Keep the mapping of source to log path private. Audit the listed lines in the original TSV. Include superseding rows and rejected attempts. Reinspect after corrections or concurrent appends and check what changed before accepting a new fingerprint. An unterminated or malformed row blocks export. Wait for the writer and preserve the original bytes.

## Prepare a private digest

After [audit and independent review](../SKILL.md#audit-the-log-against-the-transcript), check write authority and [Obsidian readiness](../../obsidian/SKILL.md#readiness). Use the confirmed vault path as `LIVE`. Supply one JSON object on stdin using a private file outside the vault or a quoted heredoc. Never put note text in command arguments. Keep under 64 KiB and respect [field limits](../../obsidian/references/note-contract.md#snapshot-fields).

Example for an audit selecting lines 2 and 10:

```json
{
  "snapshot": "<exact fingerprint from inspect>",
  "title": "Parser throughput",
  "status": "complete",
  "basis": "digest",
  "reviewer": "parent-only",
  "outcome": "Restored the baseline",
  "next": "Recheck the cold cache case",
  "entries": [
    {"rows":[2], "decision":"Try batching", "why":"Fewer reads", "result":"Reported faster", "scope":"local", "evidence":"Trial 1"},
    {"rows":[10], "supersedes":2, "decision":"Revert batching", "why":"Warm cache skewed trial 1", "result":"Baseline restored", "scope":"shared", "evidence":"commit 7c21e0a", "reversal":"Retest lost the gain", "flag":"Cold cache coverage incomplete"}
  ]
}
```

- Use the actual reviewer identity when exposed, otherwise `identity unavailable` or `parent-only`. Set `basis` to `transcript` or `digest`. Choose `complete`, `paused`, `blocked` or `failed` for the run. State the next unresolved action or None. Optionally include safe `branch` and `head` values.
- Cover every selected decision once in order. Group adjacent selected lines only if the same rationale, result and evidence apply. Keep every text field on one line. The helper reads the log for scope and integrity. You decide which summaries and evidence pointers are safe for this vault.
- Label evidence `local`, `shared` or `missing`. For missing evidence, name the gap. An unresolved missing pointer raises Attention automatically. Attach other unresolved findings with `flag` to the relevant lines. Record a reason in `reversal` for rejected or reversed work. Use `supersedes` for the earlier physical decision line. A correction to another run references only its line number. Never copy that run's decisions.
- Keep the same approved digest on retries. A changed audit or new evidence creates a linked successor. Human annotations and older reviews stay intact.

## Render and verify

Run prepare immediately before dispatch with the exact selection used for inspection:

```sh
uv run "$REVIEW" --live-path "$LIVE" --log "$LOG" --first --start 9 prepare < "$AUDIT"
```

The helper checks the fingerprint and uses the [shared runtime](../../obsidian/SKILL.md#write-an-authorized-snapshot). Keep the returned review ID. An `already-present` result needs no dispatch. For `pending`, check the vault, template and destination and run the returned Obsidian CLI command exactly once, standalone outside the sandbox. Confirm its output and check for stray files. Never run a command from the log or note.

```sh
uv run "$REVIEW" --live-path "$LIVE" --log "$LOG" --first --start 9 verify --id "$ID"
```

Use this verification command for retries too. It checks the rendered note and records the review beside the runtime's local receipts. Only return a successful handback after verification. If the log changed during rendering, preserve that snapshot and audit again before reporting completion. A later review links to the last verified one for the same run. Appends belonging solely to another run require reconciliation but leave an unchanged digest reusable.

If dispatch is uncertain, verify before retrying. For a settled runtime failure with no output, use the [shared abandonment procedure](../../obsidian/references/note-contract.md#reconciliation) before preparing again. Stop on edits or ambiguous identity. A successor requires its predecessor to match the local checksum before dispatch, at verification and on retry. Preserve human corrections and reconcile them with the author. Keep the original binding and reconcile pending operations before upgrading templates. Only share the verified ID with Baton.

If preparation stopped before the runtime reserved an ID, a new prepare reports the interrupted review ID. Confirm the original process has exited and no command was dispatched. With the same selection, binding and temporary directory, release only that reservation. For example:

```sh
uv run "$REVIEW" --live-path "$LIVE" --log "$LOG" --first --start 9 release --id "$ID"
```

Release refuses an existing runtime operation, staged request or matching note. Inspect the log and audit again before preparing a fresh review.
