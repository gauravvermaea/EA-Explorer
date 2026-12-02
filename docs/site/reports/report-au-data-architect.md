---
title: AU-data_architect Data architect dashboard
summary: The headline view of every report a data architect usually wants, on one page.
group: Audience
roles: user
---

## What it shows

**What it gathers:** [[report-sr-04|SR-04 Data entity catalogue]], [[report-sr-11|SR-11 Application against data entity (CRUD)]], [[report-vp-03|VP-03 Information Structure view]], [[report-vp-46|VP-46 Business Service/Information diagram view]], [[report-vp-47|VP-47 Information Map view]], [[report-vp-54|VP-54 Data ownership view]], [[report-vp-55|VP-55 Data quality view]], [[report-vp-56|VP-56 Data lineage view]], [[report-tm-06|TM-06 Data entity and business function matrix]].

**On its dashboard:**

- **SR-04 Data entity catalogue: summary**: a summary table, rows by entity type, columns by data classification, counting the entities in each cell.
- **SR-11 Application against data entity (CRUD)**: a summary table, rows by a name, columns by b name, counting the entities in each cell.
- **VP-03 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-46 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-47 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-54 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-55 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-56 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **TM-06 Data entity and business function matrix**: a summary table, rows by a type, a name, columns by b name, counting the entities in each cell.

## Why it matters

An audience dashboard gathers, on one page, the headline charts of the reports one kind of person usually needs, so they start from what matters to them instead of browsing the whole catalogue.

**In TOGAF terms:** Stakeholder management: each audience sees the views that address its concerns. See [[ea-explorer-and-togaf]].

## Who it is for

Data architect.

## How to use it

Use it as the starting dashboard for the Data architect dashboard: the reports that matter to this audience, together.

## How to read it

Each chart is described where it comes from; open the full report from the Reports tab for detail.

**What good looks like:** The headline charts look as you expect for this audience, with no empty charts.

**What to watch for:** Empty charts (the reports behind them have no data yet) and any chart that has moved since last time.

## What to do about it

Open the report behind a chart to look closer: [[report-sr-04|SR-04]] Data entity catalogue, [[report-sr-11|SR-11]] Application against data entity (CRUD), [[report-vp-03|VP-03]] Information Structure view, [[report-vp-46|VP-46]] Business Service/Information diagram view, [[report-vp-47|VP-47]] Information Map view, [[report-vp-54|VP-54]] Data ownership view, [[report-vp-55|VP-55]] Data quality view, [[report-vp-56|VP-56]] Data lineage view, [[report-tm-06|TM-06]] Data entity and business function matrix.

## What it needs

The data each gathered report needs.

## What it cannot tell you

Anything the gathered reports do not show.

## Where to find it

Open a model, **Reports › Reports**, and choose **Data architect dashboard**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
