import subprocess

NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
TIMEOUT_SECONDS = 20


# What a command prints, or "" when it fails or isn't installed, or takes too long.
def output_of(command, **options):
    try:
        result = subprocess.run(command, capture_output=True, encoding="utf-8", errors="replace",
                                stdin=subprocess.DEVNULL, creationflags=NO_WINDOW, timeout=TIMEOUT_SECONDS, **options)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return result.stdout if result.returncode == 0 else ""
