---
title: Test upgrades from older releases
summary: Prove that installations on older releases upgrade safely to this release, before it is published.
group: Running it
roles: system-admin, platform-developer
screen: #/admin/self-test
---

## Why do this

People do not all upgrade at once: some are one release behind, some several. The upgrade test proves that each of them reaches this release with their data whole, both straight and one release at a time, before anyone relies on it. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** A report that says which releases were upgraded to which, and that every one passed.

> **Before you start** It stops this installation while it runs (the old releases use the same ports) and starts it
> again at the end; it takes hours. It downloads the old releases from GitHub into a folder of its own.

## Steps

1. Open **System Admin › Tools › Self-test**: the **Upgrade test** card shows both commands.
2. On the machine: `eax test upgrade`. It installs each of the last published releases from GitHub, makes content and fingerprints, upgrades it to this code (main) straight and one release at a time, and runs the smoke test and the checks after each step.
3. From a release you choose, all the way up: `eax test upgrade --from 18.0.0` goes through every release after it, up to this code.
4. It is part of `eax test full` too.

## Check it worked

The report starts with **The upgrades proved: to main (version, commit), from …** and has one row for each start: from, to, how (straight, or one release at a time) and the route, each passed. The Self-test page's Summary shows the same table.

## If something goes wrong

- **A step failed**: the report names the release and the step; the test's folder keeps the logs.
- **This installation is stopped**: the test starts it again at the end; if it was stopped early, `eax up --wait-all`.

## Related

- [Run the self-test](run-the-self-test.md)
- [Run the quick test](run-the-quick-test.md)
