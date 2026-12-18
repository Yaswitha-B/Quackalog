import argparse

from quack.github import show_commits
from quack.init_flow import run_init
from quack.start import run_start
from quack.table_setup import add_team_index

COMMANDS = {
    "init": run_init,
    "start": run_start,
    "commits": show_commits,
    "add-team-index": add_team_index,
}


def main():
    parser = argparse.ArgumentParser(prog="duck")
    parser.add_argument("command", choices=COMMANDS)
    COMMANDS[parser.parse_args().command]()


if __name__ == "__main__":
    main()
