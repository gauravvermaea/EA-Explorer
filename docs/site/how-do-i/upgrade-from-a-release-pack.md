---
title: Upgrade from a release pack
summary: Move EA Explorer up one release on a machine with no internet, the safe way, from a release pack.
group: Running it
roles: system-admin
screen: #/admin/updates
---

## Why do this

An upgrade normally downloads the release's files and images. With no internet, a release pack brings them, and the upgrade is otherwise the same: the DR check first, the upgrade with its own backup, then a test. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** EA Explorer is on the next release, upgraded with nothing downloaded.

> **Before you start** You need the Super Admin or IT Admin role on the machine, an installation made from the deploy
> repository on 19.5.0 or newer, and the pack of the next release after the one it runs (one release at a time).

## Steps

1. Check the version this installation runs: **System Admin › Updates**, or `eax update --status`.
2. Copy the pack of the next release to the machine, for example `D:\packs\eax-release-20.0.0`.
3. In the installation's folder: `eax upgrade --pack D:\packs\eax-release-20.0.0`, and type YES.
4. It checks the pack, makes sure it is the next release, loads its images, then runs the DR check (a copy restored beside this installation and tested), the upgrade (with its own backup) and the smoke test.

Two releases behind: the first release's pack, then the second's, one after the other.

## Check it worked

The version at the top left changes; **System Admin › Updates** shows it in the history. The report is in `work/tests/upgrade-<time>/report.md`.

## If something goes wrong

- **Not the next release**: the message names the release to bring first; make its pack.
- **The upgrade failed**: it stops and asks: roll back (`eax rollback`) or leave it to look at.
- **The test after it failed**: the upgrade stays; read the test's report, and roll back only if you decide to.

## Related

- [Make a release pack](make-a-release-pack.md)
- [Update to a new release](update-to-a-new-release.md)
- [Roll back an update](roll-back-an-update.md)
