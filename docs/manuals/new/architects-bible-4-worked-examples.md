---
title: "The Architect's Bible, Part 4: Worked examples"
summary: Three projects followed through EA Explorer. Fynbos Mutual's digital transformation from the first click to sign-off, then Ridgeview City Council's citizen services (the Government Reference Model) and Karoo Re's risk and security architecture, each only where it differs.
new: written for the printed guides (R18, owner, 2 Dec 2026)
---

## About the worked examples

The first three parts taught the work chapter by chapter. This part puts it together. Each example is a sample shipped with the laptop installation, so you can open it and follow along; the samples' names start with their project type. After each stage come the screens it uses, each with its picture, its steps and every field and button on it.

1. **Fynbos Mutual's digital transformation**, in full: a group insurer selling direct and through partners. The Digital transformation project type on the existing Fynbos Mutual models.
2. **Ridgeview City Council's citizen services**, where it differs: an invented local government using the Government Reference Model in Phase B.
3. **Karoo Re's risk and security architecture**, where it differs: a reinsurer knowing what is at risk and how it is protected, phase by phase.

The sample content (names, numbers, decisions) is illustrative. Your own projects will differ; the way of working will not.

## Fynbos Mutual: the question

Fynbos Mutual is a group insurer with two lines of business, Fynbos Life and Fynbos Commercial. Its models: **Fynbos Mutual** (the group, from the insurance reference model) and its two children **Fynbos Life** and **Fynbos Commercial**.

The chief executive wants to sell personal policies directly to customers online and through partners' channels, not only through brokers, within two years. The question for architecture, written so the answer is a decision:

> What must change, across the business, data, applications and technology, to sell and service personal policies digitally within two years, and in what order?

## Fynbos Mutual: setting up

**Who**: the Project Admin sets up; the Lead Architect leads; two Architects do the work; a Committer reviews on the target model; the chief executive sponsors.

1. **The project type.** The change starts from the customer and the business model, so the **Digital transformation** type fits better than Transformation (*The project types guide*). The Project Admin starts the project from its template.
2. **The models.** Current state: the existing **Fynbos Mutual** model. Target: a **child** of it, so it can merge back, with the Digital transformation model template's structure. Two **transition** states, one per year. The **Digital Business Reference Model** joined as a reference.
3. **Scope.** Breadth: personal lines, direct and partner channels; commercial lines out. Depth: capability level 2, applications and their integrations. Time: two years.
4. **People and sign-off.** The team, and sign-off by the sponsor and the head of architecture, quorum two.
5. **Phases.** The template's phases kept; two steps of Phase D removed with the reason "hosting is the vendor's".

**What good looks like at this point:** a project whose Home shows Phase A in progress, a primary working model (the target), and a stakeholder list that is the template's plus the people the template could not know.

### The screens

Start a project from a template; add models to a project; make a child model; set the project's scope; give people roles on a project; choose the ADM cycle; tailor the ADM steps.

## Fynbos Mutual: the charter and plan

