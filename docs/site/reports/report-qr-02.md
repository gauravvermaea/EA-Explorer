---
title: QR-02 Quality by type and owner
summary: Completeness, failing rules, stale entities and orphans by entity type and by owner, weakest first.
group: Data quality
roles: user, model-admin
---

## What it shows

**On its dashboard:**

- **Completeness by entity type**: a bar chart over time, name along the bottom, by the model.
- **Completeness by owner**: a bar chart over time, name along the bottom, by the model.
- **Type and owner in detail**: a list, one row each, with grouped by, name, entities, completeness, incomplete, failing, errors, stale, orphans, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| grouped by | grouped by |
| name | its name |
| entities | how many entities |
| completeness | how complete, in % |
| incomplete | incomplete |
| failing | failing |
| errors | errors |
| stale | stale |
| orphans | orphans |
| open | Open: go to it in EA Explorer |

## Why it matters

Data quality reports show how far each model can be trusted, and where to start improving it.

**In TOGAF terms:** Supports every phase: the content framework is only useful if its building blocks are complete and correct. See [[ea-explorer-and-togaf]].

## Who it is for

Model owner, Enterprise architect, Data steward.

## How to use it

Use it to see where the data is weakest and who should fix it: click a bar to drill down to the entities behind it, and Open on a row to fix the entity in EA Explorer.

## How to read it

Scores run from 0 to 100: half completeness, almost a third the share of entities failing no rule, a fifth the share that is not stale. The latest measurement of each model is shown; the trend shows every measurement.

**What good looks like:** No type or owner far behind.

**What to watch for:** The weakest first: the types and owners at the top.

## What to do about it

Give each owner their part of [[report-qr-03|QR-03]].

## What it needs

Quality measured.

## What it cannot tell you

The cause of the gaps.

## Where to find it

Open a model, **Reports › Reports**, and choose **Quality by type and owner**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.quality_groups`; its dashboard is `eax-qr02`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
