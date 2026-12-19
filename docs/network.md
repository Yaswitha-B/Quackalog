# Duckling network

How ducks on one team give each other tasks and talk, live.

## Rules

- Anyone can give a task to anyone on the team, including themselves. No leader special case.
- A task is private: only the giver and the assignee see it.
- The assignee or the giver can change its status: `open`, `done`, `stuck` or `rejected`.
- When a task is marked done or rejected, the giver's duck is told (live, or at welcome back). Finer rules come later.
- Anyone can message one teammate (direct) or the whole team (broadcast).

## Flow

1. When `duck run` starts, the duck opens a WebSocket to API Gateway with its user id and team code.
2. On `$connect`, the Lambda checks that the user is on that team, then saves the connection.
3. A duck sends a `task`, `status` or `chat` action.
4. The Lambda saves it in DynamoDB, finds who should hear about it, and pushes it to their open connections.
5. Anyone offline loses nothing: the message waits as unread, and welcome back shows it.

```
duck A --action--> API Gateway --> Lambda --> DynamoDB (save)
                                     |
duck B <--push---- API Gateway <-----+  (only if duck B is connected)
```

## AWS pieces

All in `ap-southeast-2`, tagged `project=quackalog`.

| Piece | Name | Job |
|---|---|---|
| WebSocket API | `quackalog-network` | Holds the live connections |
| Lambda | `quackalog-network` | One function for all routes |
| IAM role | `quackalog-network-role` | Lets the Lambda use the table, push to connections and write logs |
| DynamoDB table | `quackalog-person` (existing) | Tasks, messages and connections |

## Routes

API Gateway picks the route from the message's `action`.

| Route | What the Lambda does |
|---|---|
| `$connect` | Check membership, save a `CONN#` row |
| `$disconnect` | Delete that `CONN#` row |
| `task` | Save a `TASK#` row on the assignee, tell the assignee |
| `status` | Update the `TASK#` row, tell the other person |
| `chat` | Save a `MSG#` row for each receiver, push to each |

The connect URL is `wss://<api>/prod?user=<userId>&code=<code>`.

The Lambda finds the sender and the team code from the connection, so a message carries neither.

## What a duck sends

```json
{"action": "task", "to": "u-91bc", "task_id": "a1b2c3d4", "title": "Add join screen"}
{"action": "status", "assignee": "u-91bc", "task_id": "a1b2c3d4", "status": "done"}
{"action": "chat", "to": "u-91bc", "text": "Lunch?"}
{"action": "chat", "to": "team", "text": "Pushed the join screen"}
```

- `task_id` is 8 random hex characters made by the duck.
- `to` can be your own user id, to give yourself a task.
- `to: "team"` is a broadcast: everyone on the team but the sender.
- A `status` is accepted only from the assignee or the giver.

## What a duck gets pushed

The same shape as its `MSG#` row:

```json
{"from": "u-7f3a", "code": "F75F05", "kind": "task", "task_id": "a1b2c3d4", "text": "Add join screen", "time": "2026-12-18T14:35:00Z"}
```

`kind` is `chat`, `broadcast`, `task` or `status`.

## Push alerts

Your duck tells the other ducks when you push. No GitHub webhook and no token.

1. Every 5 seconds the duck reads git's own log of `origin`, in `.git/logs/refs/remotes/origin`. Git marks your pushes there as "update by push"; fetches look different.
2. It reads the new commits' titles from `.git/objects`, so git itself need not be installed on Windows.
3. It sends a normal broadcast: "Asha to the team: I pushed 2 commits to join-screen:" and the last 3 titles.
4. The names of the changed files go at the end of that text, up to 200. This step needs git, on Windows or in WSL.
5. The duck that gets it hides the list, and warns if you have uncommitted or unpushed changes in any of those files: "Careful, you're working on this too: src/app.py".

- A push made while the duck is off or offline is told when it reconnects. The last push told is kept in `~/.quackalog/pushes.json`.
- Only pushes from a laptop running the duck are seen. A merge on github.com or a teammate without a duck is not.
- Tags and deleted branches are skipped.

