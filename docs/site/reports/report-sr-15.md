---
title: SR-15 Application interaction matrix
summary: Application-to-application flows.
group: Standard
roles: user
---

## What it shows

**On its dashboard:**

- **Application interaction matrix**: a summary table, rows by a name, columns by b name, counting the entities in each cell.
- **Application network**: a network, from a name to b name.
- **Application interaction matrix: relationships**: a list, one row each, with a type, a name, verb, b type, b name, relationship type, cell.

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

Integration architect, Solution architect.

## How to use it

Use it to see application-to-application flows in one grid.

## How to read it

Each filled cell is a flow from the row application to the column one. Dense rows or columns are integration hubs; their change needs the most coordination.

**What good looks like:** Flows are spread out, with each one known by source and target.

**What to watch for:** A few applications at the centre of most flows; pairs that flow both ways in tangles.

## What to do about it

Treat the central applications as hubs in any change; consider an integration layer where tangles grow.

## What it needs

Flow relationships between applications.

## What it cannot tell you

What each flow carries in volume or timing.

## Where to find it

Open a model, **Reports › Reports**, and choose **Application interaction matrix**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.sr_matrix`; its dashboard is `eax-sr15`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
