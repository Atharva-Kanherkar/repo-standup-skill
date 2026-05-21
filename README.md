# Repo Standup Skill

Codex and Claude Code support for generating corporate-style engineering standups from a git repository.

## What It Does

- Summarizes completed work from recent commits.
- Summarizes in-progress work from staged, modified, untracked, and branch status.
- Flags risks from TODO/FIXME/HACK/BLOCKED markers and merge conflicts.
- Produces a manager-ready standup with Completed, In Progress, Next, Blockers/Risks, and Ask/Support Needed.

## Codex Install

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
cp -R repo-standup "${CODEX_HOME:-$HOME/.codex}/skills/repo-standup"
```

Then ask Codex:

```text
Use repo-standup to give me a standup for /path/to/repo since yesterday.
```

## Claude Code Install

Copy the command into a project:

```bash
mkdir -p .claude/commands
cp .claude/commands/repo-standup.md /path/to/project/.claude/commands/repo-standup.md
```

Keep the `repo-standup/scripts/repo_standup.py` path reachable, or edit the command file to point at the installed script.

Then ask Claude Code:

```text
/repo-standup /path/to/repo since 2026-05-20
```

## Direct Script Usage

```bash
python3 repo-standup/scripts/repo_standup.py /path/to/repo --days 2
python3 repo-standup/scripts/repo_standup.py /path/to/repo --since 2026-05-20
```
