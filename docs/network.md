# Duckling network

How ducks on one team give each other tasks and talk, live. What people type and click is in [commands.md](commands.md). Someone who works alone uses none of this: their duck never connects.

## Rules

- Anyone can give a task to anyone on the team, including themselves. The leader has no special powers here.
- A task is private: only the giver's and the assignee's ducks see it.
- The assignee changes its status: `in progress`, `done`, `stuck` or `rejected`. The giver's duck is told, live or when it is next online.
- Anyone can message one teammate (direct) or the whole team (broadcast).
- A message shows who sent it and who it went to: `Asha (@team): standup moved to 6`, `Asha (@you): can you check my PR?`.
- An alert is a message that can't wait. A rejected task also reaches its giver as an alert.

## Flow

1. When `duck run` starts, the duck opens a WebSocket to API Gateway with its user id, private token and team code.
2. On `$connect`, the Lambda checks the token and that the user is on that team, then saves the connection.
3. A duck sends a `task`, `status` or `chat` action.
4. The Lambda puts the message in the receiver's mailbox in DynamoDB, then pushes it to their open connections.
5. The receiver's duck saves the message and confirms it, and the Lambda deletes the mailbox copy. If the duck was offline, it collects the message on the next connect.
6. The receiving duck saves it on the laptop first, then shows it. A task also becomes a to-do there.

```
duck A --action--> API Gateway --> Lambda --> DynamoDB mailbox --> duck B, now or when it next connects
```

## AWS pieces

All in `ap-southeast-2`, tagged `project=quackalog`.

| Piece | Name | Job |
|---|---|---|
| WebSocket API | `quackalog-network` | Holds the live connections |
| Lambda | `quackalog-network` | One function for all routes |
| IAM role | `quackalog-network-role` | Lets the Lambda use the table, push to connections and write logs |
| DynamoDB table | `quackalog-person` | Team list, mailbox and connections |

## Routes

API Gateway picks the route from the message's `action`.

| Route | What the Lambda does |
|---|---|
| `$connect` | Check membership, save a `CONN#` row |
| `$disconnect` | Delete that `CONN#` row |
| `task` | Deliver it to the assignee |
| `status` | Deliver the new status to the giver |
| `chat` | Deliver to one teammate, or to everyone but the sender |
| `ask` | Answer a question: sign up, make or join a team, list members, share or read decisions, collect waiting messages |

"Deliver" means: put it in the mailbox, then push it to the receiver's open connections.

The connect URL is `wss://<api>/prod?user=<userId>&code=<code>`, with the token in an `Authorization` header. A duck that has not signed up yet connects with neither, and all it can do is sign up.

The Lambda finds the sender and the team code from the connection, so a message carries neither.

## What a duck sends

```json
{"action": "task", "to": "u-91bc", "task_id": "a1b2c3d4", "title": "Add join screen"}
{"action": "status", "to": "u-7f3a", "task_id": "a1b2c3d4", "title": "Add join screen", "status": "done"}
{"action": "chat", "kind": "chat", "to": "u-91bc", "text": "Lunch?"}
{"action": "chat", "kind": "broadcast", "to": "team", "text": "Standup moved to 6"}
{"action": "chat", "kind": "alert", "to": "team", "text": "We need this by 5"}
```

- `task_id` is 8 random hex characters made by the duck.
- A to-do for oneself is never sent: it goes straight into that person's own list.
- `to: "team"` is a broadcast: everyone on the team but the sender.
- The receiver must be on the team.
- Alerts and pushes use the `chat` action with their own `kind`, so they share its route on AWS.

## What a duck gets pushed

The same fields as a mailbox row:

```json
{"from": "u-7f3a", "code": "F75FQ5KM", "kind": "task", "task_id": "a1b2c3d4", "text": "Add join screen", "time": "2026-12-18T14:35:00Z"}
```

`kind` is `chat`, `broadcast`, `alert`, `push`, `task` or `status`. The first four also carry `to`.

## Alerts

