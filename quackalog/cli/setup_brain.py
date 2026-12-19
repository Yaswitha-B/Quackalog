import sys

from quackalog.brain.model import download_model
from quackalog.cli.brain_work import brain_work
from quackalog.core.settings import BRAIN, OLLAMA_MODEL

MEGABYTE = 1_000_000


# Written over the same line each time.
def show_progress(done, total):
    if total:
        print(f"\r{done * 100 // total}% of {total // MEGABYTE} MB   ", end="", file=sys.stderr, flush=True)


def setup_brain():
    if BRAIN != "ollama":
        sys.exit(f"The brain is set to {BRAIN}, so there is nothing to download.")
    brain_work(f"Downloading {OLLAMA_MODEL}. This can take a few minutes.", "Nothing was set up.",
               download_model, show_progress)
    print("\nThe brain is ready.")
