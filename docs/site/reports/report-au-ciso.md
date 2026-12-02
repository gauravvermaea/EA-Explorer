---
title: AU-ciso Chief Information Security Officer dashboard
summary: The headline view of every report a Chief Information Security Officer usually wants, on one page.
group: Audience
roles: user, executive
---

## What it shows

**What it gathers:** [[report-sr-11|SR-11 Application against data entity (CRUD)]], [[report-sr-23|SR-23 Obsolescence risk]], [[report-vp-50|VP-50 Risk register view]], [[report-vp-51|VP-51 Controls against risks view]], [[report-vp-52|VP-52 Security requirements view]], [[report-vp-53|VP-53 Classified information view]], [[report-tm-03|TM-03 Role and application matrix]], [[report-tm-07|TM-07 Data security matrix]].

**On its dashboard:**

- **SR-11 Application against data entity (CRUD)**: a summary table, rows by a name, columns by b name, counting the entities in each cell.
- **SR-23 Applications at risk by technology**: a summary table, rows by band, technology, columns by the model, counting the entities in each cell.
- **VP-50 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-51 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-52 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-53 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **TM-03 Role and application matrix**: a summary table, rows by a type, a name, columns by b name, counting the entities in each cell.
- **TM-07 Data against who and what accesses it**: a summary table, rows by classification, data, columns by accessed by type, counting the entities in each cell.

## Why it matters

An audience dashboard gathers, on one page, the headline charts of the reports one kind of person usually needs, so they start from what matters to them instead of browsing the whole catalogue.

**In TOGAF terms:** Stakeholder management: each audience sees the views that address its concerns. See [[ea-explorer-and-togaf]].

## Who it is for

Chief Information Security Officer.

## How to use it

Use it as the starting dashboard for the Chief Information Security Officer dashboard: the reports that matter to this audience, together.

## How to read it

Each chart is described where it comes from; open the full report from the Reports tab for detail.

**What good looks like:** The headline charts look as you expect for this audience, with no empty charts.

**What to watch for:** Empty charts (the reports behind them have no data yet) and any chart that has moved since last time.

## What to do about it

Open the report behind a chart to look closer: [[report-sr-11|SR-11]] Application against data entity (CRUD), [[report-sr-23|SR-23]] Obsolescence risk, [[report-vp-50|VP-50]] Risk register view, [[report-vp-51|VP-51]] Controls against risks view, [[report-vp-52|VP-52]] Security requirements view, [[report-vp-53|VP-53]] Classified information view, [[report-tm-03|TM-03]] Role and application matrix, [[report-tm-07|TM-07]] Data security matrix.

## What it needs

The data each gathered report needs.

## What it cannot tell you

Anything the gathered reports do not show.

## Where to find it

Open a model, **Reports › Reports**, and choose **Chief Information Security Officer dashboard**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
