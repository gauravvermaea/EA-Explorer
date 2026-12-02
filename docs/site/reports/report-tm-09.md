---
title: TM-09 Capability and organisation matrix
summary: Which organisation units each capability depends on, through the applications, processes and roles that realise it.
group: TOGAF matrix
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Capability and organisation matrix**: a summary table, rows by capability, columns by organisation, counting the entities in each cell.
- **Capability and organisation matrix: through**: a list, one row each, with capability, organisation, organisation type, through, via.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| capability | capability |
| organisation | organisation |
| organisation type | organisation type |
| through | through |
| via | via |

## Why it matters

A matrix, in the TOGAF Standard's content framework, shows how two kinds of building block relate: rows of one kind, columns of the other, a mark where they are connected. It answers "what touches what" at a glance.

**In TOGAF terms:** A matrix of the TOGAF content framework (phase: B: business). See [[ea-explorer-and-togaf]].

## Who it is for

COO, Business unit head, Business architect.

## How to use it

Use it as the TOGAF Capability and organisation matrix: which items of one kind relate to which of another.

## How to read it

A filled cell is a relationship between the row and the column. Empty rows or columns are items with no link to the other kind; very full rows or columns are hubs.

**What good looks like:** Rows and columns relate where you expect, and no row or column is empty.

**What to watch for:** Empty rows or columns: the types it shows or the types it shows that relate to nothing on the other side.

## What to do about it

Link the empty ones, or ask whether they are still needed.

## What it needs

the types it shows and the types it shows, and the relationships between them.

## What it cannot tell you

How strong or important a link is, only that it exists.

## Where to find it

Open a model, **Reports › Reports**, and choose **Capability and organisation matrix**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.tm_capability_org`; its dashboard is `eax-tm09`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
