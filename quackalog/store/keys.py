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


def message_prefix(code):
    return f"MSG#{code}#"


def decision_key(time):
    return f"{DECISION}{time}"


# Where a decision sits among its writer's rows; teammates find it by decision_key.
def shared_decision_key(code, time):
    return f"{DECISION}{code}#{time}"
