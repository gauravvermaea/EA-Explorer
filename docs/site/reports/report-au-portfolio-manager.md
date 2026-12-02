---
title: AU-portfolio_manager Portfolio manager dashboard
summary: The headline view of every report a portfolio manager usually wants, on one page.
group: Audience
roles: user, executive
---

## What it shows

**What it gathers:** [[report-sr-01|SR-01 Application portfolio inventory]], [[report-sr-18|SR-18 Application TIME quadrant]], [[report-sr-19|SR-19 Criticality against technical health]], [[report-sr-25|SR-25 Rationalisation candidates]], [[report-vp-21|VP-21 Outcome Realization view]], [[report-vp-22|VP-22 Resource Map view]], [[report-vp-23|VP-23 Project view]], [[report-vp-25|VP-25 Implementation and Migration view]], [[report-vp-26|VP-26 Gap view]], [[report-tc-07|TC-07 Contract and measure catalogue]], [[report-tc-08|TC-08 Work package and roadmap catalogue]], [[report-tm-11|TM-11 Plateau and architecture matrix]], [[report-gr-04|GR-04 Gap resolutions and work packages]], [[report-gr-05|GR-05 Gap entities in the models]].

**On its dashboard:**

- **SR-01 Application portfolio inventory: summary**: a summary table, rows by lifecycle, columns by hosting, counting the entities in each cell.
- **SR-18 Functional fit (rows) against technical fit (columns)**: a summary table, rows by functional fit, columns by technical fit, counting the entities in each cell.
- **SR-19 Criticality (rows) against technical fit (columns)**: a summary table, rows by criticality, columns by technical fit, counting the entities in each cell.
- **SR-25 Capabilities served by more than one application**: a summary table, rows by capability, columns by application, counting the entities in each cell.
- **VP-21 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-22 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-23 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-25 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-26 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **TC-07 Goals and outcomes by priority**: a summary table, rows by entity type, columns by priority, counting the entities in each cell.
- **TC-08 Work by status and start year**: a summary table, rows by entity type, schedule status, columns by start year, counting the entities in each cell.
- **TM-11 Plateau and architecture matrix**: a summary table, rows by a type, a name, columns by b name, counting the entities in each cell.

## Why it matters

An audience dashboard gathers, on one page, the headline charts of the reports one kind of person usually needs, so they start from what matters to them instead of browsing the whole catalogue.

**In TOGAF terms:** Stakeholder management: each audience sees the views that address its concerns. See [[ea-explorer-and-togaf]].

## Who it is for

Portfolio manager.

## How to use it

Use it as the starting dashboard for the Portfolio manager dashboard: the reports that matter to this audience, together.

## How to read it

Each chart is described where it comes from; open the full report from the Reports tab for detail.

**What good looks like:** The headline charts look as you expect for this audience, with no empty charts.

**What to watch for:** Empty charts (the reports behind them have no data yet) and any chart that has moved since last time.

## What to do about it

Open the report behind a chart to look closer: [[report-sr-01|SR-01]] Application portfolio inventory, [[report-sr-18|SR-18]] Application TIME quadrant, [[report-sr-19|SR-19]] Criticality against technical health, [[report-sr-25|SR-25]] Rationalisation candidates, [[report-vp-21|VP-21]] Outcome Realization view, [[report-vp-22|VP-22]] Resource Map view, [[report-vp-23|VP-23]] Project view, [[report-vp-25|VP-25]] Implementation and Migration view, [[report-vp-26|VP-26]] Gap view, [[report-tc-07|TC-07]] Contract and measure catalogue, [[report-tc-08|TC-08]] Work package and roadmap catalogue, [[report-tm-11|TM-11]] Plateau and architecture matrix, [[report-gr-04|GR-04]] Gap resolutions and work packages, [[report-gr-05|GR-05]] Gap entities in the models.

## What it needs

The data each gathered report needs.

## What it cannot tell you

Anything the gathered reports do not show.

## Where to find it

Open a model, **Reports › Reports**, and choose **Portfolio manager dashboard**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
