"""How to read each report (R15.3; owner, 2 Dec 2026, 12:29: "report needs to have how it will be interpreted"; D1065).

For every report, written for that report: what good looks like, what to watch for, what to do about it, the data it
needs and what it cannot tell you. The website's report pages are made from it (tools/build_report_pages.py), beside the
dashboard's own charts and columns, read from the dashboards themselves (eax/setup/superset_reports.py), so a page
always names what the dashboard really shows.

The views (VP) and audience dashboards (AU) follow one pattern each, filled in with the report's own types, attribute
and reports, in reading(); every other report has its own text here.

reading(report, view=None) -> {"good", "watch", "act", "needs", "cannot"}
"""

from __future__ import annotations

R: dict[str, dict[str, str]] = {
    "MO": {
        "good": "Every type you care about has entities, and the recent changes run up to the last week or two.",
        "watch": "Types with none or a handful of entities, and a list of recent changes that stops weeks ago.",
        "act": "Open the thin types with their owners and fill them; ask whoever owns a quiet model whether it is still kept.",
        "needs": "Only the model's entities and its change history.",
        "cannot": "Whether what is there is right: that is the quality reports (QR-01 to QR-04)."},
    "SR-01": {
        "good": "Every application has an owner, a lifecycle, a criticality, an annual cost and a TIME classification.",
        "watch": "Blanks in owner, cost or TIME; high cost marked Tolerate or Eliminate; Invest on low criticality; go-live or retirement dates in the past that still say active.",
        "act": "Send the blanks to the owners to complete; take the high-cost Tolerate and Eliminate applications to the portfolio review.",
        "needs": "Application entities with owner, lifecycle, criticality, annual cost, vendor, hosting and TIME filled.",
        "cannot": "How applications are used or how well they work for people: TIME and fit are what someone recorded."},
    "SR-02": {
        "good": "A tree a few levels deep with every capability owned, and every leaf capability supported by at least one application.",
        "watch": "Capabilities with no applications (done by hand, or not modelled), many applications on one capability (overlap), low maturity on high criticality.",
        "act": "Confirm the unsupported ones with the business; send overlaps to SR-25; put low-maturity critical capabilities on the investment list.",
        "needs": "Capabilities with a parent, level, owner, maturity and criticality, and relationships from applications to them.",
        "cannot": "Whether a capability is really performed well: maturity is an assessment someone recorded."},
    "SR-03": {
        "good": "Every component has a vendor, a version and an end-of-life date, and none is past it.",
        "watch": "End of life already passed or within the next year; missing versions or vendors.",
        "act": "Plan an upgrade or replacement for each component near its end of life (SR-17, SR-23); fill the blanks from the CMDB.",
        "needs": "Technology entities with vendor, version, lifecycle and an end-of-life (retirement) date.",
        "cannot": "Support contracts or security patch levels unless they are recorded as attributes."},
    "SR-04": {
        "good": "Every data entity has an owner and a classification.",
        "watch": "Restricted or confidential data with no owner; data entities with no classification at all.",
        "act": "Agree owners with the data governance group; check who touches the restricted data in SR-11 and TM-07.",
        "needs": "Business and data objects with owner and data classification.",
        "cannot": "Where the data physically lives, or its volume."},
    "SR-05": {
        "good": "Each process has an owner and at least one role that performs it, and the levels go as deep in each area as decisions need.",
        "watch": "Processes with no role (unassigned work); one role on very many processes (a bottleneck); an area that stops at level 1.",
        "act": "Assign roles with the process owners; look again at the overloaded roles in SR-13.",
        "needs": "Processes and functions with parent, level, owner and domain, and relationships from actors and roles to them.",
        "cannot": "How long processes take or how often they run."},
    "SR-06": {
        "good": "Each integration has a source, a target and what flows, and the busiest applications are known.",
        "watch": "One application at the end of very many links (a hub whose change ripples widely); interfaces with no flows (perhaps unused).",
        "act": "Check hubs before any change to them (SR-22); ask whether flow-less interfaces can be retired.",
        "needs": "Flow, serving and similar relationships between applications and interfaces, with what flows.",
        "cannot": "Volumes, frequency or whether an integration is real-time or batch, unless recorded."},
    "SR-07": {
        "good": "Every stakeholder has concerns recorded, and every actor has a role.",
        "watch": "Stakeholders with no concerns; actors with no role; domains with nobody in them.",
        "act": "Fill in concerns before engagement planning; give each actor its role.",
        "needs": "Actors, roles, collaborations and stakeholders, and their relationships.",
        "cannot": "How engaged or supportive a stakeholder is: that is the project's stakeholder map."},
    "SR-08": {
        "good": "Every driver leads to a goal, every goal to an outcome, and every requirement is realised by something.",
        "watch": "Goals with no outcome, requirements nothing realises, drivers nobody acted on.",
        "act": "Take the open goals and requirements to their owners: realise them, or retire them on purpose.",
        "needs": "Drivers, goals, outcomes, principles, requirements, constraints and assessments, with influence and realisation relationships.",
        "cannot": "Whether a goal was met: that is TC-07's measures."},
    "SR-09": {
        "good": "Each capability has one main application, and each application supports at least one capability.",
        "watch": "Capabilities with several applications (overlap) or none; applications supporting nothing (candidates to retire, or not linked yet).",
        "act": "Take overlaps to SR-25; link or question the applications that support nothing.",
        "needs": "Applications and capabilities, and the relationships between them.",
        "cannot": "How well an application covers a capability, only that it is linked."},
    "SR-10": {
        "good": "Every process is served by the applications it really uses.",
        "watch": "Processes with no application (manual, or not modelled); applications serving no process.",
        "act": "Confirm the manual processes with their owners; they are candidates for automation.",
        "needs": "Applications and processes, and serving relationships between them.",
        "cannot": "How much of a process an application automates."},
    "SR-11": {
        "good": "Each data entity has one application that creates it (its master), and the rest read it.",
        "watch": "Several applications creating or updating the same data (more than one master); data nobody creates; deletes nobody expected.",
        "act": "Agree one master for each data entity; take the others to the integration design.",
        "needs": "Access relationships from applications to data, with the access type (create, read, update, delete).",
        "cannot": "Which fields are touched, only the data entity as a whole."},
    "SR-12": {
        "good": "Every application runs on technology that is current.",
        "watch": "Applications with no technology recorded; many applications on one component that is near its end of life.",
        "act": "Fill the hosting from the CMDB; look at the shared components in SR-17 and SR-23.",
        "needs": "Applications, technology, and the relationships between them.",
        "cannot": "Capacity or performance."},
    "SR-13": {
        "good": "Each process has an owner and the roles that do it; no role carries far more than the others.",
        "watch": "Processes with no role; one role on many processes.",
        "act": "Balance the load with the process owners; record the missing roles.",
        "needs": "Processes, actors and roles, and assignment relationships.",
        "cannot": "How many people fill a role."},
    "SR-14": {
        "good": "Every value stream stage is enabled by at least one capability.",
        "watch": "Stages with no capability: the value stream has a gap there.",
        "act": "Find or add the capability, and check it has applications in SR-09.",
        "needs": "Value streams and their stages, capabilities, and the relationships between them.",
        "cannot": "How long a stage takes or what it costs."},
    "SR-15": {
        "good": "Flows are spread out, with each one known by source and target.",
        "watch": "A few applications at the centre of most flows; pairs that flow both ways in tangles.",
        "act": "Treat the central applications as hubs in any change; consider an integration layer where tangles grow.",
        "needs": "Flow relationships between applications.",
        "cannot": "What each flow carries in volume or timing."},
    "SR-16": {
        "good": "Critical capabilities are well supported and mature.",
        "watch": "Hot cells: critical capabilities with few applications or low maturity; cold ones carrying many applications.",
        "act": "Put the critical, weak capabilities on the investment list; look at the over-served ones for rationalisation.",
        "needs": "Capabilities with maturity and criticality, and the applications linked to them.",
        "cannot": "The reasons behind a low maturity score."},
    "SR-17": {
        "good": "Nothing is past its end of life, and what ends in the next two years has a plan.",
        "watch": "Anything past its end of life; a year with many ends at once.",
        "act": "Raise a work package for each component near its end of life; spread upgrades over the years.",
        "needs": "Technology with lifecycle and an end-of-life date.",
        "cannot": "Extended support you may have bought, unless recorded."},
    "SR-18": {
        "good": "Most applications sit in Invest or Tolerate, and the TIME set on each matches where its fit puts it.",
        "watch": "Low functional and low technical fit marked Invest; a TIME that disagrees with the fit; many in Migrate with no plan.",
        "act": "Review the disagreements with the owners; turn Migrate and Eliminate into work packages.",
        "needs": "Applications with functional fit, technical fit and a TIME classification.",
        "cannot": "Cost or business value on its own: read it with SR-01 and SR-20."},
    "SR-19": {
        "good": "Critical applications are technically healthy.",
        "watch": "High criticality with low technical fit: the top-left corner is where outages hurt most.",
        "act": "Put those applications first in the technical debt plan.",
        "needs": "Applications with criticality and technical fit.",
        "cannot": "Incident history, unless recorded."},
    "SR-20": {
        "good": "The most expensive capabilities are the most important ones.",
        "watch": "Large spend on capabilities that matter little; capabilities with no cost because their applications have none.",
        "act": "Question spend that does not match importance; fill the missing costs.",
        "needs": "Applications and technology with annual cost, linked to the capabilities they support.",
        "cannot": "Exact allocation: shared costs are counted against every capability they support."},
    "SR-21": {
        "good": "Spend is spread so no single vendor's failure or price change would hurt badly.",
        "watch": "One vendor holding most of the cost or most critical applications.",
        "act": "Take concentration to procurement and the risk register; plan alternatives for the riskiest.",
        "needs": "Applications and technology with vendor and annual cost.",
        "cannot": "Contract terms or the vendor's own health."},
    "SR-22": {
        "good": "You know, before a change, everything it touches up to four steps away.",
        "watch": "A long list of dependants, especially critical ones close to the entity.",
        "act": "Share the list with the owners of what depends on it before deciding the change.",
        "needs": "Relationships between the entities; the more complete they are, the truer the list.",
        "cannot": "What is not modelled: a missing relationship is a missing dependant."},
    "SR-23": {
        "good": "No application or capability depends on technology past or near its end of life.",
        "watch": "Critical applications on technology that is phasing out.",
        "act": "Raise the work to move them before the end-of-life date.",
        "needs": "Technology end-of-life dates and the relationships from applications and capabilities to it.",
        "cannot": "The real risk of running out-of-support technology, which depends on your environment."},
    "SR-24": {
        "good": "Components with many dependants have alternatives.",
        "watch": "High dependants with no alternative: a single point of failure.",
        "act": "Plan resilience or an alternative for the top of the list; record it in the risk register.",
        "needs": "Relationships between applications and technology.",
        "cannot": "Failover that exists outside the model."},
    "SR-25": {
        "good": "Each capability is served by one application, or overlaps are deliberate.",
        "watch": "Capabilities with many applications, especially with high combined cost.",
        "act": "Take the largest overlaps to a rationalisation review; record the decision.",
        "needs": "Applications linked to capabilities, with cost.",
        "cannot": "Whether two applications really do the same thing: only that they are linked to the same capability."},
    "SR-26": {
        "good": "Every type and owner close to 100% complete.",
        "watch": "Owners or types well below the rest; the entities missing required values.",
        "act": "Send each owner their list of missing values.",
        "needs": "Attributes marked required in the metamodel.",
        "cannot": "Whether a value is correct, only that it is there."},
    "SR-27": {
        "good": "Few orphans: entities connect to the rest.",
        "watch": "Many entities with no relationships, no parent and no children.",
        "act": "Link them, or retire those nobody needs.",
        "needs": "Only the model.",
        "cannot": "Whether an entity is meant to stand alone."},
    "SR-28": {
        "good": "No pairs above the similarity you treat as a duplicate.",
        "watch": "Pairs scoring near 1: likely the same thing entered twice.",
        "act": "Merge the real duplicates with the duplicate finder; mark the rest as different.",
        "needs": "Entity names.",
        "cannot": "Duplicates with quite different names."},
    "SR-29": {
        "good": "Steady change week by week, by several people.",
        "watch": "Long quiet spells; all changes by one person; bursts with nothing after.",
        "act": "Ask whether a quiet model is still kept; spread ownership.",
        "needs": "The change history.",
        "cannot": "Why something changed: read the commit messages."},
    "SR-30": {
        "good": "Changes from the source model are the ones you meant.",
        "watch": "Removed entities you did not expect; changes to content that should follow the source.",
        "act": "Take changes from the parent, or send yours back, as the model's role says.",
        "needs": "A model made from another.",
        "cannot": "Changes in the source made after the comparison."},
    "HM": {
        "good": "Pick-list values spread as you expect, with few left blank.",
        "watch": "A large blank share; one value holding almost everything (often a default left in place).",
        "act": "Fill the blanks; check whether a dominant value was chosen or defaulted.",
        "needs": "Pick-list attributes filled.",
        "cannot": "Whether each value is right."},
    "TC-01": {"good": "Each principle has a priority, an owner and the goals it supports.", "watch": "Principles with no goal or no owner.",
              "act": "Link them to goals, or retire them.", "needs": "Principles and goals, with influence relationships.",
              "cannot": "Whether a principle is followed: that is the compliance review."},
    "TC-02": {"good": "Every stakeholder has the drivers, goals and requirements they care about.", "watch": "Stakeholders with no concerns.",
              "act": "Record concerns before planning engagement.", "needs": "Stakeholders and motivation elements, related.",
              "cannot": "Their attitude or influence."},
    "TC-03": {"good": "Each driver leads through assessments and goals to outcomes and requirements.", "watch": "Chains that stop half way.",
              "act": "Complete or retire the broken chains with their owners.", "needs": "Drivers, assessments, goals, outcomes and requirements, related.",
              "cannot": "Whether the outcome was reached."},
    "TC-04": {"good": "Each requirement has a priority and something that realises it.", "watch": "High-priority requirements nothing realises.",
              "act": "Assign them to work packages or solutions.", "needs": "Requirements with priority, and realisation relationships.",
              "cannot": "Whether the realisation is complete."},
    "TC-05": {"good": "Each location lists what is there.", "watch": "Locations with nothing at them; technology with no location.",
              "act": "Record where things are; close or merge empty locations.", "needs": "Locations and relationships to them.",
              "cannot": "Distances or network links between locations."},
    "TC-06": {"good": "Each product lists its services and the business objects it carries.", "watch": "Products with no services.",
              "act": "Complete the product structure with the product owners.", "needs": "Products, services and business objects, related.",
              "cannot": "Revenue or customers."},
    "TC-07": {"good": "Each goal and outcome has a measure.", "watch": "Goals with nothing to measure them.",
              "act": "Agree a measure for each goal.", "needs": "Goals and outcomes with measures recorded.",
              "cannot": "The measured values over time, unless recorded."},
    "TC-08": {"good": "Work packages and plateaus have dates that follow each other.", "watch": "Work packages with no dates; overlaps you did not plan.",
              "act": "Date them; check the order with the project.", "needs": "Work packages, deliverables and plateaus with dates.",
              "cannot": "Progress: that is the project's tasks."},
    "TC-09": {"good": "Each role has the actors that fill it and the processes it performs.", "watch": "Roles nobody fills; roles that do nothing.",
              "act": "Fill or retire them.", "needs": "Roles, actors and processes, related.", "cannot": "Headcount."},
    "DR-01": {"good": "Upstream and downstream both make sense for the entity you chose.", "watch": "A long downstream list: a change here reaches far.",
              "act": "Tell the owners downstream before changing it.", "needs": "Relationships between entities.",
              "cannot": "Links that are not modelled."},
    "DR-02": {"good": "The two types relate where you expect.", "watch": "Empty rows or columns: entities with no link to the other type.",
              "act": "Link or question the empty ones.", "needs": "Relationships between the two types you chose.",
              "cannot": "The strength of a link."},
    "DR-03": {"good": "Each technology traces up to the value streams it supports.", "watch": "Technology that reaches many value streams; chains that break.",
              "act": "Treat wide-reaching technology as critical; repair broken chains.", "needs": "The chain of relationships from technology to value streams.",
              "cannot": "Anything a missing link hides."},
    "DR-04": {"good": "Few entities in the highest bands.", "watch": "Entities with many dependants: the hot spots.",
              "act": "Check resilience and change plans for the hot spots; set the bands to what you treat as high.",
              "needs": "Relationships between entities.", "cannot": "Dependencies outside the model."},
    "GR-01": {"good": "Each analysis says which baseline and target it compared and when.", "watch": "Analyses compared long ago, before the models moved on.",
              "act": "Compare again before relying on an old one.", "needs": "Gap analyses run on models or tags.",
              "cannot": "What changed in the models since."},
    "GR-02": {"good": "The gaps by domain match the plan's scope.", "watch": "Large eliminated or new counts in a domain nobody planned to change.",
              "act": "Confirm them with the domain owners.", "needs": "Gap analyses.", "cannot": "Why an element changed."},
    "GR-03": {"good": "Each baseline element is kept, changed or eliminated on purpose, and each new one is needed.", "watch": "Eliminated elements with nothing new in their place.",
              "act": "Check that what they did is covered by something in the target.", "needs": "A gap analysis between a baseline and a target.",
              "cannot": "The cost of closing a gap."},
    "GR-04": {"good": "Every gap has a resolution and a work package.", "watch": "Gaps still unresolved.",
              "act": "Resolve them, then plan the work packages (migration planning).", "needs": "Gaps with resolutions and work packages.",
              "cannot": "Whether the work package is done."},
    "GR-05": {"good": "The Gap entities in the models match the analyses they came from.", "watch": "Gap entities from analyses since run again.",
              "act": "Bring them up to date, or remove the old ones.", "needs": "Gaps added to the models.", "cannot": "Gaps not added to a model."},
    "QR-01": {"good": "Scores high and rising, with completeness, rules and freshness all healthy.", "watch": "A score falling, or one part far below the others.",
              "act": "Start with the weakest part in QR-02 and QR-03.", "needs": "Quality measured (it runs on a schedule).",
              "cannot": "Whether the content is true, only that it is complete, consistent and fresh."},
    "QR-02": {"good": "No type or owner far behind.", "watch": "The weakest first: the types and owners at the top.",
              "act": "Give each owner their part of QR-03.", "needs": "Quality measured.", "cannot": "The cause of the gaps."},
    "QR-03": {"good": "A short list.", "watch": "Missing required values and failing rules on critical entities.",
              "act": "Work through it by owner; measure again to see it shrink.", "needs": "Quality measured.",
              "cannot": "Findings since the last measurement."},
    "QR-04": {"good": "No errors; few warnings.", "watch": "Rules failed by many entities: the rule may be wrong, or the data is.",
              "act": "Fix the data, or change the rule with the Model Admin.", "needs": "Quality rules on the model.",
              "cannot": "Rules nobody has written."},
    "KR-01": {"good": "The trends move the way your plans say: cost down where you rationalise, quality up, Eliminate shrinking.",
              "watch": "Flat or reversed trends after a plan said otherwise.",
              "act": "Bring the trend to the steering committee with the plan beside it.",
              "needs": "KPIs kept on the 1st of every month and at every tag.", "cannot": "Why a figure moved."},
}

