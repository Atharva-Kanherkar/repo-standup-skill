# /repo-standup

Generate a corporate-style standup for a repository.

## Usage

`/repo-standup [repo path] [days or since date]`

## Instructions

1. Resolve the repository path from the user argument, defaulting to the current working directory.
2. Run:

```bash
python3 repo-standup/scripts/repo_standup.py "$REPO" --days 2
```

Use `--since YYYY-MM-DD` when the user gives a date. If this command file is copied into another repository, update the script path to point at the installed `repo_standup.py`.

3. Convert the output into a polished corporate standup with these headings:
   - Completed
   - In Progress
   - Next
   - Blockers/Risks
   - Ask/Support Needed

Do not invent work. If there are no commits or dirty files, say that local repo evidence is limited and ask whether to include PRs, issues, CI, or another branch.
