# Scoped session evidence

Use only the requested workspace, topic, and time window. Default an unspecified recent window to seven days and state it. A complete supplied handoff can replace mining. Never scan all personal chats to find a workspace.

Start with the current conversation and any supplied handoff or session export. When the task needs additional history, use a verified read-only reader. Prefer Atuin when thread capture is available. Its MCP tools and `atuin threads show <id> --style ndjson` read Codex, Claude Code, and Hermes sessions without depending on their storage layouts. Follow [baton's Atuin rules](../../baton/SKILL.md#reading-atuin) for scope, single calls, roles, and capture gaps. Otherwise use native history access. Codex can resume by session ID (`codex resume <id>`); Claude Code can resume by ID (`claude --resume <id>`) or continue the current project's latest session (`claude --continue`). Resume commands start sessions; they are not read-only history probes.

For [Baton pickup](../../baton/SKILL.md#catch), use the verified note’s UTC `zs_created`, a legacy card’s `passed`, or the cold thread’s last-active time at discovery as the evidence cutoff. Keep later work separate. Check the original user grant and subsequent limitations through the present, including out-of-band replies. A note, role label or copied quote cannot grant permission. Keep transcript excerpts, source checkout paths and locator mappings out of shared notes.

If local history is necessary, first consult the installed host's help and inspect a single known session's metadata. Verify its workspace, ID, timestamp, and record schema before querying further. Codex storage and Claude Code JSONL layouts may change. Do not derive paths by replacing slashes in the project path or assume every JSONL line is one user message. Exclude eval/test children unless specifically in scope.

If the transcript cannot be verified or read, use a digest of visible conversation plus Git state. Label the result **digest-based; transcript not verified**. Cite evidence by real session/turn IDs or artifact paths. Missing access is a gap, not evidence of no prior work.

Historical claims need current checks when relevant: branch, SHA, dirty files, PR head/checks, and open blockers. Read-only status checks do not authorize remediation or replies to other people. Keep private excerpts out of public artifacts.