MATRIX = {"good": "Rows and columns relate where you expect, and no row or column is empty.",
          "watch": "Empty rows or columns: {a} or {b} that relate to nothing on the other side.",
          "act": "Link the empty ones, or ask whether they are still needed.",
          "needs": "{a} and {b}, and the relationships between them.",
          "cannot": "How strong or important a link is, only that it exists."}


def _words(names) -> str:
    import re
    return ", ".join(re.sub(r"(?<!^)(?=[A-Z])", " ", n) for n in names or []) or "the types it shows"


def reading(report: dict, view: dict | None = None, gathers: list[str] | None = None) -> dict[str, str]:
    """How to read one report: its own text, or its family's pattern filled in with its own types and reports."""
    code, family = report["code"], report.get("family")
    if code in R:
        return dict(R[code])
    if family == "TOGAF matrix":
        a, b = _words(report.get("a_types")), _words(report.get("b_types"))
        return {k: v.format(a=a, b=b) for k, v in MATRIX.items()}
    if family == "View" and view:
        types, heat = _words(view.get("element_types")), view.get("heat_attribute", "its attribute")
        return {"good": f"Every element type the view shows ({types}) has entities, related as the view expects, "
                        f"and {heat} is filled.",
                "watch": f"Types with no entities (that part is not modelled), elements with no relationships, and blanks in {heat} "
                         "on the heat map.",
                "act": f"Fill the missing parts with their owners, then show the view to the people it is for: {view.get('stakeholders', 'its stakeholders')}.",
                "needs": f"Entities of {types}, their relationships, and {heat}.",
                "cannot": "Anything outside its types: it shows one concern at a time, by design."}
    if family == "Audience":
        inside = ", ".join(gathers or []) or "the reports it gathers"
        return {"good": "The headline charts look as you expect for this audience, with no empty charts.",
                "watch": "Empty charts (the reports behind them have no data yet) and any chart that has moved since last time.",
                "act": f"Open the report behind a chart to look closer: {inside}.",
                "needs": "The data each gathered report needs.",
                "cannot": "Anything the gathered reports do not show."}
    return {"good": "", "watch": "", "act": "", "needs": "", "cannot": ""}
