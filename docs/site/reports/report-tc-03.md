---
title: TC-03 Driver, goal and outcome catalogue
summary: From each driver through assessments and goals to the outcomes and requirements that realise them.
group: TOGAF catalogue
roles: user, executive
---

## What it shows

**On its dashboard:**

- **From driver to goal**: a flow diagram, from driver to goal.
- **Driver, goal and outcome catalogue**: a list, one row each, with driver, assessment, goal, goal priority, goal measure, outcome, requirement.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| driver | driver |
| assessment | assessment |
| goal | goal |
| goal priority | goal priority |
| goal measure | goal measure |
| outcome | outcome |
| requirement | requirement |

## Why it matters

A catalogue, in the TOGAF Standard's content framework, is a structured list of one kind of building block with its key attributes: the reference others check against. This one belongs to the ADM phase shown above.

**In TOGAF terms:** A catalogue of the TOGAF content framework (phase: A: vision). See [[ea-explorer-and-togaf]].

## Who it is for

CEO, Enterprise architect, Architecture board.

## How to use it

Use it as the TOGAF driver, goal and outcome catalogue: the list to review with its owners and keep current, filtered by model.

## How to read it

Each row is one item with its key attributes; blanks are data to complete. Open goes to the item in EA Explorer.

**What good looks like:** Each driver leads through assessments and goals to outcomes and requirements.

**What to watch for:** Chains that stop half way.

## What to do about it

Complete or retire the broken chains with their owners.

## What it needs

Drivers, assessments, goals, outcomes and requirements, related.

## What it cannot tell you

Whether the outcome was reached.

## Where to find it

Open a model, **Reports › Reports**, and choose **Driver, goal and outcome catalogue**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.tc_motivation_chain`; its dashboard is `eax-tc03`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
