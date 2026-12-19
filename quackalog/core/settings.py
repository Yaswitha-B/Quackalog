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
OLLAMA_HOST = "http://localhost:11434"
OLLAMA_MODEL = "llama3.2:3b"
BEDROCK_MODEL = "amazon.nova-lite-v1:0"
JOURNAL_CONTEXT = 20
