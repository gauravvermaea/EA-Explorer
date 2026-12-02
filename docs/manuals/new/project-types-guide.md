---
title: The project types guide
summary: Every kind of architecture project EA Explorer offers: what each is for, when to use it and when not, the models it needs, the views it produces, who signs it off, and how it ends.
new: written for the printed guides (R17, owner, 2 Dec 2026)
---

## About this guide

Architecture work is always done for a reason, and the reason decides the work. Documenting how things are today needs catalogues and diagrams but no target. A cloud migration needs a target, waves and a roadmap. A merger needs two current states side by side. EA Explorer sets a project up for its reason with a **project template**: which ADM phases it runs, which models it needs and in what role, which views it produces, which stakeholders it starts with, and how it finishes.

This guide takes the nineteen templates one at a time. For each it says what the project is for, when to choose it and when not to, the models it asks for, the views it produces, the people it starts with, and how it ends. It closes with a way to choose, a decision tree, and what happens when no template fits.

It is written for Project Admins who set projects up, the architects who work in them, and the sponsors who need to know what they are paying for. You do not need to know the TOGAF Standard to use it; where a term from the TOGAF Architecture Development Method (the ADM) matters, it is explained where it first appears.

## How a project template works

When you start a project from a template, the **New project** wizard asks for the project's name and question, then works through what the template says.

**The models, and their roles.** A project works on models, and each model has a role in it:

| Role | What it is | Example |
| --- | --- | --- |
| Current state | How things are today | The application landscape as it runs now |
| Target state | How things should be | The landscape after the transformation |
| Transition state | An intermediate step between the two (a TOGAF transition architecture) | Wave 1 of a migration |
| Scenario | One possible target, compared with others | "Buy a SaaS platform" against "build on what we have" |
| Working copy | A copy you change and merge back | An update to the capability map |
| Reference | Read for context only, never changed by the project | An industry reference model |

The template says which roles the project needs, how many of each (one target, or two or more scenarios), and how each model starts:

- **Existing**: a model that is already there, joined to the project.
- **Child**: a new model derived from another and kept linked to it, so it can be **merged back** when the work is done. This is how a target state usually starts: from the current state, so that only the differences need to be made.
- **Copy**: a separate copy that never merges back.
- **Empty**: a new model with only a metamodel, for content that does not exist yet.

**The ADM phases.** The ADM is the TOGAF Standard's cycle for architecture work: Preliminary (P), A Architecture Vision, B Business, C Information Systems (C-D data, C-A applications), D Technology, E Opportunities and Solutions, F Migration Planning, G Implementation Governance, H Change Management, and Requirements Management (RM) running throughout. A template switches on the phases its kind of project needs. A documentation project has no migration planning; a scenario study stops at E. You can change the phases on the project's **ADM cycle** step at any time.

**The views.** Each template names the views the project is expected to produce, by their codes in EA Explorer's catalogue of viewpoints (VP-01 to VP-58). They are offered on the project's views step, and key questions can point at them.

**The stakeholders.** Each template starts the project's stakeholder list with the people such a project usually involves, each with their power, interest and concerns. You change the list to fit; it is a start.

**Goals and outcomes.** Most templates ask for the project's goals and the outcomes that show they are met. Templates that change nothing (documentation, assessment, a copy for reports) skip them.

**The finish.** Each template says how the project ends: merge the target into the current state, freeze the models, or carry the chosen option into another project. **Finish** on the project does it.

Everything a template sets up can be changed afterwards. The template is a good start, not a cage.

## The nineteen templates at a glance

