import winsound

from quackalog.duck.config import QUACK_PATH


def quack():
    winsound.PlaySound(str(QUACK_PATH), winsound.SND_FILENAME | winsound.SND_ASYNC)
