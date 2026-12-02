---
title: SR-10 Application against process
summary: Which applications serve which processes.
group: Standard
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Application against process**: a summary table, rows by a name, columns by b name, counting the entities in each cell.
- **Application against process: relationships**: a list, one row each, with a type, a name, verb, b type, b name, relationship type, cell.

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

COO, Process owner, Application owner.

## How to use it

Use it to see which applications serve each process.

## How to read it

Read across a process for the systems it needs; read down an application for the processes that stop if it stops. Empty rows are manual processes.

**What good looks like:** Every process is served by the applications it really uses.

**What to watch for:** Processes with no application (manual, or not modelled); applications serving no process.

## What to do about it

Confirm the manual processes with their owners; they are candidates for automation.

## What it needs

Applications and processes, and serving relationships between them.

## What it cannot tell you

How much of a process an application automates.

## Where to find it

Open a model, **Reports › Reports**, and choose **Application against process**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.sr_matrix`; its dashboard is `eax-sr10`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
