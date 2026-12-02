---
title: Put up a banner
summary: One short message under the top bar for everyone, or for admins only, with optional start and end times.
group: Running it
roles: system-admin
screen: #/admin/banner
---

## Why do this

A banner tells people about planned maintenance, a new release or an incident. It starts and ends by itself, so it never outstays its purpose.

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** Everyone sees an important message at the top of every screen.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Settings › Banner**.
2. Write the message, choose the level (information, notice or urgent), who sees it (everyone or admins only), and if
   you like a link and the times it shows.
3. **Save**: it shows at once, and starts and ends by itself.
4. **Clear** to show nothing.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Banner** (a tab): One short message under the top bar for everyone signed in, or for admins only. When no banner is set, nothing is shown. It is kept in persist/banner.json, so it survives resets. Write the message, choose the level (information, notice or urgent) and, if you like, a link and the times it shows. Save the banner: it shows at once, and starts and ends by itself. Clear the banner to show nothing.

**For example:** Notice: EA Explorer is being upgraded on Saturday from 08:00 to 10:00, with a link to the release notes.

## Related

- [Schedule a command](schedule-a-command.md)
