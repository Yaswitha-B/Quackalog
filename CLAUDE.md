# Quackalog (Coding Ducky)

An agentic rubber duck that lives on your desktop and starts from your terminal. You talk to it, it learns your project from what you say, keeps a journal of your thinking and decisions, and talks to your teammates' ducklings so the team stays in sync.

Built for WeMakeDevs Winter Hacks with AWS Builder Center. Deadline: Dec 20, 2026, midnight IST. Submit a GitHub repo, a short writeup, and a demo video under 3 minutes.

## MVP scope
1. **Watch:** teammates' pushes with nicknames, what changed, and a warning when it touches files you're working on.
2. **Welcome back:** a summary of what the team did and what you left pending since you last opened it.
3. **Talk and journal:** type a thought, it saves it to the journal; respond mode answers from those notes.
4. **Two ducklings talking:** the leader assigns a task, the teammate's duckling shows it and replies "done" or "stuck".

Voice is built too. Later, if time allows: think mode, flowcharts.

## Design
- One duckling codebase. Every duckling runs the same code; its name and role go in its prompt.
- All ducklings talk through one shared network. Notes never leave the laptop, except to Bedrock if that is the brain.

## Tech stack
- **App:** Python CLI, tkinter for the duck and its bubbles. Windows only.
- **Brain:** Strands Agents, with a local Ollama model by default or Amazon Bedrock by a setting.
- **Voice:** faster-whisper, on the laptop.
- **Memory:** local files for the journal, to-dos and received messages.
- **Network:** API Gateway WebSocket, Lambda and DynamoDB (team list and mailbox).
- **Pushes:** read from git's own log on the laptop. The GitHub API is only for recent commits.

## Structure
One package, `quackalog/`, with one folder per job:
- `cli/`: the `duck` commands (listed in `docs/commands.md`).
- `team/`: sign-in, profile, team create and join, terminal questions.
- `network/`: the duck's live connection, messages and logs. `network/server/` is the Lambda, the only code that touches DynamoDB.
- `git/`: git config and the GitHub API.
- `duck/`: the desktop duck (window, sprites, motion, dialogue box).
- `journal/`: saves and reads what you tell the duck.
- `brain/`: the AI (Strands Agents), its context and the project summary.
- `core/`: settings, hashing, local state, the one-duck lock.

Install with `pip install -r requirements.txt`, then `duck init` and `duck run` in a repo. Deploying to AWS is in `deploy/`.

## Coding rules
- Every line of code is simple.
- Modular: each function does one very small job.
- No two functions do similar jobs. If similar code already exists, pull it into a shared function and call it.
- DRY, easy to change (ETC), orthogonality.
- No hardcoding: values that may change go in settings or a named constant, and no feature may guess from fixed trigger words in a person's note.
- Comments only when the code doesn't explain itself. An important comment is one line. A design decision gets a pointer of 5 to 6 lines at most.

## How we work
- Build one piece at a time. Yaswitha reviews each diff before moving on.
- Tell Yaswitha every design decision you make, and every new file or component you create.
- Keep the demo in mind: the duck understanding you, the journal, and two ducklings talking.
