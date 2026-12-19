import zlib
from dataclasses import dataclass

REMOTE_LOGS = ".git/logs/refs/remotes/origin"
PUSHED = "update by push"
SHOWN_COMMITS = 3
TITLE_LENGTH = 80


# Git logs every move of origin's branches: "<old> <new> <who> <time> <zone>\t<reason>".
# Only this laptop's own pushes have the reason "update by push"; fetches say "fetch".
@dataclass(frozen=True)
class Move:
    branch: str
    old: str
    new: str
    time: int
    reason: str


def parse_move(branch, line):
    details, _, reason = line.partition("\t")
    words = details.split()
    return Move(branch, words[0], words[1], int(words[-2]), reason)


def branch_moves(folder, path):
    branch = path.relative_to(folder).as_posix()
    return [parse_move(branch, line) for line in path.read_text("utf-8", "replace").splitlines()]


def origin_moves(repo_root):
    folder = repo_root / REMOTE_LOGS
    return [move for path in folder.rglob("*") if path.is_file() for move in branch_moves(folder, path)]


def pushes_after(moves, time):
    found = [move for move in moves if move.reason == PUSHED and move.time > time]
    return sorted(found, key=lambda move: move.time)


# Returns (title, parent), or None for a commit git has packed away, which is an old one.
def read_commit(repo_root, sha):
    path = repo_root / ".git" / "objects" / sha[:2] / sha[2:]
    if not path.exists():
        return None
    content = zlib.decompress(path.read_bytes()).decode("utf-8", "replace").partition("\0")[2]
    header, _, message = content.partition("\n\n")
    parents = [line.removeprefix("parent ") for line in header.splitlines() if line.startswith("parent ")]
    return message.partition("\n")[0][:TITLE_LENGTH], parents[0] if parents else None


# Newest first. Also says whether it ended at one of the `stops`.
def titles_until(repo_root, sha, stops):
    titles = []
    while sha and sha not in stops:
        commit = read_commit(repo_root, sha)
        if commit is None:
            return titles, False
        titles.append(commit[0])
        sha = commit[1]
    return titles, sha in stops


# A new or force-pushed branch never reaches its old commit, so there
# everything already on origin counts as old.
def pushed_titles(repo_root, push, moves):
    titles, reached = titles_until(repo_root, push.new, {push.old})
    if reached:
        return titles
    on_origin = {sha for move in moves if move != push for sha in (move.old, move.new)}
    return titles_until(repo_root, push.new, on_origin)[0]


def describe_push(branch, titles):
    if not titles:
        return f"I pushed to {branch}."
    count = "1 commit" if len(titles) == 1 else f"{len(titles)} commits"
    lines = [f"- {title}" for title in reversed(titles[:SHOWN_COMMITS])]
    hidden = len(titles) - len(lines)
    if hidden:
        lines.append(f"and {hidden} more")
    return "\n".join([f"I pushed {count} to {branch}:", *lines])
