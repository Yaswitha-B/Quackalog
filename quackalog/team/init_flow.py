from quackalog.team.ask import ask, choose
from quackalog.git.git_info import git_user, github_owner, load_git_config, require_repo
from quackalog.core.local_state import save_repo_code, saved_duck_name, saved_repo_code
from quackalog.core.settings import network_url, save_setting, use_setting
from quackalog.network.wire import NETWORK_ERRORS, open_socket
from quackalog.team.duck_name import ensure_duck_name, share_duck_name
from quackalog.team.online import online_or_exit
from quackalog.team.profile import sign_in
from quackalog.team.solo import bring_notes, is_solo, new_solo_code
from quackalog.team.teams import create_team, join_team


def who_am_i(config):
    name, email = git_user(config)
    return name or ask("Your name"), email or ask("Your git email")


def works_alone():
    return choose("Do you work alone or in a team?", ["alone", "team"]) == "alone"


def get_code(email):
    if choose("Create a new team or join one?", ["create", "join"]) == "join":
        return join_team(email)
    code = create_team("leader", email)
    print(f"Your team code is {code}. Teammates need it and the network address to join: {network_url()}")
    return code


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


def set_up_alone(old_code):
    return old_code or new_solo_code()


def set_up_team(root, old_code):
    ensure_network()
    config = load_git_config(root)
    name, email = who_am_i(config)
    sign_in(name, email, github_owner(config) or name)
    share_duck_name(saved_duck_name())
    code = get_code(email)
    if old_code:
        bring_notes(old_code, code)
    return code


# Someone who started alone can run this again to make or join a team.
def set_up(root):
    ensure_duck_name()
    old_code = saved_repo_code(root)
    if old_code and not is_solo(old_code):
        ensure_network()
        print(f"Already set up here. Team code: {old_code}")
        return
    save_repo_code(root, set_up_alone(old_code) if works_alone() else set_up_team(root, old_code))
    print("All set. Start your duck with: duck run")


def run_init():
    online_or_exit(set_up, require_repo())
