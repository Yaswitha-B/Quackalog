import secrets

from quackalog.core.local_state import LOCAL_DIR
from quackalog.journal.files import journals_dir
from quackalog.team.todos import todos_file

PREFIX = "solo-"


# Someone working alone needs no network and no sign-up, so their code is made here.
def new_solo_code():
    return PREFIX + secrets.token_hex(4)


def is_solo(code):
    return code.startswith(PREFIX)


# Never over files that are already there.
def move(old, new):
    if old.exists() and not new.exists():
        old.rename(new)


# The journal and to-dos made alone come along when the person joins or makes a team.
def bring_notes(old_code, new_code):
    move(journals_dir(old_code), journals_dir(new_code))
    move(LOCAL_DIR / todos_file(old_code), LOCAL_DIR / todos_file(new_code))
