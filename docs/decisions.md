# Decisions

The questions that came up while building Quackalog, what I chose, and why. Database decisions are in [db.md](db.md).

## Setting up

**What does `duck init` do in a repo?**
It names the duck, then asks whether the person works alone or in a team. Alone needs no network and no sign-up. For a team, it signs the person in once and makes or joins the team, then adds their git email for this repo to their profile.

**Can someone who works alone join a team later?**
Yes, with `duck init` again. Their journal and to-dos move to the team's code.

**Where do the name, email and GitHub username come from?**
From git, so init doesn't have to ask: name and email from git config, GitHub username from the owner in the repo's GitHub URL. Init asks only for what git can't know: the duck's name and the team choice.

**Why read git's config files instead of running git?**
Git may not be installed on Windows. If no name or email is set there, the duck asks the git inside WSL.

**How is the team code made?**
The Lambda picks 8 random letters and digits. My first version worked the code out from the repo name and the leader's name and email, but anyone can read those in a public repo.

**When is the duck named?**
On the first `duck init`, before anything else. `pip install` can't ask questions, so init is the first chance. Enter keeps the default, Duckie. If the name is ever missing, the next `duck init` asks again.

**Where is the duck's name kept?**
In `~/.quackalog/user.json`, so the duck can read it offline, and on the person's profile in DynamoDB if they are in a team.

**Why keep local state in `~/.quackalog`, not the repo?**
So nothing lands in teammates' git. `~` is the home folder on both Windows and Linux.

**How is there only one duck per repo?**
`duck run` takes an OS file lock and holds it while the duck runs. The OS frees it when the duck stops, even on a crash.

## The brain

**Which AI does the duck use?**
Strands Agents, AWS's open-source agent library. By default it runs a free local model through Ollama, so anyone can try the duck without an AWS account. Setting `DUCK_BRAIN` in `.env` switches it to Amazon Bedrock. The AI runs only when someone talks to the duck, for `duck journal` and `duck summarize`, and once a week to finish last week's summary.

**What does the brain know when it answers?**
The project summary, the team and roles, the latest decisions, unfinished to-dos, the last day's commits, the last 5 notes, and up to 5 older notes that share words with the question. Each source is one function in `brain/context.py`, and one that fails is skipped.

**How are replies kept quick on a laptop?**
Short answers, a short prompt, and the model stays loaded for 30 minutes after the last message. For a slower laptop, `DUCK_OLLAMA_MODEL` in `.env` can be set to the smaller `llama3.2:1b`.

**Why does the duck run Ollama on its own port?**
So it doesn't clash with an Ollama that is already running, for example in WSL. The duck starts its own on port 11435 when needed.

**Why does the duck wait to show an answer?**
Nothing replaces the bubble while someone is talking or typing in it, so their words are never lost. The answer shows when they're done.

## The journal

**Where does the journal live?**
On the laptop only, in the duck's folder: one raw file per day for each team code, so projects don't mix. See [db.md](db.md).

**What goes in it?**
Everything said to the duck, word for word. Notes starting with "decided", "decision:" or "let's go with" are also shared with the team, and the duck says when it does that. One made offline is shared later. If one can't be shared, such as one that is too long, the duck says why and it stays in the journal.

**What does `duck journal` show?**
Today so far, rewritten by the duck and linked to the last 3 journaled days. `duck journal 2026-12-18` shows that day, and `-r` shows the raw notes. A past day is written once and kept, since it can't change; today is written fresh each time.

**How is the refined journal kept honest?**
The small model likes to make things up, so it runs at temperature 0 and is shown two example entries. It can still get a detail wrong, so the raw notes are never changed.

**What does `duck summarize` show?**
This week, Monday to Sunday: finished tasks, pushes and other team updates, and a short summary of the notes. Only the notes go through the AI; the rest is listed as it is. When the duck starts, it also finishes last week's summary, once.

## The team

**Where do messages and to-dos live?**
A message goes straight to a teammate's duck if it is online, and waits in DynamoDB until that duck confirms it has saved it. To-dos and received messages are files on the laptop. See [db.md](db.md).

**What is an alert?**
A message that can't wait: the duck jumps and quacks until it is answered. `@name alert ...` sends one, and a rejected task becomes one for its giver. Stuck stays a normal message. See [network.md](network.md).

**How do the logs know what is new?**
Every message is saved once, with a seen mark. Pressing a button on its bubble, or opening its log with `duck log`, makes it seen. Welcome back counts the unseen ones.

**What does welcome back show?**
Alerts first, then unfinished to-dos, then what the team did. New messages open one by one after it, because each may need a reply. With nothing to tell, the duck just says hello.

## What's next

**Bedrock for the whole team.**
A Bedrock key works only on the laptop that has it. I plan to have the duck send its prompt to the Lambda, which would call Bedrock with its own role and a daily limit per person. Ollama would stay the default.

**A listen-only mode.**
Today the duck answers everything. I want it to be able to just listen when someone is thinking out loud, switched by hand or decided by the duck.
