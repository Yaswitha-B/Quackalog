import subprocess

NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


# What a command prints, or "" when it fails or isn't installed.
def output_of(command, **options):
    try:
        result = subprocess.run(command, capture_output=True, encoding="utf-8", errors="replace",
                                stdin=subprocess.DEVNULL, creationflags=NO_WINDOW, **options)
    except OSError:
        return ""
    return result.stdout if result.returncode == 0 else ""