| Template | The question it answers | Models | Ends by |
| --- | --- | --- | --- |
| Transformation | How do we get from today to a chosen target? | Current, target, transitions | Merging the target into the current state |
| Document the as-is | What do we have today? | Current | Freezing it when signed off |
| Create a new product | What does the new product need? | The product's own model; references | Freezing it, or merging it into the enterprise model |
| Copy a model for new reports | Can we report on it without touching it? | A copy | Freezing the copy |
| Copy, update and merge back | How do we update a model safely? | A working copy (child) | Merging the copy back |
| Scenario planning | Which of several futures should we choose? | Current, two or more scenarios | Keeping the chosen scenario, freezing the rest |
| Regulatory or compliance change | What must change to comply? | Current, target; regulatory references | Merging the target once compliant |
| Technology refresh or cloud migration | How do we move platforms in waves? | Current, target, transitions | Merging each wave as it goes live |
| Application rationalisation | Which applications do we keep, change or retire? | Current, target | Merging decisions as they are carried out |
| Operating model redesign | How should the organisation work? | Current, target, transitions | Merging the target |
| Capability-based planning | Which capabilities need investment, and when? | Current, target | Merging the target |
| Architecture assessment or health check | How good is what we have? | The models assessed (read only) | Freezing it when signed off |
| Solution architecture for one initiative | How does this solution fit the enterprise? | The solution model (child); references | Merging the solution model after go-live |
| Due diligence, merger or acquisition | What do two organisations look like together? | Two current states, a combined target | Merging the combined target into ours |
| Agile architecture in sprints | How do we deliver architecture just enough, just in time? | Target, a transition per release | Merging each release as it goes live |
| Digital transformation | How do we change from the customer and the business model inwards? | Current, target, transitions | Merging the target when reached |
| Establish or evolve the EA capability | How do we build or improve our architecture practice? | The practice today and to be | Freezing the target, then measuring again |
| Risk and security architecture | What is at risk, and how is it protected? | Current, target | Residual risk signed off, then merging |
| Data architecture and governance | Who owns which data, and how good is it? | Current, target | The data forum approves, then merging |

## Transformation

**What it is for.** Moving from today's architecture to a chosen target through one or more intermediate states, with the gaps between them and a migration roadmap. It is the full ADM: every phase is on.

**Choose it when** the destination is agreed and the question is how to get there: a new operating platform, a digital channel built across business, data, application and technology, a programme of several years.

**Do not choose it when** the destination is still open (use Scenario planning first, then carry the chosen option into a Transformation), or when only technology moves (Technology refresh or cloud migration is lighter).

**The models.** A current state (an existing model, or a new one if nothing has been documented), a target state started as a child of the current state so it can merge back, as many transition states as the roadmap has steps, and any reference models for context.

**The views it produces.** The Layered view (VP-05), Goal Realization (VP-15), the Capability Map (VP-19), Migration (VP-24), Implementation and Migration (VP-25), Gap (VP-26), the Value Stream Stages catalogue (VP-33) and the Business Footprint diagram (VP-45).

**Who it starts with.** The chief executive, CIO and CFO, the architecture board, the programme management office, the business unit executives, the business domain experts, IT operations, enterprise security, and suppliers and partners.

**How it ends.** When the target is reached, **Finish › merge into its parent**: the target state's changes become the new current state.

**Working it well.** Write the goals first, and their outcomes, so every gap can be traced to a reason. Make the target a child of the current state on day one: every change you make in it is then a difference you can see in the Gap view and carry into work packages. Use transition states for each plateau the business will actually live in; a transition nobody will operate is not worth modelling.

## Document the as-is

**What it is for.** A trustworthy picture of how the enterprise works today: catalogues, matrices and diagrams of the current state. There is no target and there are no goals; the project skips them.

**Choose it when** decisions are being made on guesswork: nobody can list the applications, the owners are unknown, a regulator or an auditor has asked what you have. It is also the natural first project in a new EA practice.

**Do not choose it when** a change is already planned: document only what the change touches, inside that change's own project.

**The phases.** Preliminary, A, B, C (with data and applications), D, and the project's own work. No E to H: nothing is planned or migrated.

**The models.** One current state, existing or new, and any references.

**The views it produces.** Organization (VP-01), Application Structure (VP-02), Information Structure (VP-03), Technology (VP-04), Layered (VP-05), the Capability Map (VP-19), the Organization/Actor catalogue (VP-27), the Role catalogue (VP-28), the Business Service/Function catalogue (VP-30) and the Information Map (VP-47).

**Who it starts with.** The CIO, the architecture board, the business unit executives, the domain experts, IT operations and enterprise security.

**How it ends.** Freeze the model when the documentation is signed off: it is then the agreed baseline for later projects.

