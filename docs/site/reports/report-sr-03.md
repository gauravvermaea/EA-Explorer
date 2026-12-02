---
title: SR-03 Technology component inventory
summary: Technology components with version, vendor, lifecycle and end of life.
group: Standard
roles: user, executive, system-admin
---

## What it shows

**On its dashboard:**

- **Technology component inventory: summary**: a summary table, rows by entity type, columns by lifecycle, counting the entities in each cell.
- **Technology component inventory**: a list, one row each, with entity type, display id, name, description, owner, lifecycle, criticality, annual cost, vendor, version, hosting, go live date, end of life, open.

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
| end of life | its end-of-life date |
| open | Open: go to it in EA Explorer |

## Why it matters

The standard reports answer the questions most architecture practices are asked again and again: what we have, what it costs, how it depends on what, and where the risks are. They work on any model built on a metamodel with the matching types and attributes.

**In TOGAF terms:** Architecture views and catalogues that address common stakeholder concerns, in phases B to F. See [[ea-explorer-and-togaf]].

## Who it is for

CTO, Technology architect, IT operations.

## How to use it

Use it to keep the technology inventory current and plan upgrades.

## How to read it

Check the end-of-life dates: anything past or within the next year needs a plan (see [[report-sr-17|SR-17]] and [[report-sr-23|SR-23]]). Missing versions or vendors mean the inventory cannot inform support-contract or risk decisions yet.

**What good looks like:** Every component has a vendor, a version and an end-of-life date, and none is past it.

**What to watch for:** End of life already passed or within the next year; missing versions or vendors.

## What to do about it

Plan an upgrade or replacement for each component near its end of life ([[report-sr-17|SR-17]], [[report-sr-23|SR-23]]); fill the blanks from the CMDB.

## What it needs

Technology entities with vendor, version, lifecycle and an end-of-life (retirement) date.

## What it cannot tell you

Support contracts or security patch levels unless they are recorded as attributes.

## Where to find it

Open a model, **Reports › Reports**, and choose **Technology component inventory**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.sr03_technology_inventory`; its dashboard is `eax-sr03`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
