PROFILE = "PROFILE"
MEMBER = "MEMBER#"


def person_key(user_id):
    return f"PERSON#{user_id}"


def repo_key(code):
    return f"REPO#{code}"


def member_key(user_id):
    return f"{MEMBER}{user_id}"


def journal_prefix(code):
    return f"JOURNAL#{code}#"


def decision_key(time):
    return f"DECISION#{time}"
