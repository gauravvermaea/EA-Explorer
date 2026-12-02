---
title: "The Architect's Bible, Part 1: In a project"
summary: The practising architect's work in a project, ordered as the work is done: setting the project up, then each phase of the TOGAF ADM taught in our own words and then done on screen, with every screen an architect uses.
new: written for the printed guides (R18, owner, 2 Dec 2026, 15:38: "build it like we had earlier thought"; screens part of the documentation, not an appendix)
---

## About the Architect's Bible

The Architect's Bible is the practising architect's book. It follows the work as it is done, teaches the method behind each step, and shows every screen an architect uses where the work needs it. It comes in four parts, each its own printed guide:

| Part | What it covers |
| --- | --- |
| **1. In a project** (this part) | Setting a project up, then each phase of the TOGAF Architecture Development Method (ADM) and Requirements Management: what the phase is for, then how it is done on screen |
| **2. In a model** | Finding, changing and committing content; the metamodel; views and drawing; versions and tags; quality; reports; bringing data in and out; journeys and canvases |
| **3. The library, reference models and your AI** | Starting from what exists; copying or referring; industry packs; comparing; giving back; and working with your own AI assistant |
| **4. Worked examples** | Fynbos Mutual's digital transformation followed from the first click to sign-off; Ridgeview City Council and Karoo Re only where they differ |

**How each chapter is laid out.** First the method, in our own words: what the TOGAF Standard asks at that point and why. Then how it is done in EA Explorer: the screen, its tabs and what each is for. Then who may do it, and what good looks like. Then the screens themselves: each How do I page for the chapter, with its picture, its steps and every field and button on it.

**The TOGAF Standard.** EA Explorer follows the TOGAF Standard, 10th Edition, and the TOGAF Series Guides. This book explains them in our own words; it does not reproduce them. The Standard and the guides are The Open Group's, read online at pubs.opengroup.org and downloaded (with a free account) from www.opengroup.org/library. EA Explorer's **Reference library** lists each guide it follows, its document number and where it is used.

**Three other books** go deeper on parts of the work: *The project types guide*, *Scenario planning and Monte Carlo with your AI*, and *Discovery with your AI*. This book points to them rather than repeating them.

## Who does what in a project

Architecture work is done by people in roles. EA Explorer has two kinds: **global roles**, given in the sign-in service (Keycloak) and the role mapping, and **roles on a project or a model**, given in EA Explorer itself. One person may hold different roles on different projects and models.

| Role | Kind | What it may do in a project |
| --- | --- | --- |
| **Project Admin** | Project | Everything on the project: its setup, people, models, template, phases, finishing it |
| **Project Sub Admin** | Project | Day-to-day setup: people, documents, phases; not deleting or finishing the project |
| **Lead Architect** | Project | Leads the architecture work: phases and steps, deliverables, sign-off requests, the governance log, the plan |
| **Architect** | Project and model | Does the work: documents, stakeholders, key questions, requirements, gaps, records; changes content in the project's models |
| **Sponsor** | Project | Approves the charter; usually signs off the vision and the final architecture |
| **Sign-off people** | Project | Approve deliverables and decisions, with the quorum the project sets |
| **Architecture Board** | Organisation | Accepts decision records and dispensations in the organisation's Governance Log, and the project's where the project says so |
| **Report Viewer** | Model | Reads the models and reports; changes nothing |

A Super Admin can do everything; Model Creators may create models. The TOGAF architect roles (enterprise, segment, solution and the rest) are recorded on each person's **My profile** with a skill level from 1 (Background) to 4 (Expert), and the Skills repository finds people by skill when a project is staffed.

The rule of thumb for the whole book: **the reasons live in the project, the facts live in the model.** Why a platform is replaced is in the project's charter, requirements and decisions. The platform, what it serves and what replaces it are in the models. Keep the two apart and both stay useful long after the project has finished.

## Finding your way around a project

**Architecture work › Projects** lists the projects you have a role on; **Work** shows your projects and models with what needs you, pinned ones first. A project's page has its tabs in six groups:

