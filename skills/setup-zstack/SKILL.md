---
name: setup-zstack
description: "Check zstack installation in Codex, Claude Code, or Hermes and configure requested native model settings."
---

# Setup zstack

Inspect the selected host's discovery and report what is installed versus actually loaded. Preview installation collisions before requested installation. This library maintains no parallel model-routing rule.

Obsidian Desktop, its official CLI, Templater, Bases and the managed assets are required. Report host installation separately from environment readiness. Follow the read-only [setup-obsidian doctor checks](../setup-obsidian/SKILL.md#doctor-and-preview) in the selected workspace. Require current CLI and plugin availability plus doctor's dated live verification for this binding and asset set. If absent, stale or pending, report setup incomplete and direct the user to invoke setup-obsidian explicitly. Keep host installation, diagnosis and repair available. Never infer vault write permission from host setup.

Default to native inheritance. For a requested model change inspect native configuration and current help/docs, show the exact proposed fields, then preserve unrelated settings. Codex agent TOML may use separate model and model_reasoning_effort fields. Claude agent Markdown uses model: inherit or a verified supported model, with effort separately where supported. Never fabricate effort-suffixed IDs or infer entitlement.

See the [native contract](../z-mode/references/native-hosts.md). Bundled roles are z-agent and comment-sicko. Installer reruns preserve modified agent copies and report collisions. Verify explicit invocation and a delegated read-only investigation in a new session. If delegation is unavailable, report the gap. Inspect the project harness before suggesting create-verification-skill.

Inspect existing project formal tooling (models, proofs, and verifier commands) and skills before offering formal verification. When relevant risks such as races, retries, or state invariants lack suitable existing coverage, offer [create-formal-verification-skill](../create-formal-verification-skill/SKILL.md) once. If accepted, ask the user to explicitly invoke the generator through the selected host; acceptance alone does not load this explicit-only skill. Do not load it directly to bypass host invocation restrictions. If declined, continue setup.

For Hermes, inspect the native plugin listing, verify an explicit `skill_view` load of a qualified name such as `zstack:how`, and check the current Hermes hook controls. Do not install Codex/Claude agent files or run another host's controls. Use verified Hermes model configuration for requested changes. Verify explicit activation, resume, disable, and reset; report the compaction session-ID rotation limit from the native contract.
