---
title: Set who may reach EA Explorer by address
summary: The network addresses allowed in.
group: Security
roles: system-admin
screen: #/admin/security
---

## Why do this

The allow list limits which addresses can reach the site or its sensitive parts, adding a network layer to sign-in. See [[roles-and-access]].

Security in EA Explorer is a set of layers: who can reach it, how they prove who they are, what their roles allow, and secrets no one can read. Each layer is set on the screens, and nothing here ever shows a secret's value.

**In TOGAF terms:** Outside the method: this protects the repository and who reaches it. See [[ea-explorer-and-togaf]].

**The goal:** Only trusted networks reach EA Explorer.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Security**.
2. Add the addresses or ranges allowed; check that yours is in.
3. **Save**.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Security** (a tab): Who may reach EA Explorer (IP allow lists) and how people sign in (multi-factor sign-in). Allow lists: one per place (everything, sign-in, System Admin, AI, the client-certificate port); an empty list lets everyone in; this machine and EA Explorer's own containers are always allowed. A change that would shut you out is refused; on the machine itself eax allow clear empties every list. Multi-factor sign-in: off (the default), admins, or everyone; reset the authenticator of someone who lost their phone.

**For example:** Allow only 10.20.0.0/16 (head office) for System Admin.

## Related

- [Limit who can reach EA Explorer](limit-who-can-reach-ea-explorer.md)
