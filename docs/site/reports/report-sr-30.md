---
title: SR-30 Comparison with the source model
summary: Each model against the model it was created from: kept, changed, new and removed entities (gap analysis).
group: Standard
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Kept, changed, new and removed by type**: a summary table, rows by compared with, entity type, columns by status, counting the entities in each cell.
- **Differences from the source model**: a list, one row each, with compared with, status, entity type, name, name in source, what changed, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| compared with | compared with |
| status | active or retired |
| entity type | the entity type |
| name | its name |
| name in source | name in source |
| what changed | what changed |
| open | Open: go to it in EA Explorer |

## Why it matters

The standard reports answer the questions most architecture practices are asked again and again: what we have, what it costs, how it depends on what, and where the risks are. They work on any model built on a metamodel with the matching types and attributes.

**In TOGAF terms:** Architecture views and catalogues that address common stakeholder concerns, in phases B to F. See [[ea-explorer-and-togaf]].

## Who it is for

Enterprise architect, Architecture board.

## How to use it

Use it to see how a model has moved away from the model it was created from.

## How to read it

Kept means unchanged, changed has different values, new was added here, removed was dropped. Large numbers of changes may mean the source should be updated too, or the copy merged back.

**What good looks like:** Changes from the source model are the ones you meant.

**What to watch for:** Removed entities you did not expect; changes to content that should follow the source.

## What to do about it

Take changes from the parent, or send yours back, as the model's role says.

## What it needs

A model made from another.

## What it cannot tell you

Changes in the source made after the comparison.

## Where to find it

Open a model, **Reports › Reports**, and choose **Comparison with the source model**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.sr30_source_comparison`; its dashboard is `eax-sr30`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
