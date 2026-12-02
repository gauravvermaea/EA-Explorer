---
title: Pin a backup
summary: Keep a backup for good: pinned backups are never removed.
group: Backups and recovery
roles: system-admin
screen: #/admin/backups
---

## Why do this

Backups are removed as newer ones arrive. Pinning keeps one for good: the state before an upgrade, the year-end, the day of an audit. See [[backups-and-recovery]].

Recovery is planned before it is needed: what to protect, how often, how to check it, and how far back each kind of restore reaches. EA Explorer takes a backup of now before any restore, so a restore can itself be undone.

**In TOGAF terms:** Outside the method: this protects the Architecture Repository itself, the record every ADM phase relies on. See [[ea-explorer-and-togaf]].

**The goal:** A backup is kept for good.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Backups**.
2. Find the backup; **Pin**.
3. Unpin it when it is no longer needed.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Backups** (a tab): Backups: infrastructure (every database and file) and application (every model as a file). Back up now, see the schedule, download or restore a backup; pinned backups are never removed.

**For example:** Back up now before an upgrade.

