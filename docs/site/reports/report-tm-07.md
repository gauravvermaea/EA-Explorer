---
title: TM-07 Data security matrix
summary: Who and what accesses each item of data, with its classification: restricted and confidential data first.
group: TOGAF matrix
roles: user, executive, system-admin
---

## What it shows

**On its dashboard:**

- **Data against who and what accesses it**: a summary table, rows by classification, data, columns by accessed by type, counting the entities in each cell.
- **Data security matrix**: a list, one row each, with classification, data type, data, accessed by type, accessed by, access, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| classification | classification |
| data type | data type |
| data | data |
| accessed by type | accessed by type |
| accessed by | accessed by |
| access | access |
| open | Open: go to it in EA Explorer |

## Why it matters

A matrix, in the TOGAF Standard's content framework, shows how two kinds of building block relate: rows of one kind, columns of the other, a mark where they are connected. It answers "what touches what" at a glance.

**In TOGAF terms:** A matrix of the TOGAF content framework (phase: C: data). See [[ea-explorer-and-togaf]].

## Who it is for

Chief Information Security Officer, Chief Data Officer, Security architect, Internal audit, Chief Compliance Officer.

## How to use it

Use it as the TOGAF Data security matrix: which items of one kind relate to which of another.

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

Open a model, **Reports › Reports**, and choose **Data security matrix**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.tm_data_security`; its dashboard is `eax-tm07`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
