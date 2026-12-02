---
title: SR-19 Criticality against technical health
summary: Business criticality against technical fit for every application.
group: Standard
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Criticality (rows) against technical fit (columns)**: a summary table, rows by criticality, columns by technical fit, counting the entities in each cell.
- **Applications by criticality and technical fit**: a list, one row each, with name, criticality, technical fit, functional fit, time classification, lifecycle, owner, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| name | its name |
| criticality | how critical it is to the business |
| technical fit | how sound it is technically (technical fit) |
| functional fit | how well it does the job (functional fit) |
| time classification | its TIME (Tolerate, Invest, Migrate, Eliminate) |
| lifecycle | its lifecycle (plan, active, phasing out, retired ...) |
| owner | who owns it |
| open | Open: go to it in EA Explorer |

## Why it matters

The standard reports answer the questions most architecture practices are asked again and again: what we have, what it costs, how it depends on what, and where the risks are. They work on any model built on a metamodel with the matching types and attributes.

**In TOGAF terms:** Architecture views and catalogues that address common stakeholder concerns, in phases B to F. See [[ea-explorer-and-togaf]].

## Who it is for

CIO, CTO, Portfolio manager.

## How to use it

Use it to find critical applications in poor technical health.

## How to read it

Top left (high criticality, low technical fit) is the risk zone: critical to the business and fragile. Bubble size shows cost where it is known.

**What good looks like:** Critical applications are technically healthy.

**What to watch for:** High criticality with low technical fit: the top-left corner is where outages hurt most.

## What to do about it

Put those applications first in the technical debt plan.

## What it needs

Applications with criticality and technical fit.

## What it cannot tell you

Incident history, unless recorded.

## Where to find it

Open a model, **Reports › Reports**, and choose **Criticality against technical health**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.sr18_application_fit`; its dashboard is `eax-sr19`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
