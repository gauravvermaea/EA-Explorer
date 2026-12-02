---
title: Export settings to a file
summary: The settings you tick, in one file for another site.
group: Running it
roles: system-admin
screen: #/admin/settings-transfer
---

## Why do this

Setting up a new environment the same as an existing one by hand is slow and error-prone. Exporting the settings you tick gives one file another site can import, seeing every difference before it takes them. No content, people or secrets are ever in it.

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** This site's settings are in a file another site can import.

> **Before you start** You need the Super Admin role.

## Steps

1. Open **System Admin › Settings import and export**.
2. Tick the parts.
3. **Export**: download it, or put it on git.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Settings import and export** (a tab): Every admin setting in one file, the parts you tick: System settings, branding, alerts, keep-for rules, report audiences, webhooks, pairings' settings, the banner, the IP allow lists and the schedules (R6.7). Never content, people, a password, key or certificate. The same as eax settings export and import, and their Jenkins pipelines. Tick the parts, then Export to a file, or Put on git. To import: Choose a settings file (or From git). Every difference is shown with the value here and in the file; nothing changes yet. Tick what to take, then Take: a safety copy of the settings here is kept first and each change goes in the audit trail. Nothing here is ever removed by an import. A file from a newer release is refused. Undo on a safety copy puts those settings back (and keeps the ones before, so it can be undone too).

