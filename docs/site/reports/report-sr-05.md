---
title: SR-05 Business process catalogue
summary: Processes and functions by level with owners and the roles that perform them.
group: Standard
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Business process catalogue: summary**: a summary table, rows by level, columns by entity type, counting the entities in each cell.
- **Business process catalogue**: a list, one row each, with entity type, display id, name, description, parent, level, owner, domain, roles, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| entity type | the entity type |
| display id | its id in EA Explorer |
| name | its name |
| description | its description |
| parent | the element above it |
| level | its level in the tree |
| owner | who owns it |
| domain | its ArchiMate domain (business, application, technology ...) |
| roles | the roles that perform it |
| open | Open: go to it in EA Explorer |

## Why it matters

The standard reports answer the questions most architecture practices are asked again and again: what we have, what it costs, how it depends on what, and where the risks are. They work on any model built on a metamodel with the matching types and attributes.

**In TOGAF terms:** Architecture views and catalogues that address common stakeholder concerns, in phases B to F. See [[ea-explorer-and-togaf]].

## Who it is for

COO, Process owner, Business architect.

## How to use it

Use it to agree the process landscape and who performs each process.

## How to read it

Processes with no role are unassigned work; a role on very many processes may be a bottleneck. Levels show how deep the process model goes in each area.

**What good looks like:** Each process has an owner and at least one role that performs it, and the levels go as deep in each area as decisions need.

**What to watch for:** Processes with no role (unassigned work); one role on very many processes (a bottleneck); an area that stops at level 1.

## What to do about it

Assign roles with the process owners; look again at the overloaded roles in [[report-sr-13|SR-13]].

## What it needs

Processes and functions with parent, level, owner and domain, and relationships from actors and roles to them.

## What it cannot tell you

How long processes take or how often they run.

## Where to find it

Open a model, **Reports › Reports**, and choose **Business process catalogue**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.sr05_process_catalogue`; its dashboard is `eax-sr05`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
