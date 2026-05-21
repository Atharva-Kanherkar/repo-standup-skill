#!/usr/bin/env python3
"""Collect repository activity and render a corporate-style standup draft."""

from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


TODO_PATTERN = re.compile(r"\b(TODO|FIXME|HACK|XXX|BLOCKED)\b[:\s-]*(.*)", re.IGNORECASE)


@dataclass
class CommandResult:
    returncode: int
    stdout: str
    stderr: str


def run_git(repo: Path, *args: str) -> CommandResult:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    return CommandResult(proc.returncode, proc.stdout.strip(), proc.stderr.strip())


def require_git_repo(path: Path) -> Path:
    result = run_git(path, "rev-parse", "--show-toplevel")
    if result.returncode != 0:
        raise SystemExit(f"Not a git repository: {path}")
    return Path(result.stdout).resolve()


def since_value(args: argparse.Namespace) -> str:
    if args.since:
        return args.since
    start = dt.date.today() - dt.timedelta(days=args.days)
    return start.isoformat()


def collect_commits(repo: Path, since: str, max_commits: int) -> list[str]:
    fmt = "%h%x09%ad%x09%an%x09%s"
    result = run_git(
        repo,
        "log",
        f"--since={since}",
        f"--max-count={max_commits}",
        "--date=short",
        f"--pretty=format:{fmt}",
    )
    if result.returncode != 0 or not result.stdout:
        return []
    return result.stdout.splitlines()


def collect_status(repo: Path) -> list[str]:
    result = run_git(repo, "status", "--short", "--branch")
    if result.returncode != 0 or not result.stdout:
        return []
    return result.stdout.splitlines()


def collect_stats(repo: Path, since: str) -> tuple[str, str]:
    log_stat = run_git(repo, "log", f"--since={since}", "--stat", "--oneline", "--decorate")
    diff_stat = run_git(repo, "diff", "--stat")
    return log_stat.stdout, diff_stat.stdout


def list_candidate_files(repo: Path) -> list[Path]:
    result = run_git(repo, "ls-files")
    if result.returncode != 0:
        return []
    candidates: list[Path] = []
    skip_dirs = {".git", "node_modules", ".venv", "venv", "dist", "build", "target", ".next"}
    skip_suffixes = {
        ".png",
        ".jpg",
        ".jpeg",
        ".gif",
        ".pdf",
        ".zip",
        ".gz",
        ".tar",
        ".lock",
        ".svg",
        ".ico",
    }
    for rel in result.stdout.splitlines():
        path = Path(rel)
        if any(part in skip_dirs for part in path.parts):
            continue
        if path.suffix.lower() in skip_suffixes:
            continue
        full = repo / path
        try:
            if full.stat().st_size > 250_000:
                continue
        except OSError:
            continue
        candidates.append(path)
    return candidates[: args_global.max_files]


def collect_todos(repo: Path, max_todos: int) -> list[str]:
    todos: list[str] = []
    for rel in list_candidate_files(repo):
        full = repo / rel
        try:
            lines = full.read_text(errors="ignore").splitlines()
        except OSError:
            continue
        for number, line in enumerate(lines, start=1):
            match = TODO_PATTERN.search(line)
            if match:
                detail = match.group(2).strip() or match.group(1).upper()
                todos.append(f"{rel}:{number} - {detail[:140]}")
                if len(todos) >= max_todos:
                    return todos
    return todos


def bulletize(lines: list[str], empty: str, limit: int | None = None) -> str:
    selected = lines[:limit] if limit else lines
    if not selected:
        return f"- {empty}"
    return "\n".join(f"- {line}" for line in selected)


def summarize_commit(line: str) -> str:
    parts = line.split("\t")
    if len(parts) != 4:
        return line
    commit, date, author, subject = parts
    return f"{subject} ({commit}, {date}, {author})"


def render_markdown(repo: Path, since: str, commits: list[str], status: list[str], todos: list[str], log_stat: str, diff_stat: str) -> str:
    completed = [summarize_commit(line) for line in commits]
    in_progress = [line for line in status if not line.startswith("##")]
    branch = next((line for line in status if line.startswith("##")), "## branch unavailable")

    blockers: list[str] = []
    blockers.extend(todos)
    if any("UU " in line or line.startswith(("AA ", "DD ")) for line in status):
        blockers.insert(0, "Merge conflicts detected in working tree status.")

    next_items: list[str] = []
    if in_progress:
        next_items.append("Finish, test, and commit the current working tree changes.")
    if blockers:
        next_items.append("Resolve the highlighted TODO/FIXME/BLOCKED items or confirm they are intentionally deferred.")
    if not next_items:
        next_items.append("Confirm the next priority from the issue tracker or product plan.")

    sections = [
        "**Standup**",
        f"**Repository:** `{repo}`",
        f"**Window:** since `{since}`",
        f"**Branch:** `{branch.removeprefix('## ').strip()}`",
        "",
        "**Completed**",
        bulletize(completed, "No repo-local commits found in this window.", 12),
        "",
        "**In Progress**",
        bulletize(in_progress, "Working tree is clean based on git status.", 16),
        "",
        "**Next**",
        bulletize(next_items, "No next step inferred from repository state."),
        "",
        "**Blockers/Risks**",
        bulletize(blockers, "No explicit blockers detected from git status or TODO markers.", 12),
        "",
        "**Ask/Support Needed**",
        "- Confirm whether this standup should include GitHub PRs/issues, CI results, or work done outside this local branch.",
    ]

    if log_stat:
        changed = [line.strip() for line in log_stat.splitlines() if " file" in line and ("changed" in line or "insertion" in line or "deletion" in line)]
        if changed:
            sections.extend(["", "**Change Volume**", bulletize(changed[:8], "No change volume found.")])
    if diff_stat:
        sections.extend(["", "**Uncommitted Diff Stat**", f"```text\n{diff_stat}\n```"])

    return "\n".join(sections) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a corporate-style repo standup draft.")
    parser.add_argument("repo", nargs="?", default=".", help="Path to the git repository.")
    parser.add_argument("--days", type=int, default=2, help="Look back this many days when --since is omitted.")
    parser.add_argument("--since", help="Git-compatible since date, e.g. 2026-05-20.")
    parser.add_argument("--max-commits", type=int, default=30)
    parser.add_argument("--max-files", type=int, default=500)
    parser.add_argument("--max-todos", type=int, default=20)
    parser.add_argument("--format", choices=["markdown"], default="markdown")
    return parser.parse_args()


args_global = argparse.Namespace(max_files=500)


def main() -> int:
    global args_global
    args = parse_args()
    args_global = args
    repo = require_git_repo(Path(args.repo).expanduser().resolve())
    since = since_value(args)
    commits = collect_commits(repo, since, args.max_commits)
    status = collect_status(repo)
    log_stat, diff_stat = collect_stats(repo, since)
    todos = collect_todos(repo, args.max_todos)
    sys.stdout.write(render_markdown(repo, since, commits, status, todos, log_stat, diff_stat))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
