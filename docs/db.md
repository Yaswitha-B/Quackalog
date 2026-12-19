# Database design

The design is derived from the questions the app asks.

## Questions the app asks

1. Which repos am I in, and what is my role in each?
2. What have I journaled in this repo?
3. What are my to-dos in this repo?
4. What tasks were given to me, by whom, and what is their status?
5. Who is on my team, and what are their roles?
6. What tasks did I give to others, and what is their status?
7. What did my teammates push or decide recently? (welcome back)
8. Do I have unread duck messages?
9. Which reminders are due?

## Decisions

**Why one table?**
Every question above is one query on one table, and DynamoDB has no joins, so splitting into tables only adds wiring.

**Why person-first (`pk` is the person)?**
Most questions start with "my": my repos, my journal, my tasks. One query on my `pk` answers them.

**Why separate rows, not nested lists?**
An item is capped at 400 KB, appending to a list rewrites the whole item (billed by size), and two ducklings editing one list overwrite each other.

**Why no list of repos on the profile?**
A `begins_with REPO#` query on my `pk` already finds them, so a list would only be a second copy to keep in sync.

**Why a user id, not email?**
Git emails can differ per repo, but a person is one profile. A one-time sign-in makes a user id, and every git email the person uses is listed on that profile.

**Why a `gsi_sk` on the team index?**
One repo's members and decisions share `gsi_pk`. The `gsi_sk` prefix (`MEMBER#`, `DECISION#`) lets one query fetch just one kind.

**Why are tasks not on the team's `gsi_pk`?**
Tasks are private to the two people involved. A task row lives on the assignee's `pk` and puts the giver's `PERSON#` in `gsi_pk`, so each of them finds it with one query and nobody else does. One row means no copies to keep in sync.

**Who can give a task?**
Anyone on the team, to anyone, including themselves. There is no leader special case.

**Why do decisions go on the team index?**
So welcome back can show what teammates decided since I last looked. Plain thoughts stay private. Pushes come from the GitHub API, not the table.

**Why a summary row?**
The brain needs the whole story, but a long journal makes a slow prompt. After every 10 new notes the duck rewrites one short summary per person per repo. It is private, like the notes it comes from. `upto` is the last journal row it covers, so only newer rows are read next time.

## How each question is answered

1. Query `pk = PERSON#me`, `sk begins_with REPO#`.
2. Query `pk = PERSON#me`, `sk begins_with JOURNAL#<code>#`.
3. Query `pk = PERSON#me`, `sk begins_with TODO#<code>#`.
4. Query `pk = PERSON#me`, `sk begins_with TASK#<code>#`.
5. Query index `team`: `gsi_pk = REPO#<code>`, `gsi_sk begins_with MEMBER#`.
6. Query index `team`: `gsi_pk = PERSON#me`, `gsi_sk begins_with TASK#<code>#`.
7. Query index `team`: `gsi_pk = REPO#<code>`, `gsi_sk > DECISION#<last seen>`.
8. Query `pk = PERSON#me`, `sk begins_with MSG#<code>#`, keep rows where `read = false`.
9. Query `pk = PERSON#me`, `sk between REMIND# and REMIND#<now>`.

## Final structure

One DynamoDB table, `quackalog-person`, with one index, `team`.

- `pk` is always `PERSON#<userId>`.
- `code` is the repo's 6-character team code.
- `time` is an ISO-8601 UTC timestamp, so rows sort by time.
- `from` holds a user id, or a GitHub name for a push by someone not on the team.

| Row | `sk` | Fields | `gsi_pk` / `gsi_sk` |
|---|---|---|---|
| Profile | `PROFILE` | name, nickname, duck name, GitHub username, git emails, settings | |
| Repo membership | `REPO#<code>` | role (solo, leader or member), git email used in this repo | `REPO#<code>` / `MEMBER#<userId>` |
| Journal entry | `JOURNAL#<code>#<time>` | text, kind (thought or decision) | decisions only: `REPO#<code>` / `DECISION#<time>` |
| Project summary | `SUMMARY#<code>` | text, upto (`sk` of the last journal row covered) | |
| To-do | `TODO#<code>#<id>` | text, done | |
| Task given to me | `TASK#<code>#<id>` | title, from, status (open, done, stuck or rejected) | `PERSON#<from>` / `TASK#<code>#<id>` |
| Duck message | `MSG#<code>#<time>` | from, kind (chat, broadcast, task, status or push), text, task_id, pusher (push only), read | |
| Reminder | `REMIND#<time>` | text, code | |
| Open connection | `CONN#<connectionId>` | code, expires (TTL) | `CONN#<connectionId>` / `PERSON#<userId>` |

### Sample items

```json
{"pk": "PERSON#u-7f3a", "sk": "PROFILE", "name": "Yaswitha", "nickname": "Yash", "duck_name": "Quackers", "github": "Yaswitha-B", "emails": ["yash@example.com", "yash@work.example.com"], "settings": {}}
{"pk": "PERSON#u-7f3a", "sk": "REPO#F75F05", "role": "leader", "email": "yash@example.com", "gsi_pk": "REPO#F75F05", "gsi_sk": "MEMBER#u-7f3a"}
{"pk": "PERSON#u-91bc", "sk": "TASK#F75F05#t1", "title": "Add join screen", "from": "u-7f3a", "status": "open", "gsi_pk": "PERSON#u-7f3a", "gsi_sk": "TASK#F75F05#t1"}
{"pk": "PERSON#u-7f3a", "sk": "JOURNAL#F75F05#2026-12-18T14:30:00Z", "text": "Use one table, person-first", "kind": "decision", "gsi_pk": "REPO#F75F05", "gsi_sk": "DECISION#2026-12-18T14:30:00Z"}
{"pk": "PERSON#u-91bc", "sk": "MSG#F75F05#2026-12-18T14:35:00Z", "from": "u-7f3a", "kind": "chat", "text": "Is the join screen done?", "read": false}
{"pk": "PERSON#u-91bc", "sk": "CONN#Xa1bCd=", "code": "F75F05", "expires": 1797616800, "gsi_pk": "CONN#Xa1bCd=", "gsi_sk": "PERSON#u-91bc"}
```
