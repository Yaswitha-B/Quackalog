import base64
import hashlib
import hmac

BRANCH = "refs/heads/"
SHOWN_COMMITS = 3
TITLE_LENGTH = 80


def raw_body(event):
    body = event.get("body") or ""
    return base64.b64decode(body) if event.get("isBase64Encoded") else body.encode()


# GitHub signs every call with the shared secret; without a secret nothing is accepted.
def is_signed(body, signature, secret):
    expected = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return bool(secret) and hmac.compare_digest(expected.encode(), signature.encode())


# Tags, deleted branches and new branches without commits are not news.
def is_news(push):
    return push["ref"].startswith(BRANCH) and bool(push["commits"])


# A push can carry other people's commits, so only the pusher's own emails count.
def pusher_emails(push):
    pusher = push["pusher"]
    own = [commit["author"] for commit in push["commits"] if commit["author"].get("username") == pusher["name"]]
    return {person["email"].lower() for person in [pusher, *own] if person.get("email")}


def commit_title(commit):
    return commit["message"].partition("\n")[0][:TITLE_LENGTH]


def describe(push):
    commits = push["commits"]
    count = "1 commit" if len(commits) == 1 else f"{len(commits)} commits"
    lines = [f"- {commit_title(commit)}" for commit in commits[-SHOWN_COMMITS:]]
    hidden = len(commits) - len(lines)
    if hidden:
        lines.append(f"and {hidden} more")
    return "\n".join([f"{count} to {push['ref'].removeprefix(BRANCH)}:", *lines])
