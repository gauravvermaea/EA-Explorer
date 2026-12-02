---
title: Run a SQL query
summary: Read the database with SQL, as your own sign-in allows.
group: Running it
roles: system-admin, developer, platform-developer
screen: #/admin/sql
---

## Why do this

Sometimes a question needs the database directly. The SQL page lets an administrator query it with their own sign-in deciding what they may see.

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** You can answer an unusual question straight from the database.

> **Before you start** You need the Super Admin or IT Admin role.

## Steps

1. Open **System Admin › SQL**.
2. Pick the database; write the query.
3. **Run**; download the result.

## On this screen

**SQL**: Query this installation's PostgreSQL with a database login (IT and Super Admins). What the login may see and do decides the rest; a run is rolled back unless Keep the changes is ticked. Choose the database, give the user and password, then Connect: the tree on the left lists its schemas, and each schema its tables and views, by name only. Click a database, schema, table or view to see its Properties in the panel under the tree: what it is for, how many tables it holds or rows it has, and its size. Hover a name for the same description. Click a table or view to open it in a tab of its own: its columns, keys and rows. Double-click a name to put it in the query. Write the query in a Query tab and run it; + Query opens another. Explain shows the plan. Results can be sorted and downloaded. Nothing is changed unless you tick Keep the changes; every run is in the audit trail.

- **SQL** (a tab): Read-only SQL on the reporting views. Write a SELECT and run it.
- **SQL** (a field): The statements to run. Ctrl+Enter runs (the selection only, when there is one); Ctrl+Space completes a table or column name.
- **Run** (a tab): Choose what to test and start it now (runs are never scheduled). The same runs start with eax test. Smoke test: a few minutes: every role signs in, every main area answers, the key journeys work once. Detailed tests: tick the suites (or All); Role and Area narrow them. Watch it in this browser: the browser journeys run in this page, in this browser, while you watch (keep the page open). Start: it shows how long it takes and asks to confirm.
- **Run** (a button): Run this case in the session's test data.
- **Run** (a field): Show the fixtures of one self-test run, or of every run.

**For example:** Detailed, API only, role architect, area models.

