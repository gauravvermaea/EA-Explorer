---
title: Rotate every password and key
summary: Every one changed together, behind the maintenance page.
group: Security
roles: system-admin
screen: #/admin/secrets
---

## Why do this

Rotating every secret limits the damage of any that leaked, and is often required by policy or after staff leave. It runs behind the maintenance page, so it warns first. See [[running-the-installation]].

Security in EA Explorer is a set of layers: who can reach it, how they prove who they are, what their roles allow, and secrets no one can read. Each layer is set on the screens, and nothing here ever shows a secret's value.

**In TOGAF terms:** Outside the method: this protects the repository and who reaches it. See [[ea-explorer-and-togaf]].

**The goal:** Every password and key is new.

> **Before you start** You need the Super Admin role.

## Steps

1. Open **System Admin › Secrets**, **Rotate all**.
2. Read the maintenance page warning and accept it.
3. Restart when asked. On Windows: `eax secrets rotate --all --restart` from PowerShell.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Secrets** (a tab): Every password, key and certificate EA Explorer uses, by name: their values are never shown. How each changes (by itself, or by a person), when it last changed, when it is next due, and what needs a person and by when (R6-S1). Read the yellow box first: what needs a person, and why (for example the mail server's password, changed on the mail server first). Rotate now changes one at once: a database login in the database too, a sign-in client's secret in Keycloak too; the services that use it start again in a few seconds. Certificates (certificate mode) renew by themselves; the authority itself is changed only with eax certs on the machine.
- **Rotate all** (a button): Every password and key EA Explorer can rotate, behind the maintenance page: the background is let finish first, the services are made again at the end, then you are asked to restart. What needs a person is listed, never changed. One rotation at a time.

**For example:** Rotate every one that is due now, then watch the run on System Admin › Commands.

