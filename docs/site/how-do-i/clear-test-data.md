---
title: Clear the self-test's data
summary: Remove test fixtures and results for good.
group: Running it
roles: system-admin
screen: #/admin/self-test
---

## Why do this

The self-test makes its own models, projects and accounts to test in, so nothing real is touched. Clearing them when you no longer need their evidence keeps the database lean.

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** Old self-test data no longer takes up space.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Tools › Self-test**, **Test data**.
2. Tick what to remove.
3. Type DELETE to confirm; this cannot be undone.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Tools** (a tab): What the AI assistant can do through MCP. Read the list; changing tools always preview first and need a confirmation.
- **Self-test** (a tab): Tests this installation: the Smoke test or the Full test, with their history and reports, and the test data they made. Super Admins and IT Admins. Run: two choices. Smoke test: every role signs in, every main area answers, every page opens and the key journeys work once. Full test: every API endpoint as every role, the database, security, then every page and journey in a browser. Each run removes the test data earlier runs left, starts a test container of its own, makes the data it needs (self_test_<id>_<n>), tests, writes the report and removes the container. Nothing else changes. Follow it live: its step and counts; Stop ends it at its next step. History: open a run's results; each failure says why, with what was asked and what came back, or a screenshot or video; download its report as HTML or Excel. Test data: delete what runs made, for good, one item, one run or all of it; the reports stay. From the command line: eax test (smoke), eax test full, eax test clean. The runs show here too.
- **Self-test** (a button): Open the self-test run of this full test, with every result.
- **Test data** (a tab): The test data every run made (self_test_<id>_<n> models, projects, test accounts and credentials). Each run removes what earlier runs left before it starts; delete it here at any time, the same as eax test clean. Filter by run, tick fixtures, or use All of this run / All runs. Delete selected, then type DELETE: they are removed for good as a background task with its progress; only fixtures the self-test recorded are ever touched. The runs' reports stay, marked fixtures removed.

**For example:** A smoke test before and after an update; detailed API tests as architect after changing roles.

