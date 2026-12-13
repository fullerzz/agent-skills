---
name: setup-obsidian
description: "Provision or diagnose zstack’s required Obsidian Desktop environment. Use explicitly for setup-obsidian, doctor, apply or live verification."
disable-model-invocation: true
---

# Set up Obsidian

Work in the target workspace. Resolve this installed skill through symlinks and use the absolute path to [setup.py](scripts/setup.py). Invoke it as `uv run "$SETUP" [action]`. Default to read-only preview. Only apply requested changes. Verification creates and cleans up three synthetic notes. Never install plugins, change trust or edit global triggers silently.

## Bind this workspace

Read `$XDG_CONFIG_HOME/zstack/obsidian.toml` (default `~/.config/zstack/obsidian.toml`) if present. Use `--config PATH` for isolated tests. Keep configuration and the adjacent receipts outside repositories and vaults.

```toml
[[workspace]]
root = "/absolute/path/to/checkout"
project = "Example"
vault_id = "0123456789abcdef"
vault = "/absolute/path/to/vault"
handoffs = "Zstack/Handoffs"
reviews = "Zstack/Run Reviews"
bases = "Zstack"
```

Use the approved vault, never a guessed name or last active window. Match one workspace root including its descendants. Map separate worktrees explicitly. Reject overlaps. The last three paths are optional defaults. Both note kinds can share an existing notes folder. Keep work and personal bindings independent.

Optionally set `project_note` to an existing vault-relative Markdown path before verifying. Follow the [shared note contract](../obsidian/references/note-contract.md) for link syntax. Keep the sibling obsidian and setup-obsidian skills installed together. Updating managed template bytes requires applying the upgrade and verifying again.

For an unmapped checkout, put just the proposed stanza in a private temporary TOML file outside the vault and repository. Use `uv run "$SETUP" preview --proposal "$DRAFT"` at the preview step. Keep the active config path unchanged so preview checks existing roots and ownership receipts. Report the exact proposal and asset changes. On requested apply, recheck the proposal, then append that stanza to the active config (create it if absent), preserving unrelated entries. Remove only your temporary draft.

## Doctor and preview

1. Check Obsidian Desktop and the [official CLI](https://help.obsidian.md/cli) with `obsidian help`. Run each CLI invocation separately, never in a script, pipeline or command substitution. In a sandbox request unsandboxed execution on the first attempt. Check the actual text for errors even on exit zero.
2. Use `obsidian vaults verbose` to confirm the chosen name and path. Obtain the ID from the selected vault’s **Open vault** details or its matching entry in Obsidian’s local vault registry. On macOS the registry is `~/Library/Application Support/obsidian/obsidian.json`. Only return the matching ID. Verify `obsidian vault="<id>" vault info=path` against the configured absolute path. Stop on missing or ambiguous identity. Always put the vault selector first.
3. Run `obsidian vault="<id>" plugins:enabled versions` and `obsidian vault="<id>" help templater:create-from-template`. Require Bases, Templater and actual command help with both template and file arguments. A listed plugin may still be restricted. If missing, name the prerequisite and its repair. Use a Templater release providing the CLI handler (tested with 2.27.0). The user controls community-plugin trust.
4. Run the helper without an action to preview folders and all three assets. For `doctor` run `uv run "$SETUP" doctor` to check installed hashes and pending verification. The helper reads standard `.obsidian` settings. Configure an existing visible Templater folder. This integration uses explicit commands and requires the global new-file trigger off. Preserve existing automation and report incompatibility.
5. Report installed, configured and live-verified separately. Doctor reports a dated result only for the current workspace binding, vault and asset hashes. An unverified local install needs the verification steps below. On an error stop that operation and give the specific repair. No alternate renderer.

## Apply

Before changing managed templates, use the **previous installed runtime and original binding** to [reconcile pending operations](../obsidian/references/note-contract.md#reconciliation) for every workspace using this vault. Check local operation receipts for IDs without a checksum or abandonment record. Verify each completed render. Only abandon a failed request after confirming no writer or output remains. Finish any pending setup batch too. Stop the upgrade on an unresolved operation. The new template signature prevents the old request from being verified or abandoned after upgrade.

For every write step pass `--live-path "<path>"` using the exact absolute path returned for that vault. Apply only the previewed scope with `uv run "$SETUP" apply --live-path "<path>"`. The helper assembles two executable templates with the bundled [request reader](templates/request.js) in the existing template folder’s zstack subdirectory and installs [Zstack.base](bases/Zstack.base). It never edits plugin settings.

Reapply to repair missing resources. Only upgrade assets matching a local ownership receipt. Show conflicts before writing anything. Preserve customized files and get the user’s choice of how to reconcile them. Do not adopt foreign copies for later replacement. Rerun doctor after applying.

## Verify

1. Check doctor first. Confirm the OS temporary directory is local, outside the vault and excluded from sync. The Desktop app and helper must see the same directory. Run `uv run "$SETUP" verify --live-path "<path>"`. Each synthetic request has a private random directory, ten-minute expiry, expected ID, vault, kind and path.
2. Run each printed Obsidian command individually after checking its vault, template and output path against the preview. Templater’s handler creates a note directly without a hotkey, clipboard or global trigger. Require the exact expected path in the result. Never repeat a dispatched create on timeout. Check for late completion at that path first. Inspect the vault for extra notes.
3. Run `uv run "$SETUP" check --live-path "<path>"`. It verifies the three rendered files and clears the staged requests. For delayed writes retry the check for up to 15 seconds. Inspect the handoff and flagged run in Reading view. Check headings, property types and omission of empty sections.
4. Run `obsidian vault="<id>" base:query path="<bases>/Zstack.base" view="Open handoffs" format=paths` and separately query `view="Needs review"`. Of the three exact paths, only the blocked handoff belongs in the first view and only the flagged review in the second. The clean review belongs in neither. Preserve unrelated rows. Report any indexing delay or failure.
5. Only after both queries and Reading view pass, run `uv run "$SETUP" cleanup --live-path "<path>" --open-handoff "<observed handoff path>" --needs-review "<observed flagged run path>"`. Supply the vault-relative fixture paths actually returned by those views. This attests to the manual checks, including exclusions. The helper checks them against this batch, removes verified fixtures and records success beside the installation receipt. Confirm the fixtures disappeared and rerun doctor.

On interruption or a failed view check, wait for outstanding writes to settle and inspect the batch. Run `uv run "$SETUP" cleanup --live-path "<path>"` without view arguments to abandon the attempt without recording success. Restore the original temporary directory if it changed. Cleanup preserves unknown or changed content. Reconcile conflicts before retrying. Never delete unrelated notes.

Report the selected project, asset changes, actual results, any residual fixtures and the next repair. This setup proof uses synthetic data only. Reapply and verify the current Baton and Run Review templates before using either workflow.