| Group | Tabs | What they hold |
| --- | --- | --- |
| **Overview** | Home, Charter, Project plan, Calendar, Tasks | The project at a glance, its purpose, plan, dates and work |
| **Plan** | Phases (All phases, Steps), Key questions, Principles, Standards, Sprints (Agile projects) | The ADM cycle and what governs the work |
| **Business** | Stakeholders, Organisation, Business artifacts, Business model canvas, Customer journeys, Business views | The people and the business architecture |
| **Architecture** | Models, Gaps and comparison, Scenarios, Scenario planning, Monte Carlo, Model reports | The architecture content, its comparisons and its studies |
| **Governance** | Governance log, Sign-off, Content framework, Discussions | Decisions, dispensations, approvals and the deliverables by TOGAF area |
| **Documents** | Documents, Deliverables and artifacts, Enterprise Repository (Project Scope), Other views and documents, Sheets, Library, Project report | Everything written, filed and produced |

**Home** is the place to start each day: the current phase, progress, what is waiting for you, and recent activity. Press **?** on any screen for its help; press **/** or **Ctrl+K** to jump to anything.

## Starting a project

### What the method asks

Before the ADM starts, someone must say what the work is for. The TOGAF Standard calls the formal request a **Request for Architecture Work**: the sponsor, the problem, the constraints, the budget and the time. The architecture team answers with an agreed scope and approach, later written up as the **Statement of Architecture Work** in Phase A. Work started without that agreement drifts.

### How it is done in EA Explorer

**+ New project** starts the guided wizard. Its steps, in order:

1. **Basics**: the name, purpose and description.
2. **Template**: the kind of project (see *The project types guide*), which chooses the models by role, the phases and steps, the views and the starting stakeholders. Or a blank project.
3. **Sponsor**: the person who sponsors the work and approves the charter.
4. **Charter**: the scope, goals, outcomes and sponsor, filled now or later.
5. **Goals and outcomes**: what the project aims for and how success is judged (skipped by templates that change nothing).
6. **Scope**: breadth (which parts of the enterprise), depth (how much detail), time (the period the architecture covers) and what is out of scope.
7. **Models**: the models the project uses and the role of each, and how each starts (existing, child, copy or empty). Then the **primary working model**: the model most work happens in.
8. **Stakeholders**: the template's list, to change; their position and concerns can follow later.
9. **Key questions** and **Views**: the questions the project must answer and the views that answer them.
10. **Principles**: from the organisation's library, plus the project's own.
11. **Phase by phase**: the ADM phases and steps the project runs; steps that do not apply are removed with a reason; your own steps added.
12. **Reference** and **Template libraries**: reference material and template libraries the project uses.
13. **People and sign-off**: who works on the project, in which role, and who signs off, with the quorum.
14. **Notes and files**, then **Review**: check everything; go back to change; finish.

The project then appears with its repository folders made, its stakeholders, its phases and its models in their roles. A project can also be **derived** from another (a copy of its setup), started from a template the organisation saved, or based on chosen models at a chosen tag (**Base**).

### Who may do it

Project Admins (and Super Admins) create projects; anyone may ask for one through the Service desk.

### Good practice

- **Decide the target model's start on day one.** A target that starts as a **child** of the current state can be merged back when the work is done; a separate copy cannot.
- **Name the primary working model.** Views, reports and the roadmap default to it.
- **Remove steps that do not apply, with a reason.** The reason is the record that it was considered, not forgotten.
- **Keep the scope in the model's terms**: the capabilities, organisation units and domains it covers. Scope written only in prose cannot be checked.

### The screens

Start a project from a template; start a blank project; derive a new project; choose a project's base; add models to a project; set the project's scope; edit a project.

## The charter, scope and plan

### What the method asks

The charter turns a request into an agreement: what question the work answers, for whom, within what limits, and how success will be known. In TOGAF terms most of this is the core of the Statement of Architecture Work. The TOGAF Series Guide on **Architecture Project Management** adds the plan: phases with dates, milestones, who is responsible, accountable, consulted and informed (RACI), the approval gates, and regular status reports.

### How it is done in EA Explorer

The **Charter** tab holds the purpose, scope, goals and outcomes, sponsor and stakeholders. The sponsor **approves the charter** to start the work; from then on it is the test for every request to add work.

The **Project plan** tab holds:

- a start and end for each phase (a phase past its end and not complete shows late);
- milestones, ticked when done (late ones marked);
- the RACI, if the project records it (chosen at setup), for each phase, deliverable or step;
- the approval gates the architect chooses;
- status reports, with a summary and next steps;
- the roadmap of the primary working model, for the period chosen.

The **Calendar** holds meetings, reviews, gates and deadlines, and can be subscribed to from your own calendar. **Tasks** holds the project's work with owners, status and dates, shown as a list or a board.

### Who may do it

Architects and Lead Architects write the charter; the sponsor approves it; Lead Architects and Project Admins keep the plan.

### Good practice

- **One question, written so the answer is a decision.** "Understand the application landscape" is not a question; "Which applications should we retire by 2028, and in what order?" is.
- **Outcomes that can be measured**, each with how and by whom.
- **Short beats long.** A charter is read by busy people; two pages that are clear are worth twenty that are complete.
- **Report status on a rhythm** the sponsor expects, even when nothing has changed.

### The screens

Write the project charter; approve a project charter; add a task; set task statuses; add a calendar event; subscribe to a project calendar.

## Stakeholders, concerns and key questions

### What the method asks

Architecture is done for people, and different people care about different things. The TOGAF Standard asks the architect to identify the **stakeholders**, understand their **concerns**, and choose **viewpoints** that address those concerns, so that each view of the architecture answers someone's real question. It suggests placing stakeholders by their power and interest, to decide how closely to manage each.

### How it is done in EA Explorer

The **Stakeholders** tab lists the project's stakeholders. Each has four tabs:

- **Who**: name, role, organisation and contact.
- **Position**: power and interest (high, medium or low) and attitude; the stakeholder map places them in the four quadrants (manage closely, keep satisfied, keep informed, monitor).
- **Concerns**: what they care about, in their words, each linked to the views that answer it.
- **Engagement**: how often and how the project keeps in touch, who keeps in touch, and the next contact.

**Key questions** turn concerns into questions the project must answer: who asks each, the views that answer it, and the answer when decided. **Discussions** keeps notes of meetings with stakeholders: when, who, and what was agreed. **Organisation** holds the organisation units and people relevant to the project, linked to the stakeholders.

### The thread that makes architecture useful

*A stakeholder has a concern; the concern becomes a key question; the key question is answered by a view of the model; the view is evidence for a deliverable.* When anyone asks why a deliverable exists, the thread is the answer. When a stakeholder has a concern no view answers, the thread shows the gap.

### Who may do it

Architects and Lead Architects.

### Good practice

- **Use the stakeholders' own words** for their concerns. "Will brokers lose business?" is a concern; "channel conflict" is the architect's label for it.
- **Revisit positions** at each phase: interest rises as decisions near.
- **Record discussions the same day.** What was agreed is the first thing forgotten.

### The screens

Add a stakeholder; map stakeholders; add key questions; answer a key question; see the project's organisation.

## Principles and standards

### What the method asks

**Principles** are the enduring rules the organisation decides in advance, so that each decision does not start from nothing: each with a statement, a rationale (why it matters) and implications (what following it means). **Standards** are the specific technologies, formats and practices the organisation has agreed to use. Both are set in the Preliminary phase and used in every phase after it: to choose between options, and to check that what is built is what was agreed.

### How it is done in EA Explorer

The organisation's principles live in the **Organisation base** and are shown under **Repository › Principles** as cards grouped by area (Business, Security, Data, Application, Technology and so on). A Super Admin sets each one **enforced** (it comes to every project and cannot be removed there; departing from it needs a dispensation) or **optional** (it comes to every new project, which may take it out). A principle may **refine** another.

In a project, the **Principles** tab lists what the project follows. **+ Add a principle** takes one from the library or adds the project's own. The **Standards** tab does the same for standards.

### Who may do it

Super Admins set the organisation's principles; Architects and Lead Architects add the project's.

### Good practice

- **Few, and used.** Ten principles that are cited in decisions are worth more than fifty no one reads.
- **Cite them.** Every decision record names the principles it rests on; every compliance review checks against them.
- **A departure is a dispensation**, recorded with an end date, not a quiet exception.

### The screens

Add a principle to a project; refine a principle; the principles library; add a standard.

## The ADM cycle, phases and steps

### What the method asks

The **Architecture Development Method** is the TOGAF Standard's cycle for architecture work: a Preliminary phase, then phases A to H around a centre of Requirements Management. It is not a waterfall. The Standard expects iteration: around the whole cycle, between adjacent phases (for example B, C and D together), and within a phase. It also expects the method to be **tailored**: the phases, steps and outputs chosen to fit the work.

### How it is done in EA Explorer

The **Phases** tab shows the project's phases. **All phases** lists every phase with its steps and deliverables; open a phase to see its **Steps**, tick them as they are done, and add your own. A step can be **repeated** for another iteration. The template chose which phases are on; **Choose the ADM cycle** changes them, and **Tailor the ADM steps** removes steps that do not apply (with a reason) or adds the project's own.

Each phase also carries the **documents** expected there (in the project's repository, filed by phase) and the **deliverables** to be approved.

### Who may do it

Lead Architects and Project Admins change the cycle; Architects tick steps and do the work.

### Good practice

- **Treat the phases as a checklist, not a timetable.** Go back when you learn something.
- **Iterate B, C and D together** when the domains depend on each other; most do.
- **A step removed with a reason is a decision**; a step simply skipped is a risk.

### The screens

Follow the ADM phases; choose the ADM cycle; tailor the ADM steps; repeat a step; see the content framework.

## The Preliminary phase

### What the method asks

The Preliminary phase prepares the organisation to do architecture: what architecture means here, who does it, how it is governed, which framework is used and how it is tailored, which principles apply, and what tools and repository hold the work. It is done once for the practice and revisited when the practice changes, and lightly at the start of a project to confirm what applies.

The outputs are the **Organisational Model for Enterprise Architecture** (scope, roles, governance, budget), the **Tailored Architecture Framework**, the **Architecture Principles**, and the **Architecture Repository** set up.

### How it is done in EA Explorer

Much of the Preliminary work lives in the organisation, not the project:

- **Repository › Principles**: the organisation's principles.
- **Repository**: the architecture repository's areas: architecture capability, landscape, standards, reference library and governance.
- **Governance › Governance log**: the organisation's own decision records and dispensations.
- **The Architecture Board**: its members, meetings and reviews.
- **Maturity**: assessments of the practice, scored 0 to 5 per area, with evidence EA Explorer measures itself.
- **The Skills repository** and **My profile**: the TOGAF roles and skill levels of each architect.

In a project, the Preliminary phase's steps confirm which principles, standards and governance apply, and record any tailoring. The **Establish or evolve the EA capability** project type runs Preliminary in full, for building or improving the practice itself.

### Who may do it

Super Admins and the Architecture Board for the organisation; Lead Architects for a project.

### Good practice

- **Do it lightly but do it.** Even a small project should confirm in a page which principles and standards apply and who signs off.
- **Measure the practice** with a maturity assessment once a year, and act on the lowest area.

### The screens

Use the architecture repository; see the architecture board; assess EA capability maturity; see the skills repository; change your profile and skills.

## Phase A: Architecture Vision

### What the method asks

Phase A sets the scope and the ambition, and gets agreement to proceed. The architect identifies the stakeholders and their concerns, confirms the business goals and drivers, sets the scope, describes the baseline and the target at a high level (enough to show the value and the size of the change), identifies risks, and agrees the approach. The outputs are the **Architecture Vision**, the **Statement of Architecture Work** (approved), the stakeholder map and the communications plan. The TOGAF Series Guides on **business models**, **business capabilities** and **value streams** suggest the first, high-level cut of each here, detailed in Phase B.

### How it is done in EA Explorer

- **Charter** and **Goals and outcomes**: the drivers, goals and how success will be measured.
- **Stakeholders**, **Key questions** and **Discussions**: the stakeholder map and concerns (previous chapter).
- **Business model canvas**: the business model as is and to be.
- **Business artifacts**: the high-level capability map, value streams, information map and organisation map, each filled from the model and kept linked to it.
- **Business scenarios** in Requirements Management: the problem, the environment, the actors, the objectives and the measures of success, as a document or a pointer to a model element.
- **Documents**: the Architecture Vision and the Statement of Architecture Work, started from their templates in the Phase A folder.
- **Sign-off**: the Statement of Architecture Work sent for approval.

### Who may do it

Architects write; the Lead Architect sends for sign-off; the sponsor and sign-off people approve.

### Good practice

- **Enough to decide, no more.** The vision should let the sponsor say yes or no; detail belongs to B, C and D.
- **Show the value** in the stakeholders' terms: customers served faster, cost avoided, risk reduced.
- **Name the risks early**, with who owns each.

### The screens

Fill in the business model canvas; see the business view; compare business scenarios; add a document from a template; open a deliverable; approve a deliverable.

## Phase B: Business Architecture

### What the method asks

Phase B describes how the business works today and must work in the target, and the gaps between. It covers the organisation (units, actors, roles), capabilities (what the business can do), value streams (how it delivers value to a stakeholder), processes, business services and functions, information concepts, and the locations where it works. The TOGAF Series Guides give each its method: **business capabilities** (a map, levelled, with maturity and importance), **value streams** (stages, each enabled by capabilities), **organisation mapping** and **information mapping**, **business scenarios** to bring out requirements, and **customer journeys** where the customer's experience drives the change.

### How it is done in EA Explorer

The content lives in the project's models (Part 2 shows how to change it); the project holds the work around it:

- **Business artifacts**: the capability map, value stream definitions, organisation map and information map, each filled from the model and kept linked; ready ones can be sent for sign-off.
- **Business views**: ready-made business views drawn from the model each time (value stream maps, capability maps and more).
- **Customer journeys**: a person's journey, stage by stage, with what they do, where they meet the organisation, what hurts, the moments that matter, the opportunities, and how they feel at each step (from -2 to +2, drawn as a curve). Each part can be linked to the model.
- **Business model canvas**: the nine boxes, linked to entities.
- **Surveys**: the ready-made business capability assessment collects maturity and importance from the people who know.
- **Reference models**: an industry reference model, the Government Reference Model or the Digital Business Reference Model, joined as a reference and used to place the organisation (Part 3).

### Who may do it

Architects; domain experts answer surveys; the Lead Architect sends artifacts for sign-off.

### Good practice

- **Capabilities are stable; organisations change.** Build the map on what the business does, not on who does it today.
- **Record maturity and importance on every capability** in both the current and target models: the heat map then shows where the gaps that matter are.
- **Journeys find requirements.** Each pain point is a requirement waiting to be written.

### The screens

Map a customer journey; colour a view as a heat map; design a survey; send a survey; read survey results; use AI for surveys.

## Phase C: Information Systems Architectures

### What the method asks

Phase C describes the **data** and the **applications** the business needs: the data entities, their owners, their classification and where each is mastered; the applications, what they do, what data they hold and how they work together. The TOGAF Standard allows the two to be done in either order or together. The Series Guides on **information architecture** (master data, metadata, business intelligence and analytics) give the data side its method; the **Data architecture and governance** project type follows them.

### How it is done in EA Explorer

- The project's **models** hold the data entities and applications, with their attributes (owner, lifecycle, cost, functional and technical fit, TIME, classification) and relationships.
- **Standard views** show the application structure, application cooperation, application usage, the information structure and the data views.
- **Reports** read them: the application portfolio, the TIME quadrant, cost by capability, single points of failure, duplicate candidates, data ownership and quality.
- **Compare** shows what changes between current and target.
- **Impact** shows what depends on an element before it is changed.

### Who may do it

Architects; Committers review and commit on models that need review.

### Good practice

- **Every application an owner; every master entity a system of record.** These two facts answer more questions than any diagram.
- **Fill functional fit, technical fit and TIME** before rationalising.
- **Look at impact before retiring anything.**

### The screens

Open a standard view; open a standard report; see the impact of a change; compare two models.

## Phase D: Technology Architecture

### What the method asks

Phase D describes the technology the applications run on: platforms, infrastructure, networks, locations and the technology standards, today and in the target. Its questions are about lifecycle (what is reaching end of support), resilience (what has no fallback), cost and standardisation.

### How it is done in EA Explorer

- The models hold the technology elements: nodes, devices, system software, technology services, networks and their relationships to the applications.
- **Standard views**: Technology, Technology Usage, Physical, Implementation and Deployment.
- **Reports**: the technology lifecycle, obsolescence risk, single points of failure and standards compliance.
- **Standards** on the project list the technology standards that apply.

### Who may do it

Architects; infrastructure and operations experts supply the facts, often through import sources (*Discovery with your AI*).

### Good practice

- **Lifecycle dates on every technology element.** Without them, the obsolescence report is empty and the roadmap is blind.
- **Bring data in** from the CMDB rather than typing it.

### The screens

Load data from Excel; bring data in with the guide; set up a delivery source.

## Phase E: Opportunities and Solutions

### What the method asks

Phase E turns the gaps found in B, C and D into a set of changes that can be delivered. The architect consolidates the gaps, groups them into **work packages**, identifies dependencies, decides how each is delivered (build, buy, reuse), chooses the **building blocks**, and outlines the **transition architectures**: the stable intermediate states the business will live in on the way to the target. The Series Guide on **selecting building blocks** gives a method for the choice.

### How it is done in EA Explorer

- **Gaps and comparison**: **+ New gap analysis** compares baseline and target; each gap lists what is added, changed and retired; **each gap can become a work package**.
- **Scenarios** and **Scenario planning**: where the way forward is open, options compared before the choice (*Scenario planning and Monte Carlo with your AI*).
- **Building blocks**: chosen in E and F with their own steps, document types and the Building Block attribute; view VP-58 shows them.
- **Transition states**: models in the role Transition, one per plateau.

### Who may do it

Architects and Lead Architects.

### Good practice

- **Work packages a delivery team would recognise.** A work package no one can estimate is too big or too vague.
- **Transitions the business will actually operate.** A plateau that exists only on paper is not worth modelling.
- **Record the build-or-buy decision** as a decision record, with the options considered.

### The screens

Make a gap analysis; make a work package from a gap; run a gap analysis between models; compare business scenarios.

## Phase F: Migration Planning

### What the method asks

Phase F turns the work packages and transitions into a plan: in what order, when, at what cost and with what value. The architect confirms dependencies, estimates cost and benefit, assesses risk, and agrees the **Implementation and Migration Plan** and the final **Architecture Roadmap** with those who will deliver it.

### How it is done in EA Explorer

- **Make a migration plan** from the gaps and work packages: the order, the dates and the transitions.
- **The roadmap** on the Project plan tab, from the primary working model's work packages and plateaus.
- **Monte Carlo**: a roadmap study gives the chance of reaching each date, and a business case study the chance the value is positive (*Scenario planning and Monte Carlo with your AI*).
- **Standard views**: Migration, Implementation and Migration.

### Who may do it

Lead Architects with the programme or portfolio office.

### Good practice

- **Commit to a confidence, not a date.** "80% likely by March" is a plan; "March" is a hope.
- **Value first.** Order work packages so that value arrives early, within the dependencies.

### The screens

Make a migration plan; plan a migration from gaps; make a tracking sheet.

## Phase G: Implementation Governance

### What the method asks

Phase G makes sure what is built is what was designed. The architecture team agrees an **Architecture Contract** with each delivery project, reviews their designs for **compliance** with the architecture, principles and standards, and handles departures: accepted with a **dispensation** that has an end date, or corrected.

### How it is done in EA Explorer

- **Run a compliance review** against the principles and standards; the result is kept in the governance log.
- **The Governance log**: decision records (ADRs) and dispensations, each numbered per year (ADR-2026-001, DISP-2026-001), linked to the project, its phase, principles and standards, requirements and the affected elements.
- **Dispensations end**: a review or expiry date is required; on the end date the owner, the sponsor, the project's admins and Lead Architects and the Architecture Board are told, and the dispensation expires by itself. Those ending within 30 days show on the governance dashboard.
- **An element's page** shows the decisions and dispensations linked to it.
- **Sign-off**: deliverables and decisions waiting for approval, approved or rejected with evidence; a **sign-off link** can be sent to someone without a role.

### Who may do it

Architects log records; the Architecture Board or the project's sign-off people accept them.

### Good practice

- **Record decisions when they are made.** A decision written months later is a story, not a record.
- **Every dispensation has an end** and an owner.

### The screens

Run a compliance review; log a governance record; read the governance log; accept a record as the board; record a sign-off; send a sign-off link; see what waits for your approval.

## Phase H: Architecture Change Management

### What the method asks

Phase H watches for change after the architecture is delivered: new business needs, new technology, lessons from delivery. Each change is assessed: a small one is handled within the architecture as it is; a large one starts a new cycle of the ADM. The architecture must stay a true picture of the enterprise, or it stops being used.

### How it is done in EA Explorer

- **Change documents** on a model record a change: what was asked, decided and done.
- **Merge** keeps the current state true: as each transition goes live, its model is merged into its parent.
- **Tags** mark the architecture at each point, for comparison later.
- **KPIs** show the model's key figures month by month and at every tag.
- **A new project** is derived from the finished one when a change needs a new cycle.

### Who may do it

Model Admins and Lead Architects.

### Good practice

- **Merge as you go.** A current state updated only at the end of a programme is wrong for its whole length.
- **Watch the KPIs**: cost, end-of-life technology and uncovered capabilities say when the architecture needs another cycle.

### The screens

Send a child for merge; review a merge request; tag a model; see the model KPIs; derive a new project.

## Requirements Management

### What the method asks

Requirements Management sits at the centre of the ADM: every phase finds requirements and every phase must meet them. The architect records each requirement with its source, priority and status, traces it to what realises it, and manages changes to it, so that at any moment it is known which requirements are met and which are not.

### How it is done in EA Explorer

- **Requirements** are elements in the model (requirements, constraints, principles, goals and outcomes), related to what realises them; the **Requirements Realization** and **Motivation** views show the trace.
- **Business scenarios** sit in Requirements Management, as a document or a pointer to a model element, and the requirements they bring out are linked to them.
- **Agile projects** draw their **backlog** from the requirements, epics and features in the project's models (*The project types guide*).

### Who may do it

Architects.

### Good practice

- **A requirement with no source is an opinion.** Link each to the stakeholder, regulation or scenario it came from.
- **A requirement with nothing realising it is a gap.** The trace view shows them.

### The screens

Relate an entity to many; see an entity's network.

## Documents, deliverables and the repository

### What the method asks

The TOGAF **content framework** sorts what architecture work produces into **deliverables** (formally reviewed and agreed), **artifacts** (catalogues, matrices and diagrams that describe the architecture) and **building blocks** (reusable parts). The **Architecture Repository** keeps them: the landscape, the standards, the reference library, the governance log and the capability of the practice.

### How it is done in EA Explorer

- **Documents**: the project's repository, in folders by phase and document class, with versions; checked out to change and checked in again. Start one from a template; mark a template not needed for this project.
- **Deliverables and artifacts**: each with its versions and sign-off.
- **Content framework**: the project's deliverables and artifacts by TOGAF content framework area, with their status.
- **Enterprise Repository (Project Scope)**: the part of the enterprise repository the project uses and produces.
- **Other views and documents**: sample templates to download and files the team uploads.
- **Sheets**: tracking tables edited in place, or loaded from Excel or CSV.
- **Use a view as project evidence**: a deliverable that points at a living view shows the model as it is.

### Who may do it

Architects; Project Sub Admins organise folders and templates.

### Good practice

- **Write less, link more.** A deliverable that points at a current view is worth more than ten pages describing one.
- **File as you go**, in the phase's folder, so the repository is the record without a clean-up at the end.

### The screens

Add a document from a template; check a document out; check a document in; see earlier versions of a document; organise project documents in folders; upload project files; mark a template not needed; use a view as project evidence; build a project's repository.

## Reporting and finishing

### What the method asks

Architecture work is reported in the sponsor's terms, and it ends: the target reached and made the new baseline, or the decision made and handed on. What remains is the record of what was decided and why.

### How it is done in EA Explorer

- **The project report**: status, phases, deliverables, decisions, risks, gaps and the plan, downloaded as Word or PDF.
- **The deck** for a meeting, made from the same sources.
- **Back up a project** to a file, and restore it, with its documents and studies.
- **Finish** does what the template says: merge the target into its parent, freeze the models, or carry the chosen option forward. A finished project keeps everything and can still be read.
- **Save a project as a template** when its setup should be reused.

### Who may do it

Lead Architects report; Project Admins finish.

### The screens

See the project report; write a report with AI; back up a project; finish a project; save a project as a template; see the project portfolio.
