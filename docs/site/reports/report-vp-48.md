---
title: VP-48 Product Lifecycle diagram view
summary: The model through the Product Lifecycle diagram view: the stages of each product's life, from design to withdrawal. As a catalog, a matrix, a network and a heat map. EA Explorer's own view.
group: View
roles: user
---

## What it shows

**Its concerns:** The stages of each product's life, from design to withdrawal. **For:** Product owners, Business Architects. **Purpose:** Designing, deciding.

**Element types shown:** Product, Product Lifecycle Stage.

**Relationships shown:** Composition, Triggering. The heat map colours by **Owner**.

**The TOGAF artifact it supports:** Product Lifecycle diagram.

**Reports that go with it:** [[report-tc-06|TC-06]].

**On its dashboard:**

- **Elements by domain and type**: a summary table, rows by domain, entity type, columns by lifecycle, counting the entities in each cell.
- **Heat map: elements coloured by an attribute**: a summary table, rows by entity type, name, columns by value, counting the entities in each cell.
- **Network**: a network, from source name to target name.
- **Matrix: source against target**: a summary table, rows by source type, source name, columns by target name, counting the entities in each cell.
- **Catalog**: a list, one row each, with domain, entity type, display id, name, description, owner, lifecycle, criticality, maturity, data classification, priority, architecture state, parent, open.
- **Relationships**: a list, one row each, with source type, source name, verb, target type, target name, relationship type, allowed.

**The columns of its lists:**

| Column | What it holds |
| --- | --- |
| domain | its ArchiMate domain (business, application, technology ...) |
| entity type | the entity type |
| display id | its id in EA Explorer |
| name | its name |
| description | its description |
| owner | who owns it |
| lifecycle | its lifecycle (plan, active, phasing out, retired ...) |
| criticality | how critical it is to the business |
| maturity | its maturity |
| data classification | its classification (public, internal, confidential, restricted) |
| priority | its priority |
| architecture state | baseline, transition or target |
| parent | the element above it |
| open | Open: go to it in EA Explorer |
| source type | the type it starts from |
| source name | where a link starts |
| verb | how they relate, in words |
| target type | the type it ends at |
| target name | where a link ends |
| relationship type | the relationship type |
| allowed | whether the metamodel allows it |

## Why it matters

Views from the ArchiMate 4 Specification each serve a set of stakeholders and concerns, by showing only the element and relationship types that matter to them. EA Explorer shows each one from your model as a catalogue, a matrix, a network and a heat map.

**In TOGAF terms:** An architecture view, addressing stakeholders' concerns; it usually supports the TOGAF artifact named below. See [[ea-explorer-and-togaf]].

## Who it is for

Product owner, Business architect.

## How to use it

Use it to look at the model the way the Product Lifecycle diagram view's stakeholders need: only the element and relationship types that matter to their concerns.

## How to read it

The catalog lists the elements, the relationships table shows how they connect, and the heat map colours elements by the view's attribute. Missing elements of a type mean that part is not modelled yet.

**What good looks like:** Every element type the view shows (Product, Product Lifecycle Stage) has entities, related as the view expects, and Owner is filled.

**What to watch for:** Types with no entities (that part is not modelled), elements with no relationships, and blanks in Owner on the heat map.

## What to do about it

Fill the missing parts with their owners, then show the view to the people it is for: Product owners, Business Architects.

## What it needs

Entities of Product, Product Lifecycle Stage, their relationships, and Owner.

## What it cannot tell you

Anything outside its types: it shows one concern at a time, by design.

## Where to find it

Open a model, **Reports › Reports**, and choose **Product Lifecycle diagram view**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.vp_elements`; its dashboard is `eax-vp48`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
