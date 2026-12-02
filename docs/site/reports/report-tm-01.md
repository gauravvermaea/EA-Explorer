---
title: TM-01 Business interaction matrix
summary: Which organisation units and collaborations work with which.
group: TOGAF matrix
roles: user, executive
---

## What it shows

**Rows:** Business Actor, Collaboration. **Columns:** Business Actor, Collaboration.

**On its dashboard:**

- **Business interaction matrix**: a summary table, rows by a type, a name, columns by b name, counting the entities in each cell.
- **Business interaction matrix: relationships**: a list, one row each, with a type, a name, verb, b type, b name, relationship type, direction.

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

**In TOGAF terms:** A matrix of the TOGAF content framework (phase: B: business). See [[ea-explorer-and-togaf]].

## Who it is for

COO, Business architect, Business unit head.

## How to use it

Use it as the TOGAF Business interaction matrix: which items of one kind relate to which of another.

## How to read it

A filled cell is a relationship between the row and the column. Empty rows or columns are items with no link to the other kind; very full rows or columns are hubs.

**What good looks like:** Rows and columns relate where you expect, and no row or column is empty.

**What to watch for:** Empty rows or columns: Business Actor, Collaboration or Business Actor, Collaboration that relate to nothing on the other side.

## What to do about it

Link the empty ones, or ask whether they are still needed.

## What it needs

Business Actor, Collaboration and Business Actor, Collaboration, and the relationships between them.

## What it cannot tell you

How strong or important a link is, only that it exists.

## Where to find it

Open a model, **Reports › Reports**, and choose **Business interaction matrix**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.type_pairs`; its dashboard is `eax-tm01`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
