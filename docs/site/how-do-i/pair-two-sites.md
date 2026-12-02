---
title: Pair two sites
summary: One site sends content, or everything for DR, to another.
group: Running it
roles: system-admin
screen: #/admin/pairings
---

## Why do this

Pairing keeps two sites in step: content from one environment to another, or everything to a disaster recovery site that can take over. See [[backups-and-recovery]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** One site sends content, or everything, to another.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. On the receiving site: **System Admin › Site pairings**, **Make a pairing key**; copy it.
2. On the sending site: **Pair with a site**: its address and the key.
3. Choose content sync or DR sync; **Pair**.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Site pairings** (a tab): This site paired with another: content sync (models, projects, organisations) or DR sync (everything, the other site kept read only and up to date) (R6.5). On the receiving site: Make a key (shown once). On the sending site: Pair with a site, with its address and the key. On the receiving site: accept the pairing; batches then arrive and are committed by hand or by themselves. Sync now sends at once; Stop and take over ends a DR pairing.
- **Make a pairing key** (a pop-up): A key another site uses to pair with this one: shown once, only its fingerprint kept here. Give it a name, make it, copy it into the other site's Pair with a site. A key that leaks: remove it; pairings made with it stop.
- **Pair with a site** (a pop-up): This site sends to another: content sync or DR sync. The other site's address and the key it made. What is sent: content, or everything for DR. By hand or every few minutes; Read its fingerprint checks you reach the right site.
- **Pair with a site** (a button): Pair this site with another, to send it content or keep it as a DR copy.