**Working it well.** Set the completeness you need before you start (owners, lifecycle, cost on every application) and watch the data quality reports (QR-01 to QR-04) and SR-26 (completeness by type and owner) rise. Bring data in from the systems that already know it, the CMDB or the HR system, through deliveries, rather than typing it.

## Create a new product

**What it is for.** Designing a new product or service: its business model, its value proposition, the capabilities it needs and the architecture that delivers them.

**Choose it when** the business is launching something new: a product line, a service, a channel. The Business Model Canvas and the customer journey are at home here.

**Do not choose it when** an existing product is being changed: that is a Transformation of the product's part of the estate.

**The phases.** Preliminary, A, B, C with applications, E, F and Requirements Management. Data and technology come in when the solution needs them.

**The models.** The new product's own model, usually new and empty from the ArchiMate 4 metamodel, and today's enterprise models as references.

**The views it produces.** Product (VP-07), Goal Realization (VP-15), Strategy (VP-18), the Capability Map (VP-19), Value Stream (VP-20), Outcome Realization (VP-21), the Contract/Measure catalogue (VP-36), the Product Lifecycle diagram (VP-48) and the Business Scenario (VP-49).

**Who it starts with.** The product owner, the CIO, business unit executives, marketing and sales, the domain experts, the solution delivery team, IT operations and enterprise security.

**How it ends.** Freeze it, or merge its model into the enterprise model once the product is live.

**Working it well.** Fill in the Business Model Canvas early and keep a current and a target canvas: the difference between them is what the architecture must deliver. Map the customer journey with its pain points; each pain point is a requirement waiting to be written.

## Copy a model for new reports

**What it is for.** A copy of an existing model to build new views and reports on, without touching the original.

**Choose it when** you want to experiment with reports, dashboards or views, or hand a team a model to play with, and the original must stay as it is.

**Do not choose it when** the content needs to change and come back: use Copy, update and merge back.

**The phases.** Preliminary, A and the project's own work; goals, the sponsor and principles are skipped.

**The models.** One working copy: a separate copy of the model's metamodel and content that never merges back.

**The views it produces.** The Layered view (VP-05), and whatever you build.

**Who it starts with.** The CIO, the report users and the domain experts.

**How it ends.** Freeze the copy when the reports are done.

## Copy, update and merge back

**What it is for.** Taking a working copy of a model, updating its content, and merging it back when the update is agreed.

