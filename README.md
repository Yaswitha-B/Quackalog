# Quackalog

An agentic rubber duck that lives on your desktop.

You talk to it, it learns your project from what you say, keeps a journal of your thinking and decisions, and talks to your teammates' ducklings so the team stays in sync over the winter break.

Built for WeMakeDevs Winter Hacks with AWS Builder Center.

## What you need

1. Windows 10 or 11. The duck runs only on Windows.
2. [Python](https://www.python.org/downloads/) 3.11 or newer.
3. [Git for Windows](https://git-scm.com/download/win).
4. [Ollama](https://ollama.com/download), which runs the duck's AI on your laptop.
5. About 3 GB of free space.
6. Your team's network address, which starts with `wss://`. Ask your team leader for it, and for the join code if you're joining a team.

You don't need an AWS account.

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

1. `duck init` asks for the network address, a name for your duck, and whether you work alone or in a team.
2. `duck run` puts the duck on your screen. Click it to talk, double-click to type, right-click for more.
3. `duck stop` sends it home.

The first time you talk to it, it downloads a small speech model. Every command is in [docs/commands.md](docs/commands.md).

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

You don't need any to start. [.env.example](.env.example) lists them all; put the ones you want to change in `.quackalog\.env` in your home folder.

Your journal, to-dos and messages are kept in that folder too, on your laptop only.
