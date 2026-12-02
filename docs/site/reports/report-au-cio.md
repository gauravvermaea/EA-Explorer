---
title: AU-cio CIO dashboard
summary: The headline view of every report a CIO usually wants, on one page.
group: Audience
roles: user, executive
---

## What it shows

**What it gathers:** [[report-sr-01|SR-01 Application portfolio inventory]], [[report-sr-09|SR-09 Application against capability]], [[report-sr-16|SR-16 Capability heatmap]], [[report-sr-18|SR-18 Application TIME quadrant]], [[report-sr-19|SR-19 Criticality against technical health]], [[report-sr-20|SR-20 Cost by capability]], [[report-sr-25|SR-25 Rationalisation candidates]], [[report-vp-05|VP-05 Layered view]], [[report-vp-19|VP-19 Capability Map view]], [[report-vp-24|VP-24 Migration view]], [[report-vp-25|VP-25 Implementation and Migration view]], [[report-tc-01|TC-01 Principles catalogue]], [[report-tc-08|TC-08 Work package and roadmap catalogue]], [[report-tm-04|TM-04 Application and organisation matrix]], [[report-tm-11|TM-11 Plateau and architecture matrix]], [[report-dr-03|DR-03 Impact chain from technology to value stream]], [[report-gr-01|GR-01 Gap analyses]], [[report-gr-04|GR-04 Gap resolutions and work packages]], [[report-qr-01|QR-01 Data quality across models]], [[report-kr-01|KR-01 KPI trends]].

**On its dashboard:**

- **SR-01 Application portfolio inventory: summary**: a summary table, rows by lifecycle, columns by hosting, counting the entities in each cell.
- **SR-09 Application against capability**: a summary table, rows by a name, columns by b name, counting the entities in each cell.
- **SR-16 Capabilities by band of supporting applications**: a summary table, rows by level, parent, name, columns by band, counting the entities in each cell.
- **SR-18 Functional fit (rows) against technical fit (columns)**: a summary table, rows by functional fit, columns by technical fit, counting the entities in each cell.
- **SR-19 Criticality (rows) against technical fit (columns)**: a summary table, rows by criticality, columns by technical fit, counting the entities in each cell.
- **SR-20 Annual cost by capability**: a bar chart over time, capability along the bottom, by cost of.
- **SR-25 Capabilities served by more than one application**: a summary table, rows by capability, columns by application, counting the entities in each cell.
- **VP-05 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-19 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-24 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-25 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **TC-01 Principles by priority**: a summary table, rows by priority, columns by the model, counting the entities in each cell.

## Why it matters

An audience dashboard gathers, on one page, the headline charts of the reports one kind of person usually needs, so they start from what matters to them instead of browsing the whole catalogue.

**In TOGAF terms:** Stakeholder management: each audience sees the views that address its concerns. See [[ea-explorer-and-togaf]].

## Who it is for

CIO.

## How to use it

Use it as the starting dashboard for the CIO dashboard: the reports that matter to this audience, together.

## How to read it

Each chart is described where it comes from; open the full report from the Reports tab for detail.

**What good looks like:** The headline charts look as you expect for this audience, with no empty charts.

**What to watch for:** Empty charts (the reports behind them have no data yet) and any chart that has moved since last time.

## What to do about it

Open the report behind a chart to look closer: [[report-sr-01|SR-01]] Application portfolio inventory, [[report-sr-09|SR-09]] Application against capability, [[report-sr-16|SR-16]] Capability heatmap, [[report-sr-18|SR-18]] Application TIME quadrant, [[report-sr-19|SR-19]] Criticality against technical health, [[report-sr-20|SR-20]] Cost by capability, [[report-sr-25|SR-25]] Rationalisation candidates, [[report-vp-05|VP-05]] Layered view, [[report-vp-19|VP-19]] Capability Map view, [[report-vp-24|VP-24]] Migration view, [[report-vp-25|VP-25]] Implementation and Migration view, [[report-tc-01|TC-01]] Principles catalogue, [[report-tc-08|TC-08]] Work package and roadmap catalogue, [[report-tm-04|TM-04]] Application and organisation matrix, [[report-tm-11|TM-11]] Plateau and architecture matrix, [[report-dr-03|DR-03]] Impact chain from technology to value stream, [[report-gr-01|GR-01]] Gap analyses, [[report-gr-04|GR-04]] Gap resolutions and work packages, [[report-qr-01|QR-01]] Data quality across models, [[report-kr-01|KR-01]] KPI trends.

## What it needs

The data each gathered report needs.

## What it cannot tell you

Anything the gathered reports do not show.

## Where to find it

Open a model, **Reports › Reports**, and choose **CIO dashboard**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
