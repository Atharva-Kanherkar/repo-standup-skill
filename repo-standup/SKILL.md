---
name: repo-standup
description: Generate a concise corporate-style standup for a repository from git history, working tree changes, branches, TODOs, and optional issue context. Use when the user asks for a standup, daily update, work completed, what is left, blockers, risks, next steps, repo progress summary, manager update, or corporate status report for a particular repo in Codex or Claude Code.
---

# Repo Standup

## Quick Start

For a repository path supplied by the user, run:

```bash
python3 <this-skill>/scripts/repo_standup.py /path/to/repo --days 2
```

If the user does not supply a path, use the current working directory when it is a git repo. If it is not a git repo, ask for the repository path.

Use `--since YYYY-MM-DD` when the user gives a date range, or `--days N` for recent activity. Use `--format markdown` by default.

## Workflow

1. Resolve the target repo and time window.
2. Run `scripts/repo_standup.py` to gather objective signals from git.
3. Read the generated sections and, if needed, inspect relevant changed files or issue/PR context.
4. Produce the final response in a corporate standup voice:
   - crisp, factual, and manager-ready
   - no jokes, no theatrical phrasing
   - use "Completed", "In Progress", "Next", "Blockers/Risks", and "Ask/Support Needed"
   - mention uncertainty explicitly when evidence is thin
5. Keep the response scoped to the requested repo. Do not invent finished work that is not supported by commits, diffs, TODOs, issues, or user-provided context.

## Output Style

Write like a strong daily standup update in a corporate engineering team:

```markdown
**Standup**
**Completed:** ...
**In Progress:** ...
**Next:** ...
**Blockers/Risks:** ...
**Ask/Support Needed:** ...
```

Prefer short paragraphs or bullets under each heading. Include dates when useful. Group commit hashes only when they help traceability.

## Signal Guidance

Treat merged or local commits in the selected window as completed work. Treat modified, staged, untracked, or branch-ahead files as in progress. Treat TODO/FIXME/HACK markers, failing tests, merge conflicts, dependency errors, and dirty generated outputs as risks or blockers.

When the script reports no commits and no working tree changes, say there is no repo-local evidence of completed work in the selected window and ask whether work happened in another branch, PR, issue tracker, or workspace.

For deeper summaries, inspect:

- `git status --short --branch`
- `git log --since=<date> --oneline --decorate --stat`
- `git diff --stat`
- relevant PRs or issues if the user supplied links or asks for GitHub context

## Claude Code

This repo includes `.claude/commands/repo-standup.md`, which can be copied into a project's `.claude/commands/` directory to expose `/repo-standup`. The command should tell Claude Code to run this same script and then format the response using the style above.
