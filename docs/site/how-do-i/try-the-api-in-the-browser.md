---
title: Try the API in the browser
summary: Every API call described, to try with your own sign-in.
group: Access for systems
roles: developer, platform-developer
screen: /api/docs
---

## Why do this

The API page describes every call, what it takes and what it returns, and lets you try it with your own sign-in. It is the quickest way to get an integration right. See [[bringing-data-in-and-out]].

Systems that talk to EA Explorer need identities of their own, limited to what they do, so their access can be watched and stopped without affecting people. This is part of keeping integration safe as well as useful.

**In TOGAF terms:** Outside the method: this keeps the repository connected to the systems that feed it, so the Architecture Repository stays current. See [[ea-explorer-and-togaf]].

**The goal:** You see and try every API call before writing a script.

## Steps

1. Open `https://<your EA Explorer address>/api/docs` (or, as a Super Admin, **System Admin › Self-test**, **API harness**).
2. Pick a call; fill in its values.
3. **Try it**; copy the call for your script.

## On this screen

- **Self-test** (a tab): Tests this installation: the Smoke test or the Full test, with their history and reports, and the test data they made. Super Admins and IT Admins. Run: two choices. Smoke test: every role signs in, every main area answers, every page opens and the key journeys work once. Full test: every API endpoint as every role, the database, security, then every page and journey in a browser. Each run removes the test data earlier runs left, starts a test container of its own, makes the data it needs (self_test_<id>_<n>), tests, writes the report and removes the container. Nothing else changes. Follow it live: its step and counts; Stop ends it at its next step. History: open a run's results; each failure says why, with what was asked and what came back, or a screenshot or video; download its report as HTML or Excel. Test data: delete what runs made, for good, one item, one run or all of it; the reports stay. From the command line: eax test (smoke), eax test full, eax test clean. The runs show here too.
- **Self-test** (a button): Open the self-test run of this full test, with every result.
- **API harness** (a tab): Call any endpoint of EA Explorer's API, as yourself or as one of a session's test roles, and see the status, time, headers and answer, with the same call as a curl line (R3.16). Reads go anywhere; writes only into test data. Start a session: it makes test accounts for the roles ticked and its own models and project. Find an endpoint, fill its form, choose who to call it as, then Send. Save a call as a case with the status expected; run the cases here, and the self-test runs them too.

**For example:** A smoke test before and after an update; detailed API tests as architect after changing roles.

