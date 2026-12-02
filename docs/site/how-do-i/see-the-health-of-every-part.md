---
title: See the health of every part
summary: The API, the databases, sign-in, reports, documents and the rest.
group: Running it
roles: system-admin
screen: #/admin/health
---

## Why do this

Health shows every part (API, databases, sign-in, reports, documents) in one place. Checking it first saves guessing when someone says something is wrong. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** You know whether EA Explorer is healthy.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Look at the dot in the top bar: green, amber or red.
2. Open **System Admin › Running › Health** for every part.
3. Open a red part for why.

## On this screen

**Health**: Whether every part of EA Explorer is up: the API, databases, sign-in, reports, documents and the rest. Green is up, amber is slow or partly up, red is down. Recalculate checks again now. A part that is not up shows its error code (EAX-AREA-NNN) and what to do; the website's error guide, or eax errors <code> on the machine, says more.

- **Health** (a tab): Whether every service is up. Recalculate to check again; open a red one to see why. A part that is not up shows its error code and what to do.

