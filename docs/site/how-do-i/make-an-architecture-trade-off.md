---
title: Make an architecture trade-off
summary: Weigh the options for an architecture question against weighted criteria, choose, and send the decision for sign-off.
group: Projects
roles: user, project-admin
screen: #/projects/{p}/tradeoffs
---

## Why do this

Every architecture gives something up to get something else. A trade-off made in a meeting is forgotten by the next one; made here, its criteria, scores and reasons stay with the project, and anyone can see later why it was decided that way.

**In TOGAF terms:** Trade-off analysis in the ADM: the criteria come from the Architecture Vision, the principles and the requirements, and the decision is recorded and governed as an architecture decision. See [[ea-explorer-and-togaf]].

**The goal:** A decision with its criteria, scored options, reasons and sign-off, kept as an architecture decision record.

> **Before you start** You need the Architect role on the project. Someone named under People and sign-off, or record the decision taken outside.

## Steps

1. Open the project, then **Trade-offs**, and **+ New trade-off**: write the question being decided.
2. **The question and criteria**: add the criteria, each weighted 1 to 5; **Suggest from vision, principles and requirements** offers one for each item no criterion comes from yet.
3. **Next: the options ›**: **+ Add an option** for each, with its pros and cons and a score of 1 to 5 against every criterion.
4. **Next: compare ›**: the weighted totals, the highest marked; **⬇ Excel** downloads them.
5. **Next: decide ›**: select one option or several, each for the criteria it serves; write why. What the selection meets and does not is shown criterion by criterion.
6. **Save**, then **Send for sign-off…**, or **Record a decision taken outside…**. The decision record is in the Governance log.

## On this screen

**Trade-offs**: The project's architecture trade-offs: one for each architecture question it must settle. A signed-off trade-off is locked and kept as an Architecture Decision Record in the Governance log.

- **+ New trade-off**: starts one with its question; then its four steps: the question and criteria, the options, compare, the decision and sign-off.
- **Send for sign-off…** (a pop-up): sends it to the project's sign-off people, with their quorum, as a decision record.
