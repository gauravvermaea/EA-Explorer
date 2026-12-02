---
title: TC-07 Contract and measure catalogue
summary: Goals and outcomes with how they are measured.
group: TOGAF catalogue
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Goals and outcomes by priority**: a summary table, rows by entity type, columns by priority, counting the entities in each cell.
- **Contract and measure catalogue**: a list, one row each, with entity type, display id, name, measure, priority, owner, contributors, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| entity type | the entity type |
| display id | its id in EA Explorer |
| name | its name |
| measure | measure |
| priority | its priority |
| owner | who owns it |
| contributors | contributors |
| open | Open: go to it in EA Explorer |

## Why it matters

A catalogue, in the TOGAF Standard's content framework, is a structured list of one kind of building block with its key attributes: the reference others check against. This one belongs to the ADM phase shown above.

**In TOGAF terms:** A catalogue of the TOGAF content framework (phase: B: business). See [[ea-explorer-and-togaf]].

## Who it is for

CEO, CFO, Architecture board, Portfolio manager.

## How to use it

Use it as the TOGAF contract and measure catalogue: the list to review with its owners and keep current, filtered by model.

## How to read it

Each row is one item with its key attributes; blanks are data to complete. Open goes to the item in EA Explorer.

**What good looks like:** Each goal and outcome has a measure.

**What to watch for:** Goals with nothing to measure them.

## What to do about it

Agree a measure for each goal.

## What it needs

Goals and outcomes with measures recorded.

## What it cannot tell you

The measured values over time, unless recorded.

## Where to find it

Open a model, **Reports › Reports**, and choose **Contract and measure catalogue**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.tc_measures`; its dashboard is `eax-tc07`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
