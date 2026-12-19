import secrets

TEAM = "team"


def task(to, title):
    return {"action": "task", "to": to, "task_id": secrets.token_hex(4), "title": title}


def status(to, task_id, title, new_status):
    return {"action": "status", "to": to, "task_id": task_id, "title": title, "status": new_status}


# `kind` says how the receiver's duck treats it: chat, broadcast, alert or push.
def chat(to, text, kind="chat"):
    return {"action": "chat", "to": to, "text": text, "kind": kind}


def broadcast(text, kind="broadcast"):
    return chat(TEAM, text, kind)
