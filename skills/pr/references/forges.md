# Forge workflows

Run Git and forge commands in the target checkout. Select the authenticated host and repository explicitly, including the source repository for forks. Match open requests by source repository, source branch, and base branch. A failed or incomplete lookup is insufficient evidence to create a request. Use the request number or IID for subsequent operations.

## GitHub

- **Find.** List open matches on the target repository with `gh api --hostname "$host" --method GET --paginate "repos/$repo/pulls" -f state=open -f "head=$source_owner:$head" -f "base=$base"`. Confirm the source repository from `head.repo.full_name` on every candidate and select the matching `html_url`. Read a match with `gh pr view "$url" --json body,title,isDraft,headRefName,headRefOid,baseRefName,url`.
- **Create.** Use `gh pr create --repo "$repo" --base "$base" --head "$head_spec" --title "$title" --body-file "$body_file"`. Use the branch for a same-repository request or `user:branch` for a user-owned fork. Add `--draft` when needed. For an organization-owned fork, use `POST /repos/{owner}/{repo}/pulls` on the target repository with the owner-qualified `head`, `base`, `title`, the body file’s contents as `body`, and the intended `draft` boolean. When both repositories belong to the same organization, include the source repository’s short name in `head_repo`. Read back the returned `html_url`.
- **Update and verify.** Use `gh pr edit "$url" --body-file "$body_file"`, then repeat the JSON view. Compare the decoded `body` field.

## Forgejo

Use the authenticated client for the target instance’s `/api/v1` API. Its OpenAPI schema is available at `/swagger.v1.json`. Paths below are relative to the API root.

- **Find.** Page through `GET /repos/{owner}/{repo}/pulls?state=open` on the base repository. Match `head.repo.full_name`, `head.ref`, and `base.ref`. Read the matching `GET /repos/{owner}/{repo}/pulls/{index}`.
- **Create.** Send `POST /repos/{owner}/{repo}/pulls` with `base`, `head`, `title`, and `body` as JSON fields. Use the branch or fork-qualified `owner:branch` for the head. When using `fj` 0.7.0, check for a YAML PR form first. Its CLI parses the body file as a completed form. Use the API path for the ZStack body when a form is present, flag the form to the author, and report any server-enforced rejection with the saved Markdown. Otherwise the CLI command is `fj pr create --repo "$repo" --base "$base" --head "$head_spec" --body-file "$body_file" "$title"` on the selected host. For a draft, use the instance’s recognized work-in-progress title prefix (commonly `WIP: `) and verify draft state.
- **Update and verify.** Send only the `body` field to `PATCH /repos/{owner}/{repo}/pulls/{index}`. Repeat the single-request GET and compare `body`. Check `head.sha`, `base.ref`, `draft`, and `html_url`.

## GitLab

Use the target GitLab instance. In API paths, project IDs are numeric or URL-encoded full paths. An MR’s IID belongs to its target project.

- **Find.** Page through `GET /projects/{target}/merge_requests` with `state=opened`, `source_branch`, and `target_branch`. Confirm `source_project_id` and `target_project_id`. Read the match with `GET /projects/{target}/merge_requests/{iid}`.
- **Create.** Use `glab mr create --repo "$target_url" --source-branch "$head" --target-branch "$base" --title "$title" --description-file "$body_file" --yes`. For a fork, add `--head "$source_url"`. Add `--draft` when needed. The API alternative is `POST /projects/{source}/merge_requests` with `target_project_id`, `source_branch`, `target_branch`, `title`, and `description`. For a draft via API, use GitLab’s `Draft: ` title prefix.
- **Update and verify.** Use `glab mr update "$iid" --repo "$target_url" --description-file "$body_file"` or send just `description` to `PUT /projects/{target}/merge_requests/{iid}`. Read the target MR again and compare `description`. Check `sha`, `target_branch`, `draft`, and `web_url`.
- **Attach evidence.** Where supported, upload to `POST /projects/{target}/uploads` and place the returned Markdown in the intended body before writing it.
