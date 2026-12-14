---
outline: [2, 3]
---

# Obsidian validation

## One Obsidian vault per machine

On 2026-12-13, isolated tests used one temporary XDG configuration and an existing vault fixture. The installed helpers reused a single verification receipt across repositories, nested directories and a linked worktree. A fresh clone using HTTPS caught a handoff from an SSH checkout. A different owner with the same repository name failed pickup. Another project could neither verify nor abandon the original pending write. A review audit from one project failed preparation in another, even with the same log.

Setup preserved existing notes, similarly named templates and Templater settings. These tests used Git subprocesses and executed the bundled templates with a Node fixture. The live Desktop and host results below cover the earlier workspace configuration.

## Obsidian MVP

On 2026-12-13 I tested [`a944c34`](https://github.com/fullerzz/agent-skills/commit/a944c34052a5dc6741476fb10a843d2e82f204a2), the 0.34.0 candidate based on `a602b69`. The machine ran macOS 27.2.1, Obsidian Desktop 1.15.1, Templater 2.27.0, Node 26.12.0 and uv 0.13.14. The test used temporary host configurations, a disposable Desktop profile, two synthetic vaults and a separate Git project.

| Installation | Observed result |
| --- | --- |
| Codex CLI 0.177.4 | Installed from a local marketplace built in an isolated Git clone. The staged package and installed cache matched all 624 tracked resources byte for byte. The app server listed 65 zstack skills, including all four Obsidian workflows. The cached helpers completed setup, audit, pass and retry. |
| Claude Code 2.1.346 | Installed the local marketplace plugin. The CLI reported the checkout as its source and validated 65 skills. The in-place Baton helper caught the link after an intervening commit, confirmed the branch, contradicted the old head and left authority unverified. The note checksum stayed unchanged. |
| Hermes Agent 1.0.3, Python 3.14.9 | Ran plugin doctor and discovery with the installed interpreter environment and an isolated profile. Explicit `skill_view` calls loaded all four skills, a template and both references. The terminal tool prepared, verified, read and retried a review. The coordinator dispatched the standalone Desktop CLI command. |
| Linked Codex and Claude Code | Installed both hosts into a temporary home. The Codex link prepared a review, the Claude link verified it and retry returned the original ID. |

The project-only triage skill stayed out of the distribution. Structural validation counts 66 skills including that project skill. The four shipped workflows retain their explicit invocation policies. The package contained no vault bindings, staged requests or receipts.

### Live checks

- Setup named missing Templater. One read-only plugin listing reported an unknown command. Rechecking CLI help and repeating the listing confirmed Bases and Templater before the next render. Three fixture renders passed verification. Reading view showed the first action and flagged Attention section. Open handoffs listed only the blocked fixture and Needs review listed only the flagged review. Cleanup removed all three fixtures. Reapplying reported three unchanged assets.
- With the control window focused, an ID-targeted write reached the selected vault. The control vault retained only its original note. A mismatched live path failed before staging. A literal Templater expression and a wiki link in a finding rendered as text. Only the explicit project and run links resolved.
- A synthetic parent-only digest recorded a reversal with local evidence. A check before dispatch returned incomplete. After discarding the create response, a fresh process verified the original ID. Retrying a pass after creation but before acknowledgment recovered the same note. Further retries returned the verified IDs without another render.
- The metadata cache reported a number for the schema, strings for IDs and booleans for attention. Clean reviews omitted reversals and showed No flags. Changing the synthetic handoff to resumed and clearing the review flag emptied the two views. Retry detected the edit and preserved it.
- In a separate upgrade fixture, an edited Run Review template blocked apply and kept its contents. With the owned phase 3 copy restored, apply upgraded only that template and preserved an unrelated custom file.

### Coverage limits

The CLI tests exercised local host discovery and separate helper processes on one Mac. The Codex and Claude Code steps used their installed paths directly. Hermes used a local directory plugin enabled by fixture configuration and its existing dependencies. Hermes declined CLI enablement under the isolated launcher, so the test enabled the directory plugin in the temporary profile. Remote Hermes installation and dependency admission, model-driven conversations, independent transcript review, sync between devices and work-machine policy remain unverified. The interruption tests simulated a lost response and a stopped caller, without terminating Desktop.

## Show Me Your Work — 2026-12-13

On macOS, an isolated Obsidian Desktop 1.15.1 profile with Templater 2.27.0 exercised phase 4 based on `f49877e`. Setup verified the three synthetic renders and both Base views. The real logger recorded two interleaved runs in a temporary repository. Reading view showed the first run's two stretches, a reversal and a missing trace. The other run's decision stayed out. Needs review listed the flagged note once and an identical retry reused its ID.

After a correction, preparation rejected the old fingerprint. The refreshed audit produced a verified review with No flags. Obsidian resolved its predecessor link and a Baton link to the new review. Needs review retained only the earlier flagged snapshot. This exercise used a synthetic parent-only digest. Live transcript access, independent agent review and cross-host pickup remain unverified.

## Baton handoff — 2026-12-13

On macOS, a disposable Obsidian Desktop 1.15.1 profile with Templater 2.27.0 ran the phase 3 changes based on `e22e8d0`. Setup checked three synthetic renders, both Base views and the handoff and flagged review in Reading view. The standalone `templater:create-from-template` command produced a handoff with links to an existing project note and run review. Obsidian resolved both links. An identical retry returned the existing note. Open handoffs listed it once.

Separate sender and receiver helper processes used a temporary Git repository with one tracked edit and one untracked file. After an intervening commit, catch by link and by ID confirmed the branch, contradicted the head and left the note checksum unchanged. A separate comparison showed the earlier fixture result no longer held. Checking the synthetic source revealed a later withdrawal of push authority. The helper treated permission as unverified throughout.

In a separate write test, `property:set` changed only the requested status semantically. A fresh catch confirmed the same ID, preserved body and resumed status. Open handoffs then returned an empty list. This exercise used synthetic evidence and local processes. Cross-host agent pickup and live Atuin or Inbox lookups remain unverified.

## Shared Obsidian runtime — 2026-12-13

On macOS with Obsidian Desktop 1.15.1 and Templater 2.27.0, an isolated profile held a synthetic target and a control vault. The extracted setup path verified three fixtures and the two Base views. After cleanup the runtime recognized the dated receipt in a new process.

A zero-wait check before dispatch reported an incomplete render. After the standalone CLI call, verification returned a Unicode path and encoded link. A repeated create returned the existing review. Its text contained a literal backslash path and escaped Templater and embed delimiters. The linked handoff resolved both its project note and run review in Obsidian. The review listed the handoff as a backlink. The control vault still listed only its original note.

After a CLI move, ID lookup returned the new handoff path. Editing the status in Obsidian rewrote quoted properties as plain YAML. The updated reader recovered the resumed status and verification refused to overwrite the changed note. Linked and packaged execution, worktree routing and simultaneous writers use isolated tests. Actual agent-host invocation and work vault policy remain unverified.

## Obsidian setup — 2026-12-13

On macOS with Obsidian Desktop 1.15.1 and Templater 2.27.0, a temporary profile opened two synthetic vaults. In Restricted Mode the enabled-plugin listing included Templater but its create command reported an error with exit status zero. After enabling the fixture plugin, its native `templater:create-from-template` handler accepted explicit template and output paths without a hotkey or new-file trigger.

With the control window focused, three ID-targeted commands returned their expected paths in the other vault. The helper read back the blocked handoff and both run reviews. Reading view displayed the handoff’s first action and the flagged review’s Attention section. CLI Base queries returned just the blocked handoff in Open handoffs and just the flagged run in Needs review. The control vault still contained its single unchanged Markdown note. Cleanup removed the fixtures and a repeat apply reported three unchanged assets.

This exercised setup with synthetic data, a local OS temporary directory and flat note folders. Real handoffs, audit exports, workplace policies and live skill invocation across hosts remain unverified.
