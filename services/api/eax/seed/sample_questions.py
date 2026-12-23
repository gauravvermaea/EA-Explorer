"""Key questions for the sample projects (owner, 9 Nov 2026, D341): laptop only, with the sample data, made once per
project (a project that has key questions already is left alone). Every name is invented.

Each sample project gets the questions its kind of work answers, in every state, so the Key questions tab can be tried
at once: open; answered (a summary pointing to the views, a page of the project, a document when there is one),
waiting for the stakeholder; accepted by user_stakeholder in the application; accepted as recorded by a contributor
for a stakeholder outside the application; rejected and opened again. Some answers use a placeholder view (a
text, or an empty file made in the project's files when Documents is up).
"""

from __future__ import annotations

import contextlib

from sqlalchemy import text

# a question: (question, asked by, expected answer or approach, views, what happens, answer, placeholder[, template key])
#   template key: one of the template's suggested questions (D1262): its question, asker and approach are the
#   template's own (project_templates.json), so the warning on the project home counts it
#   what happens: open | answered | accepted (user_stakeholder, in the application) | recorded (accepted, recorded for
#   the one who asks) | rejected (rejected with a reason, open again) | reopened (accepted, then opened again)
#   placeholder: None or {name, kind: text | file, file_type, description}
#   answer: rich text (HTML, cleaned on the way in) or plain text (one paragraph)
Q = tuple
GENERIC: list[Q] = [
    ("Which stakeholders does this work affect, and what does each need from it?", "Project sponsor",
     "A stakeholder map with each one's concerns, and the views that answer them.", ["VP-14"], "accepted",
     "The stakeholder map lists every group with its power, interest and concerns; each concern is mapped to the view "
     "that answers it. See the Stakeholders tab and the Stakeholder view.", None),
]
BY_TEMPLATE: dict[str, list[Q]] = {
    "transformation": [
        ("What is the impact of removing the legacy claims application?", "Chief Information Officer",
         "Show what integrates with it and which processes use it: an application cooperation view and a process-to-application map.",
         ["VP-11", "VP-08"], "accepted",
         "<p><b>Eleven interfaces and four claims processes use it.</b></p><ul><li>Seven interfaces move to the claims hub in "
         "the transition state; the other four retire with it.</li><li>First notice of loss and assessment are the processes "
         "to re-point first; payments and recoveries follow.</li></ul><p>See the application cooperation and usage views.</p>", None),
        ("What does the target look like, domain by domain?", "Head of Claims",
         "One layered view of the target: business, application and technology.", ["VP-05"], "recorded",
         "The layered view of the 2028 target: straight-through claims on the claims hub, with the document service and "
         "payments shared with policy administration.", None),
        ("In which order do we move, and what does each transition deliver?", "Chief Operating Officer",
         "A migration view through the transition state, and the work packages that deliver it.", ["VP-24", "VP-25"], "answered",
         "One transition state in 2027: the claims hub and digital first notice of loss go live; assessment and payments "
         "follow in 2028. The work packages are on the migration view.", None),
        ("What will it cost to run the claims estate after 2028?", "Chief Financial Officer",
         "A run-cost comparison of today against the target, from the application portfolio.", [], "rejected",
         "Run cost falls by a fifth once the legacy claims application is retired.",
         {"name": "Claims run-cost comparison", "kind": "file", "file_type": "xlsx",
          "description": "Today's and the target's run cost per application, from the portfolio."}),
        ("Which capabilities are weakest today?", "Head of Claims", "A capability map with today's maturity as a heat map.", ["VP-19"], "open", "", None),
    ],
    "document-as-is": [
        ("Which applications do we run, and who owns each?", "Chief Information Officer",
         "The application structure and the organisation that owns each application.", ["VP-02", "VP-01"], "accepted",
         "Forty-two applications, each with its business owner and support team; nine have no named owner and are flagged.", None),
        ("Where is our data held?", "Data protection officer", "The information structure and the applications that hold each data object.",
         ["VP-03"], "answered", "Policy and claims data sit in two systems; customer data is copied into five. The copies are listed with their owners.", None),
        ("What runs on which infrastructure?", "Head of Infrastructure", "A technology view of the data centre and the cloud tenancy.",
         ["VP-04"], "open", "", None),
    ],
    "new-product": [
        ("What will the pet insurance product offer, and through which channels?", "Head of Product",
         "A product view: the product, its services and the channels that sell it.", ["VP-07"], "accepted",
         "Two cover levels sold online and through vets' practices; claims are paid to the vet directly.", None),
        ("Which capabilities must we build, and which can we reuse from the group?", "Chief Operating Officer",
         "The capability map of the target, marking the capabilities the group already has.", ["VP-19"], "answered",
         "Underwriting, billing and claims payment are reused from Fynbos Commercial; vet network management is new.", None),
        ("How does the launch serve the group's strategy?", "Chief Executive", "Goal and outcome realisation for the launch.",
         ["VP-15", "VP-21"], "open", "", None),
    ],
    "copy-for-reports": [
        ("What should the board see each quarter?", "Company secretary", "One layered summary and three measures, the same every quarter.",
         ["VP-05"], "recorded", "The board pack's layered summary and the three measures were agreed with the company secretary.", None),
    ],
    "update-and-merge": [
        ("What changed in Karoo Digital since the last refresh?", "Head of Digital", "The changes in the child copy, before they merge back.",
         ["VP-05"], "answered", "Two new channels and the retirement of the old quote engine; see the layered view and the change log.", None),
    ],
    "scenario-planning": [
        ("Build or buy: which scenario serves the policy platform goal better?", "Board",
         "Goal realisation for each scenario, and the gaps each leaves.", ["VP-15", "VP-26"], "accepted",
         "Buying closes the gaps sooner and at lower risk; building keeps the pricing engine in house. The board chose to buy.", None),
        ("Which capabilities change in each scenario?", "Chief Operating Officer", "A capability map per scenario.", ["VP-19"], "accepted",
         "Policy administration and product configuration change in both; only building changes pricing.", None),
    ],
    "regulatory-change": [
        ("Which requirements does the conduct standard put on us?", "Head of Compliance",
         "The requirements, traced to the parts of the architecture that meet them.", ["VP-16"], "accepted",
         "Twenty-three requirements; nineteen are met today, four need changes to the advice and complaints processes.", None),
        ("Where are we not compliant today?", "Chief Risk Officer", "A gap view of today against the compliant target.", ["VP-26"], "answered",
         "The four gaps are in advice records, complaints turnaround and disclosure at sale.",
         None),
        ("How will we show the regulator we comply?", "Head of Compliance", "An evidence pack per requirement.", [], "open", "",
         {"name": "Regulator evidence pack outline", "kind": "file", "file_type": "docx",
          "description": "The evidence for each requirement, to fill in as the changes land."}),
    ],
    "cloud-migration": [
        ("What is the impact of moving the core platforms to the cloud?", "Chief Information Officer",
         "What runs where today and in the target, and what depends on it.", ["VP-04", "VP-13"], "accepted",
         "The core platforms move in three waves; the two batch interfaces to the reinsurance bureau need re-hosting first.", None),
        ("Which applications move in each wave?", "Head of Infrastructure", "The migration view and its work packages.", ["VP-24"], "recorded",
         "Wave 1: the eight stateless services; wave 2: policy and claims; wave 3: the data warehouse.", None),
        ("What is left in the data centre after the last wave?", "Chief Financial Officer", "A gap view of the data centre against the target.",
         ["VP-26"], "reopened", "Nothing but the archive server, which retires in 2029.", None),
    ],
    "app-rationalisation": [
        ("Which applications can we retire without hurting the business?", "Chief Information Officer",
         "Application usage by process, and the gaps retiring each one would leave.", ["VP-08", "VP-26"], "accepted",
         "<p>Fourteen applications can go without leaving a gap:</p><ul><li>nine are used by no process today;</li>"
         "<li>five serve only processes another application already serves.</li></ul><p>The gap view lists each one.</p>", None),
        ("What is the impact of removing an application?", "Head of Operations",
         "For any application: what integrates with it and which processes use it.", ["VP-11", "VP-08"], "answered",
         "The application cooperation view shows each application's interfaces; the usage view shows the processes. "
         "Together they are the impact check run before any retirement.", None),
        ("Which applications overlap?", "Enterprise architect", "The application structure grouped by the capability each serves.",
         ["VP-02"], "open", "", None),
    ],
    "operating-model": [
        ("Which services should the group share?", "Group Chief Executive", "The organisation and the processes each business runs, side by side.",
         ["VP-01", "VP-10"], "accepted", "Finance, HR and procurement are shared; each business keeps sales and claims.", None),
        ("What resources does the shared service centre need?", "Group Chief Financial Officer", "A resource map of the shared services.",
         ["VP-22"], "open", "", None),
    ],
    "capability-planning": [
        ("Which capabilities should we invest in first?", "Executive Committee",
         "The capability map with maturity and importance, and the value streams each serves.", ["VP-19", "VP-20"], "accepted",
         "Claims assessment and customer data management: both critical and at maturity 1.", None),
        ("What outcomes will the investments deliver?", "Chief Financial Officer", "Outcome realisation for each investment.", ["VP-21"], "answered",
         "Shorter claim cycles and fewer data errors, each with a measure and a date.", None),
    ],
    "health-check": [
        ("How healthy is Karoo Operations' architecture against the reference model?", "Chief Information Officer",
         "A layered view read against the reference model, and the principles it breaks.", ["VP-05", "VP-17"], "recorded",
         "Sound in the business domain; three principles broken in the application domain (duplicate customer data, no "
         "single sign-on, point-to-point interfaces).", None),
    ],
    "solution-architecture": [
        ("How does the broker portal fit with what we already run?", "Head of Broker Distribution",
         "The application cooperation view of the portal with the estate.", ["VP-11"], "accepted",
         "The portal calls policy administration and rating through the integration layer; nothing new is built in the core.", None),
        ("Which services must the portal realise?", "Product owner", "Service realisation from the broker's point of view.", ["VP-12"], "answered",
         "Quote, bind and endorse; claims notification follows in the second release.", None),
        ("Where will it be deployed?", "Head of Infrastructure", "Implementation and deployment of the portal.", ["VP-13"], "open", "",
         {"name": "Broker portal deployment notes", "kind": "text", "description": "To be replaced by the deployment view once the hosting choice is made."}),
    ],
    "due-diligence": [
        ("What would we take on if Fynbos buys Karoo Re?", "Group Chief Executive",
         "Karoo Re's applications and capabilities, and the gaps against the Fynbos group.", ["VP-02", "VP-19", "VP-26"], "accepted",
         "Karoo Re brings a sound reinsurance capability and nine applications, three of which duplicate the group's.", None),
        ("What would integration cost?", "Group Chief Financial Officer", "The gap view priced per gap.", ["VP-26"], "rejected",
         "About a year of work for one team.", None),
    ],
    # Release 12 (D879): the questions each new kind of work answers
    "agile": [
        ("What does this sprint deliver, and who accepts it?", "Product owner",
         "The sprint's agreed phases and deliverables, and the backlog view of the epics and features it changes.", ["VP-57"], "answered",
         "Sprint 2 delivers the claims-lodgement target architecture (phases B and C); the product owner accepts it at the "
         "sprint review. See the Agile backlog view.", None),
        ("Which capabilities does the claims app change?", "Head of Claims", "The epics and features against the capability map.",
         ["VP-57", "VP-19"], "open", "", None),
    ],
    "digital-transformation": [
        ("Where are our customers' journeys weakest?", "Chief Digital Officer",
         "The value stream map with each stage's capabilities, coloured by maturity.", ["VP-20", "VP-19"], "accepted",
         "Claims and renewals are the weakest stages: the capabilities behind them are at maturity 1 or 2.", None),
        ("In which order do we move, and what does each transition give the customer?", "Chief Executive",
         "The roadmap of transitions and the benefits of each.", ["VP-24"], "open", "", None),
    ],
    # the EA capability kind of project: its template's twelve suggested questions (D1262), made as the wizard makes
    # them (each keeps its suggestion's key), in every state, so the project home's warning shows the ones still to be
    # accepted (owner, 23 Dec 2026: the videos on the architecture project's set-up, D1268); the two of before follow
    "ea-capability": [
        ("Which work will the EA capability support: strategy, portfolio, projects or solutions, and in which order?",
         "Chief Information Officer", "", [], "accepted",
         "Portfolio first, then projects: the architecture board reviews every investment over R5 million from April, and "
         "every claims and policy project from July. Strategy support follows in 2028.", None, "what-it-serves"),
        ("What is the EA capability expected to achieve, for whom, and why now?", "Chief Information Officer", "", [],
         "accepted", "Fewer duplicate applications (eleven today), investment decisions with their reasons kept, and a "
         "repository the board trusts, before the claims transformation spends its budget.", None, "expected-outcomes"),
        ("How broad and how deep should the architecture work go?", "Chief Architect", "", [], "answered",
         "The whole enterprise at capability level 2, claims and policy administration to level 4, technology only "
         "where it hosts claims.", None, "depth-and-breadth"),
        ("Which parts of the EA capability are in place today, and which must be built or improved?", "Chief Architect",
         "", [], "open", "", None, "capability-model"),
        ("How will the EA team be organised: function-centric, strategy-centric or IT-centric?",
         "Chief Information Officer", "", [], "accepted",
         "IT-centric for the first year, reporting to the CIO, because the claims transformation is where the value is; "
         "reviewed in March 2028 for a move to strategy-centric.", None, "team-type"),
        ("Which roles and skills does the capability need, how many people, and how will the gaps be filled?",
         "Chief Architect", "", [], "rejected",
         "Four architects: a lead, two solution architects, a data architect.", None, "roles-skills-capacity"),
        ("How will architecture decisions be governed?", "Architecture board", "", [], "answered",
         "An architecture board every second Tuesday, decision records in the Governance log, dispensations for six "
         "months at most.", None, "governance"),
        ("Where does architecture join the organisation's existing processes?", "Programme management office", "", [],
         "recorded", "At project start-up (a charter needs an architect's review), at the budget round and at change "
         "approval.", None, "touch-points"),
        ("Which architecture principles will guide decisions, and who agreed them?", "Architecture board", "", [],
         "accepted", "Twelve principles, from the EA Explorer library, refined and agreed by the board on 3 March.", None,
         "principles"),
        ("What will the repository hold, in which framework, with which tools, and who keeps it current?", "Architects",
         "", [], "open", "", None, "content-and-repository"),
        ("How will success be measured?", "Chief Information Officer", "", [], "answered",
         "Duplicates down from eleven to four, every investment over R5 million reviewed, the repository's quality score "
         "above 80%: each with its baseline and owner as a project KPI.", None, "success-measures"),
        ("In which order will the capability be built, and what does each step deliver?", "Chief Architect", "", [],
         "open", "", None, "roadmap"),
        ("How mature is our architecture practice today?", "Chief Information Officer",
         "The architecture capability maturity survey, and the gap to the target.", [], "answered",
         "Level 2 overall: governance and the repository are weakest. See the maturity survey's results.", None),
        ("Who does what in architecture, and with which skills?", "Chief Architect",
         "The organisation map of the practice and the roles with their skill levels.", ["VP-01", "VP-28"], "open", "", None),
    ],
    "risk-security": [
        ("Which risks are still high once the controls are in place?", "Chief Risk Officer",
         "The risk register, coloured by residual risk.", ["VP-50"], "accepted",
         "One: customer data exposed through the portal stays medium until multi-factor sign-in is in place.", None),
        ("Which risks have no control?", "Internal audit", "Controls against risks: the rows with no control.", ["VP-51"],
         "rejected", "None found.", None),
    ],
    "data-governance": [
        ("Who owns our customer data, and which system is its master?", "Chief Data Officer",
         "The data ownership catalogue: each domain's owner, steward and system of record.", ["VP-54"], "answered",
         "The customer data domain is owned by the Chief Data Officer; the policy administration system is its system of record.", None),
        ("Where does the claims dashboard get its data?", "Head of Claims", "The data lineage view from source to report.",
         ["VP-56"], "open", "", None),
    ],
}
SAMPLE_PROJECT = [   # Protea Target Architecture 2028 (sample project): no template
    ("Which teams change in the 2028 target?", "Chief Operating Officer", "The organisation view, today against the target.",
     ["VP-01"], "answered", "Claims and policy servicing merge into one operations team; the broker desk moves to distribution.", None),
    ("How do our applications work together in 2028?", "Chief Information Officer", "The application cooperation view of the target.",
     ["VP-11"], "accepted", "Through the integration layer only: the twelve point-to-point interfaces are gone.", None),
]


