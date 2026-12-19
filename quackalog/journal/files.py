from datetime import date

from quackalog.core.settings import LOCAL_DIR


# One folder per team, so one project's notes never mix with another's.
def journals_dir(code):
    return LOCAL_DIR / "journals" / code


def daily_file(code, day):
    return journals_dir(code) / "daily" / f"{day}.md"


def refined_file(code, day):
    return journals_dir(code) / "refined" / f"{day}.md"


def journaled_days(code):
    return sorted(date.fromisoformat(path.stem) for path in (journals_dir(code) / "daily").glob("*.md"))


def read_text(path):
    return path.read_text(encoding="utf-8") if path.exists() else ""


def write_text(path, text, mode="w"):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, mode, encoding="utf-8") as file:
        file.write(text)
