---
title: SR-21 Vendor concentration
summary: Applications and technology per vendor, with their cost.
group: Standard
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Applications and technology per vendor**: a bar chart over time, vendor along the bottom, by role.
- **Annual cost per vendor**: a summary table, rows by vendor, columns by role, showing annual cost.
- **Vendors and what they supply**: a list, one row each, with vendor, role, entity type, name, lifecycle, annual cost, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| vendor | who supplies it |
| role | role |
| entity type | the entity type |
| name | its name |
| lifecycle | its lifecycle (plan, active, phasing out, retired ...) |
| annual cost | what it costs a year |
| open | Open: go to it in EA Explorer |

## Why it matters

The standard reports answer the questions most architecture practices are asked again and again: what we have, what it costs, how it depends on what, and where the risks are. They work on any model built on a metamodel with the matching types and attributes.

**In TOGAF terms:** Architecture views and catalogues that address common stakeholder concerns, in phases B to F. See [[ea-explorer-and-togaf]].

## Who it is for

CFO, Procurement and vendor manager, Chief Risk Officer.

## How to use it

Use it to see dependence on each vendor, for sourcing and risk discussions.

## How to read it

A vendor with many applications or a large share of the cost is a concentration risk and a negotiation lever.

**What good looks like:** Spend is spread so no single vendor's failure or price change would hurt badly.

**What to watch for:** One vendor holding most of the cost or most critical applications.

## What to do about it

Take concentration to procurement and the risk register; plan alternatives for the riskiest.

## What it needs

Applications and technology with vendor and annual cost.

## What it cannot tell you

Contract terms or the vendor's own health.

## Where to find it

Open a model, **Reports › Reports**, and choose **Vendor concentration**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.sr21_vendors`; its dashboard is `eax-sr21`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
