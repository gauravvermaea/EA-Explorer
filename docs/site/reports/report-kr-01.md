---
title: KR-01 KPI trends
summary: Each model's KPIs over time: entities by type, applications by TIME and lifecycle, total cost, quality score, orphans, end-of-life technology and the model's own KPIs, kept on the 1st of each month and on every tag.
group: KPI trends
roles: user, executive, model-admin
---

## What it shows

**On its dashboard:**

- **The KPI over time**: a line chart over time, taken at along the bottom, by dimension.
- **The latest values**: a list, one row each, with kpi, dimension, value, taken at, reason, tag name.
- **Every value kept**: a list, one row each, with period, reason, tag name, kpi, dimension, value.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| kpi | kpi |
| dimension | dimension |
| value | the attribute's value |
| taken at | taken at |
| reason | reason |
| tag name | tag name |
| period | period |

## Why it matters

KPI trends show how each model's key figures move over time, kept on the 1st of every month and at every tag.

**In TOGAF terms:** Architecture governance and the architecture capability: measuring the repository over time. See [[ea-explorer-and-togaf]].

## Who it is for

Enterprise architect, Architecture board, Model owner, CIO.

## How to use it

Use it to follow how each model moves month by month and between tags: choose a KPI (Entities, Applications by TIME, Total annual cost, Data quality score...) and the models to compare; Model Admins add their own KPIs on the model page.

## How to read it

Each line is a model (and, for KPIs split by type, TIME class or lifecycle, each part of it); a point is a snapshot kept on the 1st of a month or when the model was tagged. A rising orphan count or a falling quality score is the model drifting; end-of-life technology that does not fall is a plan not acted on.

**What good looks like:** The trends move the way your plans say: cost down where you rationalise, quality up, Eliminate shrinking.

**What to watch for:** Flat or reversed trends after a plan said otherwise.

## What to do about it

Bring the trend to the steering committee with the plan beside it.

## What it needs

KPIs kept on the 1st of every month and at every tag.

## What it cannot tell you

Why a figure moved.

## Where to find it

Open a model, **Reports › Reports**, and choose **KPI trends**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.kpi_trends`; its dashboard is `eax-kr01`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
