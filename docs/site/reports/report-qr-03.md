---
title: QR-03 What to fix
summary: Every finding of the latest measurement: missing values, failing rules, stale entities, orphans and broken seals, with who is responsible; each opens the entity to fix it.
group: Data quality
roles: user, model-admin
---

## What it shows

**On its dashboard:**

- **Findings by kind**: a bar chart over time, kind along the bottom, by entity type.
- **Findings by owner**: a bar chart over time, owner along the bottom, by kind.
- **What to fix (Open goes to the entity)**: a list, one row each, with display id, name, entity type, owner, responsible, kind, message, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| display id | its id in EA Explorer |
| name | its name |
| entity type | the entity type |
| owner | who owns it |
| responsible | responsible |
| kind | kind |
| message | message |
| open | Open: go to it in EA Explorer |

## Why it matters

Data quality reports show how far each model can be trusted, and where to start improving it.

**In TOGAF terms:** Supports every phase: the content framework is only useful if its building blocks are complete and correct. See [[ea-explorer-and-togaf]].

## Who it is for

Model owner, Data steward, Enterprise architect.

## How to use it

Use it to see where the data is weakest and who should fix it: click a bar to drill down to the entities behind it, and Open on a row to fix the entity in EA Explorer.

## How to read it

Scores run from 0 to 100: half completeness, almost a third the share of entities failing no rule, a fifth the share that is not stale. The latest measurement of each model is shown; the trend shows every measurement.

**What good looks like:** A short list.

**What to watch for:** Missing required values and failing rules on critical entities.

## What to do about it

Work through it by owner; measure again to see it shrink.

## What it needs

Quality measured.

## What it cannot tell you

Findings since the last measurement.

## Where to find it

Open a model, **Reports › Reports**, and choose **What to fix**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.quality_findings`; its dashboard is `eax-qr03`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
