---
title: Watch a self-test as it runs
summary: The step running now, the counts and each result as it comes.
group: Running it
roles: system-admin, platform-developer
screen: #/admin/self-test
---

## Why do this

A full self-test takes a while. Watching it shows each step and result as it comes, so after an update or while chasing a fault you see the first failure at once instead of waiting for the report.

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** You see a self-test as it runs.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › Tools › Self-test** and the run.
2. **Watch**: follow each step.
3. **Stop** asks first; it keeps what it found.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Tools** (a tab): What the AI assistant can do through MCP. Read the list; changing tools always preview first and need a confirmation.
- **Self-test** (a tab): Tests this installation: the Smoke test or the Full test, with their history and reports, and the test data they made. Super Admins and IT Admins. Run: two choices. Smoke test: every role signs in, every main area answers, every page opens and the key journeys work once. Full test: every API endpoint as every role, the database, security, then every page and journey in a browser. Each run removes the test data earlier runs left, starts a test container of its own, makes the data it needs (self_test_<id>_<n>), tests, writes the report and removes the container. Nothing else changes. Follow it live: its step and counts; Stop ends it at its next step. History: open a run's results; each failure says why, with what was asked and what came back, or a screenshot or video; download its report as HTML or Excel. Test data: delete what runs made, for good, one item, one run or all of it; the reports stay. From the command line: eax test (smoke), eax test full, eax test clean. The runs show here too.
- **Self-test** (a button): Open the self-test run of this full test, with every result.
- **Watch** (a button): Open a window that follows this run as it happens: the step now, each check, each failure and the log.

**For example:** A smoke test before and after an update; detailed API tests as architect after changing roles.

