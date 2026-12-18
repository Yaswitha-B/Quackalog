import hashlib

JOIN_CODE_LENGTH = 6


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def join_code(repo, name, email):
    return sha(f"{repo}-{name}-{email}")[:JOIN_CODE_LENGTH].upper()
