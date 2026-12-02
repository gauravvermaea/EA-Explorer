---
title: Accept a pairing on the receiving site
summary: Let another site start sending to this one.
group: Running it
roles: system-admin
screen: #/admin/pairings
---

## Why do this

A pairing links two EA Explorer sites so one sends to the other: content between environments, or everything to a disaster recovery site. Nothing is sent until the receiving site accepts, so a site can never be filled by someone else without its admins agreeing. See [[backups-and-recovery]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** The other site may start sending to this one.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. On the receiving site: **System Admin › Site pairings**.
2. Open the pairing waiting; check where it comes from.
3. **Accept**. For DR sync this site becomes read only.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Site pairings** (a tab): This site paired with another: content sync (models, projects, organisations) or DR sync (everything, the other site kept read only and up to date) (R6.5). On the receiving site: Make a key (shown once). On the sending site: Pair with a site, with its address and the key. On the receiving site: accept the pairing; batches then arrive and are committed by hand or by themselves. Sync now sends at once; Stop and take over ends a DR pairing.

