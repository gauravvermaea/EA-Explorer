---
title: SR-14 Capability against value stream
summary: Which capabilities enable which value stream stages.
group: Standard
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Capability against value stream**: a summary table, rows by a name, columns by b name, counting the entities in each cell.
- **Capability against value stream: relationships**: a list, one row each, with a type, a name, verb, b type, b name, relationship type, cell.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| a type | a type |
| a name | a name |
| verb | how they relate, in words |
| b type | b type |
| b name | b name |
| relationship type | the relationship type |
| cell | cell |

## Why it matters

The standard reports answer the questions most architecture practices are asked again and again: what we have, what it costs, how it depends on what, and where the risks are. They work on any model built on a metamodel with the matching types and attributes.

**In TOGAF terms:** Architecture views and catalogues that address common stakeholder concerns, in phases B to F. See [[ea-explorer-and-togaf]].

## Who it is for

CEO, COO, Business architect, Product owner.

## How to use it

Use it to see which capabilities enable each stage of a value stream.

## How to read it

A stage with no capability is not supported by the architecture; a capability on many stages is critical to the value delivered.

**What good looks like:** Every value stream stage is enabled by at least one capability.

**What to watch for:** Stages with no capability: the value stream has a gap there.

## What to do about it

Find or add the capability, and check it has applications in [[report-sr-09|SR-09]].

## What it needs

Value streams and their stages, capabilities, and the relationships between them.

## What it cannot tell you

How long a stage takes or what it costs.

## Where to find it

Open a model, **Reports › Reports**, and choose **Capability against value stream**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.sr_matrix`; its dashboard is `eax-sr14`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
