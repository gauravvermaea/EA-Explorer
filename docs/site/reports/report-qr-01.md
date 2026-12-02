---
title: QR-01 Data quality across models
summary: Each model's quality score and its parts (completeness, rules passed, freshness), and how they moved over time.
group: Data quality
roles: user, executive, model-admin
---

## What it shows

**On its dashboard:**

- **Each model now**: a list, one row each, with score, completeness, passing, fresh, entities, incomplete, failing, stale, orphans, run at, open.
- **Quality score over time**: a line chart over time, run at along the bottom, by the model.
- **Entities with problems, by model**: a bar chart over time, model name along the bottom, by the model.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| score | score |
| completeness | how complete, in % |
| passing | passing |
| fresh | fresh |
| entities | how many entities |
| incomplete | incomplete |
| failing | failing |
| stale | stale |
| orphans | orphans |
| run at | run at |
| open | Open: go to it in EA Explorer |

## Why it matters

Data quality reports show how far each model can be trusted, and where to start improving it.

**In TOGAF terms:** Supports every phase: the content framework is only useful if its building blocks are complete and correct. See [[ea-explorer-and-togaf]].

## Who it is for

Enterprise architect, Architecture board, Model owner, CIO.

## How to use it

Use it to see where the data is weakest and who should fix it: click a bar to drill down to the entities behind it, and Open on a row to fix the entity in EA Explorer.

## How to read it

Scores run from 0 to 100: half completeness, almost a third the share of entities failing no rule, a fifth the share that is not stale. The latest measurement of each model is shown; the trend shows every measurement.

**What good looks like:** Scores high and rising, with completeness, rules and freshness all healthy.

**What to watch for:** A score falling, or one part far below the others.

## What to do about it

Start with the weakest part in [[report-qr-02|QR-02]] and [[report-qr-03|QR-03]].

## What it needs

Quality measured (it runs on a schedule).

## What it cannot tell you

Whether the content is true, only that it is complete, consistent and fresh.

## Where to find it

Open a model, **Reports › Reports**, and choose **Data quality across models**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.quality_runs`; its dashboard is `eax-qr01`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
