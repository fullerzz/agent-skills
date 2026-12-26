# Workflow skills

These entries describe the workflow and style skills in this library. Each example is a chat prompt after installation. Codex uses `$skill-name`; Claude Code uses `/skill-name`. For the native plugins, use the namespaced equivalent: select `zstack:how` through the Codex skill picker or invoke `/zstack:how` in Claude Code. Replace the task details with your own files, feature, or repository.

Codex permits automatic selection for the read-only `how` and `why` skills and for `python-best-practices` when working with Python. An explicit request to open or update a pull or merge request can select `pr` in both Codex and Claude Code. In Codex every other skill, including `setup-zstack`, requires explicit invocation. Claude Code retains explicit-only flags for `how`, `why`, and `python-best-practices`; `setup-zstack` permits implicit invocation there. Reading a companion inside an explicitly selected workflow does not change that companion’s invocation policy.

Delegated workflows use native host agents by default, or [Herdr execution](#herdr-workflow) when selected explicitly or automatically by z-mode in a verified live hc terminal. Native agents inherit model configuration; Herdr-launched CLIs use their own settings. Both retain bounded concurrency and isolated write ownership. Independent runs are not proof of provider diversity. Reports disclose unavailable agents and incomplete coverage. A workflow request does not independently authorize commits, publication, messages, or tracker writes.

## Obsidian {#obsidian}

Invoke the shared [obsidian skill](../../skills/obsidian/SKILL.md) explicitly. In Codex select `zstack:obsidian`, in Claude Code use `/zstack:obsidian`, and in Hermes load `zstack:obsidian` via `skill_view`. For linked installs use the examples below.

| Host | Example invocation |
| --- | --- |
| Codex | `$obsidian Check readiness in this checkout.` |
| Claude Code | `/obsidian Read the zstack note at Notes/Transferred handoff.md.` |

### Expected result

The runtime verifies the machine vault and installed assets, then derives the project key from the current checkout. A requested snapshot returns its ID, verified path and Obsidian link. An identical retry reuses the note. Edits, duplicate IDs or incomplete renders require reconciliation. See the [note contract](../../skills/obsidian/references/note-contract.md) for fields and recovery. Setup owns template installation. See [recovery](../guide/01-setup.md#obsidian-recovery) and [removal](../guide/01-setup.md#obsidian-removal). Baton uses this runtime for handoffs. Show Me Your Work uses it for audited run reviews.

## Set up Obsidian {#setup-obsidian}

Use [setup-obsidian](../../skills/setup-obsidian/SKILL.md) explicitly once per machine after host installation. Preview the vault configuration and changes before applying them. Run doctor to diagnose missing dependencies or conflicting assets. Verify renders two note types and checks the Open handoffs and Needs review views with synthetic data.

| Host | Example invocation |
| --- | --- |
| Codex | `$setup-obsidian doctor` |
| Claude Code | `/setup-obsidian doctor` |

### Expected result

Separate results for installed software, configured resources and the live render. See the [setup guide](../guide/01-setup.md#obsidian) for prerequisites.

## Herdr workflow {#herdr-workflow}

`herdr-workflow` is a compatibility entrypoint for the installed **herdr-zstack:hc-workflow** companion. Zstack owns session selection and the normal playbook's scope, authority and acceptance. Herdr-zstack owns native hc preflight, launch, collection, pause, pickup and cleanup; use its [installation guide](https://github.com/fullerzz/herdr-zstack/blob/main/docs/installation.md), [skill](https://github.com/fullerzz/herdr-zstack/blob/main/skills/hc-workflow/SKILL.md) and [operations](https://github.com/fullerzz/herdr-zstack/blob/main/skills/hc-workflow/references/operations.md).

Enable z-mode in a verified live hc terminal for automatic preflight and selection, explicitly request “use z-mode with Herdr”, or invoke `herdr-workflow` to select execution without z-mode. The [session guide](../guide/herdr.md) covers host invocation and preference controls. Resolve the installed companion through the host catalog or session hook. A missing or ambiguous companion is a capability gap, with no legacy fallback. Loading a skill grants no extra delegation or external-action authority; small work stays direct.

## Benchmark checklist {#benchmark-checklist}

Use this before reporting or acting on a measured speedup or regression.

| Host | Example invocation |
| --- | --- |
| Codex | `$benchmark-checklist Vet the before/after export benchmark and its measurement script.` |
| Claude Code | `/benchmark-checklist Vet the before/after export benchmark and its measurement script.` |

### How it works

Checks the limiter, production tuning, physical limits, failures, repeatability, end-to-end relevance, and whether the timed work happened. Comparative runs use at least five samples per side with counterbalanced or balanced randomized ordering, equivalent starting state, and independent warmup where needed. Record the order and state preparation, and report the median and range. A requested single-run ballpark still checks errors and completed work and is labeled as one run.

### Expected result

A faster, slower, no measurable difference, or inconclusive verdict with units, run count, spread, limiter evidence, and artifact paths.

### Dependencies and limits

Uses [Explain the number](principles.md#principle-explain-the-number). Z-mode's performance and hillclimb playbooks read this companion without changing its explicit-only policy. Missing evidence stays a gap; the skill does not expand the requested runtime budget or authorize publication.

[Full benchmark-checklist instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/benchmark-checklist/SKILL.md)

## Architect {#architect}

You need types, ownership, or module boundaries before a non-trivial implementation.

| Host | Example invocation |
| --- | --- |
| Codex | `$architect Design the queue admission API. Stop after the design for review.` |
| Claude Code | `/architect Design the queue admission API. Stop after the design for review.` |

### How it works

The agent traces every system the change touches through its callers and runtime flow, then sketches two shapes from caller usage. It picks the one where each piece of state has one owner, each task has one way to do it, and callers need to know least. A large or contested design runs arena instead. It presents tradeoffs before implementation and redesigns when workarounds repeat.

### Expected result

A grounded design with signatures, ownership, invariants, and tradeoffs. Code follows only when requested.

### Dependencies and limits

Uses why for historical constraints and arena for large or contested designs. A design request does not authorize scaffolding or implementation.

[Full architect instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/architect/SKILL.md)

## Arena {#arena}

Several plausible approaches could produce materially different designs or artifacts.

| Host | Example invocation |
| --- | --- |
| Codex | `$arena Compare three designs for queue coalescing and synthesize the strongest result.` |
| Claude Code | `/arena Compare three designs for queue coalescing and synthesize the strongest result.` |

### How it works

The agent defines the artifact and 3–6 criteria, then assigns the same brief to 2–3 independent native candidates unless you request another useful count. Each candidate has isolated output. After every candidate finishes, a fresh read-only judge from a model family other than the coordinator's scores the artifacts. Under native execution, an installed Codex or Claude CLI from a family other than the coordinator's can supply that judge. When no other-family judge can run, the coordinator skips judging and picks the base alone. The coordinator chooses a base, adapts useful ideas, and verifies the synthesis.

### Expected result

A verified artifact plus the chosen base, adopted ideas, rejected ideas, the judge's identity and verdict or the skipped judging, and coverage gaps.

### Dependencies and limits

Requires native delegation for independent candidates. Concurrency stays within host limits. Missing candidates remain gaps; a rejected model drops its seat and the run tops up to two candidates. An inherited or same-family model never judges. Same-model runs do not establish cross-provider comparison.

[Full arena instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/arena/SKILL.md)

## Automate me {#automate-me}

You want a personal mode that records stated conventions or patterns from explicitly scoped history.

| Host | Example invocation |
| --- | --- |
| Codex | `$automate-me Draft a project mode named review-first from my stated preferences in this chat.` |
| Claude Code | `/automate-me Draft a project mode named review-first from my stated preferences in this chat.` |

### How it works

The agent locates an existing named mode, preserves confirmed rules, and mines history only when requested. It writes concise SKILL.md metadata and instructions, references companions, and validates a local draft. For both hosts, one canonical directory has a collision-safe link into the other discovery directory.

### Expected result

A reviewable personal-mode skill, with its evidence basis and registration status. Subjective rules remain open to your review.

### Dependencies and limits

Defaults to explicit-only invocation. Project paths are .agents/skills for Codex and .claude/skills for Claude Code. Personal paths require that scope in your request. History access can be unavailable. Authoring does not authorize publication.

[Full automate-me instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/automate-me/SKILL.md)

## Baton {#baton}

Pass work to a fresh agent, session or machine through a verified Obsidian handoff. History capture is optional.

| Host | Example invocation |
| --- | --- |
| Codex | `$baton pass` or `$baton catch <handoff ID>` |
| Claude Code | `/baton pass` or `/baton catch <handoff ID>` |
| Hermes | `Load zstack:baton with skill_view and catch <handoff ID>.` |

The Codex and Claude Code rows are linked-install examples. For native plugins, select `zstack:baton` through the Codex skill picker or invoke `/zstack:baton pass` in Claude Code.

### How it works

`pass` stops at an atomic boundary and creates one note with the goal, first action, decisions, constraints, Git snapshot, local gaps, claims, evidence and authority references. A related run review can be linked by ID. Private checkout and worker details stay in the local pause record.

In a fresh destination session, invoke `catch` with the link or exact ID. The receiver compares the branch and head, checks current PR and CI state, and verifies relevant claims and original permissions. Later restrictions still apply. A historical v1 card remains readable. A cold investigation uses scoped history only when requested.

### Expected result

Pass returns a verified link, ID, path and next action. An incomplete pass reports the failed step and recovery ID. Catch returns inherited and refreshed facts, claim verdicts, remaining gaps and the next action. Read-only pickup leaves the note unchanged.

### Dependencies and limits

Run [setup-obsidian](#setup-obsidian) and verify the current templates first. Baton is explicit-only. Atuin thread capture can supply additional evidence. Transcript import requires an explicit request and a user-run resume command. Only a successful pickup with separate write permission can mark the handoff resumed.

[Full baton instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/baton/SKILL.md)

## Blast radius {#blast-radius}

You need to know what a change can break beyond its immediate callers or diff.

| Host | Example invocation |
| --- | --- |
| Codex | `$blast-radius Review the blast radius of the cache eviction diff and prove its key safety assumption.` |
| Claude Code | `/blast-radius Review the blast radius of the cache eviction diff and prove its key safety assumption.` |

### How it works

The agent reads the diff and history, identifies the fact that makes the change safe, and follows indirect contracts through pinned dependencies, wire formats, database state, and timing. It separates confirmed risks from cleared cases and runs the cheapest real-code proof available. Wide reviews can use independent read-only reviewers.

### Expected result

A cited account of the change, its safety fact and proof level, confirmed risks, cleared cases, and the cheapest pre-merge check. Unproven facts are labeled.

### Dependencies and limits

Uses how, why, and unslop. A read-only request creates no files. Missing execution permission remains a proof gap. Source inspection is weaker evidence than a runnable check or live reproduction.

[Full blast-radius instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/blast-radius/SKILL.md)

## Bro {#bro}

The previous assistant reply is too dense or full of jargon.

| Host | Example invocation |
| --- | --- |
| Codex | `$bro` |
| Claude Code | `/bro` |

### How it works

The agent restates its last message in concise, ordinary language.

### Expected result

A clearer version of the previous reply.

### Dependencies and limits

This is a rewrite of the last reply, not a new investigation or implementation. To restate your goals and problem instead, use [in-your-own-words](#in-your-own-words).

[Full bro instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/bro/SKILL.md)

## Correct {#correct}

You keep correcting agents for the same repository mistakes and want enforceable prevention.

| Host | Example invocation |
| --- | --- |
| Codex | `$correct Find repeated mistakes in this repo's recent history and implement prevention. Leave changes uncommitted.` |
| Claude Code | `/correct Find repeated mistakes in this repo's recent history and implement prevention. Leave changes uncommitted.` |

### How it works

Groups cited, independent incidents into classes with at least two occurrences, then addresses the most frequent within scope. Prefers architecture, types, lint or CI, and behavioral tests, with docs reserved for judgment calls. Reproduces past mistakes in isolation to demonstrate failing checks and corrected cases, and pairs remaining rules with enforcement in the repository's agent instruction file.

### Expected result

Reviewable prevention changes and a report of each class, evidence, selected level, reasons higher levels were unsuitable, actual checks, and proof gaps. A review-only request produces findings and proposals.

### Dependencies and limits

Uses scoped history access and the repository's existing checks. Missing history or unexecuted CI is disclosed. Explicit-only on both hosts; future corrections do not automatically activate it. Commits, publication, personal memory, messages, and tracker writes require their own authorization.

[Full correct instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/correct/SKILL.md)

## Create a formal verification skill {#create-formal-verification-skill}

A race, retry, parser, or state-machine invariant needs verification beyond the cases reached by ordinary tests.

| Host | Example invocation |
| --- | --- |
| Codex | `$create-formal-verification-skill Verify that retries cannot apply this operation twice and leave a reusable project-local check.` |
| Claude Code | `/create-formal-verification-skill Verify that retries cannot apply this operation twice and leave a reusable project-local check.` |

### How it works

Selects a property from the requested code and a suitable model checker, verifier, or proof tool. Maps the verification to real code and atomic steps, states bounds and assumptions, and creates a project-local skill with reproducible commands. Tests each property against an isolated broken variant and rechecks the baseline afterward. Model mutation alone does not establish detection of implementation regressions; code-to-model correspondence must also be checked.

### Expected result

A reusable skill, retained verification evidence, and a plain-language report of findings, counterexamples, limits, and how to rerun. Pre-existing findings remain visible and cannot substitute for detecting a new mutation.

### Dependencies and limits

Explicit-only. Uses a distinct `verify-formal-<area>` name and checks canonical destinations before writing; existing runtime skills remain separate. Uses Codex or Claude Code project discovery and preserves the user's invocation policy. Hermes, unavailable discovery contracts, and restricted discovery writes use an ordinary project source folder with registration pending. Missing tools, timeouts, inconclusive checks, or undetected mutations leave a draft or blocked result. Product fixes require their own request, and checks must not be weakened to hide findings. This verifies stated properties within the tool's scope, not the whole system, and is separate from the launch/drive feature-map maintenance workflow.

[Full create-formal-verification-skill instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/create-formal-verification-skill/SKILL.md)

## Maintain a formal verification skill {#maintain-formal-verification-skill}

Covered code changed without rerunning its formal checks, so a passing result may describe an old implementation.

| Host | Example invocation |
| --- | --- |
| Codex | `$maintain-formal-verification-skill Refresh the lease checks after the refactor and distinguish drift from bugs.` |
| Claude Code | `/maintain-formal-verification-skill Refresh the lease checks after the refactor and distinguish drift from bugs.` |

### How it works

Finds checks by behavior, baselines them, and reviews history from each check's last verified commit, including moved functions, new state writers, and uncommitted changes. Updates correspondence from code, reruns, and demonstrates detection using isolated mutations. Changes a property only with evidence that the promise intentionally changed.

### Expected result

Verification-only changes and per-check outcomes: in sync, updated, bug, or blocked. Records covered files and functions, evidence, and each check's checkpoint. Blocked checks retain their old checkpoint; dirty snapshots are recorded separately. A checkpoint confirms correspondence, not that the code is bug-free.

### Dependencies and limits

Explicit-only. Uses existing project tooling and preserves invocation policy. Missing history requires disclosed full correspondence review before a new checkpoint; unavailable tools or incomplete detection leave affected checks blocked. Product fixes and publication need separate authorization. Generated-input fallbacks remain testing rather than formal proof.

[Full maintain-formal-verification-skill instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/maintain-formal-verification-skill/SKILL.md)

## Sketch {#sketch}

Render Mermaid diagrams inline as readable text, without an image viewer.

| Host | Example invocation |
| --- | --- |
| Codex | `$sketch Show the request flow as an inline text diagram.` |
| Claude Code | `/sketch Draw the job states inline.` |
| Hermes | Load `zstack:sketch` with `skill_view` and describe the diagram. |

### How it works

Writes Mermaid source and captures Sketch's text renderer with `-f text -color never -cols 80`. The agent checks the drawing and includes the actual output in a fenced text block, preserving alignment. Large diagrams are simplified or split without silently dropping relationships.

### Expected result

An inline Unicode diagram and a short explanation. Saved Mermaid source, SVG/PNG exports, and a Rex pane are optional when requested.

### Dependencies and limits

Explicit-only on all three hosts. Requires the standalone `sketch` CLI; installation is separate from invoking the skill. Captured output defaults to SVG unless text is explicitly selected. Diagram layout is not proof of the behavior it depicts, and terminal fonts or narrow chat views can affect alignment.

[Full sketch instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/sketch/SKILL.md)

## Statechart {#statechart}

Make a TLA+ model and its counterexamples readable to someone deciding what the app should do.

| Host | Example invocation |
| --- | --- |
| Codex | `$statechart Draw the sync model and its counterexamples with Pele; reproduce findings in the code before calling them bugs.` |
| Claude Code | `/statechart Check the upload model and show the shortest path to each broken rule.` |
| Hermes | Load `zstack:statechart` with `skill_view` and provide the model. |

### How it works

`scripts/statechart SPEC.tla [--config FILE] [--view FILE] [--out DIR]` checks the model with TLC on the config as written, rechecks after each broken rule, and draws the state graph as Mermaid. A view module labels states and steps in the reader's words and can supply nested states, parallel regions, phase colors, and a title. Above 500 states, the chart draws only paths to broken rules. Rules that a bounded or failed rerun leaves unchecked are listed explicitly rather than treated as passing. A TLC error on the config as written stops the command with exit 2 and no output. Temporal properties that break on a loop show the path into the loop and the repeating states.

### Expected result

A `report.md` with state counts and numbered bug paths, `chart.mmd` (when the chart fits or a rule breaks), `tlc.out`, and per-rule TLC output for paths the chart cannot show. Pele SVG rendering is optional. Findings remain model counterexamples until an isolated test or live reproduction establishes the actual code behavior.

### Dependencies and limits

Explicit-only on all three hosts. Requires Node 22.18–22.x or 23.6+, Bun 1.1.5+, or Deno 2+, and Java 11+. Set `TLA2TOOLS` (and optionally `JAVA`) to use a local TLC; otherwise the first run installs checksum-pinned tla2tools 1.7.4 and Temurin 25 through mise, which needs the network and approval. The output folder must be new or empty, and only exits 0 and 1 write output. Pele is installed in an owned scratch folder and is not a plugin dependency. The `from-chart` skeletons, `--fixed`/`--against` comparisons, and Mermaid PNG flags were removed with upstream's compiler replacement. Review view modules as executable code. Product edits and publication need their own authorization.

[Full statechart instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/statechart/SKILL.md)

## Create a verification skill {#create-verification-skill}

The project lacks a reusable way to launch, drive, and prove real user behavior.

| Host | Example invocation |
| --- | --- |
| Codex | `$create-verification-skill Create a verification skill for this CLI using its existing PTY tests.` |
| Claude Code | `/create-verification-skill Create a verification skill for this CLI using its existing PTY tests.` |

### How it works

The agent inspects the project’s real launch commands, interaction tools, observables, and isolation requirements. It creates a project-local `verify-<app>` skill with Launch, Doctor, Drive, Evidence, and Cleanup instructions, plus a feature index and initial feature files. Launch must reach a usable state. For stateful targets, prove launch from empty isolated state (an empty data directory where applicable), including any required migrations and seed data. Missing seed prerequisites fail the journey and are recorded in the feature’s Gotchas without weakening the journey. It runs one mapped feature end to end and invokes bundled helpers from a different working directory to check portability.

### Expected result

A verification skill and feature map with a demonstrated launch, health check, user action, evidence capture, and cleanup. Evidence survives teardown.

### Dependencies and limits

Prefers existing project tooling. If the checkout cannot build or start, the agent reports the blocker before generating executable instructions. A draft can remain unverified until that blocker is resolved. Product fixes need authorization. Discovery-directory restrictions leave registration pending. An unexecuted generated skill is a draft. When proof uses a stand-in, setup steps supplied by that stand-in but absent on the real target remain unverified until exercised on the real target.

[Full create-verification-skill instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/create-verification-skill/SKILL.md)

## Figure it out {#figure-it-out}

A large migration or multi-part task has no narrower playbook and needs an auditable workflow.

| Host | Example invocation |
| --- | --- |
| Codex | `$figure-it-out Plan and carry out this API migration in independently verifiable units, preserving existing behavior.` |
| Claude Code | `/figure-it-out Plan and carry out this API migration in independently verifiable units, preserving existing behavior.` |

### How it works

The agent frames a falsifiable definition of done, scope, blockers, and rigor. It writes a phase list, captures a baseline, and builds verification before features. Each unit follows a hypothesis, small change, measurement, and keep-or-revert loop. Decisions enter a show-me-your-work trail as they occur, followed by a whole-product check.

### Expected result

The designed playbook, rigor rationale, decision-trail path, verified outcomes, and remaining work.

### Dependencies and limits

Starts from z-mode principles. Uses architect for consequential unresolved designs and native workers only across isolated seams. Explicit planning checkpoints remain binding. INCONCLUSIVE is not a passing result. Trail publication requires authorization.

[Full figure-it-out instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/figure-it-out/SKILL.md)

## How {#how}

You need runtime behavior, an onboarding explanation, or a decision about where code belongs.

| Host | Example invocation |
| --- | --- |
| Codex | `$how Explain how webhook admission reaches the execution queue, with entry points and ownership.` |
| Claude Code | `/how Explain how webhook admission reaches the execution queue, with entry points and ownership.` |

### How it works

The agent anchors the question in entry points, callers, data structures, and boundaries. Narrow questions trace directly. Broad questions use 2–3 independent read-only angles, then reconcile the returned slices against code.

### Expected result

A cited overview, key concepts, runtime flow, relevant files, and gotchas at the question’s scale.

### Dependencies and limits

Read-only. Missing delegated slices remain gaps. Uses why for historical motivation because code alone does not prove intent.

[Full how instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/how/SKILL.md)

## In your own words {#in-your-own-words}

Your request is long or messy, and you want to see whether the agent understood your goals and the problem.

| Host | Example invocation |
| --- | --- |
| Codex | `$in-your-own-words <long or messy ask>` |
| Claude Code | `/in-your-own-words <long or messy ask>` |
| Hermes | `Load zstack:in-your-own-words with skill_view and restate my goals: <long or messy ask>` |

For native plugins, select `zstack:in-your-own-words` through the Codex skill picker or invoke `/zstack:in-your-own-words` in Claude Code.

### How it works

The agent restates, in its own words, what it thinks your goals are and what problem you are trying to solve.

### Expected result

Your goals and the problem, restated in the agent's words. If it got something wrong, correct it in your next message.

### Dependencies and limits

Explicit-only on all hosts. The restatement covers your goals and problem, not the agent's own reply; use [bro](#bro) to simplify the agent's last message. The skill asks only for the restatement; it does not wait for confirmation.

[Full in-your-own-words instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/in-your-own-words/SKILL.md)

## Interrogate {#interrogate}

You want an adversarial review of a defined diff, set of files, or design.

| Host | Example invocation |
| --- | --- |
| Codex | `$interrogate Review the working-tree queue changes for correctness. Return findings only.` |
| Claude Code | `/interrogate Review the working-tree queue changes for correctness. Return findings only.` |

### How it works

The agent pins scope and restates the intent, then gives 2–3 independent adversaries their own worktrees outside your checkout. When a Codex or Claude CLI from a family other than the coordinator's is installed, one adversary runs through it for a second model family, unless that CLI's sandbox blocks the project's checks. Each must prove every finding with a run against the real code. The agent reruns each finding's command in a fresh isolated worktree, keeps only failures that break the intent, and merges shared root causes.

### Expected result

The intent, each verified finding with its command, output, broken intent, and the adversaries that found it, and a Dropped list counting each adversary's unproven findings and why.

### Dependencies and limits

Review does not apply fixes. Your checkout and unrelated dirty work stay untouched; the agent removes the worktrees it created. Adversaries run code, so findings need a runnable target. Style, naming, and hypothetical risks are dropped. If native agents are unavailable, the review is labeled parent-only.

[Full interrogate instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/interrogate/SKILL.md)

## Maintain a verification skill {#maintain-verification-skill}

An existing verification skill or feature map may have drifted from the application.

| Host | Example invocation |
| --- | --- |
| Codex | `$maintain-verification-skill Audit this project’s verify-admin skill and exercise every mapped feature.` |
| Claude Code | `/maintain-verification-skill Audit this project’s verify-admin skill and exercise every mapped feature.` |

### How it works

The agent locates the canonical verification directory, reconciles its feature index, and assigns bounded read-only source readers per feature. The coordinator merges recipes and owns all live driving. It health-checks instances, captures evidence for every feature, cleans failed attempts, and re-drives every harness correction.

### Expected result

A clean, changed, or blocked outcome, with source and live coverage, proven local corrections, unreachable prerequisites, and product gaps.

### Dependencies and limits

Edits stay inside the verification skill directory. Product regressions are reported, not repaired or hidden in docs. Every feature needs a live pass. Several candidate skills require target selection. No target routes to create-verification-skill.

[Full maintain-verification-skill instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/maintain-verification-skill/SKILL.md)

## No comments {#no-comments}

You want to review redundant comments, correctness suppressions, or workarounds.

| Host | Example invocation |
| --- | --- |
| Codex | `$no-comments Review unnecessary comments in the parser. Do not edit files.` |
| Claude Code | `/no-comments Review unnecessary comments in the parser. Do not edit files.` |

### How it works

An available `comment-sicko` role or equivalent read-only native reviewer returns locations, proposed removals, refactor targets, evidence, and exceptions. Role selection, scoped briefs, and reporting capability gaps follow the [native contract](../../skills/z-mode/references/native-hosts.md#delegation). The parent checks claims and investigates ambiguous constraints through how or why. Authorized edits fix root causes before removing suppressions and then verify replacements.

### Expected result

Accepted and rejected findings, any explicitly authorized edits, proof, and unresolved constraints.

### Dependencies and limits

Protects legal headers, public contracts, external constraints, and necessary suppression explanations. Review alone does not authorize deletion or unrelated refactors.

[Full no-comments instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/no-comments/SKILL.md)

## Z mode {#z-mode}

You want evidence-driven engineering for the current conversation.

| Host | Example invocation |
| --- | --- |
| Codex | `$z-mode Fix the reconnect bug using the project’s existing harness.` |
| Claude Code | `/z-mode Fix the reconnect bug using the project’s existing harness.` |

### How it works

The mode grounds work in runtime flow and callers, selects only the relevant playbook, and loads principles when they change a decision. Simple tasks run directly. Requested delegation uses the selected execution method with exclusive write scopes, terminal results, and artifact inspection. Enable [Herdr](#herdr-workflow) once for the session to use it alongside existing playbooks; native execution remains the default. Checks target the real outcome.

### Expected result

Task-sized changes or a scoped investigation, with actual evidence, meaningful tradeoffs, and explicit proof gaps.

### Dependencies and limits

Persists until you say stop z-mode or choose another style, subject to retained conversation context. Plan-only requests remain read-only. Commits, pushes, messages, merges, and deployments remain separate requested actions. Optional plugins are not assumed.

[Full z-mode instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/z-mode/SKILL.md)

## Papercut {#papercut}

A zstack skill gave the agent a wrong instruction, left out a prerequisite, failed silently, or forced a workaround, and you want a record to follow up on later. It works even when the task succeeded.

| Host | Example invocation |
| --- | --- |
| Codex | `$papercut record the missing package check in the feature playbook` or `$papercut export <id>` |
| Claude Code | `/papercut record the missing package check in the feature playbook` or `/papercut list` |
| Hermes | `Load zstack:papercut with skill_view and record the missing package check in the feature playbook.` |
| Any host, in z-mode | `Record papercuts as you go.` |

The Codex and Claude Code rows are linked-install examples. For native plugins, select `zstack:papercut` through the Codex skill picker or invoke `/zstack:papercut` in Claude Code.

### How it works

The agent writes a short structured report and saves it with a bundled standard-library helper. The helper runs a local secret scanner: BetterLeaks when installed, otherwise gitleaks. The report names the zstack component, host, zstack version, kind of problem, what was tried, what was expected, what happened, whether it blocked progress, and any workaround. A suspected fix is optional and kept apart from these observations. Field length limits keep transcripts and raw logs out. When it saves a report, the helper removes the credentials the scanner finds. It also removes an `Authorization` value that starts with an auth scheme, the `name=value` pairs of a `Cookie` header, and the user part of a URL, which the scanners miss. Everything else stays as private local evidence. Export redacts aggressively, because you edit the draft before sharing it. It checks each word and removes paths, URLs, hosts and ports, domains, emails, session IDs, and values after credential keys or flags. The scanner then checks the finished draft, and a finding stops the export.

During a z-mode workflow, you can ask the agent to record papercuts as you go. The agent then records zstack friction without asking first, marks those reports as opt-in, and lists their IDs in its final report. Saying stop, stopping z-mode, or finishing the workflow ends capture. Installing or enabling zstack never starts it.

`export` renders one report as a Markdown draft with a suggested title. You review and edit it, then decide whether to file it.

### Expected result

`saved <id>: <path>` for a new report. `list` shows one line per report, `list --component <name>` shows one component's reports, and `list --json` returns full reports so the agent can group repeats. `show` prints one report, `delete` removes reports and their drafts, and `path` prints the store directory. `export` writes `drafts/<id>.md` in the store.

### Dependencies and limits

Explicit-only on all hosts. Needs BetterLeaks (`brew install betterleaks`) or gitleaks on `PATH`; without one, or when a scan fails, nothing is saved or exported. The scanner runs locally on stdin with live validation off and `gitleaks:allow` comments ignored. Also needs `uv` and an installed Python 3.12 or newer; the helper runs with `uv run --offline --no-python-downloads`, so it never downloads an interpreter or package. Reports are owner-only files in `~/.local/state/zstack/papercuts` (or `$XDG_STATE_HOME/zstack/papercuts`, or `%LOCALAPPDATA%\zstack\papercuts` on Windows). Set `ZSTACK_PAPERCUT_DIR` to an absolute path to use another directory. The helper refuses a store inside a Git checkout or the zstack install tree, ignoring a repository rooted at your home directory or above, such as a dotfiles repository. It leaves the mode of an existing directory alone, refuses a symbolic-linked `reports/` or `drafts/` for every command, and on Windows relies on `%LOCALAPPDATA%` being per-user rather than on file modes. The store belongs to your operating-system user and is shared by every host on that machine. It is not synced to other machines, and it survives new sessions and plugin refreshes. To remove everything, delete the directory.

A failed write prints `papercut: not saved:` and the reason, and the task continues. A host sandbox can deny the write. For a report you asked for, the agent asks once to rerun the helper outside the sandbox, or gives you the command. For an opted-in report, it names the unsaved report's component and summary in its final report, without the rest of the unscanned text. Redaction is best-effort, so read every draft before sharing it. It also removes harmless text: every `name:number` except a file reference becomes `<host>`, so `exit:127` does, and `Passwordless=true` loses its value. `delete` removes default drafts; drafts written with `--output` are yours to delete. Capture and export never use the network, a GitHub token, a browser, a prefilled issue URL, or `gh issue create`. This repository does not accept external issues; its maintainer files reports by hand. The report structure follows [Uber's papercut workflow](https://www.uber.com/us/en/blog/optimizing-ubers-agent-skills/#continuous-improvement-and-agents-filing-their-own-bugs) without its central intake.

[Full papercut instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/papercut/SKILL.md)

## Ketchup {#ketchup}

You want to catch up on this chat since your last message and decide anything still awaiting you.

When one decision covers several items, each item retains its identity, user impact, evidence, risk, and any differing recommendation. A count or link cannot replace this context; the reply grows to cover the whole batch.

| Host | Example invocation |
| --- | --- |
| Codex | `$ketchup` |
| Claude Code | `/ketchup` |
| Hermes | `Load zstack:ketchup with skill_view and catch me up on this chat.` |

For native plugins, select `zstack:ketchup` through the Codex skill picker or invoke `/zstack:ketchup` in Claude Code.

### How it works

The agent summarizes work after your preceding human message; notifications and worker reports do not move that boundary. It takes a current read-only snapshot of relevant PRs, CI, branches, and existing agents where tools and access permit. Earlier unresolved decisions are included; later answers remove resolved ones.

### Expected result

A plain-language reply aiming for about 150 words, including visual and table text, with more space when needed for every unresolved decision, material risk, and evidence gap. It opens with how many things need you; if nothing changed and nothing waits, it says so and stops, retaining any coverage gap. Otherwise it summarizes consequential results, current status, and remaining agent work. Each decision includes feasible options and tradeoffs, a recommendation and reason, prerequisites or irreversible effects, and the consequence of no answer, or explicitly says it is unknown. Report an unasked irreversible step waiting on the user without inventing a no-answer consequence. Visuals are optional: use existing captures, tables, diffs, trees, or diagrams only when they clarify status or a decision better than prose. Missing captures and unsupported comparisons remain explicit gaps. Supporting links supplement a self-contained summary.

### Dependencies and limits

Explicit-only on all hosts. Uses available conversation evidence, native history/status readers, and GitHub readers or an already available authenticated `gh`. Missing history, tools, access, captures, or rendering are disclosed. HumanLayer's show-me guidance is adapted into a bundled reference; no separate skill installation is needed. Comparisons stay in chat and use recorded evidence, with proposals and unknowns labeled. The invocation stays read-only, writes no visual files, launches no app or job, creates no new agents, and takes no proposed action. Existing workers can continue. [Recall](#recall) rebuilds context across sessions.

[Full ketchup instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/ketchup/SKILL.md)

## Recall {#recall}

You need current context across recent sessions before starting or resuming work.

| Host | Example invocation |
| --- | --- |
| Codex | `$recall Recall my queue work in this repository from the last week and identify the next step.` |
| Claude Code | `/recall Recall my queue work in this repository from the last week and identify the next step.` |

### How it works

The agent pins workspace, topic, and time window before reading scoped session evidence. It extracts goals, decisions, open threads, corrections, and artifact pointers, then checks live branch, SHA, dirty state, and relevant PR status.

### Expected result

A short context capsule, accurate per-thread status, recurring blockers, and one next action.

### Dependencies and limits

Unavailable history and digest-based evidence are labeled. Adjacent work is excluded unless it blocks the task. A single-session resume belongs to session-pickup. A catch-up on the current chat belongs to [ketchup](#ketchup). Habit mining belongs to automate-me.

[Full recall instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/recall/SKILL.md)

## Reflect {#reflect}

The active session contains lessons worth proposing as durable skill guidance.

| Host | Example invocation |
| --- | --- |
| Codex | `$reflect Reflect on this session and propose skill changes. Do not apply them yet.` |
| Claude Code | `/reflect Reflect on this session and propose skill changes. Do not apply them yet.` |

### How it works

The agent reads scoped session evidence itself, with no reviewer subagents. It keeps a lesson only if it will still hold, would change a future agent's work, and routes to a skill the session used. It reads that skill first and drops what it already says. A skill that should have fired gets its description tuned, and enforceable rules go to the Backlog. It presents Accepted, Rejected, and Backlog proposals. Approved edits go to the skill's source, never an installed copy in a host's plugin cache, and receive metadata, link, and relevant scenario validation.

### Expected result

Grounded proposals or authorized local edits, with the evidence basis and remaining gaps.

### Dependencies and limits

Applying edits requires approval or an existing explicit request that covers them. Filing backlog, writing memory, commits, and PRs are separate actions. A digest fallback remains visible.

[Full reflect instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/reflect/SKILL.md)

## Setup zstack {#setup-zstack}

You need to inspect zstack discovery or configure requested native agent models.

| Host | Example invocation |
| --- | --- |
| Codex | `$setup-zstack Inspect Codex zstack discovery and report installed versus loaded agents without changing settings.` |
| Claude Code | `/setup-zstack Inspect Claude Code zstack discovery and report installed versus loaded agents without changing settings.` |

### How it works

The agent checks the selected host’s discovery and installation collisions. For a requested model change, it verifies current native configuration and documentation, previews exact fields, and preserves unrelated settings. A fresh session checks explicit invocation and a delegated read-only investigation.

It also inspects project formal tooling (models, proofs, and verifier commands) and skills. When relevant races, retries, or state invariants lack suitable coverage, it offers [create-formal-verification-skill](#create-formal-verification-skill) once. Acceptance leads to instructions for the user to explicitly invoke the generator through the selected host; declining continues setup.

### Expected result

An installed-versus-loaded report, requested configuration changes, collision reports, and actual host verification or its gap, plus a conditional formal-verification offer and user-invocation handoff. Setup does not generate the verification skill merely because the offer was accepted.

### Dependencies and limits

Defaults to native model inheritance. Bundled roles are z-agent and comment-sicko. Modified agent copies survive installer reruns. Model entitlement, unsupported identifiers, and effort-suffixed IDs are never inferred. Delegation may be unavailable.

[Full setup-zstack instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/setup-zstack/SKILL.md)

## Reframe {#reframe}

Use reframe when you can describe what you want to build but lack the vocabulary to ask for it. For instance, “Two people edit the same note and one person's changes disappear.” Reframe reads your description and relevant files, distinguishes plausible interpretations, and ranks terms with checked examples. Review the rewritten brief or take it to [sharpen](#sharpen).

| Host | Explicit invocation |
| --- | --- |
| Codex | `$reframe <brief>` |
| Claude Code | `/reframe <brief>` |
| Hermes | `Load zstack:reframe with skill_view and reframe this brief.` |

[Full reframe instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/reframe/SKILL.md)

## Sharpen {#sharpen}

You want a stronger prompt to review before starting a task.

| Host | Example invocation |
| --- | --- |
| Codex | `$sharpen Write a migration guide for the v2 config format; leave the rollout strategy open.` |
| Claude Code | `/sharpen Write a migration guide for the v2 config format; leave the rollout strategy open.` |
| Hermes | `Load zstack:sharpen with skill_view, then rewrite: Write a migration guide for the v2 config format; leave the rollout strategy open.` |

### How it works

Briefly identifies what an expert would add, the original source material, specific methods and tools, and an independent check. It then returns a complete rewritten prompt that preserves the goal and constraints. The rewrite asks the agent to prototype any choice an experiment can settle and recommend an option from what it observed, and leaves product or preference choices to you.

### Expected result

A prompt ready for your review and later submission. The underlying task is not performed. If you want execution, send the reviewed rewrite separately, optionally with z-mode.

### Dependencies and limits

Explicit invocation only. Unknown source contents, tool availability, and user decisions stay conditional or unresolved. Sharpen does not invoke another workflow or treat the prompt being rewritten as authorization to act.

[Full sharpen instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/sharpen/SKILL.md)

## Show me {#show-me}

Explain the current topic with the smallest useful visual.

| Host | Example invocation |
| --- | --- |
| Codex | `$show-me How does a save request reach the daemon?` |
| Claude Code | `/show-me How does a save request reach the daemon?` |
| Hermes | Load `zstack:show-me` with `skill_view` and name the topic. |

For native plugins, select `zstack:show-me` through the Codex skill picker or invoke `/zstack:show-me` in Claude Code.

### How it works

The agent picks one or a few views: pseudocode, a call tree, a component tree, a file tree, a diff of one of these, a whole code block, or a Mermaid diagram. It renders each Mermaid diagram with Sketch as a visible shell command, `sketch - -f text -color always -cols 80`, so the colored terminal output is the diagram. It does not paste the captured escapes into the reply. Where the user may not see command output, such as a messaging gateway or remote session, it also puts a plain `-color never` drawing in a fenced text block. For a visual too dense for text, it writes one focused HTML file and opens it. In a remote or headless session, it sends the file through the host instead, or gives its path.

### Expected result

Short text with each visual beside the point it supports. Mermaid diagrams appear as colored Sketch output, not raw Mermaid source, plus a plain copy where the output may not reach the user.

### Dependencies and limits

Explicit-only on all three hosts. The skill body also stops if the agent loaded it without being asked. Mermaid views require the standalone `sketch` CLI and follow the [Sketch](#sketch) skill's install, check, and split rules, with color on instead of off. Color shows only where the host displays command output with ANSI color. Adapted from HumanLayer's show-me under the MIT license.

[Full show-me instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/show-me/SKILL.md)

## Show me your work {#show-me-your-work}

A long-running task needs a durable record of decisions and their evidence.

| Host | Example invocation |
| --- | --- |
| Codex | `$show-me-your-work Keep a migration trail and save the audited review in Obsidian.` |
| Claude Code | `/show-me-your-work Keep a migration trail and save the audited review in Obsidian.` |

### How it works

The agent maintains one append-only TSV with ts, phase, decision, why, evidence, and result. It logs decisions and checkpoints rather than every command. Each run tracks its own start boundaries. Before handoff, it audits its rows against scoped session evidence and obtains an independent read-only trail review when available.

### Expected result

The canonical local log, a verified Obsidian review link and ID, and a final Attention section naming the reviewer and any flags. Wrong entries receive superseding rows. The review preserves scoped row numbers and reversal reasons. A later handback links to its predecessor.

### Dependencies and limits

Defaults to an uncommitted working artifact. The bundled log helper resolves from the loaded skill’s real directory and sanitizes tabs, newlines, and spreadsheet formula prefixes. History gaps and parent-only review are labeled. [Run reviews](../guide/04-long-work.md#review-a-run-in-obsidian) require verified templates and vault write authority. Without either, the review stays pending. Commit requires separate authorization.

[Full show-me-your-work instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/show-me-your-work/SKILL.md)

## Swarm {#swarm}

The task needs partitioned parallel coverage, independent races, or a mixture.

| Host | Example invocation |
| --- | --- |
| Codex | `$swarm Use three read-only workers to trace API, database, and UI effects of this change.` |
| Claude Code | `/swarm Use three read-only workers to trace API, database, and UI effects of this change.` |

### How it works

The agent declares the done predicate and selection rule, then creates the smallest useful native worker set. Briefs define slices, write limits, exclusive output, checks, and PASS, ISSUES, or BLOCKED receipts. It waits for terminal results, inspects receipts, and drains or cancels remaining writers after a race.

### Expected result

A consolidated table, evidenced findings, the selection rule, actual identities when exposed, and gaps.

### Dependencies and limits

Workers stay within host concurrency and isolate worktrees, data, and ports where needed. Cloud placement is not assumed. Measurements require exact SHAs, workloads, samples, and methods. Missing required coverage is not a pass.

[Full swarm instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/swarm/SKILL.md)

## TDD {#tdd}

You requested a failing regression test, or the bug has an obvious cheap local test target.

| Host | Example invocation |
| --- | --- |
| Codex | `$tdd Add a failing regression test for duplicate admission, then fix it and show the before-and-after result.` |
| Claude Code | `/tdd Add a failing regression test for duplicate admission, then fix it and show the before-and-after result.` |

### How it works

The agent identifies intended behavior and the smallest reproduction, selects an existing narrow test path, and runs the new test before changing production code. It verifies the failure cause, applies a focused fix, and reruns the regression and relevant nearby checks.

### Expected result

Named failing-before and passing-after evidence, or the reason that a practical failing test was unavailable and the closest executable check used.

### Dependencies and limits

Does not create broad harnesses, brittle mocks, expensive infrastructure, or unrelated fixtures to force TDD. Existing assertions are not weakened to match a bug. Deterministic checks are preferred for flaky behavior.

[Full tdd instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/tdd/SKILL.md)

## Teach {#teach}

You want to understand a subsystem or body of work at your own pace.

| Host | Example invocation |
| --- | --- |
| Codex | `$teach Teach me how queue coalescing works and why this project uses it.` |
| Claude Code | `/teach Teach me how queue coalescing works and why this project uses it.` |

### How it works

The agent uses how for mechanisms and scoped why research for rationale, then combines their findings in plain language. It starts with a small complete explanation and adds depth as you ask. Diagrams grow progressively when the flow or layout benefits from them.

### Expected result

The explanation itself, grounded in the real code and retaining why’s confidence language.

### Dependencies and limits

Read-only teaching does not change code. Narrow questions need less research. Broad questions may use bounded read-only slices. Unavailable diagram tools get a disclosed textual fallback. No quizzes or forced pacing.

[Full teach instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/teach/SKILL.md)

## Technical writing {#technical-writing}

You need documentation, an RFC, a README, or a review of technical prose.

| Host | Example invocation |
| --- | --- |
| Codex | `$technical-writing Review docs/install.md for clear reference structure and unambiguous instructions.` |
| Claude Code | `/technical-writing Review docs/install.md for clear reference structure and unambiguous instructions.` |

### How it works

The agent selects a Diátaxis mode, applies Google developer style, limits each sentence to a clear thought or instruction, and removes ambiguous syntax with Global English rules. It uses actual repository symbols and applies unslop to the writing.

### Expected result

Clearer technical writing with a consistent document purpose, concrete names, readable sentences, and preserved meaning.

### Dependencies and limits

The rules serve clarity rather than mechanical compliance. Product UI copy follows product guidelines. Counts and trees must match the repository state.

[Full technical-writing instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/technical-writing/SKILL.md)

## PR and MR descriptions {#pr}

Use `$pr` in Codex or `/pr` in Claude Code to publish the current task. “Open a draft MR against main” also selects this workflow. “Give me a local draft of the body” produces Markdown locally.

When publication starts on the target repository’s base branch, the skill switches to a fresh task branch before committing or pushing. It commits clearly scoped task changes, pushes to the source branch as needed, and creates or updates the matching request. GitHub, Forgejo, and GitLab have publishing instructions. It reads back the body, branch, and readiness, then returns the request URL. Other forges without a usable integration get ready-to-paste Markdown.

Every body opens with one sentence explaining why, followed by Change and Merge risk. In Change, prefer a compact `diff` block to show how an existing contract, structure, or execution path changes. For a mostly new structure, show the resulting shape. Under Merge risk, reversibility stays visible. Reviewers can expand `:boom: Blast Radius` for the affected scope, then `Verification` for checks and outcomes. The author hears about any default repository template separately. Task evidence can be attached on the same forge. A requested local copy or a failed publication leaves a durable Markdown file.

[Full pr instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/pr/SKILL.md)

## Land a PR {#land-pr}

Invoke `land-pr` to babysit one existing PR through squash merge. Omit the argument for the current branch’s unique open PR, or supply a PR number or URL.

| Host | Example invocation |
| --- | --- |
| Codex plugin | `$zstack:land-pr 42` |
| Claude Code plugin | `/zstack:land-pr 42` |
| Hermes | Load `zstack:land-pr` with `skill_view` for PR 42. |

Linked installs use `$land-pr` or `/land-pr`. Invoking the skill authorizes the agent to verify human and automated feedback, commit and push fixes to the PR branch, reply to reviews, resolve addressed threads, retry transient CI failures and squash merge. Add “don’t merge” to stop at merge-ready or “status only” for one read-only check.

The agent reassesses trust on each new head. Forks and other untrusted changes require disposable verification without credentials or access to the publication checkout. If isolation is unavailable, the agent reports the blocker before running PR code. Fixes can only fast-forward the source branch from the exact commit reviewed.

The agent watches during the session and checks each new head for fresh feedback and CI results. It merges only when all applicable checks pass, required reviews are satisfied and the forge can squash the verified commit. You get the PR link, fixes, check results and merge SHA, or the exact blocker. Opening a PR with [pr](#pr) leaves this workflow off.

[Full land-pr instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/land-pr/SKILL.md)

## Python best practices {#python-best-practices}

You want Python scripts, packages, or reviews guided by uv, Ruff, mypy, extensive type hints, and Pydantic validation.

| Host | Example invocation |
| --- | --- |
| Codex | `$python-best-practices Add a typed JSON importer with Pydantic boundary validation.` |
| Claude Code | `/python-best-practices Add a typed JSON importer with Pydantic boundary validation.` |

### How it works

Uses uv for Python operations wherever supported, Ruff for both formatting and linting, and mypy for type checking. External data is parsed into typed Pydantic models or through TypeAdapter. Examples cover standalone scripts, packages, checking configuration, boundary tests, and internal domain variants.

### Expected result

Scoped Python changes with precise annotations, validated inputs, and reported formatting, lint, type-check, and runtime-test evidence.

### Dependencies and limits

Codex agents may select this skill automatically for Python work; Claude Code invocation remains explicit. Reuses type-system and boundary principles. Examples target Python 3.11+ and Pydantic 2; adapt to the project's supported versions. Existing packaging is not silently migrated, and static checks do not prove runtime behavior.

[Full python-best-practices instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/python-best-practices/SKILL.md)

## TypeScript best practices {#typescript-best-practices}

You want TypeScript changes or review guided by explicit domain and boundary types.

| Host | Example invocation |
| --- | --- |
| Codex | `$typescript-best-practices Review src/admission.ts for invalid states, unsafe casts, and boundary validation.` |
| Claude Code | `/typescript-best-practices Review src/admission.ts for invalid states, unsafe casts, and boundary validation.` |

### How it works

The agent applies discriminated unions, validated brands, constructive types, and the simplest total representation where they improve correctness. It treats external data as unknown, prefers installed schemas and derived types, uses narrowing and exhaustiveness, and verifies behavior through real tests.

### Expected result

Scoped TypeScript findings or requested changes that encode valid states and validate data at entry points.

### Dependencies and limits

Uses principle-type-system-discipline when it changes a decision. New stronger types are justified where loose types force casts or impossible-state failures. Object arguments have hot-path exceptions. Shipped telemetry uses structured logging.

[Full typescript-best-practices instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/typescript-best-practices/SKILL.md)

## Unslop {#unslop}

Requested writing contains filler, jargon, repetitive phrasing, or other AI patterns.

| Host | Example invocation |
| --- | --- |
| Codex | `$unslop Rewrite this PR description in plain English while preserving its technical claims.` |
| Claude Code | `/unslop Rewrite this PR description in plain English while preserving its technical claims.` |

### How it works

The agent scans the stable pattern catalog and rewrites wording, structure, punctuation, and tone. It removes vague attribution and generic conclusions, preserves meaning, and names concrete mechanisms. It allows at most one hedge, "may".

### Expected result

Edited text that matches the intended tone without changing its claims.

### Dependencies and limits

A style rewrite does not establish facts or authorize editing unrelated files. Pattern rules are stable identifiers used by companion skills.

[Full unslop instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/unslop/SKILL.md)

## Why {#why}

You need design rationale, regression history, postmortem context, or evidence for a threshold.

| Host | Example invocation |
| --- | --- |
| Codex | `$why Why does the queue retain tied timestamps? Scope research to Git history and relevant PRs.` |
| Claude Code | `/why Why does the queue retain tied timestamps? Scope research to Git history and relevant PRs.` |

### How it works

The agent traces blame, renamed files, substantive commits, and PR discussion. It maps available evidence sources to relevant categories within the requested topic and time window. Broad independent sources may use read-only investigators. It reconciles citations and contradictions while separating direct evidence, conclusions, inference, speculation, and unknowns.

### Expected result

Cited facts, inferences, competing hypotheses when useful, source gaps, and actual sources searched. Before a change, it derives Preserve, Change, Avoid, and Risk constraints.

### Dependencies and limits

Uses how for runtime behavior. Authentication and connectors are not assumed. Unavailable and unsearched categories are reported. Research does not authorize contacting people or editing records.

[Full why instructions](https://github.com/fullerzz/agent-skills/blob/main/skills/why/SKILL.md)
