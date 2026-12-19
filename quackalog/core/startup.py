import os
from pathlib import Path

from quackalog.core.background import background_python
from quackalog.core.command import output_of
from quackalog.core.hashing import sha

# The names come in as environment variables, so a path with quotes or any script is safe.
MAKE_SHORTCUT = (
    "$link = (New-Object -ComObject WScript.Shell).CreateShortcut($env:LINK); "
    "$link.TargetPath = $env:PROGRAM; $link.Arguments = '-m quackalog.cli run'; "
    "$link.WorkingDirectory = $env:FOLDER; $link.Save()"
)


# Windows opens everything in this folder when you sign in.
def startup_folder():
    return Path(os.environ["APPDATA"]) / "Microsoft/Windows/Start Menu/Programs/Startup"


def shortcut(repo_root):
    return startup_folder() / f"Quackalog {repo_root.name} {sha(str(repo_root))[:6]}.lnk"


def start_with_windows(repo_root):
    names = {"LINK": str(shortcut(repo_root)), "PROGRAM": background_python(), "FOLDER": str(repo_root)}
    output_of(["powershell", "-NoProfile", "-Command", MAKE_SHORTCUT], env={**os.environ, **names})
    return shortcut(repo_root).exists()


def stop_starting_with_windows(repo_root):
    shortcut(repo_root).unlink(missing_ok=True)
