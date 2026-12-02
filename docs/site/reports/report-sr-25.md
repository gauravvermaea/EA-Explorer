---
title: SR-25 Rationalisation candidates
summary: Capabilities served by more than one application, and the applications that overlap.
group: Standard
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Capabilities served by more than one application**: a summary table, rows by capability, columns by application, counting the entities in each cell.
- **Rationalisation candidates**: a list, one row each, with capability, applications, application, overlaps with.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| capability | capability |
| applications | how many applications support it |
| application | application |
| overlaps with | overlaps with |

## Why it matters

The standard reports answer the questions most architecture practices are asked again and again: what we have, what it costs, how it depends on what, and where the risks are. They work on any model built on a metamodel with the matching types and attributes.

**In TOGAF terms:** Architecture views and catalogues that address common stakeholder concerns, in phases B to F. See [[ea-explorer-and-togaf]].

## Who it is for

CIO, CFO, Portfolio manager.

## How to use it

Use it to find overlapping applications to rationalise.

## How to read it

Capabilities with more than one application are candidates; compare the applications' fit, cost and TIME before deciding which to keep.

**What good looks like:** Each capability is served by one application, or overlaps are deliberate.

**What to watch for:** Capabilities with many applications, especially with high combined cost.

## What to do about it

Take the largest overlaps to a rationalisation review; record the decision.

## What it needs

Applications linked to capabilities, with cost.

## What it cannot tell you

Whether two applications really do the same thing: only that they are linked to the same capability.

## Where to find it

Open a model, **Reports › Reports**, and choose **Rationalisation candidates**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.sr25_rationalisation`; its dashboard is `eax-sr25`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
