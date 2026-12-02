---
title: AU-application_owner Application owner dashboard
summary: The headline view of every report a application owner usually wants, on one page.
group: Audience
roles: user
---

## What it shows

**What it gathers:** [[report-sr-01|SR-01 Application portfolio inventory]], [[report-sr-10|SR-10 Application against process]], [[report-vp-02|VP-02 Application Structure view]], [[report-vp-08|VP-08 Application Usage view]], [[report-tm-03|TM-03 Role and application matrix]].

**On its dashboard:**

- **SR-01 Application portfolio inventory: summary**: a summary table, rows by lifecycle, columns by hosting, counting the entities in each cell.
- **SR-10 Application against process**: a summary table, rows by a name, columns by b name, counting the entities in each cell.
- **VP-02 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-08 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **TM-03 Role and application matrix**: a summary table, rows by a type, a name, columns by b name, counting the entities in each cell.

## Why it matters

An audience dashboard gathers, on one page, the headline charts of the reports one kind of person usually needs, so they start from what matters to them instead of browsing the whole catalogue.

**In TOGAF terms:** Stakeholder management: each audience sees the views that address its concerns. See [[ea-explorer-and-togaf]].

## Who it is for

Application owner.

## How to use it

Use it as the starting dashboard for the Application owner dashboard: the reports that matter to this audience, together.

## How to read it

Each chart is described where it comes from; open the full report from the Reports tab for detail.

**What good looks like:** The headline charts look as you expect for this audience, with no empty charts.

**What to watch for:** Empty charts (the reports behind them have no data yet) and any chart that has moved since last time.

## What to do about it

Open the report behind a chart to look closer: [[report-sr-01|SR-01]] Application portfolio inventory, [[report-sr-10|SR-10]] Application against process, [[report-vp-02|VP-02]] Application Structure view, [[report-vp-08|VP-08]] Application Usage view, [[report-tm-03|TM-03]] Role and application matrix.

## What it needs

The data each gathered report needs.

## What it cannot tell you

Anything the gathered reports do not show.

## Where to find it

Open a model, **Reports › Reports**, and choose **Application owner dashboard**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
