from quackalog.git.changes import files_in_progress

# A push alert is a normal broadcast, so its file list travels at the end of the text.
MARK = "\n\nFiles:\n"
MAX_SENT = 200  # a message over 32 KB would close the connection
MAX_SHOWN = 3


def with_files(text, files):
    return text + MARK + "\n".join(files[:MAX_SENT]) if files else text


def split_files(text):
    shown, _, files = text.partition(MARK)
    return shown, files.splitlines()


def without_files(message):
    return {**message, "text": split_files(message["text"])[0]}


def warning(files):
    hidden = len(files) - MAX_SHOWN
    more = f" and {hidden} more" if hidden > 0 else ""
    return f"\n\nCareful, you're working on this too: {', '.join(files[:MAX_SHOWN])}{more}"


# Swaps the file list for a warning about the files I'm changing too, if there are any.
def with_warning(message, repo_root):
    text, files = split_files(message["text"])
    shared = sorted(files_in_progress(repo_root).intersection(files)) if files else []
    return {**message, "text": text + warning(shared) if shared else text}
