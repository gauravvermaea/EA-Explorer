---
title: Run the lifecycle test
summary: Prove that backups, restores, DR and upgrades work end to end, on an installation made as a site makes it, with eax commands only.
group: Running it
roles: system-admin, platform-developer
screen: #/admin/self-test
---

## Why do this

Backups, restores, disaster recovery and upgrades are the parts you only find broken on the day you need them. The lifecycle test goes through each of them the way a site would, on an installation made from the deploy repository (its images downloaded, nothing built), beside your own. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** A report that says, scenario by scenario, that each way of losing and getting back your work works.

> **Before you start** You need the Super Admin or IT Admin role on the machine itself, internet (it downloads the
> newest release), tens of GB of free disk and a few hours. Your own installation is stopped while it runs (they share
> the ports) and started again at the end, whatever happens.

## Steps

1. In the installation's folder: `eax test lifecycle` (or `eax test lifecycle --from 19.0.2` to start from another release). It is also part of `eax test full`.
2. It installs the newest release beside yours with the basic installer, makes content of every kind and counts every table and file.
3. It makes the way back first: `eax dr-pack` and a backup, then upgrades that installation to this release.
4. It rolls back from the DR pack into a new folder (there is no other rollback) and checks the version and the content there are as before.
5. On this release it restores the old release's backup, makes a full backup and restores it, runs the backup cases, runs the DR drill, and tries an update that cannot happen.
6. Everything it made is removed and your installation is started again.

## Check it worked

The last lines list every scenario, L1 to L9, as passed or FAILED. The report is in `work/tests/lifecycle-<time>/report.md`, and the full test's summary has a Lifecycle card.

## If something goes wrong

- **One scenario failed**: the others still ran; the report says which step failed and why. A scenario that needs one that failed is skipped, saying so.
- **The folder beside yours is not the test's**: move it away; the test only empties a folder it made itself.
- **It ran out of time**: a step that runs out of time is a warning, not a failure: run the test again when the machine is quieter.

## Related

- [Run a restore drill](run-a-restore-drill.md)
- [Make a DR pack](make-a-dr-pack.md)
- [Test upgrades from older releases](test-upgrades-from-older-releases.md)
