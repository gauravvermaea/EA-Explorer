---
title: AU-integration_architect Integration architect dashboard
summary: The headline view of every report a integration architect usually wants, on one page.
group: Audience
roles: user
---

## What it shows

**What it gathers:** [[report-sr-06|SR-06 Interface and integration catalogue]], [[report-sr-15|SR-15 Application interaction matrix]], [[report-vp-11|VP-11 Application Cooperation view]].

**On its dashboard:**

- **SR-06 Interface and integration catalogue: summary**: a summary table, rows by source application, columns by target application, counting the entities in each cell.
- **SR-15 Application interaction matrix**: a summary table, rows by a name, columns by b name, counting the entities in each cell.
- **VP-11 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.

## Why it matters

An audience dashboard gathers, on one page, the headline charts of the reports one kind of person usually needs, so they start from what matters to them instead of browsing the whole catalogue.

**In TOGAF terms:** Stakeholder management: each audience sees the views that address its concerns. See [[ea-explorer-and-togaf]].

## Who it is for

Integration architect.

## How to use it

Use it as the starting dashboard for the Integration architect dashboard: the reports that matter to this audience, together.

## How to read it

Each chart is described where it comes from; open the full report from the Reports tab for detail.

**What good looks like:** The headline charts look as you expect for this audience, with no empty charts.

**What to watch for:** Empty charts (the reports behind them have no data yet) and any chart that has moved since last time.

## What to do about it

Open the report behind a chart to look closer: [[report-sr-06|SR-06]] Interface and integration catalogue, [[report-sr-15|SR-15]] Application interaction matrix, [[report-vp-11|VP-11]] Application Cooperation view.

## What it needs

The data each gathered report needs.

## What it cannot tell you

Anything the gathered reports do not show.

## Where to find it

Open a model, **Reports › Reports**, and choose **Integration architect dashboard**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