- Send one with `@ravi alert we need this by 5` or `@team alert ...`.
- The duck jumps, and quacks every 2.5 seconds unless it is muted, until the person presses OK or Reply. Closing the bubble any other way brings it back.
- An alert comes before other mail. If another bubble is open, the duck starts jumping and the alert shows once that bubble is closed.
- It waits while the duck naps, and comes back after a restart if it was never answered.
- A rejected task offers "Add to my to-do", which puts the task in the giver's own list. Stuck is a normal message.

## Push alerts

A duck tells the other ducks when its person pushes. This needs no GitHub webhook and no token.

1. Every 5 seconds the duck reads git's own log of `origin`, in `.git/logs/refs/remotes/origin`. Git marks pushes made on that laptop as "update by push"; fetches look different.
2. It reads the new commits' titles from `.git/objects`, so git itself need not be installed on Windows.
3. It sends a `push` to the team: "Asha (@team): I pushed 2 commits to join-screen:" and the last 3 titles.
4. The names of the changed files go at the end of that text, up to 200. This step needs git, on Windows or in WSL.
5. The duck that gets it hides the list, and warns if its person has uncommitted or unpushed changes in any of those files: "Careful, you're working on this too: src/app.py".

- A push made while the duck is off or offline is told when it reconnects. The last push told is kept in `~/.quackalog/pushes.json`.
- Only pushes from a laptop running the duck are seen. A merge on github.com or a teammate without a duck is not.
- Tags and deleted branches are skipped.

## DynamoDB items

Full table in [db.md](db.md).

| Row | On whose `pk` | `sk` | Index (`gsi_pk` / `gsi_sk`) |
|---|---|---|---|
| Mailbox message | receiver | `MSG#<code>#<time>` | |
| Open connection | owner | `CONN#<connectionId>` | `CONN#<connectionId>` / `PERSON#<userId>` |

- Broadcast receivers: query the index on `REPO#<code>`, `MEMBER#`.
- Pushing: query `pk = PERSON#<to>`, `sk begins_with CONN#`.
- Finding the sender: query the index on `CONN#<connectionId>`.
- `expires`, on connections only, is a TTL 2 hours ahead (API Gateway's longest connection), so rows from crashed ducks delete themselves.
- A push to a dead connection fails with `GoneException`; the Lambda deletes that row.

## On the duck's side

- A background thread holds the socket and hands pushed messages to the dialogue box.
- The `websockets` library pings every 20 seconds, because API Gateway drops a connection idle for 10 minutes. Pings are free.
- When the socket closes (after 2 hours, or a network drop), it reconnects and empties the mailbox.

If a laptop sleeps or loses its network, API Gateway can think the duck is still online for up to 10 minutes. A message sent then is not lost: the duck never confirmed it, so it is still in the mailbox on the next connect.

## Set up your own network

You need your own AWS login and `pip install .[deploy]`.

1. Run `python -m deploy.network`. It creates or updates the table, role, Lambda and API, and prints the address. Running it again changes nothing that already matches.
2. Put the address in `.env` as `DUCK_NETWORK_URL`. It is not in the code.
3. Run `duck init`, create a team, and share the address and the team code with your teammates.

## Security

- Each person gets a private token at sign-up. The table keeps only its hash, so a user id alone proves nothing.
- Team codes are random, so nobody can work one out from the repo.
- A duck can ask only for what its own team shares, never for a database query.
- Every field a duck sends is checked for its type and length. A message can be 30 KB as it is sent: about 30,000 English letters, or 5,000 Telugu or Hindi ones. The duck says so when one is too long. The duck only connects to `wss://` addresses, so the token always travels encrypted.
- At most 20 requests a second, so a stranger can't run up the bill.
- Anyone with the network address and a team code can join that team, so share the two only with teammates.

## Cost

On the Free plan, Lambda and DynamoDB stay inside their always-free amounts at this size. API Gateway is paid from the plan's credits.

| Item | Rate (us-east-1 example) | Demo month, 2 ducks, 8 h a day |
|---|---|---|
| Connection minutes | $0.25 per million | about 29,000 min, under $0.01 |
| Messages | $1.00 per million | up to a few thousand, under $0.01 |
| Lambda | 1M requests free | free |
| DynamoDB | 25 GB free | free |

Total: under one cent a month. A broadcast to a team of n writes and deletes one row per teammate, still free at team size.
