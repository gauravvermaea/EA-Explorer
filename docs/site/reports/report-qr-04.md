---
title: QR-04 Failing rules
summary: The rules entities fail, errors first, and the entities failing each.
group: Data quality
roles: user, executive, model-admin
---

## What it shows

**On its dashboard:**

- **Entities failing each rule**: a bar chart over time, rule name along the bottom, by severity.
- **The failing entities (Open goes to the entity)**: a list, one row each, with severity, rule, rule name, display id, name, entity type, responsible, message, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| severity | severity |
| rule | rule |
| rule name | rule name |
| display id | its id in EA Explorer |
| name | its name |
| entity type | the entity type |
| responsible | responsible |
| message | message |
| open | Open: go to it in EA Explorer |

## Why it matters

Data quality reports show how far each model can be trusted, and where to start improving it.

**In TOGAF terms:** Supports every phase: the content framework is only useful if its building blocks are complete and correct. See [[ea-explorer-and-togaf]].

## Who it is for

Model owner, Data steward, Architecture board.

## How to use it

Use it to see where the data is weakest and who should fix it: click a bar to drill down to the entities behind it, and Open on a row to fix the entity in EA Explorer.

## How to read it

Scores run from 0 to 100: half completeness, almost a third the share of entities failing no rule, a fifth the share that is not stale. The latest measurement of each model is shown; the trend shows every measurement.

**What good looks like:** No errors; few warnings.

**What to watch for:** Rules failed by many entities: the rule may be wrong, or the data is.

## What to do about it

Fix the data, or change the rule with the Model Admin.

## What it needs

Quality rules on the model.

## What it cannot tell you

Rules nobody has written.

## Where to find it

Open a model, **Reports › Reports**, and choose **Failing rules**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.quality_findings`; its dashboard is `eax-qr04`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
