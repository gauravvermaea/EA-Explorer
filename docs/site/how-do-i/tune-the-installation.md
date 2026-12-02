---
title: Tune the installation
summary: Suggestions to make it faster or smaller, to apply when you choose.
group: Running it
roles: system-admin
screen: #/admin/optimisation
---

## Why do this

Optimisation suggests changes based on how the installation is used, each with its reason, and you choose which to apply. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** EA Explorer runs as fast and lean as it can.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Running › Optimisation**.
2. Read each suggestion and why.
3. Apply the ones you agree with.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Optimisation** (a tab): The optimisation report: what EA Explorer suggests changing to run lighter, each with its evidence, what it saves, its risk and how to undo it. Measured on the 1st of every month and on Measure now. Read the suggestions by area: server, unused models and projects, disk, history, database. Apply one for a whole model or project; a model history suggestion asks its Model Admin to condense or remove. Download the report as Excel; on the command line: eax optimise.

