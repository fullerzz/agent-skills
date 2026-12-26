# zstack

My personal engineering skill library for Codex, Claude Code, and Hermes Agent, adapted from Lauren Tan's [pstack](https://github.com/cursor/plugins/tree/main/pstack).

Maintained for my own use and shared for reference and reuse under the [MIT license](LICENSE). I do not accept external issues or pull requests, and I do not provide user support. Please fork the repository for your own changes.

Shared instructions live in `skills/`. Workflows use native host agents by default, or Herdr execution when selected explicitly or automatically by z-mode in a verified live hc terminal. The library includes 66 skills, 24 engineering principles, 22 workflow playbooks, two native agent roles, and portable helpers.

> [!NOTE]
> Lauren Tan's upstream pstack library can be found at [**pstack**](https://github.com/cursor/plugins/tree/main/pstack) in the GitHub repo [cursor/plugins](https://github.com/cursor/plugins).

## Install

Complete setup requires Obsidian Desktop, its CLI, Templater and Bases. After installing your host, run [setup-obsidian](docs/guide/01-setup.md#obsidian) once per machine. All projects share the selected existing vault. New clones and worktrees get their project key automatically. Use [zstack:obsidian](docs/reference/workflow-skills.md#obsidian) for verified note operations. [Baton](docs/reference/workflow-skills.md#baton) passes a verified handoff and catches it by link or ID. [Show Me Your Work](docs/guide/04-long-work.md#review-a-run-in-obsidian) keeps its append-only local trail and saves authorized, audited run reviews in Obsidian. See the [recovery steps](docs/guide/01-setup.md#obsidian-recovery).

Codex can load this checkout as a native plugin: shared skills plus one trusted `SessionStart` hook. See [Codex plugin setup](docs/hosts/codex.md#native-plugin) for installation, migration from linked skills, and hook trust. `how`, `why`, and `python-best-practices` permit automatic selection in Codex. An explicit request to open or update a PR or MR also selects the [pr skill](docs/reference/workflow-skills.md#pr).

From this checkout, stage and install the native Codex plugin:

```sh
uv run scripts/package_plugin.py
codex plugin marketplace add "$PWD"
codex plugin add zstack@zstack-local
```

Start a new session and select `zstack:how` from the skill picker. Review hook trust separately. The plugin bundles native agent files but does not register their roles. To add `z-agent` while keeping the plugin, run these commands from this checkout, then start a new session:

```sh
mkdir -p "${CODEX_HOME:-$HOME/.codex}/agents"
cp -i agents/codex/z-agent.toml "${CODEX_HOME:-$HOME/.codex}/agents/z-agent.toml"
```

The copy prompts before overwriting an existing file. See [native agent setup](docs/hosts/codex.md#native-agents) for updates, removal, and the optional comment reviewer.

Claude Code loads the same checkout in place as a native plugin: shared skills, the same `SessionStart` hook, and both agent roles. See [Claude Code plugin setup](docs/hosts/claude-code.md#native-plugin) for migration from linked skills and hook behavior. Claude Code can select `setup-zstack` for setup and `pr` when the user explicitly asks to open or update a PR or MR. Other skills require invocation by name.

```sh
claude plugin marketplace add "$PWD"
claude plugin install zstack@zstack-local
```

Start a new session and invoke `/zstack:how`. Checkout edits apply at the next session or `/reload-plugins`.

Hermes loads this repository as a native directory plugin through `plugin.yaml` and `register(ctx)`, exposing all shared skills as explicit `zstack:<skill>` loads:

```sh
hermes plugins install fullerzz/agent-skills --no-enable
hermes plugins enable zstack
```

These commands use the merged default branch. See [Hermes setup](docs/hosts/hermes.md) for draft-PR installation at an exact commit, verification, and removal. Decline any Node dependency prompt: `package.json` is for the docs site. Ask Hermes to load `zstack:z-mode` with `skill_view` to select the mode. Native hooks provide session-scoped mode controls. Hermes uses available native delegation; the package registers no agent roles. See the setup guide for compaction and session-ID limits.

### Linked installation

Keep this checkout where its links can remain valid. uv runs the Python 3.14+ installer and structural validator, resolving their inline dependencies (Rich for output, markdown-it-py for source-link parsing, and PyYAML for validation). Node.js 22.18+ (23.6+ on the 23 line) runs the repository integration tests, because the statechart suites are TypeScript. The optional PR watcher, plan validator, and worktree audit use uv-managed Python 3.12+ and the standard library. Session hooks use the standard library on Python 3.11+: Codex and Claude Code launch them through uv with its default Python, and Hermes loads them in its own interpreter. Install missing tools with mise or brew.

From this checkout, preview and then apply the selected personal installation:

```sh
uv run scripts/install.py --host codex
uv run scripts/install.py --host codex --apply
```

```sh
uv run scripts/install.py --host claude
uv run scripts/install.py --host claude --apply
```

Use `--host both` for both hosts. For an explicit project installation, add `--project "/absolute/path/to/project"`. For isolated checks, `--home "/temporary/home"` targets a different personal root. Explicit `--home` and `--project` paths must be nonempty; an empty shell variable is rejected before any installation or removal.

Skills are individual folder links. Agents are native owned copies, so you can customize model settings without editing this library. The installer previews all files, refuses collisions by default, updates only unchanged owned agent copies, and never changes model or permission configuration. Add `--force` to preview replacement of conflicting skills and `--force --apply` to perform it. This deletes conflicting skill files or directories; symlink destinations are preserved. Back up custom skills first. Agent and receipt conflicts still block installation.

Start a new host session after installation. Invoke `$z-mode` or `$how` in Codex, and `/z-mode` or `/how` in Claude Code. A small first request:

```text
Explain how this command parses arguments. Keep this read-only and cite the source.
```

Explicit-only workflows retain their invocation policy. The mode reads relevant companion instructions when you select it. Simple work runs directly; broader investigations can use native agents. Missing capabilities and independent coverage are reported.

See [Codex setup](docs/hosts/codex.md), [Claude Code setup](docs/hosts/claude-code.md), [Hermes setup](docs/hosts/hermes.md), and the [guide](docs/guide/README.md).

## Remove

For the native Codex plugin, run `codex plugin remove zstack@zstack-local`. See [plugin updates and marketplace removal](docs/hosts/codex.md#plugin-update-and-removal). For the Claude Code plugin, run `claude plugin uninstall zstack@zstack-local`; see [Claude plugin removal](docs/hosts/claude-code.md#plugin-update-and-removal).

For Hermes, run `hermes plugins remove zstack`; see [Hermes removal](docs/hosts/hermes.md#update-and-remove).

For linked installations:

```sh
uv run scripts/install.py uninstall --host both
uv run scripts/install.py uninstall --host both --apply
```

Repeat the original `--project` or `--home` scope if used. Removal unlinks only this checkout's skill links and removes only unchanged owned agent copies. Modified or unowned files stay. Keep the checkout path stable; a moved checkout needs its original links uninstalled first.

## Workflows

Enable z-mode in a verified live hc terminal, or explicitly select “use z-mode with Herdr”, to apply the installed [herdr-zstack:hc-workflow companion](https://github.com/fullerzz/herdr-zstack/blob/main/skills/hc-workflow/SKILL.md) alongside existing playbooks. Herdr-zstack owns native hc operations; zstack keeps routing, session preferences, scope and acceptance. A missing or ambiguous companion is a capability gap, with no legacy fallback. Small work stays direct.

“Disable Herdr execution” restores native execution while retaining z-mode; “Stop z-mode” clears both preferences. See the [session guide](docs/guide/herdr.md) for host invocation and controls, and [herdr-zstack installation](https://github.com/fullerzz/herdr-zstack/blob/main/docs/installation.md) for setup.

- Understand with how, why, teach, recall, and blast-radius.
- Check that the agent understood a long or messy ask with explicitly invoked [in-your-own-words](docs/reference/workflow-skills.md#in-your-own-words), a restatement of your goals and the problem you are solving.
- Find the words for what you want to build with [reframe](docs/reference/workflow-skills.md#reframe). It returns a brief grounded in verified examples.
- Improve a prompt before sending it with explicitly invoked [sharpen](docs/reference/workflow-skills.md#sharpen): expert approach, original sources, methods and tools, and an independent check. It returns a rewrite, preserves your open choices, and stops before doing the task.
- Design and review with architect, arena, swarm, interrogate, and no-comments.
- Build with z-mode's bug, feature, refactoring, performance, and prototype playbooks.
- Verify with project harnesses and create-verification-skill.
- Check invariants with explicitly invoked [create-formal-verification-skill](docs/reference/workflow-skills.md#create-formal-verification-skill), which produces reusable checks with stated bounds and demonstrated failure detection.
- Refresh formal checks after code changes with explicitly invoked [maintain-formal-verification-skill](docs/reference/workflow-skills.md#maintain-formal-verification-skill), separating outdated verification from product bugs.
- Explain models with explicitly invoked [statechart](docs/reference/workflow-skills.md#statechart): one command checks a TLA+ model with TLC, draws a Mermaid statechart, and reports the shortest path to each broken rule, with optional Pele SVG rendering. Model findings need real-code reproduction before becoming software bug claims.
- Prevent repeated agent mistakes with correct, using architecture and automated enforcement before prose rules.
- Resume long work with scoped history, durable handoffs, and show-me-your-work's decision log.
- Invoke [baton](docs/reference/workflow-skills.md#baton) explicitly to hand work to a fresh session in this harness or another, including on another machine. Its card carries the decisions and next action, with pointers into Atuin for evidence when needed.
- Record zstack friction with explicitly invoked [papercut](docs/reference/workflow-skills.md#papercut): a short private report kept on your machine, which you can export as an issue draft to review and file yourself. In z-mode, ask the agent to record papercuts as you go.
- Catch up on the current chat with explicitly invoked [ketchup](docs/reference/workflow-skills.md#ketchup): a concise, read-only reply on what changed since your last message, with enough context to decide every open item, including earlier ones, and visuals when they clarify status or a decision.
- Invoke [land-pr](docs/reference/workflow-skills.md#land-pr) to babysit one PR, push tested fixes for valid findings, and squash merge once all checks pass and reviews permit it.
- Publish or merge only when the user's request authorizes those actions.

Herdr can launch a requested supported agent CLI with its own configuration; independent runs do not establish provider diversity or consensus. Public marketplace publication and the old automation runtime remain outside this release.

## Maintain

```sh
uv run scripts/validate.py
node --test scripts/*.test.mjs
uv run --with rich --with pyyaml python -m unittest discover -s scripts -p 'test_*.py'
uv run --with ty ty check skills/z-mode/scripts --extra-search-path skills/z-mode/scripts/watch-pr
uv run --with mypy --with rich --with pyyaml --with types-pyyaml mypy
```

Run `just mypy` as a shortcut for the project-wide mypy check.

### Triage a pstack change

From this checkout, set `OPENAI_API_KEY` in your environment and pass one UTF-8 JSON case per invocation.

```sh
uv run scripts/triage_upstream.py < case.json
```

Supply `case_id`, the public `upstream_url` for the `cursor/plugins` PR, `upstream_sha` and `downstream_sha` as full 40-character Git SHAs, and `evidence` as text. Pin both revisions before preparing the evidence and use the pre-port downstream SHA for historical replays. Include the relevant upstream change, matching public downstream code or shareable test observations, and any known platform requirements. Only the evidence text goes to the Decisions API as case input.

The CLI writes one JSON record with the case metadata, routing label (`review`, `already_covered`, `out_of_scope`, or `needs_context`), per-label probabilities, confidence, and model. Failures exit nonzero with a diagnostic on stderr. Keep every case available for manual review during the pilot, including `needs_context`, refusals, and errors.

### Versioning

The Codex, Claude Code, and Hermes plugins share one `0.MINOR.PATCH` version in `.codex-plugin/plugin.json`, `.claude-plugin/plugin.json`, and `plugin.yaml`. Validation fails if the manifests differ or leave `0.x`; reaching `1.0.0` is a deliberate change to that rule.

- Bump MINOR for incompatible or new behavior: added, removed, or renamed skills and agents, changed invocation policy, and hook or stored-state contract changes.
- Bump PATCH for compatible fixes and wording changes to packaged content.
- Changes that ship no plugin behavior or instructions, such as tests or the docs site, need no bump.

Run `just bump minor` or `just bump patch` (`uv run scripts/bump_version.py`) to update all three manifests together.

The documentation site in `docs/` uses VitePress, managed with pnpm:

```sh
pnpm install
pnpm docs:dev
pnpm docs:build
```

To build and serve the static site from nginx on http://localhost:8080:

```sh
docker compose up -d --build
```

Set `DOCS_PORT` to use a different host port, for example `DOCS_PORT=3000 docker compose up -d`.

GitHub Pages also serves the docs at <https://fullerzz.github.io/agent-skills/>. The `Deploy documentation to GitHub Pages` workflow builds pull requests and deploys pushes to `main` (or a manual run on `main`). In repository Settings → Pages, select **GitHub Actions** as the source. The existing Docker/nginx deployment continues to use `/`.

To build and preview the Pages subpath locally:

```sh
DOCS_BASE=/agent-skills/ pnpm docs:build
DOCS_BASE=/agent-skills/ pnpm docs:preview
```

Every docs build includes `third-party-notices.txt` with the repository license and full notices from bundled client dependencies, including the fonts. The build stops if a dependency's notice is missing or empty. Keep these notices with the published site.

The [adaptation plan](docs/adaptation-plan.md) records the approved scope and oracle findings. [Provenance](docs/provenance.md) records the copied version and retired content. The [MIT license](LICENSE) retains Lauren Tan's copyright.
