# Plan: ducks that need no AWS login

Status: proposed. Nothing in AWS has changed for this.

## Today

The duck reads and writes DynamoDB with the AWS login of whoever runs it. Only Yaswitha has one, so it would fail for everyone else.

| What the duck does | Where |
|---|---|
| Create a profile, add an email, save the duck's name | `duck init`, `duck rename` |
| Check a team code, join a team | `duck init` |
| List teammates' names and roles | commands, the @ list, the brain |
| Share a decision, read the latest ones | journal, brain |
| Collect and delete waiting messages | every time the duck connects |

## After

```
duck (no AWS login) --WebSocket--> Lambda --its own role--> DynamoDB
                                          --its own role--> Bedrock (later, optional)
```

- The duck sends `{"action": "ask", "id": "...", "do": "members"}` and gets `{"id": "...", "answer": ...}` back.
- The Lambda has one small function for each row in the table above. A duck can't send its own database query.
- Waiting messages are still deleted only after the duck says it saved them.
- The duck's code no longer uses DynamoDB. `store/` and the table setup move to `deploy/`, which only Yaswitha runs.

## Closing two holes

Today the AWS login keeps strangers out. Without it, the Lambda has to.

1. **Team codes become random, made by the Lambda.** Today a code is calculated from the repo name, your name and your email. All three are visible in a public repo, so anyone could work it out and join.
2. **Each person gets a private token at `duck init`.** Today a user id is enough to connect, and teammates see each other's ids, so one could pretend to be another. The token stays in `~/.quackalog/user.json`, and DynamoDB keeps only its hash.

Installing is `pip install quackalog`, then `duck init` with the network address and a team code from the team leader. Nobody sees the token.

## AWS changes

| Piece | Change | New? |
|---|---|---|
| Lambda `quackalog-network` | New code | no |
| WebSocket API | One new route, `ask`, and a limit on requests per second so nobody can run up the bill | the route |
| Role `quackalog-network-role` | None: it can already read and write the table | no |
| Table `quackalog-person` | Yaswitha's own rows get a token hash and a new random team code | no |

Later, for Bedrock: the role may call one model (`bedrock:InvokeModel`), and the Lambda's time limit goes from 10 to 29 seconds.

## Bedrock, once AWS unblocks it

- The duck sends its prompt with `ask`, the Lambda calls Bedrock with its own role, and the text comes back. No keys.
- Ollama stays the default. `DUCK_BRAIN=bedrock` in `.env` switches.
- Everyone's use is paid from Yaswitha's credits, so each person gets a daily limit (50 questions to start), counted in DynamoDB.
- Answers must come back within 29 seconds, the longest API Gateway waits.

## Settings

Connection settings come from a `.env` file. The order is: a real environment variable, then Quackalog's own `.env`, then `~/.quackalog/.env`, then the default in `core/settings.py`.

- `.env` is ignored by git. `.env.example` is committed and lists every name.
- The WebSocket address is not in the code. `duck init` will ask for it once, next to the team code, and save it in `~/.quackalog/.env`.
- A Bedrock API key can go in `.env` as `AWS_BEARER_TOKEN_BEDROCK`. It works only on that laptop; teammates go through the Lambda, which uses its role.
- The duck never reads the `.env` of the project you run it in.

## Git history

Nothing is pushed yet, but one old commit still has the WebSocket address. Before the first push:

1. Pause the other work on this repo and commit it.
2. Save a backup copy of the whole repo outside the folder, so it can't be pushed by mistake.
3. Replace the address in every commit with `git filter-repo --replace-text`. Commit dates and messages stay as they are; commit ids change.
4. Search the new history for the address, and compare the dates and the final files with the backup.

This can't be undone without the backup, so it runs only after Yaswitha's OK.

## Steps

1. `.env` settings. No AWS change.
2. The Lambda's new functions and the `ask` route in the code, tested on the laptop.
3. The duck uses `ask` everywhere instead of DynamoDB.
4. Deploy, after Yaswitha's OK. Then test `duck init` and two ducks with the AWS login hidden.
5. Clean the git history, after Yaswitha's OK. Then she pushes.
6. Bedrock through the Lambda, when the block lifts.
