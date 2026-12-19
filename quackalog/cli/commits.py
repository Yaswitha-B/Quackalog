import sys
from urllib.error import HTTPError, URLError

from quackalog.git.git_info import load_git_config, origin_path, require_repo
from quackalog.git.github import LOOKBACK_HOURS, describe_with_time, recent_commits


def fetch_commits(repo_path):
    try:
        return recent_commits(repo_path)
    except HTTPError as error:
        sys.exit(f"GitHub answered {error.code}. If the repo is private, set GITHUB_TOKEN.")
    except (URLError, TimeoutError):
        sys.exit("I can't reach GitHub. Are you online?")


def show_commits():
    repo_path = origin_path(load_git_config(require_repo()))
    if repo_path is None:
        sys.exit("This repo has no GitHub origin.")
    commits = fetch_commits(repo_path)
    print("\n".join(map(describe_with_time, commits)) or f"No commits in the last {LOOKBACK_HOURS} hours.")
