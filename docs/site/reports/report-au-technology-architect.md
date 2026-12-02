---
title: AU-technology_architect Technology architect dashboard
summary: The headline view of every report a technology architect usually wants, on one page.
group: Audience
roles: user
---

## What it shows

**What it gathers:** [[report-sr-03|SR-03 Technology component inventory]], [[report-sr-12|SR-12 Application against technology]], [[report-sr-17|SR-17 Technology lifecycle and end of life]], [[report-vp-04|VP-04 Technology view]], [[report-vp-06|VP-06 Physical view]], [[report-vp-09|VP-09 Technology Usage view]], [[report-vp-13|VP-13 Implementation and Deployment view]], [[report-vp-34|VP-34 Location catalog view]], [[report-tc-05|TC-05 Location catalogue]], [[report-tm-05|TM-05 Location matrix]], [[report-dr-03|DR-03 Impact chain from technology to value stream]], [[report-gr-02|GR-02 Gaps by domain and type]].

**On its dashboard:**

- **SR-03 Technology component inventory: summary**: a summary table, rows by entity type, columns by lifecycle, counting the entities in each cell.
- **SR-12 Application against technology**: a summary table, rows by a name, columns by b name, counting the entities in each cell.
- **SR-17 Technology by end-of-life band**: a summary table, rows by entity type, columns by band, counting the entities in each cell.
- **VP-04 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-06 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-09 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-13 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-34 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **TC-05 What is where**: a summary table, rows by location, columns by item domain, counting the entities in each cell.
- **TM-05 Location matrix**: a summary table, rows by a type, a name, columns by b name, counting the entities in each cell.
- **DR-03 Capabilities and value streams at risk from technology**: a summary table, rows by risk, technology, columns by value stream, counting the entities in each cell.
- **GR-02 Gaps by domain, type and status**: a summary table, rows by gap analysis, domain, entity type name, columns by status, counting the entities in each cell.

## Why it matters

An audience dashboard gathers, on one page, the headline charts of the reports one kind of person usually needs, so they start from what matters to them instead of browsing the whole catalogue.

**In TOGAF terms:** Stakeholder management: each audience sees the views that address its concerns. See [[ea-explorer-and-togaf]].

## Who it is for

Technology architect.

## How to use it

Use it as the starting dashboard for the Technology architect dashboard: the reports that matter to this audience, together.

## How to read it

Each chart is described where it comes from; open the full report from the Reports tab for detail.

**What good looks like:** The headline charts look as you expect for this audience, with no empty charts.

**What to watch for:** Empty charts (the reports behind them have no data yet) and any chart that has moved since last time.

## What to do about it

Open the report behind a chart to look closer: [[report-sr-03|SR-03]] Technology component inventory, [[report-sr-12|SR-12]] Application against technology, [[report-sr-17|SR-17]] Technology lifecycle and end of life, [[report-vp-04|VP-04]] Technology view, [[report-vp-06|VP-06]] Physical view, [[report-vp-09|VP-09]] Technology Usage view, [[report-vp-13|VP-13]] Implementation and Deployment view, [[report-vp-34|VP-34]] Location catalog view, [[report-tc-05|TC-05]] Location catalogue, [[report-tm-05|TM-05]] Location matrix, [[report-dr-03|DR-03]] Impact chain from technology to value stream, [[report-gr-02|GR-02]] Gaps by domain and type.

## What it needs

The data each gathered report needs.

## What it cannot tell you

Anything the gathered reports do not show.

## Where to find it

Open a model, **Reports › Reports**, and choose **Technology architect dashboard**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
