---
title: See the estate
summary: Every part of the installation and how they connect.
group: Running it
roles: system-admin, developer, platform-developer
screen: #/admin/estate
---

## Why do this

The estate picture shows the containers and how they talk to each other, which helps when planning servers, firewalls or a move. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** You see every part of the installation and how they connect.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Running › Estate**.
2. Read the picture; click a part for its details.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Estate** (a tab): Diagrams of EA Explorer itself: the logical one (its components and who calls whom) and the physical one of this installation as it runs. Logical and Physical switch between them; Download draw.io or SVG keeps a copy. The same from docker-compose.yml is in the documentation: estate.md.

**For example:** Physical: the proxy publishing 443, the API on the frontend and backend networks, the database's volume.