6. **The charter.** The question above; the sponsor; the scope; constraints (the policy administration system's support contract ends in 18 months); outcomes: the share of new personal policies sold digitally, and the time from quote to policy issued, each with its measure and owner. The sponsor approves it.
7. **The project plan.** Each phase with a start and end; milestones (vision approved, architecture definition approved, roadmap approved); the RACI by phase; approval gates at the end of A and of F; a status report every two weeks.

### The screens

Write the project charter; approve a project charter; add a calendar event; add a task; make a tracking sheet.

## Fynbos Mutual: stakeholders and the vision (Preliminary and Phase A)

8. **Stakeholders.** The template's list (chief executive, chief digital officer, customers, business unit executives, architecture board) gains the **head of broker relations**, high power and high interest, whose concern is in her words: "Will brokers lose business?"
9. **Key questions.** "Which capabilities must improve, and by how much?" points to the capability map and its heat map. "What will brokers still do?" points to the value stream. "When will we sell digitally, and how sure are we?" points to the migration view and a Monte Carlo study.
10. **Principles.** The enforced principles come down from the organisation. The project adds its own: *customer data is captured once*.
11. **The business model canvas**, current and target: a new channel (direct and partner), new customer relationships (self-service), new key partners (distribution partners).
12. **The seven levers** frame where change is needed: customer engagement and product digitisation most, then the business ecosystem and culture.
13. **The Architecture Vision and Statement of Architecture Work**, started from their templates in Phase A's folder, are sent for sign-off and approved.

**What good looks like:** every stakeholder's concern linked to a key question, every key question to a view.

### The screens

Add a stakeholder; map stakeholders; add key questions; add a principle to a project; fill in the business model canvas; add a document from a template; approve a deliverable.

## Fynbos Mutual: the business (Phase B)

14. **The customer journey** *Buy a policy*: stages from search to policy issued; pain points (details typed twice, days waiting for underwriting, no status while waiting); the feeling curve dipping at underwriting.
15. **The value stream** *Acquire customer*, its stages each enabled by capabilities.
16. **Capabilities against the reference.** The Digital Business Reference Model compared with the capability map: two digital capabilities missing (*Digital sales*, *Partner distribution*) are brought in.
17. **The business capability assessment** survey sent to the business unit heads: maturity today and needed, importance, for 40 capabilities. Results recorded on the capabilities in both models; the heat map shows *Digital sales*, *Automated underwriting* and *Customer self-service* as the largest gaps.
18. **A decision.** Whether brokers use the same digital sales platform as customers: logged as an ADR, the options considered with their pros and cons, decided as one platform with two front ends, accepted by the architecture board.

### The screens

Map a customer journey; see the business view; compare two models; copy a model from the library; design a survey; send a survey; read survey results; colour a view as a heat map; log a governance record; accept a record as the board.

## Fynbos Mutual: data and applications (Phase C)

19. **Data.** *Customer* and *Policy* given owners and a system of record; the principle *customer data is captured once* applied: the broker portal's own customer store is to be retired.
20. **Applications**, in the target model as private changes: add a *Digital Sales Platform* and a *Rules-based Underwriting* service; change the broker portal to use the platform; retire the quotation tool. Reviewed in the Application Cooperation view, then committed with messages citing the ADR.
21. **Impact first.** Before committing the quotation tool's retirement, its impact view shows two reports depending on it; they are moved first.

### The screens

Add an entity; add a relationship; edit entities in the grid; open a standard view; see the impact of a change; commit your changes; review someone else's changes.

## Fynbos Mutual: technology (Phase D)

22. The platform's hosting and integrations recorded; the technology lifecycle report shows one database version reaching end of support inside the two years; it is added to the plan.

### The screens

Load data from Excel; open a standard report.

## Fynbos Mutual: options and the plan (Phases E and F)

23. **Gaps.** A gap analysis of current against target lists the changes; they are grouped into five work packages: digital sales, underwriting automation, customer portal, data consolidation, broker portal change.
24. **Build or buy.** For the sales platform, a short scenario study (*Scenario planning and Monte Carlo with your AI*) finds *buy* the most robust; the building block is chosen and the decision logged.
25. **Transitions.** Year 1: digital sales and underwriting automation. Year 2: customer portal, data consolidation, broker change.
26. **Confidence.** A Monte Carlo roadmap study, with ranges from the delivery leads and the vendor's work packages grouped (medium), gives the board the year-2 date at 80% confidence, with data consolidation driving most of the uncertainty.

### The screens

Make a gap analysis; make a work package from a gap; compare business scenarios; make a migration plan; plan a migration from gaps.

## Fynbos Mutual: governance and sign-off (Phase G)

27. **Compliance review** of the vendor's design against the principles and standards: one standard (an authentication method) not met; a **dispensation** for six months, with its owner and end date.
28. **The project report and deck** for the board: the vision, the gaps, the plan and its confidence, the decisions and the one dispensation. The board signs off the architecture definition and the roadmap.

### The screens

Run a compliance review; log a governance record; record a sign-off; see the project report; write a report with AI.

## Fynbos Mutual: change and finishing (Phase H)

29. **As each transition goes live**, its model is merged into Fynbos Mutual, so the current state stays true; the model is tagged at each merge.
30. **The dispensation's end** arrives: its owner and the board are told; the vendor has fixed the method; it is closed.
31. **Finish › merge** when the target is reached. The project's charter, decisions, dispensation, reports and studies remain the record of why Fynbos Mutual's architecture is as it is.

### The screens

Send a child for merge; review a merge request; tag a model; finish a project.

## What made Fynbos Mutual work

- The **question** was agreed before any modelling.
- Every **deliverable** traced back to a stakeholder's concern.
- **Facts in the model, reasons in the project.**
- Changes were **private until reviewed**, committed with reasons.
- The target was a **child**, so finishing was a merge.
- The board saw **confidence**, not just a date.

## Ridgeview City Council: where it differs

Ridgeview City Council is an invented local government. Its sample is a TOGAF project on the **Government model template**; it differs from Fynbos Mutual in three ways.

**The reference model is the Government Reference Model.** It is joined in the role Reference. In Phase B the council's departments, agencies and services are placed against its sectors, functions and services. Two things come out that a private company's project rarely shows: **shared functions** (three departments each run their own permits and licensing service, all three placed against the same GRM function), and **the drivers for change** of each sector, which give the vision its reasons in the public sector's own terms.

**Stakeholders and drivers are public.** The stakeholders start with the political head, the accounting officer, the departments, citizens and businesses, and the oversight bodies. Drivers come from policy, legislation and the budget vote; requirements include records, transparency and the protection of personal information.

**Approval is gated.** The plan has a gate at each approval: the business case, procurement, the oversight body. Each gate is a milestone with its sign-off people; the project does not pass it until the sign-off is recorded. The roadmap's transitions follow the budget years.

What stays the same: the charter, stakeholders and concerns, the ADM, the gaps and plan, governance and finishing all work as in Fynbos Mutual.

### The screens

Use an industry pack; run a gap analysis between models; make a model of common elements; add a calendar event.

## Karoo Re: where it differs

Karoo Re is a reinsurer, its model made from the ArchiMate 4 template. Its sample is a **Risk and security architecture** project; it differs from Fynbos Mutual in that the question is not what to build but what is at risk and how it is protected, and every phase has a risk and security task.

| Phase | What the project does |
| --- | --- |
| **Preliminary** | Risk appetite and business impact agreed with the chief risk officer |
| **A** | Security in the vision: what must be protected, and from what |
| **B** | The risk assessment and the **risk register**: each risk with its likelihood, impact, score, residual risk, treatment and the controls that reduce it |
| **C** | Classification of the data and applications |
| **D** | The security of the technology |
| **E and F** | The mitigation plan: the controls to add, as work packages |
| **G** | Audit, and the **residual risk signed off** by the architecture board |
| **H** | Changes in risk handled as they arise |
| **Requirements** | The security requirements, traced to what realises them |

**The risk register** is the governance log's risk records read with the risks in the project's models; risks in the models not yet in the log are listed and logged in one step, worst residual risk first. The sample has two risks with controls, logged. A **Monte Carlo risk study** on the register adds up the year's possible losses, before and after the controls, using the organisation's risk scale.

**How it ends** is different too: the board signs off the residual risk in Phase G, then the target (the architecture with the controls in place) is merged into the current state.

### The screens

Log a governance record; read the governance log; run a compliance review; record a sign-off.
