---
title: AU-cro Chief Risk Officer dashboard
summary: The headline view of every report a Chief Risk Officer usually wants, on one page.
group: Audience
roles: user, executive
---

## What it shows

**What it gathers:** [[report-sr-17|SR-17 Technology lifecycle and end of life]], [[report-sr-21|SR-21 Vendor concentration]], [[report-sr-23|SR-23 Obsolescence risk]], [[report-sr-24|SR-24 Single points of failure]], [[report-vp-35|VP-35 Process/Event/Control/Product catalog view]], [[report-vp-50|VP-50 Risk register view]], [[report-vp-51|VP-51 Controls against risks view]], [[report-dr-03|DR-03 Impact chain from technology to value stream]], [[report-dr-04|DR-04 Dependency counts and hot spots]].

**On its dashboard:**

- **SR-17 Technology by end-of-life band**: a summary table, rows by entity type, columns by band, counting the entities in each cell.
- **SR-21 Applications and technology per vendor**: a bar chart over time, vendor along the bottom, by role.
- **SR-23 Applications at risk by technology**: a summary table, rows by band, technology, columns by the model, counting the entities in each cell.
- **SR-24 Dependants with no alternative**: a bar chart over time, name along the bottom, by role.
- **VP-35 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-50 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-51 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **DR-03 Capabilities and value streams at risk from technology**: a summary table, rows by risk, technology, columns by value stream, counting the entities in each cell.
- **DR-04 Entities by type and band**: a summary table, rows by domain, entity type, columns by band, counting the entities in each cell.

## Why it matters

An audience dashboard gathers, on one page, the headline charts of the reports one kind of person usually needs, so they start from what matters to them instead of browsing the whole catalogue.

**In TOGAF terms:** Stakeholder management: each audience sees the views that address its concerns. See [[ea-explorer-and-togaf]].

## Who it is for

Chief Risk Officer.

## How to use it

Use it as the starting dashboard for the Chief Risk Officer dashboard: the reports that matter to this audience, together.

## How to read it

Each chart is described where it comes from; open the full report from the Reports tab for detail.

**What good looks like:** The headline charts look as you expect for this audience, with no empty charts.

**What to watch for:** Empty charts (the reports behind them have no data yet) and any chart that has moved since last time.

## What to do about it

Open the report behind a chart to look closer: [[report-sr-17|SR-17]] Technology lifecycle and end of life, [[report-sr-21|SR-21]] Vendor concentration, [[report-sr-23|SR-23]] Obsolescence risk, [[report-sr-24|SR-24]] Single points of failure, [[report-vp-35|VP-35]] Process/Event/Control/Product catalog view, [[report-vp-50|VP-50]] Risk register view, [[report-vp-51|VP-51]] Controls against risks view, [[report-dr-03|DR-03]] Impact chain from technology to value stream, [[report-dr-04|DR-04]] Dependency counts and hot spots.

## What it needs

The data each gathered report needs.

## What it cannot tell you

Anything the gathered reports do not show.

## Where to find it

Open a model, **Reports › Reports**, and choose **Chief Risk Officer dashboard**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
