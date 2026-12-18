# Decisions

Database decisions are in [db.md](db.md).

**What does `duck init` do in a repo?**
Signs you in once, names your duck, then sets you up as solo, or as leader or member of a team. Your git email for this repo is added to your profile.

**How is the team code made?**
The first 6 characters of sha256(repo name + creator's name + creator's email), in capitals.

**When is the duck named?**
On the first `duck init`, right after sign-in. `pip install` can't ask questions, so init is the first chance. Enter keeps the default, Duckie. If the name is ever missing, the next `duck init` asks again.

**Where is the duck's name kept?**
On your profile in DynamoDB, so teammates' ducks can see it, and in `~/.quackalog/user.json`, so the duck can read it without AWS.

**Why keep local state in `~/.quackalog`, not the repo?**
So nothing lands in teammates' git. `~` is the home folder on both Windows and Linux.

**How is there only one duck per repo?**
`duck run` takes an OS file lock and holds it while the duck runs. The OS frees it when the duck stops, even on a crash.

**Why read git's config files instead of running git?**
Git may not be installed on Windows. If no name or email is set there, the duck asks the git inside WSL.
