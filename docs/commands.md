# Commands

Everything you can do with the duck: in the terminal, with the mouse, and by typing or talking.

## In the terminal

Run these inside your project's folder.

| Command | What it does |
|---|---|
| `duck init` | Sets up the duck for this repo: its name, then working alone or with a team |
| `duck run` | Starts the duck in the background, or calls it back from a nap. One duck per repo |
| `duck stop` | Stops the duck |
| `duck autostart on` | Starts the duck when you sign in to Windows. `off` stops that |
| `duck rename <name>` | Gives your duck a new name |
| `duck commits` | Shows this repo's GitHub commits from the last 24 hours |
| `duck journal` | Shows today's journal. `duck journal 2026-12-18` shows a past day, and `-r` shows your raw notes |
| `duck log <name>` | Shows a log and marks it seen: `messages`, `team-updates` or `alerts` |
| `duck summarize` | Shows this week: finished tasks, team updates and a summary of your notes |
| `duck setup-brain` | Downloads the duck's AI model, about 2 GB, once |
| `duck help` | Shows the list of commands |

## With the mouse

| You do | The duck does |
|---|---|
| Click it | Listens. Click again or press Done when you've finished, or Esc to cancel |
| Double-click it | Opens the typing box. Ctrl+Enter sends |
| Drag it | Sits where you drop it, on any monitor |
| Right-click it | Opens the menu: talk, type, to-dos, journal, messages, team updates, sit, nap, roam, mute, help and quit |

## What you can type or say

| You type | What happens |
|---|---|
| Anything | It's saved in your journal, and the duck answers |
| `@ravi Lunch?` | Sends Ravi a message |
| `@team Standup moved to 6` | Sends everyone a message |
| `@ravi task Add join screen` | Gives Ravi a task |
| `@team task Pull main` | Gives each teammate their own copy of the task |
| `@me task Write the docs` | Adds it to your own to-dos |
| `@ravi alert We need this by 5` | Sends an alert. Ravi's duck jumps and quacks until Ravi answers. `@team` works too |

1. The start of a name is enough: `@ra` finds Ravi if nobody else matches. Typing @ lists your team.
2. You can just say it: "tell Ravi to add the join screen". The duck writes the command, and sends nothing until you press Send. Cancel keeps what you said as a note.
3. These go to your team, not to your journal.
4. Anything that can't be sent comes back in the typing box with the reason.

## When a teammate writes

1. A task shows Done, Later, Stuck and Reject. Later keeps it in your to-dos.
2. A message shows Reply and OK. It counts as seen once you press either. One you only closed comes back when the duck next starts.
3. New mail waits while a bubble is open or the duck naps.
4. In the to-do panel, only the person doing a task can change its status. The giver's list follows.

## Logs

| Log | What is in it |
|---|---|
| `messages` | Messages to you or the team, and tasks marked stuck |
| `team-updates` | Pushes, and every other status change of a task you gave |
| `alerts` | Alerts, and tasks that were rejected |
