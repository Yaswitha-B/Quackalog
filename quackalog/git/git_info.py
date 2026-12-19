import configparser
import sys
from pathlib import Path

from quackalog.core.command import output_of

WSL_GIT = ["wsl", "-e", "git"]


def find_repo_root(start):
    for folder in [start, *start.parents]:
        if (folder / ".git").is_dir():
            return folder
    return None


# Resolved, so d:\repo and D:\Repo are the same repo, as they are for Windows.
def require_repo():
    root = find_repo_root(Path.cwd().resolve())
    if root is None:
        sys.exit("Run this inside a git repo.")
    return root


# Reads git's config files directly, so git itself need not be installed.
# Later files win, so the repo's own config overrides the global one.
# Git allows names without a value, and a plain % in a value.
def load_git_config(repo_root):
    config = configparser.ConfigParser(strict=False, allow_no_value=True, interpolation=None)
    config.read([Path.home() / ".gitconfig", repo_root / ".git" / "config"], encoding="utf-8-sig")
    return config


# On Windows, git and its user settings may live only inside WSL.
def wsl_git_value(key):
    return output_of([*WSL_GIT, "config", "--global", key]).strip() or None


def user_value(config, key):
    value = config.get("user", key, fallback=None) or wsl_git_value(f"user.{key}")
    return value and value.strip('"')


def git_user(config):
    return user_value(config, "name"), user_value(config, "email")


def origin_path(config):
    url = config.get('remote "origin"', "url", fallback="")
    if "github.com" not in url:
        return None
    return url.split("github.com")[-1].lstrip(":/").removesuffix(".git")


# The origin's owner: right for personal repos; for an org repo it is the org.
def github_owner(config):
    path = origin_path(config)
    return path.split("/")[0] if path else None
