---
title: Follow a setup guide
summary: A guide with your own values filled into every command.
group: Running it
roles: system-admin
screen: #/admin/setup
---

## Why do this

Installing on a server, setting up backups or a DR site, moving machines: each is a sequence of steps that must be right. The setup guides write every command with your server names and files filled in, for Windows or Linux, so you copy rather than compose. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** A set-up job is done right, with your own values in every command.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Setup** and pick the guide.
2. **Give your values**: the server's name, the files, the folders.
3. Copy each command, or download the whole guide.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Setup** (a tab): The guides, one step at a time: a laptop, a server, any server over SSH, DR, backups, restores, a catastrophic failure, upgrades, moving machines, security, your own database server, certificates and Jenkins (R6.6). The same guides are eax setup <guide> on the machine and a pipeline in Jenkins. Choose a guide. Read each step; Run it starts the step's eax command through the Command centre (see History for its output). A step that stops or replaces everything opens the Command centre, where it is confirmed. Tick Done for a step done by hand.

