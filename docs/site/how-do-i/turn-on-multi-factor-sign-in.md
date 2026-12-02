---
title: Turn on multi-factor sign-in
summary: Ask admins, or everyone, for a one-time code from an authenticator app when they sign in.
group: Security
roles: system-admin
screen: #/admin/security
---

## Why do this

Multi-factor sign-in asks for a code from an authenticator as well as the password. Turning it on for admins, or everyone, protects the repository against the most common attacks. See [[roles-and-access]].

Security in EA Explorer is a set of layers: who can reach it, how they prove who they are, what their roles allow, and secrets no one can read. Each layer is set on the screens, and nothing here ever shows a secret's value.

**In TOGAF terms:** Outside the method: this protects the repository and who reaches it. See [[ea-explorer-and-togaf]].

**The goal:** A stolen password is not enough to get in.

> **Before you start** You need the Super Admin or IT Admin role. People need an authenticator app on their phone.

## Steps

1. Open **System Admin › Security**.
2. Under **Multi-factor sign-in**, choose **Admins** (the Super Admins and IT Admins) or **Everyone**. **Off** is the
   default.
3. Save. It applies at once: the people it covers set up their authenticator at their next sign-in.

## Check it worked

Sign out and in: after the password, EA Explorer asks for the code (the first time, it shows a QR code to scan).

## If something goes wrong

- **Someone lost their phone**: on System Admin › Security, reset their authenticator; they set up a new one at the
  next sign-in. An administrator locked out can be helped from the machine: `eax access mfa-off <user name>`.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Security** (a tab): Who may reach EA Explorer (IP allow lists) and how people sign in (multi-factor sign-in). Allow lists: one per place (everything, sign-in, System Admin, AI, the client-certificate port); an empty list lets everyone in; this machine and EA Explorer's own containers are always allowed. A change that would shut you out is refused; on the machine itself eax allow clear empties every list. Multi-factor sign-in: off (the default), admins, or everyone; reset the authenticator of someone who lost their phone.

**For example:** Allow only 10.20.0.0/16 (head office) for System Admin.

## Related

- [Get an administrator back in](../guides/get-an-administrator-back-in.md)
- [Limit who can reach EA Explorer](limit-who-can-reach-ea-explorer.md)
