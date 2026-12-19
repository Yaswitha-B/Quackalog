import secrets

TEAM = "team"


def task(to, title):
    return {"action": "task", "to": to, "task_id": secrets.token_hex(4), "title": title}


def status(assignee, task_id, new_status):
    return {"action": "status", "assignee": assignee, "task_id": task_id, "status": new_status}


def chat(to, text):
    return {"action": "chat", "to": to, "text": text}


def broadcast(text):
    return chat(TEAM, text)
