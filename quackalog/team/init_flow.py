import sys

from quackalog.team.ask import ask, choose
from quackalog.git.git_info import git_user, github_owner, load_git_config, require_repo
from quackalog.core.local_state import save_repo_code, saved_repo_code
from quackalog.core.settings import network_url, save_setting
from quackalog.network.wire import NETWORK_ERRORS
from quackalog.team.duck_name import ensure_duck_name
from quackalog.team.profile import sign_in
from quackalog.team.teams import create_team, join_team


def who_am_i(config):
    name, email = git_user(config)
    return name or ask("Your name"), email or ask("Your git email")


def pick_role():
    if choose("Individual or team?", ["individual", "team"]) == "individual":
        return "solo"
    return "leader" if choose("Create or join?", ["create", "join"]) == "create" else "member"


def get_code(role, email):
    return join_team(email) if role == "member" else create_team(role, email)


# An installed duck doesn't know where its team's network is, so the team leader shares the address with the code.
def ensure_network():
    while not network_url():
        save_setting("NETWORK_URL", ask("Your team's network address (wss://...)", ""))


def set_up(root):
    ensure_network()
    if saved_repo_code(root):
        ensure_duck_name()
        print(f"Already set up here. Team code: {saved_repo_code(root)}")
        return
    config = load_git_config(root)
    name, email = who_am_i(config)
    sign_in(name, email, github_owner(config) or name)
    ensure_duck_name()
    role = pick_role()
    code = get_code(role, email)
    save_repo_code(root, code)
    print(f"Done. You are {role} of team {code}.")


def run_init():
    try:
        set_up(require_repo())
    except NETWORK_ERRORS as error:
        sys.exit(f"The team's network didn't work: {error}. Check DUCK_NETWORK_URL in your .env, then try again.")
