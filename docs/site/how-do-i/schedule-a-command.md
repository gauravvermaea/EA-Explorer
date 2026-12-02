---
title: Schedule a command
summary: An eax command that runs by itself: a nightly backup, a weekly check, or once at a time.
group: Running it
roles: system-admin
screen: #/admin/commands
---

## Why do this

Backups, checks and exports are best run on a schedule. The command centre runs an eax command nightly, weekly or once, and keeps every run's history. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** A command runs by itself when it should.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Tools › Command centre**, **Schedules**.
2. **New schedule**: choose the command and its options, then when it runs: every night, every week, every hour, once,
   or a cron line. Times are in the installation's time zone.
3. A command that deletes everything needs a Super Admin and the installation's name, once, when the schedule is made.
4. **Save**. Every run is in the History.

## Check it worked

The schedule shows its next run; after it runs, its last result.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Tools** (a tab): What the AI assistant can do through MCP. Read the list; changing tools always preview first and need a confirmation.
- **Command centre** (a tab): Every eax command from the browser, for IT Admins and Super Admins: a guided form per command, the Console for typing them, and the history of everything run. Commands: pick a command, fill in its options, check the command line it shows, then Run. Console: type eax commands as on the machine itself; console opens the numbered menu. History: every run and console session, with its output or transcript.
- **Schedules** (a tab): eax commands that run by themselves, a cron in the platform, in the installation's time zone. Kept in persist/schedules.json, so they survive resets: a demo can reset itself every night and keep its schedule. New schedule: choose the command and its options, then when it runs (every night, every week, every hour, once, or a cron expression). A command that deletes everything needs a Super Admin and the installation's name typed once, when the schedule is made. Turn a schedule off and on, run it now, or remove it; every run is in the History.

**For example:** Choose backup, type nightly as the tag and Run: the same as typing eax backup nightly on the server.

## Related

- [Take a backup and check it](../guides/take-and-check-a-backup.md)
