from quackalog.core.local_state import saved_repo_code, saved_user_id
from quackalog.git.git_info import require_repo


# The signed-in person and the team code of the repo we are in.
def whose():
    return saved_user_id(), saved_repo_code(require_repo())
