---
title: SR-11 Application against data entity (CRUD)
summary: Which applications create, read, update or delete which data (the access type in each cell).
group: Standard
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Application against data entity (CRUD)**: a summary table, rows by a name, columns by b name, counting the entities in each cell.
- **Application against data entity (CRUD): relationships**: a list, one row each, with a type, a name, verb, b type, b name, relationship type, cell.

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

Chief Data Officer, Data architect, Chief Information Security Officer.

## How to use it

Use it to find which applications create, read, update or delete each data entity (CRUD).

## How to read it

Each cell holds the access type. More than one application creating the same entity means more than one master: a data quality risk. An entity only read, never created, comes from outside the model.

**What good looks like:** Each data entity has one application that creates it (its master), and the rest read it.

**What to watch for:** Several applications creating or updating the same data (more than one master); data nobody creates; deletes nobody expected.

## What to do about it

Agree one master for each data entity; take the others to the integration design.

## What it needs

Access relationships from applications to data, with the access type (create, read, update, delete).

## What it cannot tell you

Which fields are touched, only the data entity as a whole.

## Where to find it

Open a model, **Reports › Reports**, and choose **Application against data entity (CRUD)**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.sr_matrix`; its dashboard is `eax-sr11`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
