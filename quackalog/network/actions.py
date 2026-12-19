import secrets

TEAM = "team"


def task(to, title):
    return {"action": "task", "to": to, "task_id": secrets.token_hex(4), "title": title}


def status(to, task_id, title, new_status):
    return {"action": "status", "to": to, "task_id": task_id, "title": title, "status": new_status}


def chat(to, text):
    return {"action": "chat", "to": to, "text": text}


def broadcast(text):
    return chat(TEAM, text)
