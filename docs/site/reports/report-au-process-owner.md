---
title: AU-process_owner Process owner dashboard
summary: The headline view of every report a process owner usually wants, on one page.
group: Audience
roles: user
---

## What it shows

**What it gathers:** [[report-sr-05|SR-05 Business process catalogue]], [[report-sr-10|SR-10 Application against process]], [[report-sr-13|SR-13 Process against role]], [[report-vp-08|VP-08 Application Usage view]], [[report-vp-10|VP-10 Process Cooperation view]], [[report-vp-12|VP-12 Service Realization view]], [[report-vp-30|VP-30 Business Service/Function catalog view]], [[report-vp-33|VP-33 Value Stream Stages catalog view]], [[report-vp-35|VP-35 Process/Event/Control/Product catalog view]], [[report-vp-44|VP-44 Event diagram view]], [[report-tc-09|TC-09 Role catalogue]], [[report-tm-02|TM-02 Actor and role matrix]], [[report-tm-06|TM-06 Data entity and business function matrix]], [[report-tm-12|TM-12 Service and process matrix]].

**On its dashboard:**

- **SR-05 Business process catalogue: summary**: a summary table, rows by level, columns by entity type, counting the entities in each cell.
- **SR-10 Application against process**: a summary table, rows by a name, columns by b name, counting the entities in each cell.
- **SR-13 Process against role**: a summary table, rows by a name, columns by b name, counting the entities in each cell.
- **VP-08 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-10 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-12 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-30 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-33 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-35 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **VP-44 Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **TC-09 Role catalogue**: a list, one row each, with role, description, filled by, performs, uses, open.
- **TM-02 Actor and role matrix**: a summary table, rows by a type, a name, columns by b name, counting the entities in each cell.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| role | role |
| description | its description |
| filled by | filled by |
| performs | performs |
| uses | uses |
| open | Open: go to it in EA Explorer |

## Why it matters

An audience dashboard gathers, on one page, the headline charts of the reports one kind of person usually needs, so they start from what matters to them instead of browsing the whole catalogue.

**In TOGAF terms:** Stakeholder management: each audience sees the views that address its concerns. See [[ea-explorer-and-togaf]].

## Who it is for

Process owner.

## How to use it

Use it as the starting dashboard for the Process owner dashboard: the reports that matter to this audience, together.

## How to read it

Each chart is described where it comes from; open the full report from the Reports tab for detail.

**What good looks like:** The headline charts look as you expect for this audience, with no empty charts.

**What to watch for:** Empty charts (the reports behind them have no data yet) and any chart that has moved since last time.

## What to do about it

Open the report behind a chart to look closer: [[report-sr-05|SR-05]] Business process catalogue, [[report-sr-10|SR-10]] Application against process, [[report-sr-13|SR-13]] Process against role, [[report-vp-08|VP-08]] Application Usage view, [[report-vp-10|VP-10]] Process Cooperation view, [[report-vp-12|VP-12]] Service Realization view, [[report-vp-30|VP-30]] Business Service/Function catalog view, [[report-vp-33|VP-33]] Value Stream Stages catalog view, [[report-vp-35|VP-35]] Process/Event/Control/Product catalog view, [[report-vp-44|VP-44]] Event diagram view, [[report-tc-09|TC-09]] Role catalogue, [[report-tm-02|TM-02]] Actor and role matrix, [[report-tm-06|TM-06]] Data entity and business function matrix, [[report-tm-12|TM-12]] Service and process matrix.

## What it needs

The data each gathered report needs.

## What it cannot tell you

Anything the gathered reports do not show.

## Where to find it

Open a model, **Reports › Reports**, and choose **Process owner dashboard**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
