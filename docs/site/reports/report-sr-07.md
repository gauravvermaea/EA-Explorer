---
title: SR-07 Stakeholder and actor catalogue
summary: Actors, roles, collaborations and stakeholders.
group: Standard
roles: user
---

## What it shows

**On its dashboard:**

- **Stakeholder and actor catalogue: summary**: a summary table, rows by entity type, columns by domain, counting the entities in each cell.
- **Stakeholder and actor catalogue**: a list, one row each, with entity type, display id, name, description, owner, domain, part of, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| entity type | the entity type |
| display id | its id in EA Explorer |
| name | its name |
| description | its description |
| owner | who owns it |
| domain | its ArchiMate domain (business, application, technology ...) |
| part of | part of |
| open | Open: go to it in EA Explorer |

## Why it matters

The standard reports answer the questions most architecture practices are asked again and again: what we have, what it costs, how it depends on what, and where the risks are. They work on any model built on a metamodel with the matching types and attributes.

**In TOGAF terms:** Architecture views and catalogues that address common stakeholder concerns, in phases B to F. See [[ea-explorer-and-togaf]].

## Who it is for

Enterprise architect, Change manager.

## How to use it

Use it to list who is involved: actors, roles, collaborations and stakeholders, for engagement planning.

## How to read it

Stakeholders with no concerns recorded, and actors with no role, are the ones to follow up.

**What good looks like:** Every stakeholder has concerns recorded, and every actor has a role.

**What to watch for:** Stakeholders with no concerns; actors with no role; domains with nobody in them.

## What to do about it

Fill in concerns before engagement planning; give each actor its role.

## What it needs

Actors, roles, collaborations and stakeholders, and their relationships.

## What it cannot tell you

How engaged or supportive a stakeholder is: that is the project's stakeholder map.

## Where to find it

Open a model, **Reports › Reports**, and choose **Stakeholder and actor catalogue**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.sr07_actors`; its dashboard is `eax-sr07`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
