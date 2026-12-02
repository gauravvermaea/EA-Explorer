---
title: See the job queue
summary: Every background job; spot stuck ones.
group: Running it
roles: system-admin
screen: #/admin/jobs
---

## Why do this

Long work runs as jobs. The queue shows what is running and waiting; a job stuck for too long is recommended for clearing, and you decide. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** You see every background job and spot stuck ones.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Jobs**.
2. Read what is running and waiting.
3. A stuck job is recommended for clearing; you decide.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Jobs** (a tab): The background job queue: what is being worked on, what is waiting and in which order, what finished lately, and which jobs are stuck. The counts at the top: being worked on, waiting, stuck, and the free job slots; when something is stuck, what to do is said beneath. Kill asks a job being worked on to stop (Restart the job runner then ends it; a job the last job runner left is marked stopped by the restart itself); Cancel takes a waiting one off the queue; Move up and Move down change the order the waiting ones start in. Restart the job runner when every slot is held by stuck jobs; add API servers (System Admin › Scaling) when the queue is simply too long. A waiting job that says it waits for the earlier run of itself is not stuck: one copy of a job runs at a time, and it starts when that one ends. One put off to a later time says when it starts.

**For example:** A backup has waited 40 minutes and four jobs have run for hours: kill the four, restart the job runner, and the backup starts.

