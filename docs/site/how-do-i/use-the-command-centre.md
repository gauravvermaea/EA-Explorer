---
title: Use the command centre
summary: Every eax command with its options, to copy and run on the machine.
group: Running it
roles: system-admin, developer, platform-developer
screen: #/admin/commands
---

## Why do this

The command centre lists every command the machine accepts, fills in the options you choose, and gives you the line to run. Nothing runs from the page.

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** Every eax command, with its options, ready to copy.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Command centre**.
2. Pick a command; fill in its options.
3. Copy the command and run it on the machine.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Command centre** (a tab): Every eax command from the browser, for IT Admins and Super Admins: a guided form per command, the Console for typing them, and the history of everything run. Commands: pick a command, fill in its options, check the command line it shows, then Run. Console: type eax commands as on the machine itself; console opens the numbered menu. History: every run and console session, with its output or transcript.

**For example:** Choose backup, type nightly as the tag and Run: the same as typing eax backup nightly on the server.

