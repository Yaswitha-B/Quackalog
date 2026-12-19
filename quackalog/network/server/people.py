import hashlib
import hmac
import secrets
import uuid

from rows import PROFILE, get, member_rows, put, team_key, update_profile

# No 0, O, 1, I or L, so a code can be read out loud.
CODE_LETTERS = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
CODE_LENGTH = 8


def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


# The token is sent once and never stored: the table keeps only its hash.
def create_person(name, github, email):
    user_id, token = uuid.uuid4().hex, secrets.token_urlsafe(32)
    put(user_id, PROFILE, name=name, nickname=name, github=github, emails={email}, settings={},
        token_hash=token_hash(token))
    return {"user_id": user_id, "token": token}


def has_token(user_id, token):
    saved = (get(user_id, PROFILE) or {}).get("token_hash", "")
    return hmac.compare_digest(saved, token_hash(token))


def save_email(user_id, email):
    update_profile(user_id, "ADD #field :value", "emails", {email})


def save_duck_name(user_id, duck_name):
    update_profile(user_id, "SET #field = :value", "duck_name", duck_name)


# Random, so nobody can work it out from the repo or its commits.
def new_code():
    return "".join(secrets.choice(CODE_LETTERS) for _ in range(CODE_LENGTH))


def team_exists(code):
    return bool(member_rows(code))


def add_member(user_id, code, role, email):
    put(user_id, team_key(code), role=role, email=email, gsi_pk=team_key(code), gsi_sk=f"MEMBER#{user_id}")
