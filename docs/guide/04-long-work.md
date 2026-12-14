# Long work and conventions

## Run long work

Give [autonomous-run](../../skills/z-mode/playbooks/autonomous-run.md) a checkable predicate, scope, and budget. It works while the session is alive.

::: info No replacement daemon
Native background or scheduling features can be used when verified and requested; this library supplies no replacement daemon.
:::

A program that outlives any single agent, such as a multi-day migration across many PRs and workers, goes to [figure-it-out](../../skills/figure-it-out/SKILL.md). It designs a scoped workflow for that program. The workflow uses native execution by default or [Herdr when selected explicitly or automatically by z-mode in a verified live hc terminal](herdr.md). [show-me-your-work](../../skills/show-me-your-work/SKILL.md) keeps an append-only TSV trail.

## Review a run in Obsidian

Complete [setup-obsidian](../reference/workflow-skills.md#setup-obsidian) first. For older templates, [settle pending requests](../../skills/setup-obsidian/SKILL.md#apply) with the previous runtime, then apply and verify the upgrade.

Ask [Show Me Your Work](../reference/workflow-skills.md#show-me-your-work) to keep the decision trail and save the audited run review in the selected vault. The TSV remains the append-only source. The review opens with Attention, who reviewed the trail, whether the transcript was available, the outcome and the next action. Follow the numbered decisions back to the local log for the evidence and the reasons behind reversals.

The coordinator returns a verified link and ID, then ends the chat reply with Attention. An unchanged retry reuses the note. Later findings or decisions produce a linked successor. Baton can link the verified review by ID. A pause before audit completion references the local trail and marks the review pending. Local logging alone grants no vault write.

Needs review lists each snapshot with unresolved flags at the time of its audit. A clean follow-up leaves the earlier flagged note in that view. Check its backlinks for a later review.

### Continue in another host

1. In the sending checkout, ask Show Me Your Work to audit the trail and save the review. Give Baton the verified review ID when requesting a pass.
2. In a fresh session, confirm that the receiving machine uses the same vault and that both checkouts report the same automatic project key. Run setup once on the receiving machine if necessary. If the machines assign different local IDs to the same synced vault, give [Baton catch](../../skills/baton/SKILL.md#catch) the verified handoff ID. The sender’s link works only when the vault ID and note path match. Stop if the destination is uncertain.
3. Compare the current head and local changes with the handoff. Recheck evidence and permissions at the source. A receipt may exist only on the sender. Return there for [recovery](./01-setup.md#obsidian-recovery) if a write is uncertain.

See the [host verification matrix](../archive/obsidian-validation.md#obsidian-mvp) for the tested installation paths and remaining gaps.

## Earn trust before unattended work

Before leaving a repeated workflow running:

- Do the task once yourself or watch an agent complete it, so the success condition is concrete.
- Give the agent the tools and signals needed to verify it: the app harness, logs, profiler, or stored state.
- Require evidence at every stage and let a failed check stop the run.
- Inspect a few run records and turn repeated failures into tools or automated checks.

Until those checks hold, supervise the run. Give unattended work an isolated write scope, an explicit action budget, a checkable finish condition, a decision log, and a stop condition. Stepping away grants no extra commit, publication, or merge authority. Requested native scheduling still needs verified host support; this library does not keep a terminated session alive.

## Catch up in the current chat

Invoke [ketchup](../../skills/ketchup/SKILL.md) when you return to an active conversation. Use `$ketchup` for linked Codex skills; for the native Codex plugin, select `zstack:ketchup` through the skill picker. Use `/zstack:ketchup` in the Claude Code plugin, or load `zstack:ketchup` with Hermes `skill_view`.

It reports what changed since your last message in plain language, checking relevant live status where available. It aims for about 150 words but expands to preserve every unresolved decision, material risk, and evidence gap. Each decision includes options and tradeoffs, a recommendation, prerequisites or irreversible effects, and the result of no answer, or explicitly says it is unknown. Report an unasked irreversible step waiting on the user without inventing a no-answer consequence. Earlier decisions still waiting on you remain included. Visuals are optional and use existing evidence only when they clarify status or a decision better than prose.

Catch-up stays read-only, composing comparisons in chat from existing evidence without writing files or launching apps. It reports missing captures and unknown values instead of inventing visuals. It reports remaining agent work without resuming it; unavailable history or status remains a gap. Use [recall](../../skills/recall/SKILL.md) for context across sessions and [session-pickup](../../skills/z-mode/playbooks/session-pickup.md) to resume a specific prior session.

## Save a handoff

Run [setup-obsidian](../reference/workflow-skills.md#setup-obsidian) once per machine. Before upgrading, [reconcile pending requests](../../skills/setup-obsidian/SKILL.md#apply) with the previous version. Then preview, apply and verify the updated Baton template. Then invoke [Baton](../reference/workflow-skills.md#baton) at a safe stopping point.

::: code-group

```text [Claude Code]
/zstack:baton pass
/zstack:baton catch <handoff link or ID>
```

```text [Codex linked install]
$baton pass
$baton catch <handoff link or ID>
```

:::

Pass returns a verified Obsidian link and ID. Start a fresh session in the destination checkout and use catch with that locator. On another machine, confirm successful verification from the sender before relying on a recovery ID. The note leads with the first action and records the goal, corrections, restrictions, Git state and evidence pointers. Catch checks the live checkout, PR and CI. Missing private evidence stays an explicit gap. If a grant changed after the handoff, the newer restriction governs. Read-only pickup leaves the note open.

[Pause safely](../../skills/z-mode/playbooks/pause-safely.md) preserves an operational record under `.agent-work/<slug>/`. A pause alone grants no vault write. Without a requested or previously authorized shared handoff, recovery stays local. Keep local files, source paths and worker bindings on the source machine. The note cannot transfer dirty work or restart processes. [Herdr pause and resume](herdr.md#turn-it-off-pause-or-resume) explains how to reconcile live workers.

If rendering fails, keep the ID and verify before retrying. Worker shutdown and the operational record remain necessary even when the handoff is incomplete. Older v1 cards remain readable. Never paste a transcript into the vault.

## Capture your working conventions

| Skill | Use it to |
| --- | --- |
| [automate-me](../../skills/automate-me/SKILL.md) | Draft a named personal mode from explicit preferences and requested scoped history. |
| [reflect](../../skills/reflect/SKILL.md) | Propose durable lessons and apply only approved changes. |
| [correct](../../skills/correct/SKILL.md) | Prevent repeated repository mistakes with architecture or automated checks, then maintain a rule-to-enforcement table. |

::: tip
These skills do not silently write memory or file external backlog.
:::

For a repeated mistake, name the failure rather than prescribing a new prose rule:

::: code-group

```text [Claude Code]
/correct agents keep adding config flags without registering them in the schema; keep fixes local
```

```text [Codex]
$correct agents keep adding config flags without registering them in the schema; keep fixes local
```

:::

The skill needs at least two independent incidents and proves that the chosen architecture or check prevents a real past mistake.

Keep one canonical skill source. Use linked installation, rebuild and refresh the native Codex plugin, or reload the in-place Claude Code plugin when that source changes. Preserve invocation policy, validate metadata and resources, and exercise behavior changes in isolated native sessions.
