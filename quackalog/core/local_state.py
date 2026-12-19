import json
import os
import threading

from quackalog.core.settings import DEFAULT_DUCK_NAME, LOCAL_DIR

# Kept in the home folder, not the repo, so nothing lands in teammates' git.
USER_FILE = "user.json"
REPOS_FILE = "repos.json"
PUSHES_FILE = "pushes.json"

# The window, the network and the push watcher all save from their own threads.
LOCK = threading.RLock()


def read_json(name):
    path = LOCAL_DIR / name
    return json.loads(path.read_text()) if path.exists() else {}


# Written beside the file, then swapped in, so a crash can't leave half a file.
def write_json(name, data):
    LOCAL_DIR.mkdir(exist_ok=True)
    draft = LOCAL_DIR / f"{name}.new"
    draft.write_text(json.dumps(data, indent=2))
    os.replace(draft, LOCAL_DIR / name)


def save_value(name, key, value):
    with LOCK:
        write_json(name, {**read_json(name), key: value})


def read_list(name):
    with LOCK:
        return list(read_json(name))


def change_list(name, change):
    with LOCK:
        write_json(name, change(read_list(name)))


def saved_push_time(repo_root):
    return read_json(PUSHES_FILE).get(str(repo_root))


def save_push_time(repo_root, time):
    save_value(PUSHES_FILE, str(repo_root), time)


def saved_user_id():
    return read_json(USER_FILE).get("user_id")


def save_user_id(user_id):
    save_value(USER_FILE, "user_id", user_id)


# Proves to the Lambda that this laptop is really that user. Never shown or shared.
def saved_token():
    return read_json(USER_FILE).get("token")


def save_token(token):
    save_value(USER_FILE, "token", token)


def saved_duck_name():
    return read_json(USER_FILE).get("duck_name")


def duck_name_or_default():
    return saved_duck_name() or DEFAULT_DUCK_NAME


def save_duck_name(duck_name):
    save_value(USER_FILE, "duck_name", duck_name)


def is_muted():
    return read_json(USER_FILE).get("muted", False)


def save_muted(muted):
    save_value(USER_FILE, "muted", muted)


def saved_repo_code(repo_root):
    return read_json(REPOS_FILE).get(str(repo_root))


def save_repo_code(repo_root, code):
    save_value(REPOS_FILE, str(repo_root), code)
