---
title: AU-solution_architect Solution architect dashboard
summary: The headline view of every report a solution architect usually wants, on one page.
group: Audience
roles: user
---

## What it shows

**What it gathers:** [[report-sr-06|SR-06 Interface and integration catalogue]], [[report-sr-15|SR-15 Application interaction matrix]], [[report-sr-22|SR-22 Impact analysis]], [[report-vp-02|VP-02 Application Structure view]], [[report-vp-05|VP-05 Layered view]], [[report-vp-11|VP-11 Application Cooperation view]], [[report-vp-13|VP-13 Implementation and Deployment view]], [[report-vp-16|VP-16 Requirements Realization view]], [[report-vp-52|VP-52 Security requirements view]], [[report-vp-57|VP-57 Agile backlog view]], [[report-vp-58|VP-58 Building blocks view]], [[report-tc-04|TC-04 Requirements catalogue]], [[report-dr-01|DR-01 Dependencies of an entity]], [[report-dr-02|DR-02 Dependency matrix between two types]], [[report-dr-04|DR-04 Dependency counts and hot spots]], [[report-gr-03|GR-03 TOGAF gap matrix]].

**On its dashboard:**

- **SR-06 Interface and integration catalogue: summary**: a summary table, rows by source application, columns by target application, counting the entities in each cell.
- **SR-15 Application interaction matrix**: a summary table, rows by a name, columns by b name, counting the entities in each cell.
- **SR-22 Dependants by type and steps away**: a summary table, rows by dependant type, columns by depth, counting the entities in each cell.
- **VP-02 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-05 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-11 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-13 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-16 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-52 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-57 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-58 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **TC-04 Requirements by priority and realisations**: a summary table, rows by priority, columns by realisations, counting the entities in each cell.

## Why it matters

An audience dashboard gathers, on one page, the headline charts of the reports one kind of person usually needs, so they start from what matters to them instead of browsing the whole catalogue.

**In TOGAF terms:** Stakeholder management: each audience sees the views that address its concerns. See [[ea-explorer-and-togaf]].

## Who it is for

Solution architect.

## How to use it

Use it as the starting dashboard for the Solution architect dashboard: the reports that matter to this audience, together.

## How to read it

Each chart is described where it comes from; open the full report from the Reports tab for detail.

**What good looks like:** The headline charts look as you expect for this audience, with no empty charts.

**What to watch for:** Empty charts (the reports behind them have no data yet) and any chart that has moved since last time.

## What to do about it

Open the report behind a chart to look closer: [[report-sr-06|SR-06]] Interface and integration catalogue, [[report-sr-15|SR-15]] Application interaction matrix, [[report-sr-22|SR-22]] Impact analysis, [[report-vp-02|VP-02]] Application Structure view, [[report-vp-05|VP-05]] Layered view, [[report-vp-11|VP-11]] Application Cooperation view, [[report-vp-13|VP-13]] Implementation and Deployment view, [[report-vp-16|VP-16]] Requirements Realization view, [[report-vp-52|VP-52]] Security requirements view, [[report-vp-57|VP-57]] Agile backlog view, [[report-vp-58|VP-58]] Building blocks view, [[report-tc-04|TC-04]] Requirements catalogue, [[report-dr-01|DR-01]] Dependencies of an entity, [[report-dr-02|DR-02]] Dependency matrix between two types, [[report-dr-04|DR-04]] Dependency counts and hot spots, [[report-gr-03|GR-03]] TOGAF gap matrix.

## What it needs

The data each gathered report needs.

## What it cannot tell you

Anything the gathered reports do not show.

## Where to find it

Open a model, **Reports › Reports**, and choose **Solution architect dashboard**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
