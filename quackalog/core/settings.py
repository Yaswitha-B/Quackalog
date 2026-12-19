import os
import sys
from pathlib import Path

LOCAL_DIR = Path.home() / ".quackalog"

# Quackalog's own .env first, then the one in the home folder for an installed duck.
# Never the .env of the project the duck runs in: that one is not ours to read.
HOME_ENV = LOCAL_DIR / ".env"
ENV_FILES = [Path(__file__).parents[2] / ".env", HOME_ENV]


# NAME=value lines. Lines starting with # are comments, and empty values are skipped.
def read_env(path):
    lines = path.read_text(encoding="utf-8-sig").splitlines() if path.exists() else []
    pairs = [line.split("=", 1) for line in lines if "=" in line and not line.startswith("#")]
    return {name.strip(): value.strip() for name, value in pairs if value.strip()}


# The first one to set a name wins, and a real environment variable beats them all.
def load_env(paths):
    for path in paths:
        for name, value in read_env(path).items():
            os.environ.setdefault(name, value)


load_env(ENV_FILES)


# See .env.example for every name.
def setting(name, default):
    return os.environ.get(f"DUCK_{name}", default)


# A typo in .env stops the duck with one clear line.
def wrong_setting(name, expected, value):
    sys.exit(f"DUCK_{name} in your .env must be {expected}, not {value}.")


# The first option is the default.
def choice(name, options):
    value = setting(name, options[0])
    return value if value in options else wrong_setting(name, " or ".join(options), value)


def number(name, default):
    value = setting(name, str(default))
    return int(value) if value.isdecimal() else wrong_setting(name, "a whole number", value)


# For this run only.
def use_setting(name, value):
    os.environ[f"DUCK_{name}"] = value


# For the next runs, in the home folder's .env.
def save_setting(name, value):
    LOCAL_DIR.mkdir(exist_ok=True)
    with open(HOME_ENV, "a", encoding="utf-8") as file:
        file.write(f"\nDUCK_{name}={value}\n")


# Read when it is needed, because `duck init` may have only just saved it.
def network_url():
    return setting("NETWORK_URL", "")


AWS_PROFILE = setting("AWS_PROFILE", "default")
AWS_REGION = setting("AWS_REGION", "ap-southeast-2")
TABLE = setting("TABLE", "quackalog-person")
TEAM_INDEX = "team"

DEFAULT_DUCK_NAME = "Duckie"

# Brain: "ollama" runs a free model on this laptop; switch to "bedrock" once it's enabled.
BRAIN = choice("BRAIN", ["ollama", "bedrock"])
# Our own port, so an Ollama already running elsewhere (such as in WSL) does not clash.
OLLAMA_HOST = setting("OLLAMA_HOST", "http://127.0.0.1:11435")
# Too slow? Use "llama3.2:1b", then run `duck setup-brain`.
OLLAMA_MODEL = setting("OLLAMA_MODEL", "llama3.2:3b")
# The very first start is slow: Windows scans the new program.
OLLAMA_START_SECONDS = number("OLLAMA_START_SECONDS", 60)
OLLAMA_CONTEXT = 4096
OLLAMA_KEEP_ALIVE = "30m"
BEDROCK_MODEL = setting("BEDROCK_MODEL", "amazon.nova-lite-v1:0")
MAX_REPLY_TOKENS = 120

# Voice: models ending in ".en" know only English. For another language use "base".
WHISPER_MODEL = setting("WHISPER_MODEL", "base.en")
VOICE_LANGUAGE = setting("VOICE_LANGUAGE", "en")

# How much the brain reads per message. Smaller is faster.
CONTEXT_ROWS = 5
CONTEXT_LINE_LENGTH = 160
SUMMARY_EVERY = 10
COMMITS_REFRESH_SECONDS = 300

# The refined journal: how long an entry can be, and how much of earlier days it reads.
JOURNAL_TOKENS = 700
EARLIER_DAYS = 3
EARLIER_DAY_LENGTH = 1200

# How long the weekly summary of your notes can be.
WEEK_TOKENS = 250

# Lines per section when the duck welcomes you back, so the bubble fits on screen.
WELCOME_ROWS = 3
