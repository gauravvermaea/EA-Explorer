---
title: Make a pairing key
summary: A key another site uses to pair with this one; shown once.
group: Running it
roles: system-admin
screen: #/admin/pairings
---

## Why do this

A pairing key is how another site proves it may send to this one. It is shown once and only its fingerprint is kept here, so a copied key cannot be read back from the site. See [[backups-and-recovery]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** Another site can pair with this one.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Site pairings**, **Make a pairing key**.
2. Name it; **Make**.
3. Copy it now: only its fingerprint is kept here.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Site pairings** (a tab): This site paired with another: content sync (models, projects, organisations) or DR sync (everything, the other site kept read only and up to date) (R6.5). On the receiving site: Make a key (shown once). On the sending site: Pair with a site, with its address and the key. On the receiving site: accept the pairing; batches then arrive and are committed by hand or by themselves. Sync now sends at once; Stop and take over ends a DR pairing.
- **Make a pairing key** (a pop-up): A key another site uses to pair with this one: shown once, only its fingerprint kept here. Give it a name, make it, copy it into the other site's Pair with a site. A key that leaks: remove it; pairings made with it stop.