def _suggested() -> dict[str, dict]:
    """The templates' suggested key questions by key (project_templates.json, D1262)."""
    import json
    from pathlib import Path
    doc = json.loads((Path(__file__).resolve().parent / "project_templates.json").read_text(encoding="utf-8"))
    return {q["key"]: q for t in doc["templates"] for q in t.get("key_questions") or []}


SUGGESTED = _suggested()


def _p(name, roles=("user",)):
    from .. import permissions as perms
    return perms.Principal(name, tuple(roles))


def run() -> list[str]:
    """Loads the sample key questions."""
    from .. import key_questions as kq
    from .. import notify
    from .. import permissions as perms
    from .. import projects as pj

    said: list[str] = []
    la, ar, pa, st = _p("user_lead_architect"), _p("user_architect"), _p("user_project_admin"), _p("user_stakeholder")
    real_notify = notify.create
    notify.create = lambda *a, **k: None          # no notifications for seed data
    token = perms.current.set(_p("user_super_admin", ("super-admin",)))
    try:
        with pj.connections(True) as conn:
            rows = conn.execute(text("""SELECT guid::text AS g, name, template_code FROM proj.projects
                                         WHERE (name LIKE '%(sample)' OR name LIKE '%(sample project)')
                                           AND status = 'active' AND coalesce(base_kind, '') = ''
                                           AND NOT EXISTS (SELECT 1 FROM proj.key_questions q WHERE q.project_id = projects.id)
                                         ORDER BY name""")).mappings().all()
            for r in rows:
                qs = (BY_TEMPLATE.get(r["template_code"] or "") or SAMPLE_PROJECT) + GENERIC
                n = _one_project(conn, kq, pj, r["g"], qs, la, ar, pa, st)
                said.append(f"{r['name']}: {n} key questions")
    finally:
        perms.current.reset(token)
        notify.create = real_notify
    return said


