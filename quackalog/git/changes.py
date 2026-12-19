import shutil

from quackalog.core.command import output_of
from quackalog.git.git_info import WSL_GIT


def git_command():
    return ["git"] if shutil.which("git") else WSL_GIT


# Every command here uses -z, so names with spaces or accents come out as they are.
def git_list(repo_root, *arguments):
    return [item for item in output_of([*git_command(), *arguments], cwd=repo_root).split("\0") if item]


# Each item is "XY name": two status letters, a space, then the file.
def uncommitted_files(repo_root):
    return [item[3:] for item in git_list(repo_root, "status", "--porcelain", "--no-renames", "-uall", "-z")]


# Empty when the branch was never pushed.
def unpushed_files(repo_root):
    return git_list(repo_root, "diff", "--name-only", "-z", "@{upstream}...HEAD")


def files_in_progress(repo_root):
    return {*uncommitted_files(repo_root), *unpushed_files(repo_root)}
