import json
import os
import sys
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from quack.git_info import load_git_config, origin_path, require_repo

API = "https://api.github.com"
LOOKBACK_HOURS = 24


# A token is needed for private repos: set GITHUB_TOKEN (read-only is enough).
def headers():
    token = os.environ.get("GITHUB_TOKEN")
    auth = {"Authorization": f"Bearer {token}"} if token else {}
    return {"Accept": "application/vnd.github+json", **auth}


def get_json(path, params):
    with urlopen(Request(f"{API}{path}?{urlencode(params)}", headers=headers())) as response:
        return json.load(response)


def since(hours):
    return (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat()


def recent_commits(repo_path, hours=LOOKBACK_HOURS):
    return get_json(f"/repos/{repo_path}/commits", {"since": since(hours)})


def describe(commit):
    info = commit["commit"]
    return f"{info['author']['date']}  {info['author']['name']}: {info['message'].splitlines()[0]}"


def show_commits():
    repo_path = origin_path(load_git_config(require_repo()))
    if repo_path is None:
        sys.exit("This repo has no GitHub origin.")
    for commit in recent_commits(repo_path):
        print(describe(commit))
