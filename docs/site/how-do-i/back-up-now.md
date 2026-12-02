---
title: Take a backup now
summary: A backup straight away, with a tag that says why.
group: Backups and recovery
roles: system-admin, model-admin
screen: #/admin/backups
---

## Why do this

Scheduled backups cover the normal case. Taking one now, with a tag that says why, is the habit that makes an upgrade, a big load or a restructure safe: if anything goes wrong, you can go back to just before it. See [[backups-and-recovery]].

Recovery is planned before it is needed: what to protect, how often, how to check it, and how far back each kind of restore reaches. EA Explorer takes a backup of now before any restore, so a restore can itself be undone.

**In TOGAF terms:** Outside the method: this protects the Architecture Repository itself, the record every ADM phase relies on. See [[ea-explorer-and-togaf]].

**The goal:** A fresh backup exists before something risky.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Backups**, **Back up now**.
2. Give it a tag (why).
3. **Back up now**; it runs in the background.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Backups** (a tab): Backups: infrastructure (every database and file) and application (every model as a file). Back up now, see the schedule, download or restore a backup; pinned backups are never removed.
- **Back up now** (a pop-up): Take a backup now. Give it a tag (why); Back up now. It runs in the background.
- **Back up now** (a button): Take a backup now.

**For example:** Back up now before an upgrade.

