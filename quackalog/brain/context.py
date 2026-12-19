import sys
import time
from functools import cache

from quackalog.brain.summary import saved_summary
from quackalog.core.background import in_parallel
from quackalog.core.settings import COMMITS_REFRESH_SECONDS, CONTEXT_LINE_LENGTH, CONTEXT_ROWS
from quackalog.git.git_info import load_git_config, origin_path, require_repo
from quackalog.git.github import recent_commits
from quackalog.journal.journal import recent_entries
from quackalog.team.teams import members
from quackalog.team.todos import describe_todo, unfinished_todos


def clip(text):
    return text[:CONTEXT_LINE_LENGTH]


# Every source gets the same details: how to ask the team, the team code, and the people by id.
def summary_lines(ask_team, code, people):
    return [saved_summary(code).get("text", "")]


def team_lines(ask_team, code, people):
    return [f"{person['name']}: {person['role']}" for person in people.values()]


def decision_lines(ask_team, code, people):
    decisions = ask_team("decisions", limit=CONTEXT_ROWS)
    return [f"{people[decision['id']]['name']}: {clip(decision['text'])}" for decision in decisions]


def task_lines(ask_team, code, people):
    return [describe_todo(todo) for todo in unfinished_todos(code)[:CONTEXT_ROWS]]


def commit_line(commit):
    info = commit["commit"]
    return f"{info['author']['name']}: {info['message'].splitlines()[0]}"


# GitHub is the slowest source, so its answer is reused until `period` changes.
@cache
def read_commits(period):
    repo_path = origin_path(load_git_config(require_repo()))
    return read_source(recent_commits, repo_path) if repo_path else []


def latest_commits():
    return read_commits(time.time() // COMMITS_REFRESH_SECONDS)


def commit_lines(ask_team, code, people):
    return [commit_line(commit) for commit in latest_commits()[:CONTEXT_ROWS]]


def journal_lines(ask_team, code, people):
    return [clip(row["text"]) for row in recent_entries(code)]


SOURCES = {
    "Project summary": summary_lines,
    "Team": team_lines,
    "Latest decisions, newest first": decision_lines,
    "The developer's unfinished to-dos": task_lines,
    "Commits in the last day": commit_lines,
    "The developer's latest notes, oldest first": journal_lines,
}


# One source failing (GitHub without a token, or the team's network) must not cost the whole answer.
def read_source(source, *details):
    try:
        return [line for line in source(*details) if line]
    except Exception as error:
        print(f"{source.__name__} skipped: {error}", file=sys.stderr)
        return []


def section(title, lines):
    return f"{title}:\n" + "\n".join(f"- {line}" for line in lines)


def people_by_id(ask_team, user_id):
    people = {person["id"]: person for person in read_source(members, ask_team)}
    return {**people, user_id: {**people[user_id], "name": "You"}} if people else {}


def build_context(ask_team, user_id, code):
    people = people_by_id(ask_team, user_id)
    found = in_parallel(lambda source: read_source(source, ask_team, code, people), SOURCES.values())
    return "\n\n".join(section(title, lines) for title, lines in zip(SOURCES, found) if lines)
