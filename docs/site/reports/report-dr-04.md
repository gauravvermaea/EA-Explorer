---
title: DR-04 Dependency counts and hot spots
summary: How many entities each entity depends on and how many depend on it, banded by thresholds you choose.
group: Dependency
roles: user, executive, system-admin
---

## What it shows

**On its dashboard:**

- **Entities by type and band**: a summary table, rows by domain, entity type, columns by band, counting the entities in each cell.
- **Most depended on**: a bar chart over time, name along the bottom, by entity type.
- **Depending on the most**: a bar chart over time, name along the bottom, by entity type.
- **Dependency counts**: a list, one row each, with domain, entity type, display id, name, dependants, depends on, band, criticality, lifecycle, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| domain | its ArchiMate domain (business, application, technology ...) |
| entity type | the entity type |
| display id | its id in EA Explorer |
| name | its name |
| dependants | how many depend on it |
| depends on | depends on |
| band | band |
| criticality | how critical it is to the business |
| lifecycle | its lifecycle (plan, active, phasing out, retired ...) |
| open | Open: go to it in EA Explorer |

## Why it matters

Dependency reports follow relationships step by step, upstream and downstream, to show what a change would affect and what something relies on.

**In TOGAF terms:** Impact analysis, used in every phase that weighs a change, and in phase H. See [[ea-explorer-and-togaf]].

## Who it is for

Chief Risk Officer, CTO, Solution architect, IT operations.

## How to use it

Use it to find dependency hot spots.

## How to read it

Entities with many dependants are hubs; with many dependencies, fragile. Set the bands in the filters.

**What good looks like:** Few entities in the highest bands.

**What to watch for:** Entities with many dependants: the hot spots.

## What to do about it

Check resilience and change plans for the hot spots; set the bands to what you treat as high.

## What it needs

Relationships between entities.

## What it cannot tell you

Dependencies outside the model.

## Where to find it

Open a model, **Reports › Reports**, and choose **Dependency counts and hot spots**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.dr_fan`; its dashboard is `eax-dr04`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
