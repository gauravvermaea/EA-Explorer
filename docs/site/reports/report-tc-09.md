---
title: TC-09 Role catalogue
summary: Roles, the actors that fill them and the processes they perform.
group: TOGAF catalogue
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Role catalogue**: a list, one row each, with role, description, filled by, performs, uses, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| role | role |
| description | its description |
| filled by | filled by |
| performs | performs |
| uses | uses |
| open | Open: go to it in EA Explorer |

## Why it matters

A catalogue, in the TOGAF Standard's content framework, is a structured list of one kind of building block with its key attributes: the reference others check against. This one belongs to the ADM phase shown above.

**In TOGAF terms:** A catalogue of the TOGAF content framework (phase: B: business). See [[ea-explorer-and-togaf]].

## Who it is for

COO, Process owner, Business architect.

## How to use it

Use it as the TOGAF role catalogue: the list to review with its owners and keep current, filtered by model.

## How to read it

Each row is one item with its key attributes; blanks are data to complete. Open goes to the item in EA Explorer.

**What good looks like:** Each role has the actors that fill it and the processes it performs.

**What to watch for:** Roles nobody fills; roles that do nothing.

## What to do about it

Fill or retire them.

## What it needs

Roles, actors and processes, related.

## What it cannot tell you

Headcount.

## Where to find it

Open a model, **Reports › Reports**, and choose **Role catalogue**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.tc_roles`; its dashboard is `eax-tc09`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
