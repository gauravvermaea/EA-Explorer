---
title: SR-09 Application against capability
summary: Which applications support which capabilities.
group: Standard
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Application against capability**: a summary table, rows by a name, columns by b name, counting the entities in each cell.
- **Application against capability: relationships**: a list, one row each, with a type, a name, verb, b type, b name, relationship type, cell.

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

CIO, Business architect, Application architect.

## How to use it

Use it to see which applications support each capability, for rationalisation and impact questions.

## How to read it

A filled cell means the application supports the capability. Rows with many cells are broad platforms; columns with many cells are capabilities with overlap; empty columns are unsupported capabilities.

**What good looks like:** Each capability has one main application, and each application supports at least one capability.

**What to watch for:** Capabilities with several applications (overlap) or none; applications supporting nothing (candidates to retire, or not linked yet).

## What to do about it

Take overlaps to [[report-sr-25|SR-25]]; link or question the applications that support nothing.

## What it needs

Applications and capabilities, and the relationships between them.

## What it cannot tell you

How well an application covers a capability, only that it is linked.

## Where to find it

Open a model, **Reports › Reports**, and choose **Application against capability**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.sr_matrix`; its dashboard is `eax-sr09`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
