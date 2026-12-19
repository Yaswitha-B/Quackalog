# Database design

The design is derived from the questions the app asks.

## Questions the app asks

1. Which repos am I in, and what is my role in each?
2. What have I journaled in this repo?
3. What are my to-dos in this repo?
4. What tasks were assigned to me, by whom, and what is their status?
5. Who is on my team, and what are their roles?
6. What tasks did I assign to others, and are they done?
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
One repo's members, tasks and decisions share `gsi_pk`. The `gsi_sk` prefix (`MEMBER#`, `TASK#`, `DECISION#`) lets one query fetch just one kind.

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
6. Query index `team`: `gsi_pk = REPO#<code>`, `gsi_sk begins_with TASK#`, keep rows where `from = me`.
7. Query index `team`: `gsi_pk = REPO#<code>`, `gsi_sk > DECISION#<last seen>`.
8. Query `pk = PERSON#me`, `sk begins_with MSG#<code>#`, keep rows where `read = false`.
9. Query `pk = PERSON#me`, `sk between REMIND# and REMIND#<now>`.

## Final structure

One DynamoDB table, `quackalog-person`, with one index, `team`.

- `pk` is always `PERSON#<userId>`.
- `code` is the repo's 6-character team code.
- `time` is an ISO-8601 UTC timestamp, so rows sort by time.
- `from` always holds a user id.

| Row | `sk` | Fields | `gsi_pk` / `gsi_sk` |
|---|---|---|---|
| Profile | `PROFILE` | name, nickname, duck name, GitHub username, git emails, settings | |
| Repo membership | `REPO#<code>` | role (solo, leader or member), git email used in this repo | `REPO#<code>` / `MEMBER#<userId>` |
| Journal entry | `JOURNAL#<code>#<time>` | text, kind (thought or decision) | decisions only: `REPO#<code>` / `DECISION#<time>` |
| Project summary | `SUMMARY#<code>` | text, upto (`sk` of the last journal row covered) | |
| To-do | `TODO#<code>#<id>` | text, done | |
| Task assigned to me | `TASK#<code>#<id>` | title, from, status (todo, done or stuck) | `REPO#<code>` / `TASK#<id>` |
| Duck message | `MSG#<code>#<time>` | from, text, read | |
| Reminder | `REMIND#<time>` | text, code | |

### Sample items

```json
{"pk": "PERSON#u-7f3a", "sk": "PROFILE", "name": "Yaswitha", "nickname": "Yash", "duck_name": "Quackers", "github": "Yaswitha-B", "emails": ["yash@example.com", "yash@work.example.com"], "settings": {}}
{"pk": "PERSON#u-7f3a", "sk": "REPO#F75F05", "role": "leader", "email": "yash@example.com", "gsi_pk": "REPO#F75F05", "gsi_sk": "MEMBER#u-7f3a"}
{"pk": "PERSON#u-91bc", "sk": "TASK#F75F05#t1", "title": "Add join screen", "from": "u-7f3a", "status": "todo", "gsi_pk": "REPO#F75F05", "gsi_sk": "TASK#t1"}
{"pk": "PERSON#u-7f3a", "sk": "JOURNAL#F75F05#2026-12-18T14:30:00Z", "text": "Use one table, person-first", "kind": "decision", "gsi_pk": "REPO#F75F05", "gsi_sk": "DECISION#2026-12-18T14:30:00Z"}
{"pk": "PERSON#u-91bc", "sk": "MSG#F75F05#2026-12-18T14:35:00Z", "from": "u-7f3a", "text": "Is the join screen done?", "read": false}
```
