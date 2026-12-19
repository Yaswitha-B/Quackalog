import json

from quackalog.core.settings import LOCAL_DIR

# Kept in the home folder, not the repo, so nothing lands in teammates' git.
USER_FILE = "user.json"
REPOS_FILE = "repos.json"
PUSHES_FILE = "pushes.json"
OPENED_FILE = "opened.json"


def read_json(name):
    path = LOCAL_DIR / name
    return json.loads(path.read_text()) if path.exists() else {}


def write_json(name, data):
    LOCAL_DIR.mkdir(exist_ok=True)
    (LOCAL_DIR / name).write_text(json.dumps(data, indent=2))


def save_value(name, key, value):
    data = read_json(name)
    data[key] = value
    write_json(name, data)


def saved_push_time(repo_root):
    return read_json(PUSHES_FILE).get(str(repo_root))


def save_push_time(repo_root, time):
    save_value(PUSHES_FILE, str(repo_root), time)


def saved_open_time(repo_root):
    return read_json(OPENED_FILE).get(str(repo_root))


def save_open_time(repo_root, time):
    save_value(OPENED_FILE, str(repo_root), time)


def saved_user_id():
    return read_json(USER_FILE).get("user_id")


def save_user_id(user_id):
    save_value(USER_FILE, "user_id", user_id)


def saved_duck_name():
    return read_json(USER_FILE).get("duck_name")


def save_duck_name(duck_name):
    save_value(USER_FILE, "duck_name", duck_name)


def saved_repo_code(repo_root):
    return read_json(REPOS_FILE).get(str(repo_root))


def save_repo_code(repo_root, code):
    save_value(REPOS_FILE, str(repo_root), code)
