from pathlib import Path

AWS_PROFILE = "default"
AWS_REGION = "ap-southeast-2"
TABLE = "quackalog-person"
TEAM_INDEX = "team"
NETWORK_URL = "wss://f08pmaeom8.execute-api.ap-southeast-2.amazonaws.com/prod"

LOCAL_DIR = Path.home() / ".quackalog"
DEFAULT_DUCK_NAME = "Duckie"

# Brain: "ollama" runs a free model on this laptop; switch to "bedrock" once it's enabled.
BRAIN = "ollama"
# Our own port, so an Ollama already running elsewhere (such as in WSL) does not clash.
OLLAMA_HOST = "http://127.0.0.1:11435"
# Too slow? Use "llama3.2:1b", then run `duck setup-brain`.
OLLAMA_MODEL = "llama3.2:3b"
OLLAMA_CONTEXT = 4096
OLLAMA_KEEP_ALIVE = "30m"
BEDROCK_MODEL = "amazon.nova-lite-v1:0"
MAX_REPLY_TOKENS = 120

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
