# Opening a PR
Run only when publication is part of the user's request.
Follow the shared [pr skill](../../pr/SKILL.md) to identify the target, prepare scoped commits, write the description, publish, and verify the result. Preserve the enclosing task’s authorization and any stack tooling. Use an isolated worktree when needed. Commit bodies do not restate the subject.

## Stacks and readiness

For a requested stack, the first PR targets trunk and each child targets its parent branch. Create or retarget through the chosen tool, read back the actual base, and record the parent commit each child was built on. After a parent merges under explicit landing authority, move its child onto trunk per [Shipping](shipping.md) step 6. Keep each layer's title and body about that layer's diff.

Follow the user's requested draft/ready state and repository policy. Otherwise open ready for review, setting the state explicitly when the tool defaults to draft. Verify the actual state after creation and correct it through the chosen tool when necessary. Ready does not authorize merge or auto-merge.
