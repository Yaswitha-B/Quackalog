# Decisions

Database decisions are in [db.md](db.md).

**What does `duck init` do in a repo?**
Signs you in once, names your duck, then sets you up as solo, or as leader or member of a team. Your git email for this repo is added to your profile.

**Where do your name, email and GitHub username come from?**
From git, so init doesn't ask: name and email from git config, GitHub username from the owner in the repo's GitHub URL. Init asks only for what git can't know: the duck's name and the team choice.

**How is the team code made?**
The first 6 characters of sha256(repo name + creator's name + creator's email), in capitals.

**When is the duck named?**
On the first `duck init`, right after sign-in. `pip install` can't ask questions, so init is the first chance. Enter keeps the default, Duckie. If the name is ever missing, the next `duck init` asks again.

**Where is the duck's name kept?**
On your profile in DynamoDB, so teammates' ducks can see it, and in `~/.quackalog/user.json`, so the duck can read it without AWS.

**Why keep local state in `~/.quackalog`, not the repo?**
So nothing lands in teammates' git. `~` is the home folder on both Windows and Linux.

**Which AI does the duck use?**
Strands Agents, AWS's open-source agent library. It runs a free local model through Ollama now, and switches to Bedrock by changing `BRAIN` in `core/settings.py`. The brain is called only when you send the duck a message.

**How are replies kept quick on a laptop?**
Short answers, a short prompt, and the model stays loaded for 30 minutes after the last message. If it is still slow, set `OLLAMA_MODEL` to `llama3.2:1b`.

**Why does the duck run Ollama on its own port?**
So it doesn't clash with an Ollama you already run, for example in WSL. The duck starts it on port 11435 when needed.

**What goes in the journal?**
Everything you tell the duck, saved to DynamoDB for this repo. Messages starting with "decided", "decision:", "we will" or "let's go with" are saved as decisions, which teammates can see.

**What does the brain know when it answers?**
Your project summary, the team and roles, the latest decisions, your unfinished tasks, the last day's commits and your last 5 notes. Each source is one function in `brain/context.py`, and one that fails is skipped.

**What does welcome back show?**
Since you last opened the duck in this repo: what teammates pushed, finished and decided. Then what you left: unfinished tasks, uncommitted files and your last note. It shows 3 lines per part (`WELCOME_ROWS`). The AI doesn't write it, so it is quick and can't make things up.

**When does welcome back start counting?**
From the last time the duck opened, kept in `~/.quackalog/opened.json`. The first time in a repo there is nothing to compare with, so the duck just says hello.

**How is there only one duck per repo?**
`duck run` takes an OS file lock and holds it while the duck runs. The OS frees it when the duck stops, even on a crash.

**Why read git's config files instead of running git?**
Git may not be installed on Windows. If no name or email is set there, the duck asks the git inside WSL.
