---
title: SR-06 Interface and integration catalogue
summary: Flows and other links between applications and interfaces, source to target.
group: Standard
roles: user, system-admin
---

## What it shows

**On its dashboard:**

- **Interface and integration catalogue: summary**: a summary table, rows by source application, columns by target application, counting the entities in each cell.
- **Data flows between applications**: a flow diagram, from source application to target application.
- **Interface and integration catalogue**: a list, one row each, with source application, relationship type, target application, flow, source type, target type.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| source application | the application a flow starts from |
| relationship type | the relationship type |
| target application | the application a flow goes to |
| flow | what flows |
| source type | the type it starts from |
| target type | the type it ends at |

## Why it matters

The standard reports answer the questions most architecture practices are asked again and again: what we have, what it costs, how it depends on what, and where the risks are. They work on any model built on a metamodel with the matching types and attributes.

**In TOGAF terms:** Architecture views and catalogues that address common stakeholder concerns, in phases B to F. See [[ea-explorer-and-togaf]].

## Who it is for

Integration architect, Solution architect, IT operations.

## How to use it

Use it to review integrations: what flows from which application to which, before a change to either end.

## How to read it

Each row is a link from source to target. Many links on one application make it a hub whose change ripples widely; an interface with no flows may be unused.

**What good looks like:** Each integration has a source, a target and what flows, and the busiest applications are known.

**What to watch for:** One application at the end of very many links (a hub whose change ripples widely); interfaces with no flows (perhaps unused).

## What to do about it

Check hubs before any change to them ([[report-sr-22|SR-22]]); ask whether flow-less interfaces can be retired.

## What it needs

Flow, serving and similar relationships between applications and interfaces, with what flows.

## What it cannot tell you

Volumes, frequency or whether an integration is real-time or batch, unless recorded.

## Where to find it

Open a model, **Reports › Reports**, and choose **Interface and integration catalogue**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.sr06_interfaces`; its dashboard is `eax-sr06`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
