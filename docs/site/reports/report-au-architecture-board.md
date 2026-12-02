---
title: AU-architecture_board Architecture board dashboard
summary: The headline view of every report a architecture board usually wants, on one page.
group: Audience
roles: user, executive
---

## What it shows

**What it gathers:** [[report-mo|MO Model overview]], [[report-sr-08|SR-08 Motivation catalogue]], [[report-sr-29|SR-29 Change activity]], [[report-sr-30|SR-30 Comparison with the source model]], [[report-vp-14|VP-14 Stakeholder view]], [[report-vp-15|VP-15 Goal Realization view]], [[report-vp-17|VP-17 Motivation view]], [[report-vp-24|VP-24 Migration view]], [[report-vp-26|VP-26 Gap view]], [[report-vp-50|VP-50 Risk register view]], [[report-vp-58|VP-58 Building blocks view]], [[report-tc-01|TC-01 Principles catalogue]], [[report-tc-02|TC-02 Stakeholder catalogue]], [[report-tc-03|TC-03 Driver, goal and outcome catalogue]], [[report-tc-07|TC-07 Contract and measure catalogue]], [[report-tm-11|TM-11 Plateau and architecture matrix]], [[report-gr-01|GR-01 Gap analyses]], [[report-gr-03|GR-03 TOGAF gap matrix]], [[report-qr-01|QR-01 Data quality across models]], [[report-qr-04|QR-04 Failing rules]], [[report-kr-01|KR-01 KPI trends]].

**On its dashboard:**

- **MO Entities by domain and type**: a summary table, rows by domain, entity type, columns by the model, showing entities.
- **SR-08 Motivation catalogue: summary**: a summary table, rows by entity type, columns by priority, counting the entities in each cell.
- **SR-29 Changes per week**: a line chart over time, at along the bottom, by the model.
- **SR-30 Kept, changed, new and removed by type**: a summary table, rows by compared with, entity type, columns by status, counting the entities in each cell.
- **VP-14 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-15 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-17 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-24 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-26 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-50 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-58 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **TC-01 Principles by priority**: a summary table, rows by priority, columns by the model, counting the entities in each cell.

## Why it matters

An audience dashboard gathers, on one page, the headline charts of the reports one kind of person usually needs, so they start from what matters to them instead of browsing the whole catalogue.

**In TOGAF terms:** Stakeholder management: each audience sees the views that address its concerns. See [[ea-explorer-and-togaf]].

## Who it is for

Architecture board.

## How to use it

Use it as the starting dashboard for the Architecture board dashboard: the reports that matter to this audience, together.

## How to read it

Each chart is described where it comes from; open the full report from the Reports tab for detail.

**What good looks like:** The headline charts look as you expect for this audience, with no empty charts.

**What to watch for:** Empty charts (the reports behind them have no data yet) and any chart that has moved since last time.

## What to do about it

Open the report behind a chart to look closer: MO Model overview, [[report-sr-08|SR-08]] Motivation catalogue, [[report-sr-29|SR-29]] Change activity, [[report-sr-30|SR-30]] Comparison with the source model, [[report-vp-14|VP-14]] Stakeholder view, [[report-vp-15|VP-15]] Goal Realization view, [[report-vp-17|VP-17]] Motivation view, [[report-vp-24|VP-24]] Migration view, [[report-vp-26|VP-26]] Gap view, [[report-vp-50|VP-50]] Risk register view, [[report-vp-58|VP-58]] Building blocks view, [[report-tc-01|TC-01]] Principles catalogue, [[report-tc-02|TC-02]] Stakeholder catalogue, [[report-tc-03|TC-03]] Driver, goal and outcome catalogue, [[report-tc-07|TC-07]] Contract and measure catalogue, [[report-tm-11|TM-11]] Plateau and architecture matrix, [[report-gr-01|GR-01]] Gap analyses, [[report-gr-03|GR-03]] TOGAF gap matrix, [[report-qr-01|QR-01]] Data quality across models, [[report-qr-04|QR-04]] Failing rules, [[report-kr-01|KR-01]] KPI trends.

## What it needs

The data each gathered report needs.

## What it cannot tell you

Anything the gathered reports do not show.

## Where to find it

Open a model, **Reports › Reports**, and choose **Architecture board dashboard**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
