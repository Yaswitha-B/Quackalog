# Decisions

Database decisions are in [db.md](db.md).

**What does `duck init` do in a repo?**
Signs you in once, names your duck, then sets you up as solo, or as leader or member of a team. Your git email for this repo is added to your profile.

**Where do your name, email and GitHub username come from?**
From git, so init doesn't ask: name and email from git config, GitHub username from the owner in the repo's GitHub URL. Init asks only for what git can't know: the duck's name and the team choice.

**How is the team code made?**
The Lambda picks 8 random letters and digits. It used to be worked out from the repo name, your name and your email, but anyone can read those in a public repo.

**When is the duck named?**
On the first `duck init`, right after sign-in. `pip install` can't ask questions, so init is the first chance. Enter keeps the default, Duckie. If the name is ever missing, the next `duck init` asks again.

**Where is the duck's name kept?**
On your profile in DynamoDB, so teammates' ducks can see it, and in `~/.quackalog/user.json`, so the duck can read it without AWS.

**Why keep local state in `~/.quackalog`, not the repo?**
So nothing lands in teammates' git. `~` is the home folder on both Windows and Linux.

**Which AI does the duck use?**
Strands Agents, AWS's open-source agent library. It runs a free local model through Ollama now, and switches to Bedrock by setting `DUCK_BRAIN` in `.env`. It runs only when you talk to the duck, for `duck journal` and `duck summarize`, and once a week to finish last week's summary.

**How are replies kept quick on a laptop?**
Short answers, a short prompt, and the model stays loaded for 30 minutes after the last message. If it is still slow, set `OLLAMA_MODEL` to `llama3.2:1b`.

**Why does the duck run Ollama on its own port?**
So it doesn't clash with an Ollama you already run, for example in WSL. The duck starts it on port 11435 when needed.

**Where do messages and to-dos live?**
A message goes straight to a teammate's duck if it is online, and waits in DynamoDB until that duck confirms it has saved it. To-dos and received messages are files on your laptop. See [db.md](db.md).

**What is an alert?**
A message that can't wait: the duck jumps and quacks until you answer it. You send one with `@name alert ...`, and a rejected task becomes one for its giver. Stuck stays a normal message. See [network.md](network.md).

**How do the logs know what is new?**
Every message is saved once, with a seen mark. Pressing a button on its bubble, or opening its log with `duck log`, makes it seen. Welcome back counts the unseen ones.

**Where does the journal live?**
On your laptop only, in the duck's folder: one raw file per day for each team code, so projects don't mix. See [db.md](db.md).

**What does `duck journal` show?**
Today so far, rewritten by the duck and linked to your last 3 journaled days. `duck journal 2026-12-18` shows that day, and `-r` shows the raw notes. A past day is written once and kept, since it can't change; today is written fresh each time.

**How is the refined journal kept honest?**
The small model likes to make things up, so it runs at temperature 0 and is shown two example entries. It can still get a detail wrong, so the raw notes are never changed.

**When will the duck answer, and when only listen? (agreed in principle, not built yet)**
You can ask the duck, with an auto or a manual mode. The details are still open.

**What goes in the journal today?**
Everything you tell the duck, as you said it. Messages starting with "decided", "decision:", "we will" or "let's go with" are also copied to DynamoDB as decisions, so teammates can see them.

**What does the brain know when it answers?**
Your project summary, the team and roles, the latest decisions, your unfinished to-dos, the last day's commits and your last 5 notes. Each source is one function in `brain/context.py`, and one that fails is skipped.

**What does welcome back show?**
Alerts first, then your unfinished to-dos, then counts such as "5 new messages · 3 new team updates". New means you haven't opened it with `duck log` or answered its bubble. With nothing to tell, the duck just says hello.

**What does `duck summarize` show?**
This week, Monday to Sunday: finished tasks, pushes and other team updates, and a short summary of your notes. Only the notes go through the AI; the rest is listed as it is. When the duck starts, it also finishes last week's summary, once.

**How is there only one duck per repo?**
`duck run` takes an OS file lock and holds it while the duck runs. The OS frees it when the duck stops, even on a crash.

**Why read git's config files instead of running git?**
Git may not be installed on Windows. If no name or email is set there, the duck asks the git inside WSL.
