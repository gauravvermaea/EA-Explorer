---
title: MO Model overview
summary: How many entities of each type, the models and recent changes (MOD-010).
group: Standard
roles: user, executive, model-admin
---

## What it shows

**On its dashboard:**

- **Entities by domain and type**: a summary table, rows by domain, entity type, columns by the model, showing entities.
- **Models**: a list, one row each, with model kind, version label, industry, owner, lifecycle, is draft, metamodel name, metamodel version, source model, parent model, modified at.
- **Changes in the last 90 days**: a list, one row each, with at, changed by, kind, operation, entity, entity type, label.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| model kind | model kind |
| version label | version label |
| industry | industry |
| owner | who owns it |
| lifecycle | its lifecycle (plan, active, phasing out, retired ...) |
| is draft | is draft |
| metamodel name | metamodel name |
| metamodel version | metamodel version |
| source model | source model |
| parent model | parent model |
| modified at | modified at |
| at | at |
| changed by | changed by |
| kind | kind |
| operation | operation |
| entity | entity |
| entity type | the entity type |
| label | label |

## Why it matters

The standard reports answer the questions most architecture practices are asked again and again: what we have, what it costs, how it depends on what, and where the risks are. They work on any model built on a metamodel with the matching types and attributes.

**In TOGAF terms:** Architecture views and catalogues that address common stakeholder concerns, in phases B to F. See [[ea-explorer-and-togaf]].

## Who it is for

Model owner, Enterprise architect, Architecture board.

## How to use it

Start here to see what a model holds and how actively it is being changed, before opening a specific report.

## How to read it

Large counts show where the model is detailed; types with few or no entities are gaps in coverage. The recent changes show whether the model is being kept up to date: no changes for months usually means stale content.

**What good looks like:** Every type you care about has entities, and the recent changes run up to the last week or two.

**What to watch for:** Types with none or a handful of entities, and a list of recent changes that stops weeks ago.

## What to do about it

Open the thin types with their owners and fill them; ask whoever owns a quiet model whether it is still kept.

## What it needs

Only the model's entities and its change history.

## What it cannot tell you

Whether what is there is right: that is the quality reports ([[report-qr-01|QR-01]] to [[report-qr-04|QR-04]]).

## Where to find it

Open a model, **Reports › Reports**, and choose **Model overview**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.mo_type_counts`; its dashboard is `eax-model-overview`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
