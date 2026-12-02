---
title: Acknowledge an alert
summary: Say you have seen it, so it stops repeating.
group: Running it
roles: system-admin
screen: #/admin/alerts
---

## Why do this

Alerts tell the System Admins that a check failed: a service down, a disk filling, backups late. Acknowledging says a person has seen it, so it stops repeating and nobody else starts on the same problem. The check keeps running, so the alert closes by itself when the cause is fixed. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** The alert stops repeating, and others see someone is on it.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Running › Alerts**.
2. Open the alert; **Acknowledge**, with a note if you like.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Alerts** (a tab): Nagios-like checks every minute: each service, the disks, memory, the certificate, the database, the web log errors, the self-test, database maintenance, and checks of your own. A state counts once it holds for two checks; an alert goes to the IT Admins and Super Admins, the webhooks and by email. Acknowledge an alert to stop it repeating; silence a check, or plan a downtime for all of them. Change a check's warning and critical levels (Super Admin). Each open alert shows its error code (EAX-AREA-NNN) and what to do; the alert's notification and email name the code too.
- **Acknowledge** (a button): Say someone is on it: the alert stops repeating (with a note).

**For example:** Plan a downtime of 60 minutes before moving the server.