## DynamoDB items

Full table in [db.md](db.md).

| Row | On whose `pk` | `sk` | Index (`gsi_pk` / `gsi_sk`) |
|---|---|---|---|
| Task | assignee | `TASK#<code>#<id>` | `PERSON#<giver>` / `TASK#<code>#<id>` |
| Message | receiver | `MSG#<code>#<time>` | |
| Open connection | owner | `CONN#<connectionId>` | `CONN#<connectionId>` / `PERSON#<userId>` |

- "Tasks given to me": query `pk`. "Tasks I gave": query the index on `PERSON#me`. Nobody else can find them.
- Broadcast receivers: query the index on `REPO#<code>`, `MEMBER#`.
- Pushing: query `pk = PERSON#<to>`, `sk begins_with CONN#`.
- Finding the sender: query the index on `CONN#<connectionId>`.
- `expires` is a TTL, 2 hours ahead (API Gateway's longest connection), so rows from crashed ducks delete themselves. This needs TTL turned on for the table.
- A push to a dead connection fails with `GoneException`; the Lambda deletes that row.

## On the duck's side

- A background thread holds the socket and hands pushed messages to the dialogue box.
- The `websockets` library pings every 20 seconds, because API Gateway drops a connection idle for 10 minutes. Pings are free.
- When the socket closes (after 2 hours, or a network drop), it reconnects.

## In the duck window

Type these (double-click the duck). A name can be shortened: `@ra` finds Ravi if nobody else matches.

| You type | What happens |
|---|---|
| `@ravi Lunch?` | Message to Ravi |
| `@team Pushed the join screen` | Broadcast |
| `task @ravi Add join screen` | Gives Ravi a task |
| `task @me Write the docs` | Gives yourself a task |

- These go to the team, not to the brain or your journal. They are matched by plain rules, so the AI never decides who gets a message.
- An incoming task shows Done, Later, Stuck and Reject. Later keeps it open. A message shows Reply and OK.
- Right-click, then My tasks, shows your unfinished tasks again.
- New mail waits while another bubble is open or the duck naps.
- A message becomes read when you press a button on it. One you only closed comes back when the duck next starts.

## Where the code goes

- `quackalog/network/link.py`: the duck's live connection. It talks only to the WebSocket, never to AWS directly.
- `quackalog/network/actions.py`: builds the messages a duck sends.
- `quackalog/network/commands.py`: turns `@name` and `task @name` into actions.
- `quackalog/network/mailbox.py`: incoming messages, unread ones and your tasks, for the duck window. It reads the table through `store/`.
- `quackalog/duck/mail.py`: the words and buttons for each kind of message.
- `quackalog/network/server/handler.py`: the Lambda. It uses boto3 inside AWS.
- `quackalog/git/pushes.py`: finds your pushes and their commit titles in git's files.
- `quackalog/network/push_watch.py`: tells the team about them.
- `quackalog/network/push_files.py`: the file list in a push alert, and the warning made from it.
- `deploy/network.py` (run with `python -m deploy.network`): creates or updates the role, Lambda and API, and prints the URL. Running it again changes nothing that already matches.
- The URL goes in `quackalog/core/settings.py` as `NETWORK_URL`, so every teammate's duck gets it from the repo.

## Security, kept simple for the hackathon

- The duck says who it is with `?user=`. The Lambda checks that this user is on the team, but it can't prove the person is who they say.
- Real sign-in (Cognito) is a later step if time allows.

## Cost

On the Free plan, Lambda and DynamoDB stay inside their always-free amounts at this size. API Gateway is paid from the plan's credits.

| Item | Rate (us-east-1 example) | Demo month, 2 ducks, 8 h a day |
|---|---|---|
| Connection minutes | $0.25 per million | about 29,000 min, under $0.01 |
| Messages | $1.00 per million | up to a few thousand, under $0.01 |
| Lambda | 1M requests free | free |
| DynamoDB | 25 GB free | free |

Total: under one cent a month. A broadcast to a team of n writes n - 1 rows, still free at team size.
