import argparse

from quackalog.cli.commits import show_commits
from quackalog.cli.run import run
from quackalog.store.table_setup import add_team_index
from quackalog.team.init_flow import run_init

# name: (what it does, the function that does it)
COMMANDS = {
    "init": ("Set up the duck for this repo: sign in, then join or create a team.", run_init),
    "run": ("Start the duck for this repo. Only one duck runs per repo.", run),
    "commits": ("Show this repo's GitHub commits from the last 24 hours.", show_commits),
    "help": ("Show this list.", None),
    "add-team-index": ("Add the team index to the DynamoDB table (one-time setup).", add_team_index),
}


def make_parser():
    parser = argparse.ArgumentParser(prog="duck", description="Quackalog: your coding duck.")
    commands = parser.add_subparsers(dest="command", title="commands", metavar="<command>")
    for name, (summary, _) in COMMANDS.items():
        commands.add_parser(name, help=summary)
    return parser


def main():
    parser = make_parser()
    command = parser.parse_args().command
    action = COMMANDS.get(command, (None, None))[1]
    if action is None:
        parser.print_help()
        return
    action()


if __name__ == "__main__":
    main()
