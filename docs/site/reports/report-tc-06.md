---
title: TC-06 Product and service catalogue
summary: Products, the services they bundle and the business objects they carry.
group: TOGAF catalogue
roles: user, executive
---

## What it shows

**On its dashboard:**

- **Products and what they bundle**: a treemap, boxes by product, part type, part, sized by count.
- **Product and service catalogue**: a list, one row each, with product, lifecycle, owner, part type, part, relationship type, open.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| product | product |
| lifecycle | its lifecycle (plan, active, phasing out, retired ...) |
| owner | who owns it |
| part type | part type |
| part | part |
| relationship type | the relationship type |
| open | Open: go to it in EA Explorer |

## Why it matters

A catalogue, in the TOGAF Standard's content framework, is a structured list of one kind of building block with its key attributes: the reference others check against. This one belongs to the ADM phase shown above.

**In TOGAF terms:** A catalogue of the TOGAF content framework (phase: B: business). See [[ea-explorer-and-togaf]].

## Who it is for

Product owner, Business unit head, Business architect.

## How to use it

Use it as the TOGAF product and service catalogue: the list to review with its owners and keep current, filtered by model.

## How to read it

Each row is one item with its key attributes; blanks are data to complete. Open goes to the item in EA Explorer.

**What good looks like:** Each product lists its services and the business objects it carries.

**What to watch for:** Products with no services.

## What to do about it

Complete the product structure with the product owners.

## What it needs

Products, services and business objects, related.

## What it cannot tell you

Revenue or customers.

## Where to find it

Open a model, **Reports › Reports**, and choose **Product and service catalogue**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.tc_products`; its dashboard is `eax-tc06`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
