---
title: TC-01 Principles catalogue
summary: Architecture principles with priority, owner and the goals they support.
group: TOGAF catalogue
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Principles by priority**: a summary table, rows by priority, columns by the model, counting the entities in each cell.
- **Principles catalogue**: a list, one row each, with display id, name, description, priority, owner, supports goals, realised by requirements, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| display id | its id in EA Explorer |
| name | its name |
| description | its description |
| priority | its priority |
| owner | who owns it |
| supports goals | supports goals |
| realised by requirements | realised by requirements |
| open | Open: go to it in EA Explorer |

## Why it matters

A catalogue, in the TOGAF Standard's content framework, is a structured list of one kind of building block with its key attributes: the reference others check against. This one belongs to the ADM phase shown above.

**In TOGAF terms:** A catalogue of the TOGAF content framework (phase: Preliminary and A). See [[ea-explorer-and-togaf]].

## Who it is for

Architecture board, Enterprise architect, CIO.

## How to use it

Use it as the TOGAF principles catalogue: the list to review with its owners and keep current, filtered by model.

## How to read it

Each row is one item with its key attributes; blanks are data to complete. Open goes to the item in EA Explorer.

**What good looks like:** Each principle has a priority, an owner and the goals it supports.

**What to watch for:** Principles with no goal or no owner.

## What to do about it

Link them to goals, or retire them.

## What it needs

Principles and goals, with influence relationships.

## What it cannot tell you

Whether a principle is followed: that is the compliance review.

## Where to find it

Open a model, **Reports › Reports**, and choose **Principles catalogue**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.tc_principles`; its dashboard is `eax-tc01`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
