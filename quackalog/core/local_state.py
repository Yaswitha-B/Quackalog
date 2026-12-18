import json

from quackalog.core.settings import LOCAL_DIR

# Kept in the home folder, not the repo, so nothing lands in teammates' git.
USER_FILE = "user.json"
REPOS_FILE = "repos.json"


def read_json(name):
    path = LOCAL_DIR / name
    return json.loads(path.read_text()) if path.exists() else {}


def write_json(name, data):
    LOCAL_DIR.mkdir(exist_ok=True)
    (LOCAL_DIR / name).write_text(json.dumps(data, indent=2))


def saved_user_id():
    return read_json(USER_FILE).get("user_id")


def save_user_id(user_id):
    write_json(USER_FILE, {"user_id": user_id})


def saved_repo_code(repo_root):
    return read_json(REPOS_FILE).get(str(repo_root))


def save_repo_code(repo_root, code):
    repos = read_json(REPOS_FILE)
    repos[str(repo_root)] = code
    write_json(REPOS_FILE, repos)
