import winsound

from quackalog.core.local_state import is_muted
from quackalog.duck.config import QUACK_PATH


def quack():
    if not is_muted():
        winsound.PlaySound(str(QUACK_PATH), winsound.SND_FILENAME | winsound.SND_ASYNC)
