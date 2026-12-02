---
title: See the databases
summary: Where each database lives, its size and whether it answers.
group: Running it
roles: system-admin
screen: #/admin/databases
---

## Why do this

EA Explorer keeps its data in several databases. Seeing them is the first stop when something is slow or failing. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** You see each database, its size and whether it answers.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Running › Databases**.
2. Read each database's state and size.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Databases** (a tab): Every database EA Explorer uses: what it holds, its setting in eaexplorer.env, where it lives (the shared PostgreSQL or a server of its own) and whether it answers. An empty setting means the shared PostgreSQL. To move one, see docs/databases.md, set its setting and run eax up. The same list on the command line: eax databases.

**For example:** tests: shared server; archive: dbarchive:5432/eaxarchive (its own), answers.

