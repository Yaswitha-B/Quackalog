import sys

from quackalog.network.wire import NETWORK_ERRORS


# For commands that need the team's network: turns a failure into one clear line.
def online_or_exit(work, *details):
    try:
        return work(*details)
    except NETWORK_ERRORS as error:
        sys.exit(f"The team's network didn't work: {error}. Check DUCK_NETWORK_URL in your .env, then try again.")
