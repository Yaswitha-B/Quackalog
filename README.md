# Quackalog

**A rubber duck that keeps your team together over winter break.**

It's December, and a hackathon team has just scattered: one person is on a train home, one is wrapping presents, one is coding at 2 AM. Nobody is online at the same time, and by January nobody remembers who decided what, or why.

Quackalog is my answer to that: a small duck in a Santa hat and a red scarf, on each teammate's desktop. You talk to it like any rubber duck. It keeps a journal of what you're thinking, remembers your decisions, and passes messages to your teammates' ducks. If someone is away, their duck hands over everything when they're back.

I built it for WeMakeDevs Winter Hacks with AWS Builder Center.

## What it does

1. **Listens.** Click the duck and talk, or double-click and type. It saves your thought and answers from your notes, your decisions and your recent commits.
2. **Keeps your journal.** `duck journal` turns the day's notes into a short entry. `duck summarize` sums up your week.
3. **Carries messages and tasks.** Say "tell Ravi to add the join screen". You check the message, and the task shows up on Ravi's duck. Ravi answers done, stuck or reject, and your duck tells you.
4. **Watches pushes.** When a teammate pushes, your duck says what changed, and warns you if you're working on the same files.
5. **Welcomes you back.** It tells you what your team did and what you left unfinished.

## How AWS fits

```
your duck <--WebSocket--> API Gateway <--> Lambda <--> DynamoDB
                               ^
teammate's duck <--WebSocket---+
```

1. **API Gateway (WebSocket)** keeps each duck connected, so messages arrive live.
2. **Lambda** checks who is asking, and delivers each message. It's the only code that touches the database, so nobody on the team needs an AWS login.
3. **DynamoDB** holds the team list, shared decisions, and messages for anyone who is away. A message is deleted once their duck has it.
4. **Strands Agents**, AWS's open-source agent library, runs the duck's brain. It uses a free model on your laptop, or Amazon Bedrock if you change one setting.

## Choices I made

1. **Private first.** The journal and the voice recognition stay on the laptop. Only messages, tasks, decisions and push details go to the team.
2. **Free to try.** The AI runs locally by default, so trying the duck needs no AWS account and no API key.
3. **No lost messages.** Each message waits in DynamoDB until the other duck confirms it has saved it, so a sleeping laptop misses nothing.
4. **Works alone too.** Without a team, the duck needs no network address or sign-up.

The reasons behind these and the rest are in [decisions](docs/decisions.md). [Network](docs/network.md) and [database](docs/db.md) explain how the AWS side works.

## What you need

1. Windows 10 or 11. The duck runs only on Windows.
2. [Python](https://www.python.org/downloads/) 3.11 or newer.
3. [Git for Windows](https://git-scm.com/download/win).
4. [Ollama](https://ollama.com/download), which runs the duck's AI on your laptop.
5. About 3 GB of free space.

You don't need an AWS account. The quickest way to try the duck is alone, which needs nothing else. To join a team, ask its leader for the network address, which starts with `wss://`, and the team code.

## Install

Run these in PowerShell, one at a time.

```powershell
git clone https://github.com/Yaswitha-B/Quackalog.git
cd Quackalog
pip install .
duck setup-brain
```

`duck setup-brain` downloads the AI model, about 2 GB. You do it once.

## Start your duck

Go to the folder of a git project you're working on, then:

```powershell
duck init
duck run
```

1. `duck init` asks for your duck's name, and whether you work alone or in a team. If you start alone, run it again later to join a team. Your notes come along.
2. `duck run` puts the duck on your screen. Click it to talk, double-click to type, right-click for more.
3. `duck stop` sends it home.

The first time you talk to it, it downloads a small speech model. Everything you can say and type is in [commands](docs/commands.md).

## Your privacy

Your journal, to-dos and received messages stay in the `.quackalog` folder in your home folder. Your voice is turned into text on your laptop. In a team, these leave it:

1. Messages and tasks you send, and the status of tasks you were given.
2. Notes that start with "decided", "decision:" or "let's go with". The duck tells you when it shares one.
3. For each push: its branch, commit titles and file names.

If you switch the brain to Bedrock, what you say and the notes it needs also go to AWS.

## If something goes wrong

| What you see | What to do |
|---|---|
| `duck` is not recognized | Use `py -m quackalog.cli` in its place, such as `py -m quackalog.cli run` |
| Ollama isn't installed | Install it, open a new terminal, and run `duck setup-brain` |
| The duck can't hear you | Allow microphone access for desktop apps in Windows Settings. If that's on, install the [Visual C++ runtime](https://aka.ms/vs/17/release/vc_redist.x64.exe). You can always type instead |
| The team's network didn't work | Check `DUCK_NETWORK_URL` in the `.env` file inside the `.quackalog` folder in your home folder |
| The answers are too slow | Set `DUCK_OLLAMA_MODEL=llama3.2:1b` in that same file, then run `duck setup-brain` |
| Anything else | Look at the end of `duck.log` in that same folder |

## Settings

You don't need any to start. [.env.example](.env.example) lists them all; put the ones you want to change in `.quackalog\.env` in your home folder. A real environment variable wins over any `.env`, and the duck never reads the `.env` of the project you run it in.

## For developers

```powershell
python -m unittest
```

The code is in `quackalog/`, one folder per job. `deploy/` sets up your own network on AWS, and [network](docs/network.md) says how. I used Claude Code to help write the code. That and everything else I used but didn't write is credited in [references](docs/references.md).

## Licence

Copyright (C) 2026 Yaswitha ([Yaswitha-B](https://github.com/Yaswitha-B)).

Quackalog is free software under the [GNU Affero General Public License, version 3](LICENSE). You can use, change and share it. If you share a changed version, or let people use one over a network, you must give them its source code under the same licence. It comes with no warranty.

For a different licence, such as for a closed product, ask me on [GitHub](https://github.com/Yaswitha-B).
