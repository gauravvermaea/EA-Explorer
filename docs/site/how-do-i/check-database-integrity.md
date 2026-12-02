---
title: Check the database's integrity
summary: Indexes, tables, constraints and sequences checked; safe fixes only when switched on.
group: Running it
roles: system-admin
screen: #/admin/db-maintenance
---

## Why do this

Integrity checks look for problems under the surface: broken indexes, constraint breaches, sequences out of step. They run weekly and after every restore; running one now is wise before an upgrade or after an incident. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** You know the databases are sound.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Database maintenance**.
2. **Check the integrity now**.
3. Read the findings; anything that touches rows waits for a Super Admin.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Database maintenance** (a tab): Every database on the server checked every day and tidied every night, in plain words. Check now: what needs doing in each database. What a tidy would do, then Tidy now: VACUUM, ANALYZE and REINDEX CONCURRENTLY, nothing locked. Who blocks whom: cancel a query or end a session, asked first. Compact (Super Admin): VACUUM FULL of one swollen table; it locks the table while it runs.
- **Check the integrity now** (a button): Check every database now: indexes, tables, constraints, sequences and the newest records.

**For example:** A table swollen with dead rows after a large import: Tidy now.

