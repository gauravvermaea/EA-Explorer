---
title: Roll back an update
summary: The backup from before the update put back: code, data and settings.
group: Backups and recovery
roles: system-admin
screen: #/admin/updates
---

## Why do this

If an update causes problems, rolling back puts back the backup taken just before it: code, data and settings. Work done since the update is lost, so it warns and waits for you. See [[running-the-installation]].

Recovery is planned before it is needed: what to protect, how often, how to check it, and how far back each kind of restore reaches. EA Explorer takes a backup of now before any restore, so a restore can itself be undone.

**In TOGAF terms:** Outside the method: this protects the Architecture Repository itself, the record every ADM phase relies on. See [[ea-explorer-and-togaf]].

**The goal:** EA Explorer is back on the release before the update.

> **Before you start** You need the Super Admin role.

## Steps

1. Open **System Admin › Updates**, **Roll back**.
2. Read what is lost (work since the update) and the maintenance page warning; accept it.
3. Confirm.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Updates** (a tab): Moving EA Explorer to a newer release: the installed version, channels (Prod, RC, Latest), versions with their notes, and the history of updates and rollbacks. Pick a channel and a version above the one installed; Update now or at a time. Everything is backed up first; a failed step stops and asks Retry or Roll back.
- **Roll back** (a pop-up): Put back the backup taken before the update: code, databases, files and settings as they were. Work done since the update is lost; the current state is backed up first; confirm to roll back.
- **Roll back** (a button): Roll back to an earlier version.

**For example:** Update 0.18.0 to 0.19.0 tonight at 22:00.

