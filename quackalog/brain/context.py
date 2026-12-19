import sys
import time
from concurrent.futures import ThreadPoolExecutor
from functools import cache

from quackalog.brain.summary import saved_summary
from quackalog.core.settings import COMMITS_REFRESH_SECONDS, CONTEXT_LINE_LENGTH, CONTEXT_ROWS
from quackalog.git.git_info import load_git_config, origin_path, require_repo
from quackalog.git.github import recent_commits
from quackalog.journal.journal import recent_entries
from quackalog.store.db import newest, person_rows, team_rows
from quackalog.store.keys import DECISION, id_after, person_key, repo_key, task_prefix
from quackalog.team.teams import member_names, members

UNFINISHED = {"open", "stuck"}


def clip(text):
    return text[:CONTEXT_LINE_LENGTH]


def summary_lines(user_id, code, names):
    return [saved_summary(user_id, code).get("text", "")]


def team_lines(user_id, code, names):
    return [f"{names[id_after(row['pk'])]}: {row['role']}" for row in members(code)]


def decision_lines(user_id, code, names):
    rows = team_rows(repo_key(code), DECISION, **newest(CONTEXT_ROWS))
    return [f"{names[id_after(row['pk'])]}: {clip(row['text'])}" for row in rows]


def task_line(row, names):
    giver, assignee = names[row["from"]], names[id_after(row["pk"])]
    return f"{row['title']} ({row['status']}, from {giver} to {assignee})"


def task_lines(user_id, code, names):
    me, prefix = person_key(user_id), task_prefix(code)
    rows = {row["sk"]: row for row in person_rows(me, prefix) + team_rows(me, prefix)}
    return [task_line(row, names) for row in rows.values() if row["status"] in UNFINISHED][:CONTEXT_ROWS]


def commit_line(commit):
    info = commit["commit"]
    return f"{info['author']['name']}: {info['message'].splitlines()[0]}"


# GitHub is the slowest source, so its answer is reused until `period` changes.
@cache
def read_commits(period):
    repo_path = origin_path(load_git_config(require_repo()))
    return read_source(recent_commits, repo_path) if repo_path else []


def commit_lines(user_id, code, names):
    commits = read_commits(time.time() // COMMITS_REFRESH_SECONDS)
    return [commit_line(commit) for commit in commits[:CONTEXT_ROWS]]


def journal_lines(user_id, code, names):
    return [clip(row["text"]) for row in recent_entries(user_id, code)]


SOURCES = {
    "Project summary": summary_lines,
    "Team": team_lines,
    "Latest decisions, newest first": decision_lines,
    "Unfinished tasks": task_lines,
    "Commits in the last day": commit_lines,
    "The developer's latest notes, oldest first": journal_lines,
}


# One source failing (GitHub without a token, say) must not cost the whole answer.
def read_source(source, *details):
    try:
        return [line for line in source(*details) if line]
    except Exception as error:
        print(f"{source.__name__} skipped: {error}", file=sys.stderr)
        return []


def section(title, lines):
    return f"{title}:\n" + "\n".join(f"- {line}" for line in lines)


def build_context(user_id, code):
    names = {**member_names(code), user_id: "You"}
    with ThreadPoolExecutor() as pool:
        found = list(pool.map(lambda source: read_source(source, user_id, code, names), SOURCES.values()))
    return "\n\n".join(section(title, lines) for title, lines in zip(SOURCES, found) if lines)
