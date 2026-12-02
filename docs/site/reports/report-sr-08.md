---
title: SR-08 Motivation catalogue
summary: Drivers, goals, outcomes, principles, requirements, constraints and assessments.
group: Standard
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Motivation catalogue: summary**: a summary table, rows by entity type, columns by priority, counting the entities in each cell.
- **Motivation catalogue**: a list, one row each, with entity type, display id, name, description, owner, priority, measure, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| entity type | the entity type |
| display id | its id in EA Explorer |
| name | its name |
| description | its description |
| owner | who owns it |
| priority | its priority |
| measure | measure |
| open | Open: go to it in EA Explorer |

## Why it matters

The standard reports answer the questions most architecture practices are asked again and again: what we have, what it costs, how it depends on what, and where the risks are. They work on any model built on a metamodel with the matching types and attributes.

**In TOGAF terms:** Architecture views and catalogues that address common stakeholder concerns, in phases B to F. See [[ea-explorer-and-togaf]].

## Who it is for

CEO, Architecture board, Enterprise architect.

## How to use it

Use it to trace why the architecture exists: drivers, goals, outcomes, principles and requirements.

## How to read it

Goals with no outcome and requirements with nothing realising them are open intentions; drivers with no goal have not been acted on.

**What good looks like:** Every driver leads to a goal, every goal to an outcome, and every requirement is realised by something.

**What to watch for:** Goals with no outcome, requirements nothing realises, drivers nobody acted on.

## What to do about it

Take the open goals and requirements to their owners: realise them, or retire them on purpose.

## What it needs

Drivers, goals, outcomes, principles, requirements, constraints and assessments, with influence and realisation relationships.

## What it cannot tell you

Whether a goal was met: that is [[report-tc-07|TC-07]]'s measures.

## Where to find it

Open a model, **Reports › Reports**, and choose **Motivation catalogue**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.sr08_motivation`; its dashboard is `eax-sr08`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
