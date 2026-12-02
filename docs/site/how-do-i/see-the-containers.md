---
title: See the containers
summary: Every container, its state and resources.
group: Running it
roles: system-admin, developer, platform-developer
screen: #/admin/containers
---

## Why do this

Each part of EA Explorer runs in a container. Seeing them shows which are up, starting or failing, and their logs. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** You see every part of the installation and its state.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Running › Containers**.
2. Read each one's state; open one for its log.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Containers** (a tab): The Docker containers that make up EA Explorer, with state, health and resources. Restart a container, read its logs or open a terminal (IT Admins).
- **Containers** (a field): Which containers to show. On the Logs tab: open the drop-down and tick one or several; several are merged by time.

