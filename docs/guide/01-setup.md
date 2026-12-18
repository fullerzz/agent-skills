# Install and route work

## First-time setup

Install Git, [uv](https://docs.astral.sh/uv/), and the host you intend to use: Codex, Claude Code, or Hermes Agent. Use mise or brew for missing tools. The installer requires Python 3.14+; `uv run` resolves that version and its inline Rich dependency. Node.js 22.18+ (23.6+ on the 23 line) is needed for repository integration tests, whose statechart suites are TypeScript; Node.js 20+ builds the documentation site. The bundled plan validator, worktree audit, and PR watcher use uv-managed Python 3.12+ and the standard library. Session hooks use the standard library on Python 3.11+: Codex and Claude Code launch them through uv with its default Python, and Hermes loads them in its own interpreter.

Clone the library to a stable location, then run all installer commands from that checkout:

```sh
git clone https://github.com/fullerzz/agent-skills.git "$HOME/Code/agent-skills"
cd "$HOME/Code/agent-skills"
```

Linked installations and the Claude Code plugin refer back to this checkout. The native Codex plugin uses a cached package, with this checkout supplying local marketplace updates.

## Obsidian

After installing the host, open the selected vault in Obsidian Desktop. Enable the [official CLI](https://help.obsidian.md/cli), [Bases](https://help.obsidian.md/bases) and [Templater](https://silentvoid13.github.io/Templater/settings.html). Configure a template folder. The tested combination is Desktop 1.15.1 with Templater 2.27.0 on macOS. Setup expects the standard `.obsidian` configuration directory and the global Templater new-file trigger off. Review conflicts before changing existing automation.

Invoke [setup-obsidian](../../skills/setup-obsidian/SKILL.md) once per machine. Select one existing vault for all hosts and projects. The machine configuration lives in `~/.config/zstack/obsidian.toml` or under `XDG_CONFIG_HOME`. Its minimal form is

```toml
[vault]
id = "0123456789abcdef"
path = "/absolute/path/to/existing/vault"
```

1. Preview the proposed configuration with `preview --proposal`. Check the vault ID and live path, especially on a machine with multiple vaults open.
2. Save the approved file and run `apply`. By default handoffs and reviews go in `Zstack/Handoffs` and `Zstack/Run Reviews`. Setup adds `Zstack/Zstack.base` and two templates in the existing Templater folder’s `zstack/` subfolder. It leaves existing notes and plugin settings alone. Reapply repairs missing assets and upgrades unchanged managed copies. Resolve edits before replacing customized files.
3. Run `doctor` to check for drift, then `verify` to render three disposable notes. Check both Base views and supply the observed fixture paths at cleanup. Plain cleanup leaves setup incomplete. Doctor reports the verification date shared across all projects.

In any checkout, `zstack:obsidian` reports the [automatic project key](../../skills/obsidian/references/note-contract.md#project-identity). Clones with the same standard network origin share a key, including SSH and HTTPS variants. Worktrees share their repository’s identity even without an origin. Outside Git, work from the same directory. No project registration is needed.

If you used the earlier `[[workspace]]` format, [migrate the configuration](../../skills/setup-obsidian/SKILL.md#migrate-workspace-configurations) before using this version. Save a backup and verify the chosen vault once. Existing notes retain their original project labels.

Before an upgrade, [reconcile pending operations](../../skills/setup-obsidian/SKILL.md#apply) with the previous version. Then apply the updated templates and verify them again. Z-mode checks readiness at the start of work. For a direct operation, select [zstack:obsidian](../reference/workflow-skills.md#obsidian) to distinguish the shared skill from other Obsidian plugins. It can create requested snapshots and read an exact ID or path. No session hook reads or creates notes.

### Obsidian recovery

| Symptom | Next step |
| --- | --- |
| Missing CLI or wrong vault | Enable the CLI in Desktop, reopen your terminal and run `obsidian help`. Check `obsidian vault="<id>" vault info=path` against the machine configuration. Stop on a mismatch. |
| Bases or Templater unavailable | Open the target vault, enable Bases and check community plugin trust. Enable Templater, select an existing template folder and check `obsidian vault="<id>" help templater:create-from-template` for both file and template arguments. Run each CLI command separately. |
| Managed file missing or changed | Preview again. Run `apply` to repair missing files and upgrade unchanged owned assets. Back up edits and compare them with the bundled version before choosing what to restore. Reverify after repair. |
| Render timed out | Retain the ID, binding and temporary directory. Inspect the destination and verify the same ID before any retry. Never repeat the create command. |

For an interrupted run review, use [review verification](../../skills/show-me-your-work/references/run-review.md#render-and-verify) so its local history advances. For a Baton pass, use [runtime verification](../../skills/obsidian/references/note-contract.md#reconciliation). Preserve partial files and human edits. Abandon an operation only after confirming that no writer or output remains. For an interrupted setup batch, follow [setup cleanup](../../skills/setup-obsidian/SKILL.md#verify).

### Obsidian removal

Uninstalling a host leaves the vault intact. To retire the machine configuration, settle outstanding requests first. Preserve local receipts and archive the configuration outside the active path. Other devices may still use this vault.

When retiring the assets too, confirm no other installation uses them. Open `obsidian-<vault_id>/assets.json` beside the machine configuration. Check that its root matches the vault. Compare the SHA-256 of each listed file with its recorded digest. Remove only matching owned copies of `Baton.md`, `Run Review.md` and `Zstack.base` at those exact paths. Keep any file whose receipt is missing or whose contents changed for manual review. Leave folders, notes, plugin settings and unrelated files alone.

## Install

Choose one installation method per host.

| Method | Includes | Use when |
| --- | --- | --- |
| [Native Codex plugin](../hosts/codex.md#native-plugin) | Namespaced skills, agent files for manual copying, and a session hook | You want plugin management and session-scoped mode persistence after trusting the hook. |
| [Native Claude Code plugin](../hosts/claude-code.md#native-plugin) | Namespaced skills, agent roles, and a session hook, loaded in place | You want plugin management and session-scoped mode persistence in Claude Code. |
| [Native Hermes plugin](../hosts/hermes.md) | Explicit namespaced skills and session hooks | You want Hermes plugin management and session-scoped mode controls. |
| Linked installer | Skill links and copied native agent roles | You need project-scoped installs or installer-managed Codex roles. |

### Native Codex plugin

From the checkout, stage the package and register its local marketplace:

```sh
uv run scripts/package_plugin.py
codex plugin marketplace add "$PWD"
codex plugin add zstack@zstack-local
```

Start a new session and select `zstack:how` in the skill picker for a small read-only question. Review and trust the session hook through Codex before using mode persistence. Installation does not activate z-mode. Codex can select `how`, `why`, `python-best-practices`, and `pr`. The [pr skill](../reference/workflow-skills.md#pr) handles explicit publication requests.

If you already use linked Codex skills, follow the [migration steps](../hosts/codex.md#native-plugin) first to avoid duplicate skills. The plugin bundles agent files but does not register native agent roles. To add `z-agent` while keeping the plugin, run these commands from this checkout, then start a new session:

```sh
mkdir -p "${CODEX_HOME:-$HOME/.codex}/agents"
cp -i agents/codex/z-agent.toml "${CODEX_HOME:-$HOME/.codex}/agents/z-agent.toml"
```

The copy prompts before overwriting an existing file. See [native agent setup](../hosts/codex.md#native-agents) for updates and removal. Use available native workers with scoped briefs when the role is unavailable, and report capability gaps that affect the requested work. Plugin updates require restaging and refreshing the cached package; see [plugin update and removal](../hosts/codex.md#plugin-update-and-removal).

### Native Claude Code plugin

From the checkout, register its local marketplace and install the plugin:

```sh
claude plugin marketplace add "$PWD"
claude plugin install zstack@zstack-local
```

Start a new session and invoke `/zstack:how` for a small read-only question. Claude Code can select `setup-zstack` for setup and `pr` when the user explicitly asks to open or update a PR or MR. Other skills require invocation by name. Installation does not activate z-mode.

If you already use linked Claude Code skills, follow the [migration steps](../hosts/claude-code.md#native-plugin) first to avoid duplicates. The plugin registers `zstack:z-agent` and `zstack:comment-sicko`. It loads in place, so checkout edits apply at the next session or `/reload-plugins`; see [plugin update and removal](../hosts/claude-code.md#plugin-update-and-removal).

### Native Hermes plugin

Install the repository with `hermes plugins install fullerzz/agent-skills --no-enable`, then `hermes plugins enable zstack`. Ask Hermes to load `zstack:how` with `skill_view` for a small read-only question. Installation does not activate z-mode. See [Hermes setup](../hosts/hermes.md) for draft-PR installation, the optional Node dependency prompt, resource loading, and manual validation.

### Linked installer

The remaining installation, discovery, update, and removal commands on this page describe linked installations. Keep their checkout at a stable path.

1. Preview the installation and check for collisions.
2. Apply it.
3. Start a new session and invoke how on a small read-only question.

::: code-group

```sh [Claude Code]
uv run scripts/install.py --host claude
uv run scripts/install.py --host claude --apply
```

```sh [Codex]
uv run scripts/install.py --host codex
uv run scripts/install.py --host codex --apply
```

:::

The commands above install for your personal account. Use `--host both` to install both hosts together. For an existing target project, preview and apply with the same scope:

```sh
uv run scripts/install.py --host both --project "/absolute/path/to/project"
uv run scripts/install.py --host both --project "/absolute/path/to/project" --apply
```

Replace `both` with `codex` or `claude` for one host. `--home "/temporary/home"` selects an isolated personal root; it cannot be combined with `--project`. Empty scope values are rejected before writes.

The preview reports `create`, `keep`, `update`, or `collision`. In a terminal, entries are grouped by host and operation; when output is piped, each entry is one tab-separated `operation  target  source` line. Any collision stops the entire installation before writes, including when installing both hosts. Existing zstack folders, links to another checkout, and locally modified agent copies can collide. Inspect the named path, back up custom work, then choose another scope or resolve only that conflict. A receipt from another checkout is rejected rather than adopted.

To replace conflicting skills, such as a previous pstack installation, add `--force`. Preview first, then apply with the same scope:

```sh
uv run scripts/install.py --host both --force
uv run scripts/install.py --host both --force --apply
```

The preview marks these skills as `replace`. Applying deletes conflicting skill files or directories (including their contents) and replaces them with links to this checkout. Existing symlinks are replaced without deleting their destinations. Back up custom skills first. `--force` does not override agent or receipt conflicts, affect other installation locations, or change uninstall behavior; without `--apply`, it writes nothing.

## Check discovery

Start a new session in the target project. Check that `how` appears in the host's skill picker or command list, then run this read-only prompt:

::: code-group

```text [Claude Code]
/how explain how this command parses arguments; read-only, cite the source
```

```text [Codex]
$how explain how this command parses arguments; read-only, cite the source
```

:::

Skills remain linked to this checkout. Native agents are owned copies; model overrides use the host's configuration. [setup-zstack](../../skills/setup-zstack/SKILL.md) checks installation and requested settings without inventing model IDs.

Setup inspects existing verification tooling and skills. When a consequential invariant would benefit from formal verification and suitable coverage is missing, it offers [create-formal-verification-skill](../../skills/create-formal-verification-skill/SKILL.md) once. If you accept, setup directs you to explicitly invoke the generator through your host; accepting the offer alone does not start generation. The absence of a formal-verification skill does not mean the project lacks formal checks.

Confirm the response uses the intended skill and cites the target command's source. An installer preview proves the file plan, not host discovery or behavior. If discovery fails, check the [host locations](#host-differences), restart the session, and follow the relevant host setup page.

## Update

From the original checkout, update the library and rerun the installation in each scope you installed. Use your original `--host` value; this example updates an installation for both hosts:

```sh
git pull --ff-only
uv run scripts/install.py --host both
uv run scripts/install.py --host both --apply
```

Repeat the original `--project` or `--home` option when applicable. Linked skills see checkout changes immediately; rerunning creates new links and updates unchanged owned agent copies. Edited agent copies produce a collision, so preserve those edits before resolving the conflict. Start a new host session after updating. For other removals or renames, the installer does not prune installed names that disappear from the checkout; uninstall before those updates.

### Upgrade to 0.11.0 {#upgrade-0-11-0}

Xray session inspection and event recording have been removed from all native plugins. Refresh the installed plugin and restart the host to unload older hooks; `ZSTACK_XRAY` is no longer used. Existing capture files in plugin data directories are left in place. For linked installations, uninstall from the old checkout before updating, then reinstall so the removed skill does not leave a stale link.

### Migrate to zstack

Rerun the preview and apply commands above in each original installation scope. This rename does not require uninstalling first. On `--apply`, the installer atomically adopts the legacy `pstack-install.json` receipt as `zstack-install.json`, removes only owned `poteto-mode` and `setup-pstack` links and unchanged owned `poteto-agent` copies, and installs `z-mode`, `setup-zstack`, and `z-agent`.

Modified agent copies and foreign files remain with a warning. If you customized an old agent, transfer those customizations to the new agent and remove the old copy yourself when ready. Start a new host session and invoke `$z-mode` in Codex or `/z-mode` in Claude Code.

## Uninstall or move the checkout

Run removal from the original checkout while it still exists, using the same host, scope, and environment overrides as installation:

```sh
uv run scripts/install.py uninstall --host both
uv run scripts/install.py uninstall --host both --apply
```

Repeat `--project "/absolute/path/to/project"` or `--home "/temporary/home"` if used. Review `remove`, `preserve`, and `absent` in the preview. Removal unlinks only links pointing to this checkout and deletes only unchanged agent copies recorded in its receipt. Modified or unowned files remain; inspect them separately. Shared directories and host settings are left in place.

Before moving or deleting the checkout, complete these steps for every installed scope:

1. Run the uninstall preview and apply commands from the original checkout.
2. If modified agent copies are preserved, move those specific files to a backup directory outside the host's discovery directories. Keep the backups so you can reapply your customizations later; leave unrelated files alone.
3. Rerun the same uninstall preview and apply commands from the original checkout. The installer clears receipt entries for the now-absent agent copies. Confirm `zstack-install.json` is gone from the selected host's native configuration directory: `.codex/` or `.claude/` beneath the original personal/project root, or the configured `CODEX_HOME` / `CLAUDE_CONFIG_DIR` for a personal installation. If a receipt remains, inspect its recorded agents and resolve those retained files before proceeding.
4. Move the checkout and preview/apply installation from the new location with the same host and scope. Reapply your backed-up customizations to the newly installed agent copies. Those edited copies will again be preserved on uninstall and reported as collisions on reinstall.

Receipts record the source path. Moving first leaves broken links and causes receipt ownership errors. If already moved, restore the original path and follow the full cleanup above; uninstall alone does not clear a receipt for preserved modified agents.

## Host differences

The table and [installation maps](visual-guide.md#from-checkout-to-host) describe linked installations. Native Codex plugin skills come from the plugin cache and use names such as `zstack:how`; the plugin does not register agent roles. Claude Code plugin skills and roles load from the checkout as `/zstack:how` and `zstack:z-agent`.

| | Claude Code | Codex |
| --- | --- | --- |
| Invoke | `/how` | `$how` or the skill picker |
| Personal skills | `~/.claude/skills/<name>` | `~/.agents/skills/<name>` |
| Personal agents | `~/.claude/agents/` | `~/.codex/agents/` |
| Project skills | `.claude/skills/<name>` | `.agents/skills/<name>` |
| Project agents | `.claude/agents/` | `.codex/agents/` |
| Agent format | Markdown frontmatter, `model: inherit` | Standalone TOML |
| Explicit-only marker | `disable-model-invocation: true` | `policy.allow_implicit_invocation: false` |
| Details | [Claude Code setup](../hosts/claude-code.md) | [Codex setup](../hosts/codex.md) |

## Route work through z-mode

Native execution is the default. To explicitly select Herdr for agents and useful long-running processes across these same workflows, follow [Use Herdr with existing workflows](herdr.md). Installation enables neither z-mode nor Herdr execution.

The [router](../../skills/z-mode/SKILL.md) reads only relevant playbooks and principle leaves. Small work runs directly. The first prompt below selects a feature workflow; the second selects investigation.

::: code-group

```text [Claude Code]
/z-mode add a --json flag; keep text output unchanged and verify both forms
/z-mode explain the retry path; no edits
```

```text [Codex]
$z-mode add a --json flag; keep text output unchanged and verify both forms
$z-mode explain the retry path; no edits
```

:::

::: tip Mode persistence
The mode remains selected until "stop z-mode" or a style switch. With the plugin hook (trusted in Codex, enabled in Claude Code), explicit activation is stored for that session and restored on resume or compaction; forks do not inherit activation, and clearing resets it. Without the hook, preserve the selection or opt-out in conversation context and resume notes. Installation alone never activates the mode.
:::
