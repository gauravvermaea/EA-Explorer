---
title: SR-04 Data entity catalogue
summary: Business objects and data objects with owners and classification.
group: Standard
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Data entity catalogue: summary**: a summary table, rows by entity type, columns by data classification, counting the entities in each cell.
- **Data entity catalogue**: a list, one row each, with entity type, display id, name, description, owner, lifecycle, data classification, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| entity type | the entity type |
| display id | its id in EA Explorer |
| name | its name |
| description | its description |
| owner | who owns it |
| lifecycle | its lifecycle (plan, active, phasing out, retired ...) |
| data classification | its classification (public, internal, confidential, restricted) |
| open | Open: go to it in EA Explorer |

## Why it matters

The standard reports answer the questions most architecture practices are asked again and again: what we have, what it costs, how it depends on what, and where the risks are. They work on any model built on a metamodel with the matching types and attributes.

**In TOGAF terms:** Architecture views and catalogues that address common stakeholder concerns, in phases B to F. See [[ea-explorer-and-togaf]].

## Who it is for

Chief Data Officer, Data architect.

## How to use it

Use it with data owners to agree the data entities, their owners and classification.

## How to read it

Every data entity should have an owner and a classification; restricted and confidential data without an owner is a governance risk. Compare with [[report-sr-11|SR-11]] to see which applications touch each entity.

**What good looks like:** Every data entity has an owner and a classification.

**What to watch for:** Restricted or confidential data with no owner; data entities with no classification at all.

## What to do about it

Agree owners with the data governance group; check who touches the restricted data in [[report-sr-11|SR-11]] and [[report-tm-07|TM-07]].

## What it needs

Business and data objects with owner and data classification.

## What it cannot tell you

Where the data physically lives, or its volume.

## Where to find it

Open a model, **Reports › Reports**, and choose **Data entity catalogue**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.sr04_data_catalogue`; its dashboard is `eax-sr04`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
