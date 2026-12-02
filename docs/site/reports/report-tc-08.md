---
title: TC-08 Work package and roadmap catalogue
summary: Work packages, deliverables and plateaus with their dates, as a roadmap.
group: TOGAF catalogue
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Work by status and start year**: a summary table, rows by entity type, schedule status, columns by start year, counting the entities in each cell.
- **Roadmap**: a list, one row each, with entity type, name, start date, end date, duration days, schedule status, priority, architecture state, owner, delivers, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| entity type | the entity type |
| name | its name |
| start date | start date |
| end date | end date |
| duration days | duration days |
| schedule status | schedule status |
| priority | its priority |
| architecture state | baseline, transition or target |
| owner | who owns it |
| delivers | delivers |
| open | Open: go to it in EA Explorer |

## Why it matters

A catalogue, in the TOGAF Standard's content framework, is a structured list of one kind of building block with its key attributes: the reference others check against. This one belongs to the ADM phase shown above.

**In TOGAF terms:** A catalogue of the TOGAF content framework (phase: E and F). See [[ea-explorer-and-togaf]].

## Who it is for

Portfolio manager, Change manager, CIO, Enterprise architect.

## How to use it

Use it as the TOGAF work package and roadmap catalogue: the list to review with its owners and keep current, filtered by model.

## How to read it

Each row is one item with its key attributes; blanks are data to complete. Open goes to the item in EA Explorer.

**What good looks like:** Work packages and plateaus have dates that follow each other.

**What to watch for:** Work packages with no dates; overlaps you did not plan.

## What to do about it

Date them; check the order with the project.

## What it needs

Work packages, deliverables and plateaus with dates.

## What it cannot tell you

Progress: that is the project's tasks.

## Where to find it

Open a model, **Reports › Reports**, and choose **Work package and roadmap catalogue**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.tc_roadmap`; its dashboard is `eax-tc08`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
