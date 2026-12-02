---
title: TM-10 Stakeholder and concern matrix
summary: Which drivers, goals and requirements each stakeholder is concerned with.
group: TOGAF matrix
roles: user
---

## What it shows

**Rows:** Stakeholder. **Columns:** Driver, Goal, Requirement, Assessment.

**On its dashboard:**

- **Stakeholder and concern matrix**: a summary table, rows by a type, a name, columns by b name, counting the entities in each cell.
- **Stakeholder and concern matrix: relationships**: a list, one row each, with a type, a name, verb, b type, b name, relationship type, direction.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| a type | a type |
| a name | a name |
| verb | how they relate, in words |
| b type | b type |
| b name | b name |
| relationship type | the relationship type |
| direction | direction |

## Why it matters

A matrix, in the TOGAF Standard's content framework, shows how two kinds of building block relate: rows of one kind, columns of the other, a mark where they are connected. It answers "what touches what" at a glance.

**In TOGAF terms:** A matrix of the TOGAF content framework (phase: A: vision). See [[ea-explorer-and-togaf]].

## Who it is for

Enterprise architect, Change manager.

## How to use it

Use it as the TOGAF Stakeholder and concern matrix: which items of one kind relate to which of another.

## How to read it

A filled cell is a relationship between the row and the column. Empty rows or columns are items with no link to the other kind; very full rows or columns are hubs.

**What good looks like:** Rows and columns relate where you expect, and no row or column is empty.

**What to watch for:** Empty rows or columns: Stakeholder or Driver, Goal, Requirement, Assessment that relate to nothing on the other side.

## What to do about it

Link the empty ones, or ask whether they are still needed.

## What it needs

Stakeholder and Driver, Goal, Requirement, Assessment, and the relationships between them.

## What it cannot tell you

How strong or important a link is, only that it exists.

## Where to find it

Open a model, **Reports › Reports**, and choose **Stakeholder and concern matrix**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.type_pairs`; its dashboard is `eax-tm10`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
