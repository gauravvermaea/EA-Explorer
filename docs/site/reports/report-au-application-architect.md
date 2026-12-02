---
title: AU-application_architect Application architect dashboard
summary: The headline view of every report a application architect usually wants, on one page.
group: Audience
roles: user
---

## What it shows

**What it gathers:** [[report-sr-01|SR-01 Application portfolio inventory]], [[report-sr-09|SR-09 Application against capability]], [[report-sr-12|SR-12 Application against technology]], [[report-vp-02|VP-02 Application Structure view]], [[report-vp-08|VP-08 Application Usage view]], [[report-vp-09|VP-09 Technology Usage view]], [[report-vp-11|VP-11 Application Cooperation view]], [[report-tm-04|TM-04 Application and organisation matrix]], [[report-dr-02|DR-02 Dependency matrix between two types]], [[report-gr-02|GR-02 Gaps by domain and type]].

**On its dashboard:**

- **SR-01 Application portfolio inventory: summary**: a summary table, rows by lifecycle, columns by hosting, counting the entities in each cell.
- **SR-09 Application against capability**: a summary table, rows by a name, columns by b name, counting the entities in each cell.
- **SR-12 Application against technology**: a summary table, rows by a name, columns by b name, counting the entities in each cell.
- **VP-02 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-08 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-09 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-11 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **TM-04 Application and organisation matrix**: a summary table, rows by a type, a name, columns by b name, counting the entities in each cell.
- **DR-02 Row type against column type**: a summary table, rows by a name, columns by b name, counting the entities in each cell.
- **GR-02 Gaps by domain, type and status**: a summary table, rows by gap analysis, domain, entity type name, columns by status, counting the entities in each cell.

## Why it matters

An audience dashboard gathers, on one page, the headline charts of the reports one kind of person usually needs, so they start from what matters to them instead of browsing the whole catalogue.

**In TOGAF terms:** Stakeholder management: each audience sees the views that address its concerns. See [[ea-explorer-and-togaf]].

## Who it is for

Application architect.

## How to use it

Use it as the starting dashboard for the Application architect dashboard: the reports that matter to this audience, together.

## How to read it

Each chart is described where it comes from; open the full report from the Reports tab for detail.

**What good looks like:** The headline charts look as you expect for this audience, with no empty charts.

**What to watch for:** Empty charts (the reports behind them have no data yet) and any chart that has moved since last time.

## What to do about it

Open the report behind a chart to look closer: [[report-sr-01|SR-01]] Application portfolio inventory, [[report-sr-09|SR-09]] Application against capability, [[report-sr-12|SR-12]] Application against technology, [[report-vp-02|VP-02]] Application Structure view, [[report-vp-08|VP-08]] Application Usage view, [[report-vp-09|VP-09]] Technology Usage view, [[report-vp-11|VP-11]] Application Cooperation view, [[report-tm-04|TM-04]] Application and organisation matrix, [[report-dr-02|DR-02]] Dependency matrix between two types, [[report-gr-02|GR-02]] Gaps by domain and type.

## What it needs

The data each gathered report needs.

## What it cannot tell you

Anything the gathered reports do not show.

## Where to find it

Open a model, **Reports › Reports**, and choose **Application architect dashboard**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
