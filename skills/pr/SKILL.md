---
name: pr
description: Create or update a pull request or merge request when the user invokes pr or explicitly requests publication on GitHub, Forgejo, or GitLab.
---

# PR and MR descriptions

A bare invocation publishes the current task. An explicit request to open or update a PR or MR also selects this workflow. When the user asks only for wording, a preview, or a local draft, return Markdown locally and skip commits, pushes, uploads, and forge writes. “Open a draft MR” requests publication in draft state.

## Prepare the change

1. Resolve the forge, target repository and base, and source repository and branch. Honor an explicit request URL or number in its repository. For an existing request, read its body, title, readiness, base, and head. For a new request, use the requested base, stack parent, or repository default. Resolve ambiguous targets before writing.
2. Before committing or pushing for publication, compare the intended push destination (forge repository identity and full branch ref) with the request’s target repository and base ref. If both match, create and switch to a fresh task branch from the current HEAD with `git switch -c "$task_branch"`, carrying local commits and uncommitted work with it. Use that branch as the source for lookup and creation. A fork’s `main` can target upstream’s `main` because they belong to different repositories.
3. Confirm the selected source branch is checked out before committing. Inspect the complete base-to-head change, relevant task context, and staged, unstaged, and untracked work. Publication covers committing clearly scoped task changes and pushing the source branch as needed. Preserve unrelated work, including staged hunks. Resolve ambiguous ownership before committing.
4. Immediately before every push, inspect the outgoing commits and diff from the selected local source branch. Run `git remote get-url --push --all "$source_remote"` and verify every effective destination identifies the intended source repository. If any URL is missing, ambiguous, or points elsewhere, use a different verified source remote or stop before pushing. Set `source_ref="refs/heads/$source_branch"` and push that exact branch with `git push --no-follow-tags "$source_remote" "$source_ref:$source_ref"`, including when updating a request without a new commit. Never push to the request’s base ref in the target repository.
5. Read the project’s contribution guidance and check the target repository for a default PR or MR template. Use the ZStack format below. Tell the author where the repository template lives and that the project may expect it, outside the published body.

## Write the body

Open with one unheaded sentence explaining why this change exists. Follow it with Change and Merge risk. Under Merge risk, keep reversibility visible, then place Verification and Blast Radius in separate collapsed blocks, in that order.

```markdown
<One sentence of motivation.>

## Change

<What changes for a caller, user, or maintainer? Show the before and after in a focused diff block when an existing structure or behavior changes.>

## Merge risk

**Reversibility** · <One-way or two-way. Explain what a revert can recover.>

<details>
<summary>Verification</summary>

<What was checked, what happened, and what relevant behavior remains unverified?>

</details>

<details>
<summary>:boom: Blast Radius</summary>

<Classify the impact and identify the affected users, data, or execution paths.>

</details>

<Overall risk label>
```

- **Change.** Use the project’s vocabulary. Prefer a short fenced `diff` block for changes to an existing API contract, schema, component tree, or execution path. Sketch the change with real names, `-` and `+` lines, and just enough context to show ownership or order. When most of the structure is new, show the resulting shape in a language or text block. Use a screenshot for visible UI changes or plain prose when a visual adds no information. Choose a format the target forge can display. Preserve relevant human-written context, issue links, checklist state, and automation markers when refreshing a body.
- **Verification.** Cite observations from the proposed change. Use before/after evidence when available. Name the focused check and its result, attribute human checks, and distinguish CI from local runs. When relevant evidence is missing, run a feasible focused check and report its outcome or the remaining gap. For a performance claim, give one primary comparison with units and link the supporting runs.
- **Evidence attachments.** Publication includes attaching task-specific evidence to the target project on the same forge when supported. Use the returned reviewer-accessible reference beside the claim. If attachment is unavailable, describe what was observed. Keep local paths out of the published body.
- **Merge risk.** Include both assessments on every request. For example, reverting a dropped-column migration can restore the schema while the old values require a backup. Inside Blast Radius, pair a classification such as “Narrow” with concrete scope, such as “Only notification deliveries retried after a provider timeout.”
- **Overall risk.** After the Blast Radius block, replace `<Overall risk label>` with one of these ratings on its own line — `LOW`, `MED`, or `HIGH`. Choose the rating using the likely impact, reversibility, and verification gaps.

For example, a Change section describing when a request is validated could include this sketch:

```diff
 submitRequest
+  validateInput
   enqueueRequest
 processRequest
-  validateInput
   persistRequest
```

## Publish and verify

Use a supported host publishing tool, or follow the [forge workflows](references/forges.md). Write the final Markdown to a temporary body file or pass it as a structured field. On creation, choose a descriptive title and open ready for review unless the user or repository asks for a draft. On update, preserve the title and review state unless the user asks to change them. Re-read the body immediately before updating and reconcile intervening human edits.

Read back the published body, source head, base, URL, and readiness. Compare the returned Markdown with the intended text, allowing line-ending normalization. If a write times out, look up the matching request and inspect it before retrying. Complete any host-required registration, then return the verified request URL and relevant verification gaps.

Keep a durable Markdown copy when requested or when publication fails, including an unverified write. Use the requested destination or a task-specific local file outside temporary storage, and give the author its path. When a forge lacks a usable publishing integration, return ready-to-paste Markdown and identify the unfinished publication step.

Adapted from HumanLayer’s [show-me](https://github.com/humanlayer/skills/tree/4d69d20f6e9b57b4fcf0d501ccfb1be961f0f329/plugins/show-me/skills/show-me) and [visual-pr](https://github.com/humanlayer/skills/tree/4d69d20f6e9b57b4fcf0d501ccfb1be961f0f329/plugins/visual-pr/skills/visual-pr), and Matt Pocock’s [pr](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/pr). [HumanLayer MIT notice](references/HUMANLAYER-LICENSE.txt) · [Matt Pocock MIT notice](references/MATT-POCOCK-LICENSE.txt).
