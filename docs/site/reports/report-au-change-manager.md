---
title: AU-change_manager Change manager dashboard
summary: The headline view of every report a change manager usually wants, on one page.
group: Audience
roles: user
---

## What it shows

**What it gathers:** [[report-sr-07|SR-07 Stakeholder and actor catalogue]], [[report-sr-22|SR-22 Impact analysis]], [[report-vp-23|VP-23 Project view]], [[report-vp-25|VP-25 Implementation and Migration view]], [[report-tc-02|TC-02 Stakeholder catalogue]], [[report-tc-08|TC-08 Work package and roadmap catalogue]], [[report-tm-10|TM-10 Stakeholder and concern matrix]], [[report-dr-01|DR-01 Dependencies of an entity]], [[report-gr-01|GR-01 Gap analyses]], [[report-gr-04|GR-04 Gap resolutions and work packages]].

**On its dashboard:**

- **SR-07 Stakeholder and actor catalogue: summary**: a summary table, rows by entity type, columns by domain, counting the entities in each cell.
- **SR-22 Dependants by type and steps away**: a summary table, rows by dependant type, columns by depth, counting the entities in each cell.
- **VP-23 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-25 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **TC-02 Stakeholders and their concerns**: a summary table, rows by stakeholder, columns by concern type, counting the entities in each cell.
- **TC-08 Work by status and start year**: a summary table, rows by entity type, schedule status, columns by start year, counting the entities in each cell.
- **TM-10 Stakeholder and concern matrix**: a summary table, rows by a type, a name, columns by b name, counting the entities in each cell.
- **DR-01 Upstream and downstream by type and steps away**: a summary table, rows by direction, entity type, columns by depth, counting the entities in each cell.
- **GR-01 Gaps by analysis**: a bar chart over time, gap analysis along the bottom, by status.
- **GR-04 Gaps by resolution**: a summary table, rows by gap analysis, status, columns by resolution, counting the entities in each cell.

## Why it matters

An audience dashboard gathers, on one page, the headline charts of the reports one kind of person usually needs, so they start from what matters to them instead of browsing the whole catalogue.

**In TOGAF terms:** Stakeholder management: each audience sees the views that address its concerns. See [[ea-explorer-and-togaf]].

## Who it is for

Change manager.

## How to use it

Use it as the starting dashboard for the Change manager dashboard: the reports that matter to this audience, together.

## How to read it

Each chart is described where it comes from; open the full report from the Reports tab for detail.

**What good looks like:** The headline charts look as you expect for this audience, with no empty charts.

**What to watch for:** Empty charts (the reports behind them have no data yet) and any chart that has moved since last time.

## What to do about it

Open the report behind a chart to look closer: [[report-sr-07|SR-07]] Stakeholder and actor catalogue, [[report-sr-22|SR-22]] Impact analysis, [[report-vp-23|VP-23]] Project view, [[report-vp-25|VP-25]] Implementation and Migration view, [[report-tc-02|TC-02]] Stakeholder catalogue, [[report-tc-08|TC-08]] Work package and roadmap catalogue, [[report-tm-10|TM-10]] Stakeholder and concern matrix, [[report-dr-01|DR-01]] Dependencies of an entity, [[report-gr-01|GR-01]] Gap analyses, [[report-gr-04|GR-04]] Gap resolutions and work packages.

## What it needs

The data each gathered report needs.

## What it cannot tell you

Anything the gathered reports do not show.

## Where to find it

Open a model, **Reports › Reports**, and choose **Change manager dashboard**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
