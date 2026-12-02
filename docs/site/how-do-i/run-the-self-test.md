---
title: Run the self-test
summary: Check the installation works: the smoke test in a few minutes, or the full test.
group: Running it
roles: system-admin, platform-developer
screen: #/admin/self-test
---

## Why do this

The self-test checks that every role can sign in, every area answers and the main journeys work, in its own fixtures, so nothing real changes. Run it after an update or a change of settings. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** You know the installation works, end to end.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Tools › Self-test**.
2. **Smoke test**: every role signs in, every main area answers, every page opens and the key journeys work once (a
   few minutes). **Full test**: every API endpoint as every role, the database, security, and every page and journey
   in a browser.
3. Start it. It makes its own test data, tests, writes a report and removes what it made; nothing else changes.

On the machine: `eax test` (smoke) or `eax test full`.

## Check it worked

The run ends **Passed**. Its History entry has the report; each failure says what was asked and what came back.

## If something goes wrong

- **Run the failed ones again**: History, the run, or `eax test failed`: only what failed, showing each check then and
  now.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Tools** (a tab): What the AI assistant can do through MCP. Read the list; changing tools always preview first and need a confirmation.
- **Self-test** (a tab): Tests this installation: the Smoke test or the Full test, with their history and reports, and the test data they made. Super Admins and IT Admins. Run: two choices. Smoke test: every role signs in, every main area answers, every page opens and the key journeys work once. Full test: every API endpoint as every role, the database, security, then every page and journey in a browser. Each run removes the test data earlier runs left, starts a test container of its own, makes the data it needs (self_test_<id>_<n>), tests, writes the report and removes the container. Nothing else changes. Follow it live: its step and counts; Stop ends it at its next step. History: open a run's results; each failure says why, with what was asked and what came back, or a screenshot or video; download its report as HTML or Excel. Test data: delete what runs made, for good, one item, one run or all of it; the reports stay. From the command line: eax test (smoke), eax test full, eax test clean. The runs show here too.
- **Self-test** (a button): Open the self-test run of this full test, with every result.
- **Full test** (a field): Which full test to show: its number, when it ended and whether it passed.

**For example:** A smoke test before and after an update; detailed API tests as architect after changing roles.

## Related

- [Check the health and alerts](../guides/check-health-and-alerts.md)
