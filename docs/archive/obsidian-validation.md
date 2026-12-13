---
outline: [2, 3]
---

# Obsidian validation

## Obsidian setup — 2026-12-13

On macOS with Obsidian Desktop 1.15.1 and Templater 2.27.0, a temporary profile opened two synthetic vaults. In Restricted Mode the enabled-plugin listing included Templater but its create command reported an error with exit status zero. After enabling the fixture plugin, its native `templater:create-from-template` handler accepted explicit template and output paths without a hotkey or new-file trigger.

With the control window focused, three ID-targeted commands returned their expected paths in the other vault. The helper read back the blocked handoff and both run reviews. Reading view displayed the handoff’s first action and the flagged review’s Attention section. CLI Base queries returned just the blocked handoff in Open handoffs and just the flagged run in Needs review. The control vault still contained its single unchanged Markdown note. Cleanup removed the fixtures and a repeat apply reported three unchanged assets.

This exercised setup with synthetic data, a local OS temporary directory and flat note folders. Real handoffs, audit exports, workplace policies and live skill invocation across hosts remain unverified.

