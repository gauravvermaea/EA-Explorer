---
title: Rotate one password or key
summary: A new value for one password, key or certificate.
group: Security
roles: system-admin
screen: #/admin/secrets
---

## Why do this

If a password or key may have been exposed (pasted in the wrong place, held by someone who left), rotating it at once closes that door. Only the services that use it start again, so the rest of EA Explorer carries on undisturbed. See [[running-the-installation]].

Security in EA Explorer is a set of layers: who can reach it, how they prove who they are, what their roles allow, and secrets no one can read. Each layer is set on the screens, and nothing here ever shows a secret's value.

**In TOGAF terms:** Outside the method: this protects the repository and who reaches it. See [[ea-explorer-and-togaf]].

**The goal:** One password or key is new.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Secrets**.
2. Find it by name; **Rotate**.
3. Confirm; what uses it is restarted if needed.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Secrets** (a tab): Every password, key and certificate EA Explorer uses, by name: their values are never shown. How each changes (by itself, or by a person), when it last changed, when it is next due, and what needs a person and by when (R6-S1). Read the yellow box first: what needs a person, and why (for example the mail server's password, changed on the mail server first). Rotate now changes one at once: a database login in the database too, a sign-in client's secret in Keycloak too; the services that use it start again in a few seconds. Certificates (certificate mode) renew by themselves; the authority itself is changed only with eax certs on the machine.

**For example:** Rotate every one that is due now, then watch the run on System Admin › Commands.

## Related

- [Rotate passwords and keys](../guides/rotate-passwords-and-keys.md)
