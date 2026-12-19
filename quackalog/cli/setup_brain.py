from quackalog.brain.model import download_model
from quackalog.cli.brain_work import brain_work
from quackalog.core.settings import OLLAMA_MODEL


def setup_brain():
    brain_work(f"Downloading {OLLAMA_MODEL}. This can take a few minutes.", "Nothing was set up.", download_model)
    print("The brain is ready.")
