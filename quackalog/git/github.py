import json
import os
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from quackalog.core.clock import local_text

API = "https://api.github.com"
LOOKBACK_HOURS = 24
TIMEOUT_SECONDS = 5


# A token is needed for private repos: set GITHUB_TOKEN (read-only is enough).
def headers():
    token = os.environ.get("GITHUB_TOKEN")
    auth = {"Authorization": f"Bearer {token}"} if token else {}
    return {"Accept": "application/vnd.github+json", **auth}


def get_json(path, params):
    with urlopen(Request(f"{API}{path}?{urlencode(params)}", headers=headers()), timeout=TIMEOUT_SECONDS) as response:
        return json.load(response)


def since(hours):
    return (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat()


def recent_commits(repo_path, hours=LOOKBACK_HOURS):
    return get_json(f"/repos/{repo_path}/commits", {"since": since(hours)})


def describe(commit):
    info = commit["commit"]
    return f"{info['author']['name']}: {info['message'].splitlines()[0]}"


def describe_with_time(commit):
    return f"{local_text(commit['commit']['author']['date'])}   {describe(commit)}"
