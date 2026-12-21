---
title: SR-20 Cost by capability
summary: Application and technology annual cost rolled up to the capabilities they support. A shared cost is counted in full under every capability it supports, so the capabilities' costs add up to more than the total spend.
group: Standard
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Annual cost by capability**: a bar chart over time, capability along the bottom, by cost of.
- **Cost by capability and item**: a summary table, rows by capability, cost of, item, columns by the model, showing annual cost.

## Why it matters

The standard reports answer the questions most architecture practices are asked again and again: what we have, what it costs, how it depends on what, and where the risks are. They work on any model built on a metamodel with the matching types and attributes.

**In TOGAF terms:** Architecture views and catalogues that address common stakeholder concerns, in phases B to F. See [[ea-explorer-and-togaf]].

## Who it is for

CFO, CEO, CIO.

## How to use it

Use it to see what each capability costs, through the applications and technology that support it.

## How to read it

Costs roll up from applications and technology; a capability with high cost and low maturity or value is a candidate for review. Missing costs make a capability look cheaper than it is. A shared cost (an application or technology supporting several capabilities) is counted in full under each of them, not split: compare capabilities with each other, and do not add them up to get the total spend (owner, 19 Dec 2026).

**What good looks like:** The most expensive capabilities are the most important ones.

**What to watch for:** Large spend on capabilities that matter little; capabilities with no cost because their applications have none.

## What to do about it

Question spend that does not match importance; fill the missing costs.

## What it needs

Applications and technology with annual cost, linked to the capabilities they support.

## What it cannot tell you

Exact allocation: shared costs are counted against every capability they support.

## Where to find it

Open a model, **Reports › Reports**, and choose **Cost by capability**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.sr20_cost_by_capability`; its dashboard is `eax-sr20`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
