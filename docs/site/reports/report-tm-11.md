---
title: TM-11 Plateau and architecture matrix
summary: What each plateau (baseline, transition, target) holds: the migration from one to the next.
group: TOGAF matrix
roles: user, executive
---

## What it shows

**Rows:** Plateau. **Columns:** Business Actor, Role, Collaboration, Business Interface, Application Component, Application Interface, Node, Device, System Software, Technology Interface, Communication Network, Path, Equipment, Facility, Distribution Network, Service, Process, Function, Event, Business Object, Data Object, Artifact, Material, Product, Capability.

**On its dashboard:**

- **Plateau and architecture matrix**: a summary table, rows by a type, a name, columns by b name, counting the entities in each cell.
- **Plateau and architecture matrix: relationships**: a list, one row each, with a type, a name, verb, b type, b name, relationship type, direction.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| a type | a type |
| a name | a name |
| verb | how they relate, in words |
| b type | b type |
| b name | b name |
| relationship type | the relationship type |
| direction | direction |

## Why it matters

A matrix, in the TOGAF Standard's content framework, shows how two kinds of building block relate: rows of one kind, columns of the other, a mark where they are connected. It answers "what touches what" at a glance.

**In TOGAF terms:** A matrix of the TOGAF content framework (phase: E and F). See [[ea-explorer-and-togaf]].

## Who it is for

Enterprise architect, Architecture board, CIO, Portfolio manager.

## How to use it

Use it as the TOGAF Plateau and architecture matrix: which items of one kind relate to which of another.

## How to read it

A filled cell is a relationship between the row and the column. Empty rows or columns are items with no link to the other kind; very full rows or columns are hubs.

**What good looks like:** Rows and columns relate where you expect, and no row or column is empty.

**What to watch for:** Empty rows or columns: Plateau or Business Actor, Role, Collaboration, Business Interface, Application Component, Application Interface, Node, Device, System Software, Technology Interface, Communication Network, Path, Equipment, Facility, Distribution Network, Service, Process, Function, Event, Business Object, Data Object, Artifact, Material, Product, Capability that relate to nothing on the other side.

## What to do about it

Link the empty ones, or ask whether they are still needed.

## What it needs

Plateau and Business Actor, Role, Collaboration, Business Interface, Application Component, Application Interface, Node, Device, System Software, Technology Interface, Communication Network, Path, Equipment, Facility, Distribution Network, Service, Process, Function, Event, Business Object, Data Object, Artifact, Material, Product, Capability, and the relationships between them.

## What it cannot tell you

How strong or important a link is, only that it exists.

## Where to find it

Open a model, **Reports › Reports**, and choose **Plateau and architecture matrix**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.type_pairs`; its dashboard is `eax-tm11`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
