---
title: TC-05 Location catalogue
summary: Locations and what is there: organisation units, technology and facilities.
group: TOGAF catalogue
roles: user, executive, system-admin
---

## What it shows

**On its dashboard:**

- **What is where**: a summary table, rows by location, columns by item domain, counting the entities in each cell.
- **Location catalogue**: a list, one row each, with location, item type, item, item domain, relationship type, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| location | location |
| item type | item type |
| item | item |
| item domain | item domain |
| relationship type | the relationship type |
| open | Open: go to it in EA Explorer |

## Why it matters

A catalogue, in the TOGAF Standard's content framework, is a structured list of one kind of building block with its key attributes: the reference others check against. This one belongs to the ADM phase shown above.

**In TOGAF terms:** A catalogue of the TOGAF content framework (phase: B to D). See [[ea-explorer-and-togaf]].

## Who it is for

COO, Technology architect, IT operations.

## How to use it

Use it as the TOGAF location catalogue: the list to review with its owners and keep current, filtered by model.

## How to read it

Each row is one item with its key attributes; blanks are data to complete. Open goes to the item in EA Explorer.

**What good looks like:** Each location lists what is there.

**What to watch for:** Locations with nothing at them; technology with no location.

## What to do about it

Record where things are; close or merge empty locations.

## What it needs

Locations and relationships to them.

## What it cannot tell you

Distances or network links between locations.

## Where to find it

Open a model, **Reports › Reports**, and choose **Location catalogue**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.tc_locations`; its dashboard is `eax-tc05`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
