---
title: See the resources EA Explorer uses
summary: Memory, processor and disk over time, per service.
group: Running it
roles: system-admin
screen: #/admin/footprint
---

## Why do this

Resource use over time shows when the machine is getting full and which part is responsible, before it becomes a problem. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** You see the memory, processor and disk each part uses over time.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Footprint**.
2. Pick the period and the service.
3. Read the trend; **Sizing** suggests what to change.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Footprint** (a tab): How much each container takes: image, its own disk, volumes, memory, CPU and seconds to start, beside the measurement before. Measure now, before and after a change; the change since the one before is in brackets. The same on the command line: eax footprint [label], kept in work/footprint.
- **Sizing** (a tab): The server sizing estimate: a best estimate of the RAM, CPU cores and disk a server needs, and per container the memory to reserve and its limit, the copies, the settings and a compose override. Enter people at once, models and their size, projects and documents, and what is switched on. Press Estimate; change the assumptions if you know better figures. Save it under a name to download it as Excel or as a compose override.

**For example:** Measure now with the label before-slim, change the images, measure again.

