---
name: show-me-your-work
description: "Keep an append-only decision trail for long-running work, audit evidence and hand back a verified Obsidian run review with Attention in chat. Use for /show-me-your-work, autonomous and multi-phase runs."
disable-model-invocation: true
---

# Show me your work

Keep one canonical local TSV. A completed handback also needs one verified [Obsidian run review](#hand-back-the-audited-run) of the audited snapshot.

## The format

A single TSV file, one row per decision. Cells stay single-line. Evidence is a pointer, not prose.

Copy `references/decision-log-template.tsv` (the header row) to start a clean log. Columns:

- **ts.** ISO8601 timestamp.
- **phase.** The phase or workstream.
- **decision.** What was chosen or done, one line.
- **why.** The reason in plain words. If a principle drove it, say it plainly, not as a jargon tag.
- **evidence.** A link or path that proves it: commit SHA, PR number, `file:line`, or an artifact, trace, or screenshot path. Never a paragraph.
- **result.** The outcome or predicate state: `tests green`, `reverted`, `pixel-diff 0`, `INCONCLUSIVE`, `open`.

An example, plain-spoken so a reviewer reads it at a glance.

```
ts	phase	decision	why	evidence	result
2026-05-24T09:02:00Z	frame	counted the work first, about 100 components and roughly 75 hours	wanted to know the size before starting a long run	commit 3a9f1c2	found 5 things to sort out before starting
2026-05-24T09:40:00Z	harness	took screenshots of the old version before changing anything	so we can compare old against new and catch any visual change	scripts/snapshot.sh, baseline/	saved 120 reference screenshots
2026-05-24T11:15:00Z	widget	moved the widget styles over without changing how it looks	keep the change small and the result identical	commit 7c21e0a, pixel-diff 0	looks identical, tests pass
2026-05-24T12:30:00Z	widget	threw out a helper's work because its screenshots were blank	checked the real files instead of trusting its summary	own unsuccessful change reverted	reverted, tightened the instructions for next time
```

## Logging a row

Write each entry the way you'd tell a teammate what you did. Plain words, concrete actions, no AI speak or abstract jargon (the **unslop** skill applies to log text too).

Resolve the loaded skill's real directory first and use its absolute quoted helper path, preserving target cwd. The invocation is `bash <absolute-skill-directory>/scripts/log.sh <logfile> <phase> <decision> <why> <evidence> <result>`. It stamps `ts`, writes the header on first use, strips stray tabs/newlines, and prefixes any cell starting with `=`, `+`, `-`, or `@` with a single quote. A bare `printf` appending a row works too, but mind those same bytes if cells come from generated or user-supplied text.

Log decision points and checkpoints, not every action: a fork chosen, a unit completed with its verification result, a pivot or revert with its trigger, a blocker surfaced, a gate fixed. For loop runs, one row per iteration. Skip the trivial and self-evident.

A run is one agent conversation, including its later turns and any summary of it. A pickup, a replacement agent, or a new chat starts a new run. When a run adds to a log that already has rows, its first row has phase `start`, and so does its first row after another run's `start` row. So a run that comes back to a log in a later turn first reads the log's last rows to see whether another run wrote since. A `start` row names the `ts` range of the rows before it that this run did not write, and its evidence names this run, such as its agent id. Use phase `start` for nothing else. Keep its evidence cell identical across all starts for the same run and distinct from other runs. Track the physical line of the first decision and each boundary locally. Timestamps can repeat.

## Where it lives

By default the log is a working artifact, not committed. Keep it at `decisions.tsv` in the work dir, or `.audit/<task-slug>.tsv` when several efforts run at once, and leave it out of git.

Commit it only when the user's request authorizes a commit and a reviewer needs the trail to trust the result. Task size alone does not authorize a commit.

## Rules

- Append-only. A wrong call gets a new row that supersedes it. Never edit or delete history.
- Prefer evidence produced by committed scripts over hand-made one-offs (the **encode-lessons-in-structure** principle skill).

## Audit the log against the transcript

Before auditing, [inspect the exact run](references/run-review.md#select-the-run) and retain its snapshot fingerprint. At the end of the run, before handing back, check the log told the truth. Follow [scoped session evidence](../z-mode/references/history.md). Read only this run's verified transcript or explicitly label a digest-based audit. Walk this run's rows against what actually happened. Each stretch of them begins at one of this run's `start` rows, or at the first row if this run created the log, and ends at the next `start` row of another run:

- Check that every row maps to a real decision or action.
- Check that each row's evidence resolves and shows what the row claims.
- A fork, pivot, or abandoned approach that shaped the work but isn't logged is a gap. Add it.

Correct the log, not the story. The audit never edits or removes a row, even an invented one. When a row records neither a real decision nor a real action, or its claim or evidence is wrong, add a row that supersedes it with what actually happened and a pointer that resolves. This audit does not check rows outside this run's stretches. If this run's own work shows one of them is wrong, supersede it like any wrong call.

## Independent review of the trail

Before handing back, use a fresh native read-only reviewer under the [native contract](../z-mode/references/native-hosts.md). Record the actual identity if exposed, without claiming provider diversity. If unavailable, label the audit parent-only. The reviewer reads the audit trail and available scoped session evidence, then flags what the user should pay attention to. Not a redo of the work, a scan for what's suboptimal or risky.

- Decisions logged with weak or absent evidence.
- Verification steps skipped or claimed without proof in the transcript.
- Choices that look risky in hindsight (premature, scope-creeping, papering over a symptom).
- Gaps the user would otherwise miss on a casual skim.

Every reply for a run that produced a trail ends with an "Attention" section. Lead with the reviewer's actual identity/model if exposed (otherwise `identity unavailable` or `parent-only`), then list each flag pointing to specific rows or moments. "No flags" is a valid value. The model name is not.

## Hand back the audited run

1. Finish the transcript or digest audit, append corrections and complete the independent review above, or label the coverage gap. Reinspect after any append. Reconcile changes with the audit and reviewer before preparing the note. Leave other runs’ decisions out. Keep the original log append-only.
2. The coordinator alone exports. Check that the user requested the vault review or existing authority covers this write to the selected vault. A request for local logging alone, an automatic stop or a read-only inspection grants no vault write. If unavailable, report **review pending** with the trail location and outstanding step. Never replace the review with a different export.
3. Follow [the run review procedure](references/run-review.md) to prepare and verify the note. Lead with unresolved flags, actual reviewer coverage, transcript or digest status, outcome and next action. Explain each choice, result and reversal with scoped evidence. Use only approved summaries. Do not copy raw transcript, credentials, private paths, session identifiers or tool output.
4. Return the local TSV path, verified review link and ID, or **review incomplete** with the failed step and recovery ID if available. Include the ID in an authorized [Baton pass](../baton/SKILL.md#pass). If pausing before completion, identify the local trail by safe reference and label the review pending. Never advertise pending work as verified.
5. End the chat reply with **Attention** even if export failed or was unauthorized. Match the reviewer and unresolved flags in the audit. Nothing in the note replaces this section.

## Reviewing the trail

Read top to bottom, follow the evidence pointers, spot-check. GitHub renders a committed TSV as a table. `column -s$'\t' -t decisions.tsv` renders it in a terminal.

## Composing this skill

Other skills route their audit trail here instead of inventing one. Reference it by name and let it own the format. Don't restate the columns.
