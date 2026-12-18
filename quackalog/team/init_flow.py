from quackalog.team.ask import ask, choose
from quackalog.git.git_info import git_user, github_owner, load_git_config, repo_name, require_repo
from quackalog.core.hashing import join_code
from quackalog.core.local_state import save_repo_code, saved_repo_code, saved_user_id
from quackalog.team.duck_name import ensure_duck_name
from quackalog.team.profile import sign_in
from quackalog.team.teams import add_member, ask_join_code


def who_am_i(config):
    name, email = git_user(config)
    return name or ask("Your name"), email or ask("Your git email")


def pick_role():
    if choose("Individual or team?", ["individual", "team"]) == "individual":
        return "solo"
    return "leader" if choose("Create or join?", ["create", "join"]) == "create" else "member"


def pick_code(role, repo, name, email):
    return ask_join_code() if role == "member" else join_code(repo, name, email)


def run_init():
    root = require_repo()
    if saved_repo_code(root):
        ensure_duck_name(saved_user_id())
        print(f"Already set up here. Team code: {saved_repo_code(root)}")
        return
    config = load_git_config(root)
    name, email = who_am_i(config)
    user_id = sign_in(name, email, github_owner(config) or name)
    ensure_duck_name(user_id)
    role = pick_role()
    code = add_member(user_id, pick_code(role, repo_name(config, root), name, email), role, email)
    save_repo_code(root, code)
    print(f"Done. You are {role} of team {code}.")
