---
title: Set what survives a reset
summary: Settings kept outside the data, so a clean start keeps them.
group: Running it
roles: system-admin
screen: #/admin/persist
---

## Why do this

Some settings are kept outside the data, so a clean start keeps them. Choosing what is kept saves setting things up again. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** Your settings survive a clean start.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Running › Persist**.
2. Read what is kept and where.
3. Change what is kept; **Save**.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Persist** (a tab): What persist/ holds: the settings that survive every reset (schedules, banner, Self-test settings), the safety backups taken before a command that deletes everything, and the reset-survival results. Delete removes one item for good (a settings file with its last good copy, or a safety backup); Delete everything empties persist/. Both ask you to type DELETE. A deleted settings file falls back to its default: no schedules, no banner. The same on the command line: eax persist, eax persist delete <item>.

**For example:** Delete safety-backups/20261101T020000Z once you no longer need that backup.

