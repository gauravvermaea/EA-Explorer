---
title: Choose where releases come from
summary: The git repository and which channels are offered.
group: Running it
roles: system-admin
screen: #/admin/updates
---

## Why do this

Releases come from a git repository and are offered by channel: production, and optionally earlier channels for testing. Choosing them decides what System Admin › Updates offers this installation. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** EA Explorer offers the releases you want, from where you want.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Updates**, **Repository and channels**.
2. Paste the public git link (https); tick the channels.
3. **Save**.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Updates** (a tab): Moving EA Explorer to a newer release: the installed version, channels (Prod, RC, Latest), versions with their notes, and the history of updates and rollbacks. Pick a channel and a version above the one installed; Update now or at a time. Everything is backed up first; a failed step stops and asks Retry or Roll back.
- **Repository and channels** (a pop-up): Where releases come from and which channels are offered. Paste the public git link (https); Prod is always on; tick RC or Latest to offer them; Save.

**For example:** Update 0.18.0 to 0.19.0 tonight at 22:00.

