import argparse

from quackalog.brain.model import setup_brain
from quackalog.cli.commits import show_commits
from quackalog.cli.journal import JOURNAL_ARGUMENTS, show_journal
from quackalog.cli.log import show_log
from quackalog.cli.run import run
from quackalog.cli.stop import stop
from quackalog.cli.summarize import summarize
from quackalog.store.table_setup import add_team_index
from quackalog.team.duck_name import rename_duck
from quackalog.team.init_flow import run_init


def show_help(topic=None):
    make_parser().parse_args([topic, "--help"] if topic else ["--help"])


# name: (what it does, the function that does it, its arguments as argparse options)
COMMANDS = {
    "init": ("Set up the duck for this repo: sign in, name your duck, then join or create a team.", run_init, {}),
    "run": ("Start the duck for this repo in the background. Only one duck runs per repo.", run, {}),
    "stop": ("Stop the duck for this repo.", stop, {}),
    "rename": ("Give your duck a new name: duck rename <name>", rename_duck, {"duck_name": {"metavar": "name"}}),
    "commits": ("Show this repo's GitHub commits from the last 24 hours.", show_commits, {}),
    "journal": ("Show today's journal, or a past day's: duck journal 2026-12-18. Add -r for your raw notes.",
                show_journal, JOURNAL_ARGUMENTS),
    "log": ("Show a log and mark it seen: duck log messages, team-updates or alerts.", show_log, {"name": {}}),
    "summarize": ("Show what got done this week, by you and your team.", summarize, {}),
    "setup-brain": ("Download the duck's local AI model (one-time setup).", setup_brain, {}),
    "help": ("Show this list, or one command's help: duck help journal", show_help, {"topic": {"nargs": "?"}}),
    "add-team-index": ("Add the team index to the DynamoDB table (one-time setup).", add_team_index, {}),
}


def make_parser():
    parser = argparse.ArgumentParser(prog="duck", description="Quackalog: your coding duck.")
    commands = parser.add_subparsers(dest="command", title="commands", metavar="<command>")
    for name, (summary, _, arguments) in COMMANDS.items():
        command = commands.add_parser(name, help=summary, description=summary)
        for argument, options in arguments.items():
            command.add_argument(argument, **options)
    return parser


def main():
    details = vars(make_parser().parse_args())
    _, action, _ = COMMANDS[details.pop("command") or "help"]
    action(**details)


if __name__ == "__main__":
    main()
