---
title: SR-18 Application TIME quadrant
summary: Applications by functional and technical fit (Tolerate, Invest, Migrate, Eliminate), with the TIME set on each.
group: Standard
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Functional fit (rows) against technical fit (columns)**: a summary table, rows by functional fit, columns by technical fit, counting the entities in each cell.
- **Portfolio: functional against technical fit, size by cost**: a bubble chart, avg functional fit across, avg technical fit up, sized by annual cost.
- **TIME set against TIME suggested by the fit scores**: a summary table, rows by time classification, columns by suggested time, counting the entities in each cell.
- **Applications and their fit**: a list, one row each, with name, time classification, suggested time, functional fit, technical fit, criticality, annual cost, lifecycle, owner, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| name | its name |
| time classification | its TIME (Tolerate, Invest, Migrate, Eliminate) |
| suggested time | suggested time |
| functional fit | how well it does the job (functional fit) |
| technical fit | how sound it is technically (technical fit) |
| criticality | how critical it is to the business |
| annual cost | what it costs a year |
| lifecycle | its lifecycle (plan, active, phasing out, retired ...) |
| owner | who owns it |
| open | Open: go to it in EA Explorer |

## Why it matters

The standard reports answer the questions most architecture practices are asked again and again: what we have, what it costs, how it depends on what, and where the risks are. They work on any model built on a metamodel with the matching types and attributes.

**In TOGAF terms:** Architecture views and catalogues that address common stakeholder concerns, in phases B to F. See [[ea-explorer-and-togaf]].

## Who it is for

CIO, CFO, Portfolio manager.

## How to use it

Use it to agree the TIME decision for each application: Tolerate, Invest, Migrate or Eliminate.

## How to read it

High functional and high technical fit: Invest. High functional, low technical: Migrate. Low functional, high technical: Tolerate. Both low: Eliminate. Compare the quadrant with the TIME set on each application; disagreements are the ones to discuss.

**What good looks like:** Most applications sit in Invest or Tolerate, and the TIME set on each matches where its fit puts it.

**What to watch for:** Low functional and low technical fit marked Invest; a TIME that disagrees with the fit; many in Migrate with no plan.

## What to do about it

Review the disagreements with the owners; turn Migrate and Eliminate into work packages.

## What it needs

Applications with functional fit, technical fit and a TIME classification.

## What it cannot tell you

Cost or business value on its own: read it with [[report-sr-01|SR-01]] and [[report-sr-20|SR-20]].

## Where to find it

Open a model, **Reports › Reports**, and choose **Application TIME quadrant**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.sr18_application_fit`; its dashboard is `eax-sr18`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
