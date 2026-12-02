---
title: SR-13 Process against role
summary: Which actors and roles perform or own which processes.
group: Standard
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Process against role**: a summary table, rows by a name, columns by b name, counting the entities in each cell.
- **Process against role: relationships**: a list, one row each, with a type, a name, verb, b type, b name, relationship type, cell.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| a type | a type |
| a name | a name |
| verb | how they relate, in words |
| b type | b type |
| b name | b name |
| relationship type | the relationship type |
| cell | cell |

## Why it matters

The standard reports answer the questions most architecture practices are asked again and again: what we have, what it costs, how it depends on what, and where the risks are. They work on any model built on a metamodel with the matching types and attributes.

**In TOGAF terms:** Architecture views and catalogues that address common stakeholder concerns, in phases B to F. See [[ea-explorer-and-togaf]].

## Who it is for

COO, Process owner.

## How to use it

Use it to see who performs or owns each process.

## How to read it

Processes with no role are unowned; one role across many processes may need support.

**What good looks like:** Each process has an owner and the roles that do it; no role carries far more than the others.

**What to watch for:** Processes with no role; one role on many processes.

## What to do about it

Balance the load with the process owners; record the missing roles.

## What it needs

Processes, actors and roles, and assignment relationships.

## What it cannot tell you

How many people fill a role.

## Where to find it

Open a model, **Reports › Reports**, and choose **Process against role**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.sr_matrix`; its dashboard is `eax-sr13`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
