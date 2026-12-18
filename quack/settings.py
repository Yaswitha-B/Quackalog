from pathlib import Path

AWS_PROFILE = "default"
AWS_REGION = "ap-southeast-2"
TABLE = "quackalog-person"
TEAM_INDEX = "team"

LOCAL_DIR = Path.home() / ".quackalog"
DUCK_MAIN = Path(__file__).parent.parent / "duck" / "main.py"
