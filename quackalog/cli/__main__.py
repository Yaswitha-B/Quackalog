import argparse

from quackalog.brain.model import setup_brain
from quackalog.cli.commits import show_commits
from quackalog.cli.log import show_log
from quackalog.cli.run import run
from quackalog.cli.stop import stop
from quackalog.store.table_setup import add_team_index
from quackalog.team.duck_name import rename_duck
from quackalog.team.init_flow import run_init

# name: (what it does, the function that does it, the arguments it takes)
COMMANDS = {
    "init": ("Set up the duck for this repo: sign in, name your duck, then join or create a team.", run_init, []),
    "run": ("Start the duck for this repo in the background. Only one duck runs per repo.", run, []),
    "stop": ("Stop the duck for this repo.", stop, []),
    "rename": ("Give your duck a new name: duck rename <name>", rename_duck, ["name"]),
    "commits": ("Show this repo's GitHub commits from the last 24 hours.", show_commits, []),
    "log": ("Show a log and mark it seen: duck log messages, team-updates or alerts.", show_log, ["name"]),
    "setup-brain": ("Download the duck's local AI model (one-time setup).", setup_brain, []),
    "help": ("Show this list.", None, []),
    "add-team-index": ("Add the team index to the DynamoDB table (one-time setup).", add_team_index, []),
}


def make_parser():
    parser = argparse.ArgumentParser(prog="duck", description="Quackalog: your coding duck.")
    commands = parser.add_subparsers(dest="command", title="commands", metavar="<command>")
    for name, (summary, _, arguments) in COMMANDS.items():
        command = commands.add_parser(name, help=summary)
        for argument in arguments:
            command.add_argument(argument)
    return parser


def main():
    parser = make_parser()
    parsed = parser.parse_args()
    _, action, arguments = COMMANDS.get(parsed.command, (None, None, []))
    if action is None:
        parser.print_help()
        return
    action(*[getattr(parsed, argument) for argument in arguments])


if __name__ == "__main__":
    main()
