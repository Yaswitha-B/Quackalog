import configparser
import subprocess
import sys
from pathlib import Path


def find_repo_root(start):
    for folder in [start, *start.parents]:
        if (folder / ".git").is_dir():
            return folder
    return None


def require_repo():
    root = find_repo_root(Path.cwd())
    if root is None:
        sys.exit("Run this inside a git repo.")
    return root


# Reads git's config files directly, so git itself need not be installed.
# Later files win, so the repo's own config overrides the global one.
def load_git_config(repo_root):
    config = configparser.ConfigParser(strict=False)
    config.read([Path.home() / ".gitconfig", repo_root / ".git" / "config"])
    return config


# On Windows, git and its user settings may live only inside WSL.
def wsl_git_value(key):
    try:
        result = subprocess.run(["wsl", "-e", "git", "config", "--global", key], capture_output=True, text=True)
    except FileNotFoundError:
        return None
    return result.stdout.strip() or None


def user_value(config, key):
    return config.get("user", key, fallback=None) or wsl_git_value(f"user.{key}")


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


def repo_name(config, repo_root):
    path = origin_path(config)
    return path.split("/")[-1] if path else repo_root.name
