---
title: TC-04 Requirements catalogue
summary: Requirements with priority, what they realise and what realises them.
group: TOGAF catalogue
roles: user, executive, system-admin
---

## What it shows

**On its dashboard:**

- **Requirements by priority and realisations**: a summary table, rows by priority, columns by realisations, counting the entities in each cell.
- **Requirements catalogue**: a list, one row each, with display id, name, priority, owner, realises, realised by, realisations, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| display id | its id in EA Explorer |
| name | its name |
| priority | its priority |
| owner | who owns it |
| realises | realises |
| realised by | realised by |
| realisations | realisations |
| open | Open: go to it in EA Explorer |

## Why it matters

A catalogue, in the TOGAF Standard's content framework, is a structured list of one kind of building block with its key attributes: the reference others check against. This one belongs to the ADM phase shown above.

**In TOGAF terms:** A catalogue of the TOGAF content framework (phase: Requirements management). See [[ea-explorer-and-togaf]].

## Who it is for

Solution architect, Enterprise architect, Chief Compliance Officer, Internal audit.

## How to use it

Use it as the TOGAF requirements catalogue: the list to review with its owners and keep current, filtered by model.

## How to read it

Each row is one item with its key attributes; blanks are data to complete. Open goes to the item in EA Explorer.

**What good looks like:** Each requirement has a priority and something that realises it.

**What to watch for:** High-priority requirements nothing realises.

## What to do about it

Assign them to work packages or solutions.

## What it needs

Requirements with priority, and realisation relationships.

## What it cannot tell you

Whether the realisation is complete.

## Where to find it

Open a model, **Reports › Reports**, and choose **Requirements catalogue**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.tc_requirements`; its dashboard is `eax-tc04`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
