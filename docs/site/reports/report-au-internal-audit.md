---
title: AU-internal_audit Internal audit dashboard
summary: The headline view of every report a internal audit usually wants, on one page.
group: Audience
roles: user, system-admin
---

## What it shows

**What it gathers:** [[report-sr-23|SR-23 Obsolescence risk]], [[report-sr-29|SR-29 Change activity]], [[report-vp-50|VP-50 Risk register view]], [[report-vp-51|VP-51 Controls against risks view]], [[report-tc-04|TC-04 Requirements catalogue]], [[report-tm-07|TM-07 Data security matrix]].

**On its dashboard:**

- **SR-23 Applications at risk by technology**: a summary table, rows by band, technology, columns by the model, counting the entities in each cell.
- **SR-29 Changes per week**: a line chart over time, at along the bottom, by the model.
- **VP-50 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-51 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **TC-04 Requirements by priority and realisations**: a summary table, rows by priority, columns by realisations, counting the entities in each cell.
- **TM-07 Data against who and what accesses it**: a summary table, rows by classification, data, columns by accessed by type, counting the entities in each cell.

## Why it matters

An audience dashboard gathers, on one page, the headline charts of the reports one kind of person usually needs, so they start from what matters to them instead of browsing the whole catalogue.

**In TOGAF terms:** Stakeholder management: each audience sees the views that address its concerns. See [[ea-explorer-and-togaf]].

## Who it is for

Internal audit.

## How to use it

Use it as the starting dashboard for the Internal audit dashboard: the reports that matter to this audience, together.

## How to read it

Each chart is described where it comes from; open the full report from the Reports tab for detail.

**What good looks like:** The headline charts look as you expect for this audience, with no empty charts.

**What to watch for:** Empty charts (the reports behind them have no data yet) and any chart that has moved since last time.

## What to do about it

Open the report behind a chart to look closer: [[report-sr-23|SR-23]] Obsolescence risk, [[report-sr-29|SR-29]] Change activity, [[report-vp-50|VP-50]] Risk register view, [[report-vp-51|VP-51]] Controls against risks view, [[report-tc-04|TC-04]] Requirements catalogue, [[report-tm-07|TM-07]] Data security matrix.

## What it needs

The data each gathered report needs.

## What it cannot tell you

Anything the gathered reports do not show.

## Where to find it

Open a model, **Reports › Reports**, and choose **Internal audit dashboard**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
