---
title: Read the logs
summary: Every service's log, and the web log.
group: Running it
roles: system-admin, developer, platform-developer
screen: #/admin/logs
---

## Why do this

Logs are where the detail of a failure lives. Reading them, or downloading them for support, is usually the fastest way to the cause. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** You see what a service did and why something failed.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Logs**.
2. Pick the service; filter by level or words.
3. Download them for support.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Logs** (a tab): Logs of the services. Pick a service; filter by words; download.