**Choose it when** a team is about to make a large update (a year's refresh of the capability map, a new set of applications) and the model others use must not change until it is reviewed.

**Do not choose it when** the update is small: architects can change the model directly; their changes stay private until committed, and a Committer reviews them.

**The phases.** Preliminary, A, the project's work and H (change management), with goals skipped.

**The models.** One working copy, a child of the model to update, kept linked so it merges back.

**Who it starts with.** The CIO, the architecture board, the model owners and the domain experts.

**How it ends.** **Finish › merge the working copy into its parent.** The merge shows every difference, and the model's owners decide which to take.

## Scenario planning

**What it is for.** Exploring two or more possible targets from the same current state and comparing them before choosing: what-if, at the level of strategy.

**Choose it when** the future is still open: build or buy, one platform or two, centralise or federate, and the decision needs evidence. It is also the place for the futures and players of the guide *Scenario planning and Monte Carlo with your AI*.

**Do not choose it when** the choice is made: go straight to a Transformation.

**The phases.** Preliminary, A, B, E and Requirements Management. The scenarios stop at opportunities and solutions; the plan comes later, in the project that carries the chosen option.

**The models.** The current state, two or more scenarios (each a copy or a child of the current state, or empty), and references.

**The views it produces.** Goal Realization (VP-15), Strategy (VP-18), the Capability Map (VP-19) and Gap (VP-26).

**Who it starts with.** The chief executive, the CIO and CFO, the strategy office, the business unit executives and the architecture board.

**How it ends.** Keep the chosen scenario (merge it into its parent, or carry it into a Transformation project) and freeze the others, so the reasons for the choice are kept with the options not taken.

**Working it well.** Give each scenario a name people will remember and a one-line story. Apply the what-ifs in each scenario model, compare each with the current state on the gap screen, and record the assessment with its scores: it becomes a Word document in the project's repository and, if you wish, a governance decision for approval.

## Regulatory or compliance change

**What it is for.** Responding to a regulation: its obligations as requirements, the gaps against the controls you have, and deliverables heavy on sign-off.

**Choose it when** an outside rule drives the change: a privacy law, a prudential standard, a reporting obligation with a date.

**Do not choose it when** the work is an internal audit of what exists: that is an Architecture assessment.

**The phases.** All of them: compliance work is a transformation with an external target and a deadline.

**The models.** The current state, the target state (a child of the current state), and the regulation or reference models read for context.

**The views it produces.** Stakeholder (VP-14), Requirements Realization (VP-16), Motivation (VP-17) and Gap (VP-26).

**Who it starts with.** The regulator, compliance and legal, the CIO, business unit executives, the domain experts, IT operations, enterprise security and the programme office.

**How it ends.** Merge the target into the current state once compliant.

**Working it well.** Write each obligation as a requirement and link it to what realises it; Requirements Realization then shows, at any moment, which obligations are met and which are not. Keep the evidence in the project's repository with its sign-off: an auditor will ask for it.

## Technology refresh or cloud migration

**What it is for.** Moving technology from today's platforms to new ones in planned waves.

**Choose it when** the business stays the same and the platforms move: a data centre exit, a move to the cloud, an end-of-life refresh.

**Do not choose it when** the applications themselves are being rethought: that is Application rationalisation, or a Transformation.

**The phases.** Preliminary, A, D, E, F, G and Requirements Management.

**The models.** The current state, the target state, a transition state for each wave, and references.

**The views it produces.** Technology (VP-04), Physical (VP-06), Technology Usage (VP-09), Implementation and Deployment (VP-13), Migration (VP-24) and Gap (VP-26).

**Who it starts with.** The CIO and CFO, infrastructure operations, the cloud provider, IT operations, enterprise security, the application owners and the programme office.

**How it ends.** Merge each wave into the current state as it goes live, so the current state is always true.

**Working it well.** Start from the technology lifecycle report (SR-17) and obsolescence risk (SR-23): they tell you what must move first. Group the waves by dependency, and check each wave with the impact analysis before it is planned.

## Application rationalisation

**What it is for.** Assessing the application portfolio (lifecycle, cost, health) and deciding for each application whether to keep it, invest in it, migrate it or retire it.

**Choose it when** the estate has grown by accretion: overlapping applications, high run cost, unsupported versions.

**Do not choose it when** you do not yet know what you have: document the as-is first.

**The phases.** Preliminary, A, C with applications, E, F and Requirements Management.

**The models.** The current state and the target state.

**The views it produces.** Application Structure (VP-02), Application Usage (VP-08), Application Cooperation (VP-11) and Gap (VP-26).

**Who it starts with.** The CIO and CFO, the application owners, business unit executives, the domain experts, IT operations, procurement and the architecture board.

**How it ends.** Merge the target into the current state as decisions are carried out.

**Working it well.** Fill functional fit, technical fit and TIME (Tolerate, Invest, Migrate, Eliminate) for every application, then read SR-18 (the TIME quadrant), SR-25 (rationalisation candidates) and SR-20 (cost by capability) together. Retire in the target model what you decide to eliminate: the Gap view becomes the decision record.

## Operating model redesign

**What it is for.** Redesigning the organisation, its roles, processes and capabilities together.

**Choose it when** the business is reorganising: a new structure, shared services, a new way of serving customers.

**Do not choose it when** only systems change.

**The phases.** Preliminary, A, B, E, F and Requirements Management.

**The models.** The current state, the target state and transition states.

**The views it produces.** Organization (VP-01), Process Cooperation (VP-10), the Capability Map (VP-19), Value Stream (VP-20), Resource Map (VP-22), the Organization/Actor catalogue (VP-27), the Business Interaction matrix (VP-37), the Capability/Organization matrix (VP-41) and the Organization Decomposition diagram (VP-42).

**Who it starts with.** The chief executive, business unit executives, human resources, the CIO, the domain experts, the programme office and the strategy office.

**How it ends.** Merge the target into the current state.

## Capability-based planning

**What it is for.** Planning change by capability: each capability's current and target maturity, the gaps between them, and a roadmap.

**Choose it when** the strategy is expressed as capabilities to build or strengthen, and investment must be prioritised across them.

**Do not choose it when** the change is already a single programme with a fixed scope.

**The phases.** Preliminary, A, B, E, F and Requirements Management.

**The models.** The current state and the target state.

**The views it produces.** Strategy (VP-18), the Capability Map (VP-19), Value Stream (VP-20), Outcome Realization (VP-21), Migration (VP-24), the Business Capabilities catalogue (VP-31), the Value Stream/Capability matrix (VP-39) and the Strategy/Capability matrix (VP-40).

**Who it starts with.** The strategy office, the CIO and CFO, business unit executives, the architecture board and the domain experts.

**How it ends.** Merge the target into the current state.

**Working it well.** Record maturity and criticality on every capability in both models; the capability heat map (SR-16) then shows where the gaps that matter are, and the cost by capability (SR-20) what they cost today.

## Architecture assessment or health check

**What it is for.** Judging existing models for quality, principles and risk, and writing an assessment. Nothing is changed.

**Choose it when** you need to know how good the architecture is: before a major investment, after an acquisition, as a yearly review.

**Do not choose it when** you intend to fix what you find in the same project: assess, then start a project for the fixes.

**The phases.** Preliminary, A, H and the project's own work; goals are skipped.

**The models.** The models assessed, joined as references: read only for everyone on the project.

**The views it produces.** Layered (VP-05) and Motivation (VP-17).

**Who it starts with.** The CIO, the architecture board, business unit executives, IT operations, enterprise security and the domain experts.

**How it ends.** Freeze it when the assessment is signed off.

**Working it well.** Run the compliance review against the principles and standards, and read the quality reports, single points of failure (SR-24) and obsolescence risk (SR-23). Your AI assistant can draft the assessment from them; you review and sign it off.

## Solution architecture for one initiative

**What it is for.** The architecture of one solution, within the enterprise architecture, merged back after go-live.

**Choose it when** a single initiative needs its design checked against the enterprise: a new system, an integration, a replacement.

**Do not choose it when** the initiative spans the enterprise: that is a Transformation.

**The phases.** A, B, C (data and applications), D, E, F and G: no Preliminary, because the enterprise context exists already.

**The models.** The solution model, a child of the enterprise model (or new and empty), and the enterprise models as references.

**The views it produces.** Application Structure (VP-02), Application Usage (VP-08), Application Cooperation (VP-11), Service Realization (VP-12) and Implementation and Deployment (VP-13).

**Who it starts with.** The product owner, the solution delivery team, the architecture board, IT operations, enterprise security, suppliers and partners, and the domain experts.

**How it ends.** Merge the solution model into its parent after go-live, so the enterprise model includes what was built.

## Due diligence, merger or acquisition

**What it is for.** Two current states, ours and theirs; the overlaps between them; and a combined target.

**Choose it when** two organisations are coming together, or one is being assessed for purchase.

**Do not choose it when** the other organisation's architecture cannot be seen: a due diligence with no data is a list of questions, best kept in the project's key questions.

**The phases.** Preliminary, A, B, C, D, E, F and Requirements Management.

**The models.** Two current states (ours, existing; theirs, existing or new to capture it) and a combined target, usually a copy of ours, then reshaped.

**The views it produces.** Application Structure (VP-02), Layered (VP-05), the Capability Map (VP-19), Gap (VP-26), the Business Capabilities catalogue (VP-31) and the Capability/Organization matrix (VP-41).

**Who it starts with.** The board or investment committee, the chief executive, CFO and CIO, the target company's management, compliance and legal, and the architecture board.

**How it ends.** Merge the combined target into ours once the integration is done.

**Working it well.** Map both organisations onto the same capability map first: the overlaps become visible capability by capability. The common analysis (comparing two models side by side) and duplicate candidates (SR-28) find the applications that do the same job.

## Agile architecture in sprints

**What it is for.** Architecture done in sprints, as the TOGAF Series Guide *Applying the TOGAF ADM using Agile Sprints* (G210) describes. A **backlog** is drawn from the project's requirements, epics and features. Each sprint picks backlog items and agrees which ADM phases it runs, its steps and its deliverables (the minimum viable architecture for that sprint) and who accepts each. At the sprint's end each deliverable is accepted, or goes back to the backlog.

**Choose it when** delivery teams work in sprints and need the architecture runway just ahead of them, not a full design up front.

**Do not choose it when** the work needs one big decision before anything is built: use Scenario planning or a Transformation.

**The models.** An optional current state; a target state, usually started from the **Agile model template** (epics, features and the capabilities and applications they change, the value stream each serves); a transition state per release; references.

**The views it produces.** VP-57, the Capability Map (VP-19), Value Stream (VP-20) and Migration (VP-24).

**Who it starts with.** The product owner, the delivery teams, the lead architect and the architecture board.

**How it ends.** Merge the target into the current state as each release goes live. Sprints default to 14 days; the project's **Sprints** tab plans them and records each review.

## Digital transformation

**What it is for.** Change that starts from the customer and the business model and works inwards to the platforms: the business model as is and to be, customer journeys and value streams, the capabilities they need and how mature each is, the data and digital platforms, the operating model, and a roadmap of transitions with the benefits of each. The seven levers of change of The Open Group's Digital Practitioner Body of Knowledge (DPBoK) frame the assessment, and the **Digital Business Reference Model** from the library is used in phase B.

**Choose it when** the reason for change is customers and digital products. It differs from a Transformation, which starts from a current and a target model, by starting from the customer.

**The models.** The current state, a target started from the **Digital transformation model template**, transitions, and references.

**The views it produces.** Value Stream (VP-20), the Capability Map (VP-19), the Business Capabilities catalogue (VP-31), the Value Stream/Capability matrix (VP-39), Outcome Realization (VP-21), Migration (VP-24) and Gap (VP-26).

**Who it starts with.** The chief executive, the chief digital officer, customers, business unit executives and the architecture board.

**How it ends.** Merge the target into the current state when it is reached.

## Establish or evolve the EA capability

**What it is for.** Setting up or improving the organisation's own architecture practice, following the TOGAF *Leader's Guide to Establishing and Evolving an EA Capability* (G184): Preliminary in full (principles, governance, the repository, roles and skills, the tailored framework), an assessment of how mature the practice is, the target capability and the roadmap to it, and its governance.

**Choose it when** you are starting an EA practice, or the practice is being reviewed or reorganised.

**The phases.** Preliminary, A, E, F, G and Requirements Management.

**The models.** The practice today (optional) and the practice to be, both from the **EA capability model template**.

**The views it produces.** Organization (VP-01), the Capability Map (VP-19), Migration (VP-24), the Organization/Actor catalogue (VP-27) and the Role catalogue (VP-28).

**Who it starts with.** The CIO, the chief architect, the architects, the architecture board and the programme office.

**How it ends.** Freeze the target when the capability is in place, then run the maturity survey (the ACMM is ready-made) again to measure it.

## Risk and security architecture

**What it is for.** Knowing what is at risk and how it is protected, phase by phase, as the TOGAF Series Guide *Integrating Risk and Security within a TOGAF Enterprise Architecture* (G152) sets out: risk appetite and business impact in Preliminary, security in the vision, the risk assessment and register in B, classification in C, the security of the technology in D, the mitigation plan in E and F, audit and the residual risk signed off in G, changes in risk handled in H, and the security requirements in Requirements Management.

**Choose it when** an audit finding, a regulation, a breach or a security review asks what is exposed.

**The models.** The current state, and a target with the controls in place, started from the **Risk and security model template**.

**The views it produces.** VP-50 to VP-53 (the risk and security views) and Gap (VP-26).

**Who it starts with.** The chief risk officer, the CISO, internal audit, the regulators and the architecture board.

**How it ends.** The architecture board signs off the residual risk in phase G; then the target is merged into the current state.

## Data architecture and governance

**What it is for.** Organising who owns which data, what it means, how good it is and where it flows: the data principles and roles (owner, steward, custodian), the domains in scope, information against the capabilities, the system of record for each master entity, definitions, lineage and classification, quality rules and targets, and the forum that approves new sources and changed definitions.

**Choose it when** there is a data strategy, master data, a catalogue, analytics, privacy or records work to do.

**The phases.** Preliminary, A, B, C (data and applications), E, F, G and Requirements Management.

**The models.** The current state, and a target started from the **Data governance model template**.

**The views it produces.** VP-54 to VP-56 (the data governance views), the Information Map (VP-47) and VP-53.

**Who it starts with.** The chief data officer, the data owners, the data stewards, the analytics and reporting users and the architecture board.

**How it ends.** The data governance forum approves the domains and owners; then the target is merged into the current state.

## Government organisations

There is no separate government project type. A government organisation uses any of the templates above with the **Government model template**, which starts from the TOGAF **Government Reference Model** (G21D) in the library: its sectors, functions and services, and the drivers for change of each sector. In phase B the departments, agencies and other spheres of government are placed against it, and the shared functions across departments come to light.

## Choosing a template

Start from the question the sponsor needs answered, not from the work you expect to do.

1. **Does anything change?** If not, it is **Document the as-is** (we do not know what we have) or an **Architecture assessment** (we know, but is it good?).
2. **Is the future chosen?** If not, it is **Scenario planning**.
3. **Does an outside rule drive it?** Then **Regulatory or compliance change**.
4. **Is it about risk, data or the EA practice itself?** Then **Risk and security architecture**, **Data architecture and governance**, or **Establish or evolve the EA capability**.
5. **Is the work done in sprints?** Then **Agile architecture in sprints**. **Does it start from the customer?** Then **Digital transformation**.
6. **Is it one initiative, or one kind of change?** One solution: **Solution architecture**. Platforms only: **Technology refresh or cloud migration**. Applications only: **Application rationalisation**. The organisation: **Operating model redesign**. Capability investment: **Capability-based planning**. Something new: **Create a new product**. Two organisations: **Due diligence, merger or acquisition**.
7. **Otherwise** it is a **Transformation**.

For model housekeeping rather than change, there are two small templates: **Copy a model for new reports** and **Copy, update and merge back**.

### The decision tree

```
What does the sponsor need?
├─ No change
│   ├─ We do not know what we have ............ Document the as-is
│   └─ We need to know how good it is ......... Architecture assessment or health check
├─ A decision between possible futures ........ Scenario planning
└─ A change that is decided
    ├─ Driven by a regulation ................. Regulatory or compliance change
    ├─ What is at risk and how it is protected  Risk and security architecture
    ├─ Who owns the data, and its quality ..... Data architecture and governance
    ├─ Our own architecture practice .......... Establish or evolve the EA capability
    ├─ Delivered in sprints ................... Agile architecture in sprints
    ├─ Starting from the customer ............. Digital transformation
    ├─ Two organisations ...................... Due diligence, merger or acquisition
    ├─ Something new to the business .......... Create a new product
    ├─ One initiative ......................... Solution architecture for one initiative
    ├─ Platforms only ......................... Technology refresh or cloud migration
    ├─ Applications only ...................... Application rationalisation
    ├─ The organisation ....................... Operating model redesign
    ├─ Capability investment .................. Capability-based planning
    └─ Across the enterprise .................. Transformation
```

## When no template fits

Start a **blank project** and choose the ADM phases you need on its **ADM cycle** step; add models in the roles you need from the project's **Models** step. When a blank project works well, **save it as a template** (Project Admin › Templates): its phases, model roles, views and stakeholders become a template others can start from. A Project Admin can also change a built-in template's phases, views and stakeholders, so it fits how your organisation works.

## Finishing a project

Every template ends the same way: **Finish** on the project, which does what the template says.

- **Merge**: the target (or working copy, or solution) is merged into its parent. The merge shows every difference; those who own the parent decide.
- **Freeze**: the project's models are frozen, kept as they are for the record, and can be read but not changed.
- **Carry forward**: a chosen scenario becomes the target of a new Transformation project, so the evidence for the choice stays with it.

A finished project keeps its documents, sign-offs, decisions and history, and its reports can still be read. It is the record of why the architecture is as it is.
