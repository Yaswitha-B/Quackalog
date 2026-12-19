# Database design

DynamoDB holds only what teammates must share: the team list, shared decisions, and a mailbox for messages a duck hasn't saved yet. Everything personal stays on each person's laptop.

I designed the table around the questions the app has to answer.

## Questions the app asks

In DynamoDB:
1. Which repos is this person in, and what is their role in each?
2. Who is on the team, and what are their roles?
3. Is a teammate's duck online?
4. What was sent to this person while they were offline?

On the laptop:
5. What are this person's to-dos in this repo, and who gave them?
6. Which messages have arrived, and which are still unseen?
7. What has this person journaled in this repo?

## Decisions

**Who reads and writes the table?**
Only the Lambda. The duck asks it questions over the WebSocket, so nobody needs an AWS login. See [network.md](network.md).

**Why one table?**
Every question above is one query on one table, and DynamoDB has no joins, so splitting into tables only adds wiring.

**Why is a message stored even when the teammate is online?**
A laptop that fell asleep still looks online for a few minutes, so a message sent straight to it could be lost. The mailbox keeps a copy until their duck says it has saved the message, usually within a second.

**Why one mailbox copy per teammate for a broadcast?**
Each teammate collects and deletes their own copy, without tracking who has read it.

**How long does a mailbox row wait?**
Until the receiver's duck confirms it, with no time limit. If rows ever pile up, I plan to add a 100-day limit, using the table's TTL on `expires`.

**Why are to-dos on the laptop?**
Only their owner works from them. One list holds a person's own to-dos (marked self), the ones teammates gave them (marked with who), and a copy of each one they gave, to show how it is going. When someone changes the status of a task they were given, their duck sends the new status to the giver's duck.

**Why person-first (`pk` is the person)?**
Most questions are about one person: their repos, their mailbox. One query on their `pk` answers them.

**Why separate rows, not nested lists?**
An item is capped at 400 KB, appending to a list rewrites the whole item (billed by size), and two ducks editing one list would overwrite each other.

**Why no list of repos on the profile?**
A `begins_with REPO#` query on the person's `pk` already finds them, so a list would only be a second copy to keep in sync.

**Why a user id, not email?**
Git emails can differ per repo, but a person is one profile. A one-time sign-up makes a user id and a private token, and every git email the person uses is listed on that profile.

**Why a `gsi_sk` on the team index?**
The index finds a repo's members (`MEMBER#`) and the person behind a connection (`PERSON#`). The `gsi_sk` prefix lets one query fetch just one kind.

**Who can give a task?**
Anyone on the team, to anyone, including themselves. The leader has no special powers here.

**Where does the journal live?**
On the laptop only, as one raw file per day for each team code. DynamoDB gets only a copy of each decision, because teammates' ducks show those.

## How each question is answered

1. Query `pk = PERSON#<userId>`, `sk begins_with REPO#`.
2. Query index `team`: `gsi_pk = REPO#<code>`, `gsi_sk begins_with MEMBER#`.
3. Query `pk = PERSON#them`, `sk begins_with CONN#`.
4. Query `pk = PERSON#<userId>`, `sk begins_with MSG#<code>#`, then delete each row once the duck says it is saved.
5. Read `todos-<code>.json`.
6. Read `log-<code>.json` and `log-opened-<code>.json`.
7. Read `journals/<code>/daily/`.

## Final structure

One DynamoDB table, `quackalog-person`, with one index, `team`.

- `pk` is always `PERSON#<userId>`.
- `code` is the team code: 8 random letters and digits, made by the Lambda. Someone who works alone gets a `solo-` code made on the laptop, which is never in DynamoDB.
- `time` is an ISO-8601 UTC timestamp, so rows sort by time.
- `from` always holds a user id.

| Row | `sk` | Fields | `gsi_pk` / `gsi_sk` |
|---|---|---|---|
| Profile | `PROFILE` | name, nickname, duck name, GitHub username, git emails, settings, token_hash | |
| Repo membership | `REPO#<code>` | role (solo, leader or member), git email used in this repo | `REPO#<code>` / `MEMBER#<userId>` |
| Mailbox message | `MSG#<code>#<time>` | from, code, kind (chat, broadcast, alert, push, task or status), to (a user id, or team), text, time, task_id, title | |
| Shared decision | `DECISION#<code>#<time>` | text | `REPO#<code>` / `DECISION#<time>` |
| Open connection | `CONN#<connectionId>` | code, expires (TTL, 2 hours) | `CONN#<connectionId>` / `PERSON#<userId>` |

### On the laptop

In `~/.quackalog`, one file per team:

| File | Holds | Fields |
|---|---|---|
| `todos-<code>.json` | This person's to-dos | id, title, from and to (a user id, or self), name and to_name (what to show for them), status (open, in progress, done, stuck or rejected), changed (when the status last changed), cleared (gone from the panel, still counted in the week) |
| `log-<code>.json` | The last 500 messages that reached this laptop | the message, plus the sender's name, and seen |
| `log-opened-<code>.json` | How far each log has been read with `duck log` | one time per log |
| `decisions-<code>.json` | Decisions not shared with the team yet, such as ones made offline | a list of texts |
| `summary-<code>.json` | The project summary the brain reads | text, upto (time of the last note covered) |

The journal is in `~/.quackalog/journals/<code>/`, as plain text that opens anywhere. Its dates and times are the laptop's own:

| File | Holds |
|---|---|
| `daily/YYYY-MM-DD.md` | That day's raw notes, one line each: `- 10:52:31 what was said` |
| `refined/YYYY-MM-DD.md` | The duck's version of a past day, written the first time it is opened |
| `weekly/YYYY-Www.md` | That week's summary, such as `2026-W51.md` |

### Sample items

```json
{"pk": "PERSON#u-7f3a", "sk": "PROFILE", "name": "Yaswitha", "nickname": "Yash", "duck_name": "Quackers", "github": "Yaswitha-B", "emails": ["yash@example.com", "yash@work.example.com"], "settings": {}}
{"pk": "PERSON#u-7f3a", "sk": "REPO#F75FQ5KM", "role": "leader", "email": "yash@example.com", "gsi_pk": "REPO#F75FQ5KM", "gsi_sk": "MEMBER#u-7f3a"}
{"pk": "PERSON#u-91bc", "sk": "MSG#F75FQ5KM#2026-12-18T14:35:00Z", "from": "u-7f3a", "code": "F75FQ5KM", "kind": "task", "text": "Add join screen", "task_id": "a1b2c3d4", "time": "2026-12-18T14:35:00Z"}
{"pk": "PERSON#u-91bc", "sk": "CONN#Xa1bCd=", "code": "F75FQ5KM", "expires": 1797616800, "gsi_pk": "CONN#Xa1bCd=", "gsi_sk": "PERSON#u-91bc"}
```

The same task in `todos-F75FQ5KM.json`, once it reaches the duck:

```json
{"id": "a1b2c3d4", "title": "Add join screen", "from": "u-7f3a", "name": "Yash", "to": "self", "to_name": "self", "status": "open", "changed": "2026-12-18T14:35:01.000000+00:00"}
```