def _one_project(conn, kq, pj, pg: str, qs: list[Q], la, ar, pa, st) -> int:
    p = pj.project_row(conn, pg)
    doc = conn.execute(text("""SELECT guid::text FROM proj.documents WHERE project_id = :p AND item_id IS NOT NULL AND file_name <> ''
                                ORDER BY id LIMIT 1"""),
                       {"p": p["id"]}).scalar()
    for i, (question, asked_by, approach, vps, what, answer, ph, *key) in enumerate(qs):
        who = la if i % 2 == 0 else ar
        if key and key[0] in SUGGESTED:
            question, asked_by, approach = (SUGGESTED[key[0]][k] for k in ("question", "asked_by", "approach"))
        # a template's suggestion keeps its key (D1262), as the wizard's Key questions step gives it
        out = kq.add_question(conn, pg, who, {"question": question, "asked_by": asked_by, "approach": approach, "views": vps,
                                              **({"template_key": key[0]} if key else {})})
        qid = out["id"]
        if ph:
            kq.add_placeholder(conn, pg, who, {**ph, "questions": [qid]})
        if what == "open":
            continue
        # what the answer points to besides its views (they link by themselves): a deliverable of the project
        # when there is one, the minutes for a decision taken at the steering committee, the repository otherwise
        links = []
        if what == "recorded":
            links.append({"url": "https://intranet.example.org/ea/steering-committee/minutes", "label": "Steering committee minutes (sample link)"})
        if not vps and not ph:
            links.append({"url": f"#/projects/{pg}/repository", "label": "The project's repository"})
        body = {"answer": answer, "links": links, **({"documents": [doc]} if doc and i == 0 else {})}
        kq.answer(conn, pg, who, qid, body)
        if what == "accepted":
            kq.decide(conn, pg, st, qid, "accepted", "Agreed in the review.")
        elif what == "recorded":
            kq.record(conn, pg, pa, qid, {"by": asked_by, "decision": "accepted", "note": "Accepted by email after the steering committee."})
        elif what == "rejected":
            kq.decide(conn, pg, st, qid, "rejected", "Not enough: show the figures behind it, per application.")
        elif what == "reopened":
            kq.decide(conn, pg, st, qid, "accepted", "Agreed.")
            kq.reopen(conn, pg, la, qid, "The archive server's retirement moved to 2030: the answer needs updating.")
    with contextlib.suppress(Exception):  # the empty files of file placeholders, when Documents is up (otherwise from the tab); noqa: BLE001 - Documents not up yet
        kq.make_files(conn, pg, la)
    return len(qs)
