# Ducks that need no AWS login

## Before

The duck read and wrote DynamoDB with the AWS login of whoever ran it. Only Yaswitha has one, so it failed for everyone else.

| What the duck does | Where |
|---|---|
| Create a profile, add an email, save the duck's name | `duck init`, `duck rename` |
| Check a team code, join a team | `duck init` |
| List teammates' names and roles | commands, the @ list, the brain |
| Share a decision, read the latest ones | journal, brain |
| Collect and delete waiting messages | every time the duck connects |

## Now

```
duck (no AWS login) --WebSocket--> Lambda --its own role--> DynamoDB
                                          --its own role--> Bedrock (later, optional)
```

- The duck sends `{"action": "ask", "id": "...", "do": "members"}` and gets `{"id": "...", "answer": ...}` back.
- The Lambda has one small function for each row in the table above. A duck can't send its own database query.
- Waiting messages are still deleted only after the duck says it saved them.
- The duck's code no longer uses DynamoDB. The table setup is in `deploy/`, which only Yaswitha runs.

## Closing two holes

The AWS login used to keep strangers out. Now the Lambda has to.

1. **Team codes become random, made by the Lambda.** A code used to be calculated from the repo name, your name and your email. All three are visible in a public repo, so anyone could have worked it out and joined.
2. **Each person gets a private token at `duck init`.** A user id used to be enough to connect, and teammates see each other's ids, so one could have pretended to be another. The token stays in `~/.quackalog/user.json`, and DynamoDB keeps only its hash.

Installing is `pip install quackalog`, then `duck init` with the network address and a team code from the team leader. Nobody sees the token.

## AWS changes

| Piece | Change | New? |
|---|---|---|
| Lambda `quackalog-network` | New code | no |
| WebSocket API | A new one, with the `ask` route and a limit of 20 requests a second. The old one is deleted once the new one works | yes |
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
- The WebSocket address is not in the code. `duck init` asks for it once, next to the team code, and save it in `~/.quackalog/.env`.
- A Bedrock API key can go in `.env` as `AWS_BEARER_TOKEN_BEDROCK`. It works only on that laptop; teammates go through the Lambda, which uses its role.
- The duck never reads the `.env` of the project you run it in.

## The old address

One old commit has the old WebSocket's address. The new WebSocket has a new address, kept only in `.env`, and deleting the old one makes the old address useless. So the git history stays as it is.
