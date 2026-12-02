---
title: Size the installation
summary: The memory, processors and disk it needs for your numbers.
group: Running it
roles: system-admin
screen: #/admin/sizing
---

## Why do this

Sizing works out the memory, processors and disk for your number of people and models, before you buy or as you grow. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** You know what machine EA Explorer needs.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Running › Sizing**.
2. Give the number of people and models.
3. Read what it needs.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Sizing** (a tab): The server sizing estimate: a best estimate of the RAM, CPU cores and disk a server needs, and per container the memory to reserve and its limit, the copies, the settings and a compose override. Enter people at once, models and their size, projects and documents, and what is switched on. Press Estimate; change the assumptions if you know better figures. Save it under a name to download it as Excel or as a compose override.

