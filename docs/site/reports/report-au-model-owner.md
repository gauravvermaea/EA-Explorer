---
title: AU-model_owner Model owner dashboard
summary: The headline view of every report a model owner usually wants, on one page.
group: Audience
roles: user, model-admin
---

## What it shows

**What it gathers:** [[report-mo|MO Model overview]], [[report-sr-26|SR-26 Completeness by type and owner]], [[report-sr-27|SR-27 Orphans and missing relationships]], [[report-sr-28|SR-28 Duplicate candidates]], [[report-sr-29|SR-29 Change activity]], [[report-hm|HM Pick-list heatmaps]], [[report-qr-01|QR-01 Data quality across models]], [[report-qr-02|QR-02 Quality by type and owner]], [[report-qr-03|QR-03 What to fix]], [[report-qr-04|QR-04 Failing rules]], [[report-kr-01|KR-01 KPI trends]].

**On its dashboard:**

- **MO Entities by domain and type**: a summary table, rows by domain, entity type, columns by the model, showing entities.
- **SR-26 Completeness % by type**: a summary table, rows by entity type, columns by the model, showing avg completeness.
- **SR-27 Orphans by domain and type**: a summary table, rows by domain, entity type, columns by the model, counting the entities in each cell.
- **SR-28 Duplicate candidates by type**: a summary table, rows by entity type, columns by the model, counting the entities in each cell.
- **SR-29 Changes per week**: a line chart over time, at along the bottom, by the model.
- **HM Pick-list values by type and attribute**: a summary table, rows by entity type, attribute, columns by value, showing entities.
- **QR-01 Quality score over time**: a line chart over time, run at along the bottom, by the model.
- **QR-02 Completeness by entity type**: a bar chart over time, name along the bottom, by the model.
- **QR-03 Findings by kind**: a bar chart over time, kind along the bottom, by entity type.
- **QR-04 Entities failing each rule**: a bar chart over time, rule name along the bottom, by severity.
- **KR-01 The KPI over time**: a line chart over time, taken at along the bottom, by dimension.

## Why it matters

An audience dashboard gathers, on one page, the headline charts of the reports one kind of person usually needs, so they start from what matters to them instead of browsing the whole catalogue.

**In TOGAF terms:** Stakeholder management: each audience sees the views that address its concerns. See [[ea-explorer-and-togaf]].

## Who it is for

Model owner.

## How to use it

Use it as the starting dashboard for the Model owner dashboard: the reports that matter to this audience, together.

## How to read it

Each chart is described where it comes from; open the full report from the Reports tab for detail.

**What good looks like:** The headline charts look as you expect for this audience, with no empty charts.

**What to watch for:** Empty charts (the reports behind them have no data yet) and any chart that has moved since last time.

## What to do about it

Open the report behind a chart to look closer: MO Model overview, [[report-sr-26|SR-26]] Completeness by type and owner, [[report-sr-27|SR-27]] Orphans and missing relationships, [[report-sr-28|SR-28]] Duplicate candidates, [[report-sr-29|SR-29]] Change activity, HM Pick-list heatmaps, [[report-qr-01|QR-01]] Data quality across models, [[report-qr-02|QR-02]] Quality by type and owner, [[report-qr-03|QR-03]] What to fix, [[report-qr-04|QR-04]] Failing rules, [[report-kr-01|KR-01]] KPI trends.

## What it needs

The data each gathered report needs.

## What it cannot tell you

Anything the gathered reports do not show.

## Where to find it

Open a model, **Reports › Reports**, and choose **Model owner dashboard**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
