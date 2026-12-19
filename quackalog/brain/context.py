import sys
import time
from dataclasses import dataclass
from functools import cache

from quackalog.brain.summary import saved_summary
from quackalog.core.background import in_parallel
from quackalog.core.settings import COMMITS_REFRESH_SECONDS, CONTEXT_ROWS
from quackalog.core.text import clip, section
from quackalog.git.git_info import load_git_config, origin_path, require_repo
from quackalog.git.github import describe, recent_commits
from quackalog.journal.journal import matching_entries, recent_entries
from quackalog.team.teams import members
from quackalog.team.todos import describe_todo, unfinished_todos



# What every source gets. `people` holds each teammate by id.
@dataclass(frozen=True)
class Question:
    ask_team: object
    code: str
    people: dict
    text: str


def summary_lines(question):
    return [saved_summary(question.code).get("text", "")]


def team_lines(question):
    return [f"{person['name']}: {person['role']}" for person in question.people.values()]


def decision_lines(question):
    decisions = question.ask_team("decisions", limit=CONTEXT_ROWS)
    return [f"{question.people[decision['id']]['name']}: {clip(decision['text'])}" for decision in decisions]


def task_lines(question):
    return [describe_todo(todo) for todo in unfinished_todos(question.code)[:CONTEXT_ROWS]]



# GitHub is the slowest source, so its answer is reused until `period` changes.
@cache
def read_commits(period):
    repo_path = origin_path(load_git_config(require_repo()))
    return read_source(recent_commits, repo_path) if repo_path else []


def latest_commits():
    return read_commits(time.time() // COMMITS_REFRESH_SECONDS)


def commit_lines(question):
    return [describe(commit) for commit in latest_commits()[:CONTEXT_ROWS]]


def journal_lines(question):
    return [clip(entry["text"]) for entry in recent_entries(question.code)]


def found_lines(question):
    return [clip(f"{entry['time'][:10]}: {entry['text']}") for entry in matching_entries(question.code, question.text)]


SOURCES = {
    "Project summary": summary_lines,
    "Team": team_lines,
    "Latest decisions, newest first": decision_lines,
    "The developer's unfinished to-dos": task_lines,
    "Commits in the last day": commit_lines,
    "The developer's latest notes, oldest first": journal_lines,
    "Older notes about this": found_lines,
}


# One source failing (GitHub without a token, or the team's network) must not cost the whole answer.
def read_source(source, *details):
    try:
        return [line for line in source(*details) if line]
    except Exception as error:
        print(f"{source.__name__} skipped: {error}", file=sys.stderr)
        return []



def people_by_id(ask_team, user_id):
    people = {person["id"]: person for person in read_source(members, ask_team)}
    return {**people, user_id: {**people[user_id], "name": "You"}} if people else {}


def build_context(ask_team, user_id, code, text):
    question = Question(ask_team, code, people_by_id(ask_team, user_id), text)
    found = in_parallel(lambda source: read_source(source, question), SOURCES.values())
    return "\n\n".join(section(title, lines) for title, lines in zip(SOURCES, found) if lines)
