from quackalog.team.ask import ask, choose
from quackalog.git.git_info import git_user, github_owner, load_git_config, require_repo
from quackalog.core.local_state import save_repo_code, saved_repo_code
from quackalog.core.settings import network_url, save_setting, use_setting
from quackalog.network.wire import NETWORK_ERRORS, open_socket
from quackalog.team.duck_name import ensure_duck_name
from quackalog.team.online import online_or_exit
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


def answers():
    try:
        open_socket().close()
        return True
    except NETWORK_ERRORS as error:
        print(f"That address didn't work: {error}")
        return False


# Saved only once it answers, so a typo is asked again.
def ask_network():
    address = ask("Your team's network address (wss://...)", "")
    use_setting("NETWORK_URL", address)
    if answers():
        save_setting("NETWORK_URL", address)
    else:
        use_setting("NETWORK_URL", "")


# An installed duck doesn't know where its team's network is, so the team leader shares the address with the code.
def ensure_network():
    while not network_url():
        ask_network()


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
    online_or_exit(set_up, require_repo())
