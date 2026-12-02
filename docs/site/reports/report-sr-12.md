---
title: SR-12 Application against technology
summary: Which technology each application runs on.
group: Standard
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Application against technology**: a summary table, rows by a name, columns by b name, counting the entities in each cell.
- **Application against technology: relationships**: a list, one row each, with a type, a name, verb, b type, b name, relationship type, cell.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| a type | a type |
| a name | a name |
| verb | how they relate, in words |
| b type | b type |
| b name | b name |
| relationship type | the relationship type |
| cell | cell |

## Why it matters

The standard reports answer the questions most architecture practices are asked again and again: what we have, what it costs, how it depends on what, and where the risks are. They work on any model built on a metamodel with the matching types and attributes.

**In TOGAF terms:** Architecture views and catalogues that address common stakeholder concerns, in phases B to F. See [[ea-explorer-and-togaf]].

## Who it is for

CTO, Technology architect, Application architect.

## How to use it

Use it to see the technology each application runs on, for upgrade and hosting decisions.

## How to read it

Read down a technology for every application affected when it changes or reaches end of life.

**What good looks like:** Every application runs on technology that is current.

**What to watch for:** Applications with no technology recorded; many applications on one component that is near its end of life.

## What to do about it

Fill the hosting from the CMDB; look at the shared components in [[report-sr-17|SR-17]] and [[report-sr-23|SR-23]].

## What it needs

Applications, technology, and the relationships between them.

## What it cannot tell you

Capacity or performance.

## Where to find it

Open a model, **Reports › Reports**, and choose **Application against technology**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.sr_matrix`; its dashboard is `eax-sr12`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
