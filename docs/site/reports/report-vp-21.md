---
title: VP-21 Outcome Realization view
summary: The model through the Outcome Realization view: how capabilities, value streams, resources and the core elements produce the outcomes and value the business wants. As a catalog, a matrix, a network and a heat map.
group: View
roles: user, executive
---

## What it shows

From the ArchiMate 4 Specification, Appendix C (The Open Group).

**Its concerns:** How capabilities, value streams, resources and the core elements produce the outcomes and value the business wants. **For:** Business Managers, Enterprise and Business Architects. **Purpose:** Designing, deciding.

**Element types shown:** Capability, Value Stream, Resource, Outcome, Value, Meaning, Business Actor, Role, Collaboration, Business Interface, Application Component, Application Interface, Node, Device, System Software, Technology Interface, Communication Network, Path, Equipment, Facility, Distribution Network, Service, Process, Function, Event, Business Object, Data Object, Artifact, Material, Product, Value Stream Stage, Grouping.

**Relationships shown:** Composition, Aggregation, Assignment, Realization, Serving, Access, Influence, Association, Triggering, Flow, Specialization. The heat map colours by **Maturity**.

**The TOGAF artifact it supports:** Goal/Outcome/Service diagram.

**Reports that go with it:** [[report-tc-03|TC-03]], [[report-sr-08|SR-08]].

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

CEO, Enterprise architect, Portfolio manager.

## How to use it

Use it to look at the model the way the Outcome Realization view's stakeholders need: only the element and relationship types that matter to their concerns.

## How to read it

The catalog lists the elements, the relationships table shows how they connect, and the heat map colours elements by the view's attribute. Missing elements of a type mean that part is not modelled yet.

**What good looks like:** Every element type the view shows (Capability, Value Stream, Resource, Outcome, Value, Meaning, Business Actor, Role, Collaboration, Business Interface, Application Component, Application Interface, Node, Device, System Software, Technology Interface, Communication Network, Path, Equipment, Facility, Distribution Network, Service, Process, Function, Event, Business Object, Data Object, Artifact, Material, Product, Value Stream Stage, Grouping) has entities, related as the view expects, and Maturity is filled.

**What to watch for:** Types with no entities (that part is not modelled), elements with no relationships, and blanks in Maturity on the heat map.

## What to do about it

Fill the missing parts with their owners, then show the view to the people it is for: Business Managers, Enterprise and Business Architects.

## What it needs

Entities of Capability, Value Stream, Resource, Outcome, Value, Meaning, Business Actor, Role, Collaboration, Business Interface, Application Component, Application Interface, Node, Device, System Software, Technology Interface, Communication Network, Path, Equipment, Facility, Distribution Network, Service, Process, Function, Event, Business Object, Data Object, Artifact, Material, Product, Value Stream Stage, Grouping, their relationships, and Maturity.

## What it cannot tell you

Anything outside its types: it shows one concern at a time, by design.

## Where to find it

Open a model, **Reports › Reports**, and choose **Outcome Realization view**; it opens its dashboard for that model. Every chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in the model's OData feed for your own tools ([[odata-feeds]]).

For developers and report builders: it reads `rpt.vp_elements`; its dashboard is `eax-vp21`.

## Related

- [[views-and-reports]]
- [[open-a-standard-report]]
- [[build-your-own-report]]
