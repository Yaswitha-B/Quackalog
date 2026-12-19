PROFILE = "PROFILE"
MEMBER = "MEMBER#"
DECISION = "DECISION#"


def person_key(user_id):
    return f"PERSON#{user_id}"


def id_after(key):
    return key.split("#", 1)[1]


def repo_key(code):
    return f"REPO#{code}"


def member_key(user_id):
    return f"{MEMBER}{user_id}"


def journal_prefix(code):
    return f"JOURNAL#{code}#"


def message_prefix(code):
    return f"MSG#{code}#"


def summary_key(code):
    return f"SUMMARY#{code}"


def decision_key(time):
    return f"{DECISION}{time}"
