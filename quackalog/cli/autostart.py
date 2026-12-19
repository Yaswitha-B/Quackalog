import sys

from quackalog.core.startup import start_with_windows, stop_starting_with_windows
from quackalog.git.git_info import require_repo
from quackalog.team.whose import code_or_exit


def turn_on(root):
    code_or_exit()
    if not start_with_windows(root):
        sys.exit("Windows didn't let me add the duck to its startup folder.")
    print("Your duck will come out when you sign in to Windows.")


def turn_off(root):
    stop_starting_with_windows(root)
    print("Your duck will wait for duck run.")


CHOICES = {"on": turn_on, "off": turn_off}


def autostart(choice):
    CHOICES[choice](require_repo())
