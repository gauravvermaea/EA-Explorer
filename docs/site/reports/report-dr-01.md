---
title: DR-01 Dependencies of an entity
summary: Choose an entity: what it depends on (upstream) and what depends on it (downstream), up to six steps, with the path.
group: Dependency
roles: user, system-admin
---

## What it shows

**On its dashboard:**

- **Upstream and downstream by type and steps away**: a summary table, rows by direction, entity type, columns by depth, counting the entities in each cell.
- **Dependencies of an entity**: a list, one row each, with chosen entity, direction, depth, entity, entity type, domain, lifecycle, criticality, last relationship, path, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| chosen entity | chosen entity |
| direction | direction |
| depth | steps away |
| entity | entity |
| entity type | the entity type |
| domain | its ArchiMate domain (business, application, technology ...) |
| lifecycle | its lifecycle (plan, active, phasing out, retired ...) |
| criticality | how critical it is to the business |
| last relationship | last relationship |
| path | path |
| open | Open: go to it in EA Explorer |

## Why it matters

Dependency reports follow relationships step by step, upstream and downstream, to show what a change would affect and what something relies on.

**In TOGAF terms:** Impact analysis, used in every phase that weighs a change, and in phase H. See [[ea-explorer-and-togaf]].

## Who it is for

Solution architect, Enterprise architect, Change manager, IT operations.

## How to use it

Choose a model, then one of its entities, to see what it depends on and what depends on it (the first of each is chosen when it opens).

## How to read it

Upstream items can break it; downstream items break if it changes. The step count shows how far away each is.

**What good looks like:** Upstream and downstream both make sense for the entity you chose.

**What to watch for:** A long downstream list: a change here reaches far.

## What to do about it

Tell the owners downstream before changing it.

## What it needs

Relationships between entities.

## What it cannot tell you

Links that are not modelled.

## Where to find it

Open a model, **Reports › Reports**, and choose **Dependencies of an entity**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.dr_dependencies`; its dashboard is `eax-dr01`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
