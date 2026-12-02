---
title: TC-02 Stakeholder catalogue
summary: Stakeholders and the drivers, goals and requirements they are concerned with.
group: TOGAF catalogue
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Stakeholders and their concerns**: a summary table, rows by stakeholder, columns by concern type, counting the entities in each cell.
- **Stakeholder catalogue**: a list, one row each, with stakeholder, description, concern type, concern, relationship type, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| stakeholder | stakeholder |
| description | its description |
| concern type | concern type |
| concern | concern |
| relationship type | the relationship type |
| open | Open: go to it in EA Explorer |

## Why it matters

A catalogue, in the TOGAF Standard's content framework, is a structured list of one kind of building block with its key attributes: the reference others check against. This one belongs to the ADM phase shown above.

**In TOGAF terms:** A catalogue of the TOGAF content framework (phase: A: vision). See [[ea-explorer-and-togaf]].

## Who it is for

Enterprise architect, Change manager, Architecture board.

## How to use it

Use it as the TOGAF stakeholder catalogue: the list to review with its owners and keep current, filtered by model.

## How to read it

Each row is one item with its key attributes; blanks are data to complete. Open goes to the item in EA Explorer.

**What good looks like:** Every stakeholder has the drivers, goals and requirements they care about.

**What to watch for:** Stakeholders with no concerns.

## What to do about it

Record concerns before planning engagement.

## What it needs

Stakeholders and motivation elements, related.

## What it cannot tell you

Their attitude or influence.

## Where to find it

Open a model, **Reports › Reports**, and choose **Stakeholder catalogue**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.tc_stakeholders`; its dashboard is `eax-tc02`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
