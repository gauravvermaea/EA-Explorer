---
title: SR-01 Application portfolio inventory
summary: Every application with owner, lifecycle, criticality, cost, vendor, hosting and TIME.
group: Standard
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Application portfolio inventory: summary**: a summary table, rows by lifecycle, columns by hosting, counting the entities in each cell.
- **Application portfolio inventory**: a list, one row each, with entity type, display id, name, description, owner, lifecycle, criticality, annual cost, vendor, version, hosting, go live date, retirement date, architecture state, time classification, functional fit, technical fit, status, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| entity type | the entity type |
| display id | its id in EA Explorer |
| name | its name |
| description | its description |
| owner | who owns it |
| lifecycle | its lifecycle (plan, active, phasing out, retired ...) |
| criticality | how critical it is to the business |
| annual cost | what it costs a year |
| vendor | who supplies it |
| version | its version |
| hosting | where it runs |
| go live date | when it went live |
| retirement date | when it is to be retired |
| architecture state | baseline, transition or target |
| time classification | its TIME (Tolerate, Invest, Migrate, Eliminate) |
| functional fit | how well it does the job (functional fit) |
| technical fit | how sound it is technically (technical fit) |
| status | active or retired |
| open | Open: go to it in EA Explorer |

## Why it matters

The standard reports answer the questions most architecture practices are asked again and again: what we have, what it costs, how it depends on what, and where the risks are. They work on any model built on a metamodel with the matching types and attributes.

**In TOGAF terms:** Architecture views and catalogues that address common stakeholder concerns, in phases B to F. See [[ea-explorer-and-togaf]].

## Who it is for

CIO, Application architect, Application owner, Portfolio manager.

## How to use it

Use it to review the application portfolio with owners: who owns what, what it costs, how critical it is and its TIME classification. Filter by lifecycle or owner and export it as the portfolio inventory.

## How to read it

Look for applications with no owner, no cost or no TIME: those are the data to complete first. High cost with Tolerate or Eliminate is where savings usually are; Invest with low criticality deserves a question.

**What good looks like:** Every application has an owner, a lifecycle, a criticality, an annual cost and a TIME classification.

**What to watch for:** Blanks in owner, cost or TIME; high cost marked Tolerate or Eliminate; Invest on low criticality; go-live or retirement dates in the past that still say active.

## What to do about it

Send the blanks to the owners to complete; take the high-cost Tolerate and Eliminate applications to the portfolio review.

## What it needs

Application entities with owner, lifecycle, criticality, annual cost, vendor, hosting and TIME filled.

## What it cannot tell you

How applications are used or how well they work for people: TIME and fit are what someone recorded.

## Where to find it

Open a model, **Reports › Reports**, and choose **Application portfolio inventory**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.sr01_application_inventory`; its dashboard is `eax-sr01`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
