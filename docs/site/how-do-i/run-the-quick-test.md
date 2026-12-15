---
title: Run the quick test
summary: More than the smoke test, far less than the full test: the main suites in under 15 minutes.
group: Running it
roles: system-admin, platform-developer
screen: #/admin/self-test
---

## Why do this

The full test takes hours and the smoke test only touches each area once. The quick test runs the API, the screens, the database, the background jobs and the AI (MCP) suites with a 15-minute limit, so a change can be checked properly in a coffee break. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** You know the main parts work, in under 15 minutes.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Tools › Self-test**.
2. On the **Quick test** card, start it.
3. It runs the API, UI, database, jobs and MCP suites, stopped at 15 minutes whatever it is doing, in its own test data; nothing real changes.

On the machine: `eax test quick`.

## Check it worked

The run ends **Passed**; its History entry has the report, suite by suite.

## If something goes wrong

- **Run the failed ones again**: History, the run, or `eax test failed`.
- **Out of time**: a run stopped at its limit is not finished, so it does not pass; run the full test instead (overnight).

## Related

- [Run the self-test](run-the-self-test.md)
- [Test upgrades from older releases](test-upgrades-from-older-releases.md)
