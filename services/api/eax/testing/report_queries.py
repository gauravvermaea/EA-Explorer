"""Report queries on a fixed data set (19.6 item 4; owner, 17 Dec 2026, 06:21: "in report testing only test queries not
UI"; 07:01: "report test write all batches"). Part of the reports suite, run first: no browser and no Superset. The run
makes a model of its own holding a small, fixed estate (data()), enters it through the API as a person would, commits
it, then reads each report's query in the rpt schema for that model only and compares the rows with the answer worked
out by hand from the data (CHECKS). A difference is a report giving a wrong answer. One result each:
"reports: query <code> <title>". The model is deleted at the end.

Every report has a check (154):
  base        MO, SR-01 to SR-30, HM, TC-01 to TC-09, TM-01 to TM-12, DR-01 to DR-04 and the 58 views (VP), straight
              after the commit
  quality     QR-01 to QR-04, after a quality measurement of the model
  KPI         KR-01, after a tag (a tag keeps the model's KPIs)
  gap         GR-01 to GR-05: the tag is the baseline; Customer Portal goes to Production, Mobile App is added and
              Legacy Reports deleted; a gap analysis kept in the model, Retire set on the eliminated gap, the gaps added
              as Gap entities
  audience    each of the 29 audience dashboards: every report it shows gave the right answer

The estate (a small lending business, 33 entities and 37 relationships, only those the ArchiMate 4 metamodel allows):
  applications   Core Banking, Loan Origination, Legacy Reports (no relationships), Customer Portal; Loan API (interface)
  capabilities   Lending (level 1) with Loan Approval (level 2) under it; Customer Management (level 1)
  technology     Mainframe (end of life a year ago), Oracle Database (in six months), Cloud Cluster (in five years),
                 Linux (none; its version "v9" breaks the version rule)
  data           Customer Record, Customer Records (a duplicate candidate, no relationships), Loan Agreement
  business       Approve Loan and Open Account (processes), Loan Service, Home Loan (product), Johannesburg (location),
                 Credit Officer (role), Branch Network and Head Office (business actors), Board (stakeholder)
  motivation     Grow lending (goal), Faster approvals (outcome), Mobile access (requirement), Cloud first (principle),
                 Digital competition (driver)
  strategy       Acquire a loan (value stream)
  migration      Cloud migration (work package, running), Cloud platform (deliverable), Target 2028 (plateau)
End-of-life and schedule dates are set from today, so the bands that depend on today always hold."""

from __future__ import annotations

import json
import time
import urllib.parse
from collections import Counter
from collections.abc import Callable
from datetime import date, timedelta
from decimal import Decimal

Record = Callable[..., None]
GAP_NAME = "the reports suite's gap analysis"
TAG_NAME = "the reports suite's baseline"
WAIT_S = 300


def dates(today: date) -> dict[str, str]:
    """The dates, from today: end of life past, within twelve months and later; the work package's start and end."""
    return {"past": (today - timedelta(days=365)).isoformat(), "soon": (today + timedelta(days=180)).isoformat(),
            "later": (today + timedelta(days=5 * 365)).isoformat(), "start": (today - timedelta(days=30)).isoformat(),
            "end": (today + timedelta(days=300)).isoformat()}


def data(today: date) -> tuple[list[dict], list[tuple[str, str, str, str]]]:
    """The fixed estate: (entities, relationships). An entity: key, type, name, values (attribute code: value), parent
    (a key, made first). A relationship: (source key, relationship type, target key, its name)."""
    d = dates(today)
    app = "ApplicationComponent"
    entities = [
        {"key": "CB", "type": app, "name": "Core Banking", "values": {
            "Owner": "Ops IT", "Lifecycle": "Production", "Criticality": 5, "Vendor": "Temenos", "Version": "12.1",
            "Hosting": "On-premises", "AnnualCost": 500000, "TimeClassification": "Invest", "FunctionalFit": 4,
            "TechnicalFit": 4}},
        {"key": "LO", "type": app, "name": "Loan Origination", "values": {
            "Owner": "Lending IT", "Lifecycle": "Production", "Criticality": 4, "Vendor": "Temenos", "Version": "3.2",
            "Hosting": "SaaS", "AnnualCost": 200000, "TimeClassification": "Migrate", "FunctionalFit": 4, "TechnicalFit": 2}},
        {"key": "LR", "type": app, "name": "Legacy Reports", "values": {
            "Owner": "Ops IT", "Lifecycle": "Phase Out", "Criticality": 2, "Hosting": "On-premises", "AnnualCost": 50000,
            "TimeClassification": "Eliminate", "FunctionalFit": 2, "TechnicalFit": 1}},
        {"key": "CP", "type": app, "name": "Customer Portal", "values": {
            "Owner": "Digital", "Lifecycle": "Plan", "Criticality": 3, "Vendor": "Acme", "Hosting": "IaaS",
            "AnnualCost": 100000}},
        {"key": "LA", "type": "ApplicationInterface", "name": "Loan API", "values": {"Owner": "Lending IT",
                                                                                    "Lifecycle": "Production"}},
        {"key": "LEN", "type": "Capability", "name": "Lending", "values": {
            "Owner": "Head of Lending", "CapabilityLevel": 1, "Maturity": "3 - Defined", "Criticality": 5}},
        {"key": "LAP", "type": "Capability", "name": "Loan Approval", "parent": "LEN", "values": {
            "Owner": "Head of Lending", "CapabilityLevel": 2, "Maturity": "2 - Managed", "Criticality": 4}},
        {"key": "CUS", "type": "Capability", "name": "Customer Management", "values": {
            "Owner": "Head of Retail", "CapabilityLevel": 1, "Maturity": "1 - Initial", "Criticality": 3}},
        {"key": "MF", "type": "Node", "name": "Mainframe", "values": {
            "Owner": "Infrastructure", "Vendor": "IBM", "Version": "15", "Lifecycle": "Phase Out", "RetirementDate": d["past"],
            "AnnualCost": 300000, "Criticality": 5, "Hosting": "On-premises"}},
        {"key": "ODB", "type": "SystemSoftware", "name": "Oracle Database", "values": {
            "Owner": "Infrastructure", "Vendor": "Oracle", "Version": "19", "Lifecycle": "Production",
            "RetirementDate": d["soon"], "AnnualCost": 80000}},
        {"key": "CC", "type": "Node", "name": "Cloud Cluster", "values": {
            "Owner": "Infrastructure", "Vendor": "Acme", "Version": "2", "Lifecycle": "Production",
            "RetirementDate": d["later"], "AnnualCost": 120000, "Hosting": "IaaS"}},
        {"key": "LNX", "type": "SystemSoftware", "name": "Linux", "values": {"Owner": "Infrastructure", "Version": "v9",
                                                                            "Lifecycle": "Production"}},
        {"key": "CR", "type": "DataObject", "name": "Customer Record", "values": {
            "Owner": "Data Office", "DataClassification": "Confidential", "Lifecycle": "Production"}},
        {"key": "CRS", "type": "DataObject", "name": "Customer Records", "values": {
            "Owner": "Data Office", "DataClassification": "Internal"}},
        {"key": "LAG", "type": "BusinessObject", "name": "Loan Agreement", "values": {
            "Owner": "Lending Ops", "DataClassification": "Restricted"}},
        {"key": "APL", "type": "Process", "name": "Approve Loan", "values": {"Owner": "Lending Ops", "ProcessLevel": 2}},
        {"key": "OAC", "type": "Process", "name": "Open Account", "values": {"Owner": "Branch Ops", "ProcessLevel": 1}},
        {"key": "SVC", "type": "Service", "name": "Loan Service", "values": {"Owner": "Lending Ops"}},
        {"key": "PRD", "type": "Product", "name": "Home Loan", "values": {"Owner": "Head of Lending"}},
        {"key": "LOC", "type": "Location", "name": "Johannesburg", "values": {"Owner": "Facilities"}},
        {"key": "CO", "type": "Role", "name": "Credit Officer", "values": {"Owner": "Human Resources"}},
        {"key": "BR", "type": "BusinessActor", "name": "Branch Network", "values": {"Owner": "Retail"}},
        {"key": "HO", "type": "BusinessActor", "name": "Head Office", "values": {"Owner": "Group"}},
        {"key": "SH", "type": "Stakeholder", "name": "Board", "values": {"Owner": "Chairman"}},
        {"key": "GL", "type": "Goal", "name": "Grow lending", "values": {"Owner": "Chief Executive",
                                                                        "Measure": "Loan book up 10%"}},
        {"key": "OC", "type": "Outcome", "name": "Faster approvals", "values": {"Owner": "Head of Lending"}},
        {"key": "RQ", "type": "Requirement", "name": "Mobile access", "values": {"Owner": "Digital"}},
        {"key": "CF", "type": "Principle", "name": "Cloud first", "values": {"Owner": "Chief Information Officer"}},
        {"key": "DC", "type": "Driver", "name": "Digital competition", "values": {"Owner": "Strategy"}},
        {"key": "VS", "type": "ValueStream", "name": "Acquire a loan", "values": {"Owner": "Head of Lending"}},
        {"key": "WP", "type": "WorkPackage", "name": "Cloud migration", "values": {
            "Owner": "Programme Office", "StartDate": d["start"], "EndDate": d["end"]}},
        {"key": "DEL", "type": "Deliverable", "name": "Cloud platform", "values": {"Owner": "Programme Office"}},
        {"key": "PL", "type": "Plateau", "name": "Target 2028", "values": {"Owner": "Enterprise Architecture"}},
    ]
    relationships = [
        ("CB", "Association", "LAP", ""), ("LO", "Association", "LAP", ""), ("CP", "Association", "CUS", ""),
        ("CB", "Assignment", "APL", ""), ("LO", "Assignment", "APL", ""), ("CP", "Assignment", "OAC", ""),
        ("CB", "Access", "CR", ""), ("LO", "Access", "LAG", ""),
        ("MF", "Serving", "CB", ""), ("ODB", "Serving", "LO", ""), ("ODB", "Serving", "CB", ""), ("CC", "Serving", "CP", ""),
        ("CB", "Flow", "LO", "customer data"), ("LO", "Flow", "CP", "loan status"),
        ("LA", "Serving", "CP", ""),
        ("CO", "Assignment", "APL", ""), ("BR", "Assignment", "OAC", ""),
        ("LAP", "Serving", "VS", ""),
        ("DC", "Influence", "GL", ""), ("SH", "Association", "GL", ""), ("OC", "Realization", "GL", ""),
        ("LAP", "Realization", "OC", ""), ("RQ", "Realization", "OC", ""), ("CP", "Realization", "RQ", ""),
        ("CF", "Influence", "GL", ""),
        ("LOC", "Aggregation", "BR", ""), ("PRD", "Aggregation", "APL", ""), ("APL", "Realization", "SVC", ""),
        ("CB", "Serving", "CO", ""), ("CP", "Serving", "BR", ""), ("LEN", "Association", "BR", ""),
        ("BR", "Association", "HO", ""), ("BR", "Assignment", "CO", ""), ("APL", "Access", "LAG", ""),
        ("WP", "Realization", "DEL", ""), ("DEL", "Realization", "CC", ""), ("PL", "Aggregation", "CC", ""),
    ]
    return entities, relationships


# ---------------------------------------------------------------- what the metamodel calls things
def type_names() -> dict[str, str]:
    """Entity type code: its name, as the ArchiMate 4 metamodel (the run's model's source) calls it."""
    from ..seed import archimate4 as A
    return {t[0]: t[1] for t in A.ENTITY_TYPES}


def attribute_names() -> dict[str, tuple[str, str]]:
    """Attribute code: (name, data type)."""
    from ..seed import archimate4 as A
    return {a[0]: (a[1], a[2]) for a in A.ATTRS}


# ---------------------------------------------------------------- the answers, worked out by hand from data()
def _matrix(code: str, title: str, a: str, b: str, rows: list[tuple]) -> dict:
    return {"code": code, "title": title, "rows": rows,
            "sql": f"""SELECT DISTINCT a_name, b_name, cell FROM rpt.sr_matrix
                        WHERE model_id = :m AND a_role = '{a}' AND b_role = '{b}'"""}


def _pairs(code: str, rows: list[tuple]) -> dict:
    """A TOGAF matrix: the pairs of the report's own row and column types (report_defs)."""
    from .. import report_defs
    r = next(x for x in report_defs.REPORTS if x["code"] == code)
    a = ", ".join(f"'{t}'" for t in r["a_types"])
    b = ", ".join(f"'{t}'" for t in r["b_types"])
    return {"code": code, "title": r["title"], "rows": rows,
            "sql": f"""SELECT DISTINCT a_name, b_name, relationship_type FROM rpt.type_pairs
                        WHERE model_id = :m AND a_type_code IN ({a}) AND b_type_code IN ({b})"""}


def pick_list_counts(today: date) -> list[tuple]:
    """HM: every list and whole-number value, counted by entity type and attribute (worked out from data())."""
    tn, an = type_names(), attribute_names()
    entities, _ = data(today)
    c: Counter = Counter()
    for e in entities:
        for code, v in e["values"].items():
            if an[code][1] in ("List", "Integer"):
                c[(tn[e["type"]], an[code][0], str(v))] += 1
    return [(*k, n) for k, n in c.items()]


def view_rows(today: date) -> list[dict]:
    """VP-01 to VP-58: each view shows the entities whose type it includes (report_defs.VIEWS)."""
    from .. import report_defs
    tn = type_names()
    entities, _ = data(today)
    out = []
    for v in report_defs.VIEWS:
        rows = [(e["name"], tn[e["type"]]) for e in entities if e["type"] in v["element_types"]]
        out.append({"code": v["code"], "title": next(r["title"] for r in report_defs.REPORTS if r["code"] == v["code"]),
                    "rows": rows,
                    "sql": f"SELECT name, entity_type FROM rpt.vp_elements WHERE model_id = :m AND view_code = '{v['code']}'"})
    return out


def kpi_rows(today: date) -> list[tuple]:
    """KR-01: the KPIs the tag keeps (worked out from data(); the quality score is the measurement's own)."""
    tn = type_names()
    entities, relationships = data(today)
    out: list[tuple] = [("entities", "", len(entities))]
    out += [("entities_by_type", t, n) for t, n in Counter(tn[e["type"]] for e in entities).items()]
    apps = [e for e in entities if e["type"] == "ApplicationComponent"]
    out += [("applications_by_time", t, n) for t, n in
            Counter(e["values"].get("TimeClassification", "Not set") for e in apps).items()]
    out += [("applications_by_lifecycle", t, n) for t, n in Counter(e["values"].get("Lifecycle", "Not set") for e in apps).items()]
    out.append(("total_cost", "", sum(e["values"].get("AnnualCost", 0) for e in entities)))
    linked = {k for s, _r, t, _l in relationships for k in (s, t)}
    parents = {e.get("parent") for e in entities}
    out.append(("orphans", "", sum(1 for e in entities if e["key"] not in linked and not e.get("parent")
                                    and e["key"] not in parents)))
    d = dates(today)
    out += [("eol_technology", "", sum(1 for e in entities if e["values"].get("RetirementDate") == d["past"])),
            ("eol_technology_soon", "", sum(1 for e in entities if e["values"].get("RetirementDate") == d["soon"]))]
    return out


def checks(today: date) -> list[dict]:
    """The base checks: each report's query on the run's model (:m, its number) and the rows it must give, in any order.
    Values are compared as text (numbers without trailing zeros, dates as YYYY-MM-DD, empty as None)."""
    d = dates(today)
    tn = type_names()
    entities, _ = data(today)
    every_type = sorted({("entity", tn[e["type"]]) for e in entities})
    return [
        {"code": "MO", "title": "Model overview",
         "sql": "SELECT entity_type, entities FROM rpt.mo_type_counts WHERE model_id = :m AND entities > 0",
         "rows": [("Application Component", 4), ("Application Interface", 1), ("Capability", 3), ("Node", 2),
                  ("System Software", 2), ("Data Object", 2), ("Business Object", 1), ("Process", 2), ("Service", 1),
                  ("Product", 1), ("Location", 1), ("Role", 1), ("Business Actor", 2), ("Stakeholder", 1), ("Goal", 1),
                  ("Outcome", 1), ("Requirement", 1), ("Principle", 1), ("Driver", 1), ("Value Stream", 1),
                  ("Work Package", 1), ("Deliverable", 1), ("Plateau", 1)]},
        {"code": "SR-01", "title": "Application portfolio inventory",
         "sql": """SELECT name, owner, lifecycle, criticality, annual_cost, vendor, version, hosting, time_classification,
                          functional_fit, technical_fit FROM rpt.sr01_application_inventory WHERE model_id = :m""",
         "rows": [("Core Banking", "Ops IT", "Production", 5, 500000, "Temenos", "12.1", "On-premises", "Invest", 4, 4),
                  ("Loan Origination", "Lending IT", "Production", 4, 200000, "Temenos", "3.2", "SaaS", "Migrate", 4, 2),
                  ("Legacy Reports", "Ops IT", "Phase Out", 2, 50000, None, None, "On-premises", "Eliminate", 2, 1),
                  ("Customer Portal", "Digital", "Plan", 3, 100000, "Acme", None, "IaaS", None, None, None)]},
        {"code": "SR-02", "title": "Business capability catalogue",
         "sql": """SELECT name, parent, level, owner, maturity, criticality, applications
                     FROM rpt.sr02_capability_catalogue WHERE model_id = :m""",
         "rows": [("Lending", None, 1, "Head of Lending", "3 - Defined", 5, 0),
                  ("Loan Approval", "Lending", 2, "Head of Lending", "2 - Managed", 4, 2),
                  ("Customer Management", None, 1, "Head of Retail", "1 - Initial", 3, 1)]},
        {"code": "SR-03", "title": "Technology component inventory",
         "sql": """SELECT name, entity_type, vendor, version, lifecycle, end_of_life, annual_cost
                     FROM rpt.sr03_technology_inventory WHERE model_id = :m""",
         "rows": [("Mainframe", "Node", "IBM", "15", "Phase Out", d["past"], 300000),
                  ("Oracle Database", "System Software", "Oracle", "19", "Production", d["soon"], 80000),
                  ("Cloud Cluster", "Node", "Acme", "2", "Production", d["later"], 120000),
                  ("Linux", "System Software", None, "v9", "Production", None, None)]},
        {"code": "SR-04", "title": "Data entity catalogue",
         "sql": "SELECT name, entity_type, owner, data_classification FROM rpt.sr04_data_catalogue WHERE model_id = :m",
         "rows": [("Customer Record", "Data Object", "Data Office", "Confidential"),
                  ("Customer Records", "Data Object", "Data Office", "Internal"),
                  ("Loan Agreement", "Business Object", "Lending Ops", "Restricted")]},
        {"code": "SR-05", "title": "Business process catalogue",
         "sql": "SELECT name, parent, level, owner, roles FROM rpt.sr05_process_catalogue WHERE model_id = :m",
         "rows": [("Approve Loan", None, 2, "Lending Ops", "Credit Officer"),
                  ("Open Account", None, 1, "Branch Ops", "Branch Network")]},
        {"code": "SR-06", "title": "Interface and integration catalogue",
         "sql": """SELECT source_application, relationship_type, target_application, nullif(flow, '')
                     FROM rpt.sr06_interfaces WHERE model_id = :m""",
         "rows": [("Core Banking", "Flow", "Loan Origination", "customer data"),
                  ("Loan Origination", "Flow", "Customer Portal", "loan status"),
                  ("Loan API", "Serving", "Customer Portal", None)]},
        {"code": "SR-07", "title": "Stakeholder and actor catalogue",
         "sql": "SELECT name, entity_type, owner FROM rpt.sr07_actors WHERE model_id = :m",
         "rows": [("Credit Officer", "Role", "Human Resources"), ("Branch Network", "Business Actor", "Retail"),
                  ("Head Office", "Business Actor", "Group"), ("Board", "Stakeholder", "Chairman")]},
        {"code": "SR-08", "title": "Motivation catalogue",
         "sql": "SELECT name, entity_type, owner, measure FROM rpt.sr08_motivation WHERE model_id = :m",
         "rows": [("Grow lending", "Goal", "Chief Executive", "Loan book up 10%"),
                  ("Faster approvals", "Outcome", "Head of Lending", None), ("Mobile access", "Requirement", "Digital", None),
                  ("Cloud first", "Principle", "Chief Information Officer", None),
                  ("Digital competition", "Driver", "Strategy", None)]},
        _matrix("SR-09", "Application against capability", "application", "capability",
                [("Core Banking", "Loan Approval", "Association"), ("Loan Origination", "Loan Approval", "Association"),
                 ("Customer Portal", "Customer Management", "Association")]),
        _matrix("SR-10", "Application against process", "application", "process",
                [("Core Banking", "Approve Loan", "Assignment"), ("Loan Origination", "Approve Loan", "Assignment"),
                 ("Customer Portal", "Open Account", "Assignment")]),
        _matrix("SR-11", "Application against data entity (CRUD)", "application", "data",
                [("Core Banking", "Customer Record", "Access"), ("Loan Origination", "Loan Agreement", "Access")]),
        _matrix("SR-12", "Application against technology", "application", "technology",
                [("Core Banking", "Mainframe", "Serving"), ("Core Banking", "Oracle Database", "Serving"),
                 ("Loan Origination", "Oracle Database", "Serving"), ("Customer Portal", "Cloud Cluster", "Serving")]),
        _matrix("SR-13", "Process against role", "process", "actor",
                [("Approve Loan", "Credit Officer", "Assignment"), ("Open Account", "Branch Network", "Assignment")]),
        _matrix("SR-14", "Capability against value stream", "capability", "value_stream",
                [("Loan Approval", "Acquire a loan", "Serving")]),
        _matrix("SR-15", "Application interaction matrix", "application", "application",
                [("Core Banking", "Loan Origination", "Flow"), ("Loan Origination", "Core Banking", "Flow"),
                 ("Loan Origination", "Customer Portal", "Flow"), ("Customer Portal", "Loan Origination", "Flow")]),
        {"code": "SR-16", "title": "Capability heatmap",
         "sql": "SELECT name, applications, maturity, criticality FROM rpt.sr02_capability_catalogue WHERE model_id = :m",
         "rows": [("Lending", 0, "3 - Defined", 5), ("Loan Approval", 2, "2 - Managed", 4),
                  ("Customer Management", 1, "1 - Initial", 3)]},
        {"code": "SR-17", "title": "Technology lifecycle and end of life",
         "sql": "SELECT name, end_of_life_year, end_of_life_status FROM rpt.sr17_technology_lifecycle WHERE model_id = :m",
         "rows": [("Mainframe", d["past"][:4], "1 Past end of life"), ("Oracle Database", d["soon"][:4], "2 Within 12 months"),
                  ("Cloud Cluster", d["later"][:4], "4 Later"), ("Linux", "Not set", "5 Not set")]},
        {"code": "SR-18", "title": "Application TIME quadrant",
         "sql": """SELECT name, time_classification, functional_fit, technical_fit, suggested_time
                     FROM rpt.sr18_application_fit WHERE model_id = :m""",
         "rows": [("Core Banking", "Invest", 4, 4, "Invest"), ("Loan Origination", "Migrate", 4, 2, "Migrate"),
                  ("Legacy Reports", "Eliminate", 2, 1, "Eliminate"), ("Customer Portal", "Not set", None, None, "Not assessed")]},
        {"code": "SR-19", "title": "Criticality against technical health",
         "sql": "SELECT name, criticality, technical_fit, annual_cost FROM rpt.sr18_application_fit WHERE model_id = :m",
         "rows": [("Core Banking", 5, 4, 500000), ("Loan Origination", 4, 2, 200000), ("Legacy Reports", 2, 1, 50000),
                  ("Customer Portal", 3, None, 100000)]},
        # an application's cost under each capability it is related to, and a technology's cost under it once for every
        # application of that capability using it (Oracle Database serves both applications of Loan Approval)
        {"code": "SR-20", "title": "Cost by capability",
         "sql": "SELECT capability, cost_of, item, annual_cost FROM rpt.sr20_cost_by_capability WHERE model_id = :m",
         "rows": [("Loan Approval", "application", "Core Banking", 500000),
                  ("Loan Approval", "application", "Loan Origination", 200000),
                  ("Customer Management", "application", "Customer Portal", 100000),
                  ("Loan Approval", "technology", "Mainframe", 300000),
                  ("Loan Approval", "technology", "Oracle Database", 80000),
                  ("Loan Approval", "technology", "Oracle Database", 80000),
                  ("Customer Management", "technology", "Cloud Cluster", 120000)]},
        {"code": "SR-21", "title": "Vendor concentration",
         "sql": "SELECT vendor, role, name FROM rpt.sr21_vendors WHERE model_id = :m",
         "rows": [("Temenos", "application", "Core Banking"), ("Temenos", "application", "Loan Origination"),
                  ("Not set", "application", "Legacy Reports"), ("Acme", "application", "Customer Portal"),
                  ("IBM", "technology", "Mainframe"), ("Oracle", "technology", "Oracle Database"),
                  ("Acme", "technology", "Cloud Cluster"), ("Not set", "technology", "Linux")]},
        # what depends on the Mainframe, up to four steps (serving, realization, assignment, flow and influence from the
        # provider; access the other way; associations and aggregations are not dependencies here)
        {"code": "SR-22", "title": "Impact analysis",
         "sql": "SELECT DISTINCT depth, dependant FROM rpt.sr22_impact WHERE model_id = :m AND chosen_entity = 'Mainframe'",
         "rows": [(1, "Core Banking"), (2, "Credit Officer"), (2, "Approve Loan"), (2, "Loan Origination"),
                  (3, "Approve Loan"), (3, "Loan Service"), (3, "Customer Portal"),
                  (4, "Loan Service"), (4, "Branch Network"), (4, "Mobile access"), (4, "Open Account")]},
        {"code": "SR-23", "title": "Obsolescence risk",
         "sql": "SELECT risk, technology, application, capability FROM rpt.sr23_obsolescence WHERE model_id = :m",
         "rows": [("1 High", "Mainframe", "Core Banking", "Loan Approval"),
                  ("2 Medium", "Oracle Database", "Core Banking", "Loan Approval"),
                  ("2 Medium", "Oracle Database", "Loan Origination", "Loan Approval"),
                  ("3 Low", "Cloud Cluster", "Customer Portal", "Customer Management")]},
        {"code": "SR-24", "title": "Single points of failure",
         "sql": "SELECT name, role, dependants, with_no_alternative FROM rpt.sr24_single_points WHERE model_id = :m",
         "rows": [("Core Banking", "application", 3, 2), ("Loan Origination", "application", 2, 1),
                  ("Customer Portal", "application", 3, 3), ("Mainframe", "technology", 1, 0),
                  ("Oracle Database", "technology", 2, 1), ("Cloud Cluster", "technology", 1, 1)]},
        {"code": "SR-25", "title": "Rationalisation candidates",
         "sql": "SELECT capability, application, applications, overlaps_with FROM rpt.sr25_rationalisation WHERE model_id = :m",
         "rows": [("Loan Approval", "Core Banking", 2, "Loan Origination"),
                  ("Loan Approval", "Loan Origination", 2, "Core Banking")]},
        # each application against its type's 16 attributes, the two required (Owner, Lifecycle) always given
        {"code": "SR-26", "title": "Completeness by type and owner",
         "sql": """SELECT name, attributes, filled, required, required_missing FROM rpt.sr26_completeness
                    WHERE model_id = :m AND entity_type = 'Application Component'""",
         "rows": [("Core Banking", 16, 10, 2, 0), ("Loan Origination", 16, 10, 2, 0), ("Legacy Reports", 16, 8, 2, 0),
                  ("Customer Portal", 16, 6, 2, 0)]},
        {"code": "SR-27", "title": "Orphans and missing relationships",
         "sql": "SELECT name, entity_type FROM rpt.sr27_orphans WHERE model_id = :m",
         "rows": [("Legacy Reports", "Application Component"), ("Linux", "System Software"),
                  ("Customer Records", "Data Object")]},
        {"code": "SR-28", "title": "Duplicate candidates",
         "sql": """SELECT entity_type, least(name, similar_name), greatest(name, similar_name) FROM rpt.sr28_duplicates
                    WHERE model_id = :m AND similarity >= 0.6""",
         "rows": [("Data Object", "Customer Record", "Customer Records")]},
        # every entity made is in the change history, under its type
        {"code": "SR-29", "title": "Change activity",
         "sql": """SELECT DISTINCT kind, entity_type FROM rpt.sr29_change_activity
                    WHERE model_id = :m AND kind = 'entity' AND lower(operation) = 'insert'""",
         "rows": every_type},
        # made from ArchiMate 4, which has a metamodel and no entities: every entity is new
        {"code": "SR-30", "title": "Comparison with the source model",
         "sql": "SELECT status, count(*) FROM rpt.sr30_source_comparison WHERE model_id = :m GROUP BY status",
         "rows": [("New", 33)]},
        {"code": "HM", "title": "Pick-list heatmaps",
         "sql": "SELECT entity_type, attribute, value, entities FROM rpt.mo_pick_list_counts WHERE model_id = :m",
         "rows": pick_list_counts(today)},
        {"code": "TC-01", "title": "Principles catalogue",
         "sql": "SELECT name, owner, supports_goals, realised_by_requirements FROM rpt.tc_principles WHERE model_id = :m",
         "rows": [("Cloud first", "Chief Information Officer", "Grow lending", None)]},
        {"code": "TC-02", "title": "Stakeholder catalogue",
         "sql": "SELECT stakeholder, concern_type, concern, relationship_type FROM rpt.tc_stakeholders WHERE model_id = :m",
         "rows": [("Board", "Goal", "Grow lending", "Association")]},
        {"code": "TC-03", "title": "Driver, goal and outcome catalogue",
         "sql": """SELECT driver, assessment, goal, outcome, requirement, goal_measure FROM rpt.tc_motivation_chain
                    WHERE model_id = :m""",
         "rows": [("Digital competition", None, "Grow lending", "Faster approvals", "Mobile access", "Loan book up 10%")]},
        {"code": "TC-04", "title": "Requirements catalogue",
         "sql": "SELECT name, realises, realised_by, realisations FROM rpt.tc_requirements WHERE model_id = :m",
         "rows": [("Mobile access", "Faster approvals", "Customer Portal (Application Component)", 1)]},
        {"code": "TC-05", "title": "Location catalogue",
         "sql": "SELECT location, item_type, item, relationship_type FROM rpt.tc_locations WHERE model_id = :m",
         "rows": [("Johannesburg", "Business Actor", "Branch Network", "Aggregation")]},
        {"code": "TC-06", "title": "Product and service catalogue",
         "sql": "SELECT product, part_type, part, relationship_type FROM rpt.tc_products WHERE model_id = :m",
         "rows": [("Home Loan", "Process", "Approve Loan", "Aggregation")]},
        {"code": "TC-07", "title": "Contract and measure catalogue",
         "sql": "SELECT entity_type, name, measure, contributors FROM rpt.tc_measures WHERE model_id = :m",
         "rows": [("Goal", "Grow lending", "Loan book up 10%", 3), ("Outcome", "Faster approvals", "Not set", 2)]},
        {"code": "TC-08", "title": "Work package and roadmap catalogue",
         "sql": "SELECT entity_type, name, start_date, end_date, schedule_status, delivers FROM rpt.tc_roadmap WHERE model_id = :m",
         "rows": [("Work Package", "Cloud migration", d["start"], d["end"], "Running", "Cloud platform"),
                  ("Deliverable", "Cloud platform", None, None, "Not scheduled", "Cloud Cluster"),
                  ("Plateau", "Target 2028", None, None, "Not scheduled", "Cloud Cluster")]},
        {"code": "TC-09", "title": "Role catalogue",
         "sql": "SELECT role, filled_by, performs, uses FROM rpt.tc_roles WHERE model_id = :m",
         "rows": [("Credit Officer", "Branch Network", "Approve Loan", "Core Banking")]},
        _pairs("TM-01", [("Branch Network", "Head Office", "Association"), ("Head Office", "Branch Network", "Association")]),
        _pairs("TM-02", [("Branch Network", "Credit Officer", "Assignment")]),
        _pairs("TM-03", [("Credit Officer", "Core Banking", "Serving")]),
        _pairs("TM-04", [("Customer Portal", "Branch Network", "Serving")]),
        _pairs("TM-05", [("Johannesburg", "Branch Network", "Aggregation")]),
        _pairs("TM-06", [("Approve Loan", "Loan Agreement", "Access")]),
        {"code": "TM-07", "title": "Data security matrix",
         "sql": "SELECT data, classification, accessed_by, access FROM rpt.tm_data_security WHERE model_id = :m",
         "rows": [("Customer Record", "Confidential", "Core Banking", "Access"),
                  ("Loan Agreement", "Restricted", "Loan Origination", "Access"),
                  ("Loan Agreement", "Restricted", "Approve Loan", "Access")]},
        _pairs("TM-08", [("Loan Approval", "Faster approvals", "Realization")]),
        {"code": "TM-09", "title": "Capability and organisation matrix",
         "sql": "SELECT capability, organisation, through, via FROM rpt.tm_capability_org WHERE model_id = :m",
         "rows": [("Lending", "Branch Network", "direct", None),
                  ("Loan Approval", "Credit Officer", "Application Component", "Core Banking"),
                  ("Customer Management", "Branch Network", "Application Component", "Customer Portal")]},
        _pairs("TM-10", [("Board", "Grow lending", "Association")]),
        _pairs("TM-11", [("Target 2028", "Cloud Cluster", "Aggregation")]),
        _pairs("TM-12", [("Loan Service", "Approve Loan", "Realization")]),
        # the Mainframe, four steps: what depends on it, each at its nearest distance (parts are providers of their whole)
        {"code": "DR-01", "title": "Dependencies of an entity",
         "sql": """SELECT direction, depth, entity FROM rpt.f_dependencies(
                     (SELECT entity_label FROM rpt.dr_entity_choices WHERE model_id = :m AND entity_label LIKE 'Mainframe (Node, %'), 4)""",
         "rows": [("Downstream: depends on it", 1, "Core Banking"), ("Downstream: depends on it", 2, "Credit Officer"),
                  ("Downstream: depends on it", 2, "Approve Loan"), ("Downstream: depends on it", 2, "Loan Origination"),
                  ("Downstream: depends on it", 3, "Loan Service"), ("Downstream: depends on it", 3, "Home Loan"),
                  ("Downstream: depends on it", 3, "Customer Portal"), ("Downstream: depends on it", 4, "Branch Network"),
                  ("Downstream: depends on it", 4, "Mobile access"), ("Downstream: depends on it", 4, "Open Account")]},
        {"code": "DR-02", "title": "Dependency matrix between two types",
         "sql": """SELECT a_name, b_name, relationship_type FROM rpt.entity_pairs
                    WHERE model_id = :m AND a_type_code = 'ApplicationComponent' AND b_type_code = 'Node'""",
         "rows": [("Core Banking", "Mainframe", "Serving"), ("Customer Portal", "Cloud Cluster", "Serving")]},
        {"code": "DR-03", "title": "Impact chain from technology to value stream",
         "sql": "SELECT technology, risk, application, behaviour, capability, value_stream FROM rpt.dr_impact_chain WHERE model_id = :m",
         "rows": [("Mainframe", "1 Past end of life", "Core Banking", "Approve Loan", "Loan Approval", "Acquire a loan"),
                  ("Oracle Database", "2 Within 12 months or phasing out", "Core Banking", "Approve Loan", "Loan Approval",
                   "Acquire a loan"),
                  ("Oracle Database", "2 Within 12 months or phasing out", "Loan Origination", "Approve Loan", "Loan Approval",
                   "Acquire a loan"),
                  ("Cloud Cluster", "4 No end of life soon", "Customer Portal", "Open Account", "Customer Management", None)]},
        {"code": "DR-04", "title": "Dependency counts and hot spots",
         "sql": """SELECT name, dependants, depends_on FROM rpt.dr_fan WHERE model_id = :m
                    AND entity_type IN ('Application Component', 'Node', 'System Software')""",
         "rows": [("Core Banking", 3, 3), ("Loan Origination", 2, 3), ("Legacy Reports", 0, 0), ("Customer Portal", 3, 3),
                  ("Mainframe", 1, 0), ("Oracle Database", 2, 0), ("Cloud Cluster", 2, 1), ("Linux", 0, 0)]},
    ] + view_rows(today)


def quality_checks() -> list[dict]:
    """After a quality measurement: 33 entities, three connected to nothing, none stale, Linux's version breaks the rule."""
    return [
        {"code": "QR-01", "title": "Data quality across models",
         "sql": "SELECT entities, orphans, stale, is_latest FROM rpt.quality_runs WHERE model_id = :m",
         "rows": [(33, 3, 0, True)]},
        {"code": "QR-02", "title": "Quality by type and owner",
         "sql": """SELECT name, entities, orphans FROM rpt.quality_groups WHERE model_id = :m AND grouped_by = 'Entity type'
                      AND name IN ('Application Component', 'System Software', 'Data Object', 'Capability', 'Node')""",
         "rows": [("Application Component", 4, 1), ("System Software", 2, 1), ("Data Object", 2, 1), ("Capability", 3, 0),
                  ("Node", 2, 0)]},
        {"code": "QR-03", "title": "What to fix",
         "sql": "SELECT name, entity_type, owner FROM rpt.quality_findings WHERE model_id = :m AND kind = 'orphan'",
         "rows": [("Legacy Reports", "Application Component", "Ops IT"), ("Linux", "System Software", "Infrastructure"),
                  ("Customer Records", "Data Object", "Data Office")]},
        {"code": "QR-04", "title": "Failing rules",
         "sql": """SELECT DISTINCT name, lower(severity) FROM rpt.quality_findings
                    WHERE model_id = :m AND kind = 'rule' AND message LIKE '%4.2%'""",
         "rows": [("Linux", "warning")]},
    ]


def kpi_checks(today: date) -> list[dict]:
    """KR-01 after the tag: the standard KPIs the tag keeps, worked out from the fixed data."""
    return [{"code": "KR-01", "title": "KPI trends",
             "sql": """SELECT kpi_code, dimension, value FROM rpt.kpi_trends
                        WHERE model_id = :m AND reason = 'tag' AND kpi_kind = 'standard' AND kpi_code <> 'quality_score'""",
             "rows": kpi_rows(today)}]


def gap_checks() -> list[dict]:
    """After the gap analysis (33 entities in the tag; one changed, one new, one eliminated; Retire on the eliminated)."""
    cells = {"changed": "Changed", "new": "New (gap: to build or buy)", "eliminated": "Eliminated (gap: to retire or replace)"}
    return [
        {"code": "GR-01", "title": "Gap analyses",
         "sql": "SELECT gap_analysis, kept, changed, new, eliminated, undecided FROM rpt.gap_analyses WHERE model_id = :m",
         "rows": [(GAP_NAME, 31, 1, 1, 1, 2)]},
        {"code": "GR-02", "title": "Gaps by domain and type",
         "sql": "SELECT name, status, entity_type_name FROM rpt.gap_items WHERE model_id = :m AND status <> 'kept'",
         "rows": [("Customer Portal", "changed", "Application Component"), ("Mobile App", "new", "Application Component"),
                  ("Legacy Reports", "eliminated", "Application Component")]},
        {"code": "GR-03", "title": "TOGAF gap matrix",
         "sql": "SELECT baseline_element, target_element, togaf_cell FROM rpt.gap_matrix WHERE model_id = :m AND status <> 'kept'",
         "rows": [("Customer Portal", "Customer Portal", cells["changed"]), ("(new)", "Mobile App", cells["new"]),
                  ("Legacy Reports", "(eliminated)", cells["eliminated"])]},
        {"code": "GR-04", "title": "Gap resolutions and work packages",
         "sql": "SELECT name, resolution, work_package_count FROM rpt.gap_items WHERE model_id = :m AND status <> 'kept'",
         "rows": [("Customer Portal", None, 0), ("Mobile App", None, 0), ("Legacy Reports", "Retire", 0)]},
        {"code": "GR-05", "title": "Gap entities in the models",
         "sql": "SELECT name FROM rpt.entity_std WHERE model_id = :m AND entity_type_code = 'Gap'",
         "rows": [("Gap: Customer Portal (changed)",), ("Gap: Mobile App (new)",), ("Gap: Legacy Reports (eliminated)",)]},
    ]


def audience_checks(results: dict[str, bool]) -> list[tuple[str, str, bool, str]]:
    """Each audience dashboard (AU-*) shows the headline of every report for its audience: right when each of those
    reports gave the right answer. [(code, title, ok, detail)]"""
    from .. import report_defs
    out = []
    for r in report_defs.REPORTS:
        if r.get("audience") is None or not r["code"].startswith("AU-"):
            continue
        members = [x["code"] for x in report_defs.REPORTS
                   if not x["code"].startswith("AU-") and r["audience"] in x.get("audiences", [])]
        wrong = [c for c in members if not results.get(c, False)]
        out.append((r["code"], r["title"], not wrong,
                    f"its {len(members)} report(s) all gave the right answer" if not wrong
                    else f"{len(wrong)} of its {len(members)} report(s) did not: {', '.join(wrong)}"))
    return out


# ---------------------------------------------------------------- comparing
def norm(v):
    """A value as text: numbers without trailing zeros, dates as YYYY-MM-DD, empty text as None."""
    if v is None or v == "":
        return None
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, Decimal)):
        return format(Decimal(v).normalize(), "f")
    if isinstance(v, float):
        return format(Decimal(repr(v)).normalize(), "f")
    if isinstance(v, date):
        return v.isoformat()[:10]
    return str(v)


def compare(got: list[tuple], want: list[tuple]) -> tuple[bool, str]:
    """The rows against the answer, as multisets (order does not matter; a row twice must be there twice)."""
    g = sorted([tuple(norm(x) for x in r) for r in got], key=repr)
    w = sorted([tuple(norm(x) for x in r) for r in want], key=repr)
    if g == w:
        return True, f"{len(g)} row(s), as worked out from the fixed data"
    missing, extra = list(w), []
    for r in g:
        if r in missing:
            missing.remove(r)
        else:
            extra.append(r)
    parts = []
    if missing:
        parts.append(f"missing {len(missing)}: " + "; ".join(map(str, missing[:8])))
    if extra:
        parts.append(f"not expected {len(extra)}: " + "; ".join(map(str, extra[:8])))
    return False, " · ".join(parts)


# ---------------------------------------------------------------- the API
def _call(base: str, token: str, method: str, path: str, body=None, timeout: int = 120):
    import urllib.request

    from .. import httpopen
    data_ = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(base + path, data=data_, method=method.upper(),
                                 headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    with httpopen.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        return json.loads(raw) if raw else {}


def build(call, sid: str, today: date) -> tuple[str, str, dict[str, str]]:
    """The model and its estate, through the API as a person would enter it, then committed: (guid, name, ids by key)."""
    name = f"self_test_{sid} report data"
    models = call("get", "/api/v1/models")
    root = next(m for m in models if m.get("kind") == "template" and str(m.get("name", "")).startswith("ArchiMate 4"))
    made = call("post", "/api/v1/models", {"kind": "project", "name": name, "source": root["id"], "copy": "metamodel",
                                            "icon": "building", "wait": True,
                                            "description": "the reports suite's fixed data (report queries)"}, timeout=600)
    guid = str((made.get("model") or made).get("id"))
    entities, relationships = data(today)
    ids: dict[str, str] = {}
    for e in entities:
        body = {"entity_type": e["type"], "name": e["name"], "values": e["values"]}
        if e.get("parent"):
            body["parent"] = ids[e["parent"]]
        got = call("post", f"/api/v1/models/{guid}/content/entities", body)
        ids[e["key"]] = str(got.get("id") or got.get("guid"))
    for src, rel, tgt, label in relationships:
        call("post", f"/api/v1/models/{guid}/content/relationships",
             {"relationship_type": rel, "source": ids[src], "target": ids[tgt], "name": label})
    call("post", f"/api/v1/models/{guid}/changes/commit", {"message": "the reports suite's fixed data"})
    return guid, name, ids


def wait_task(call, task, seconds: int = WAIT_S, sleep=time.sleep) -> None:
    """Until a background task (GET /tasks/<id>) is done; an error when it fails or takes too long."""
    if isinstance(task, dict):
        task = task.get("id")
    if not task:
        return
    end = time.time() + seconds
    while True:
        t = call("get", f"/api/v1/tasks/{task}")
        status = str(t.get("status", ""))
        if status == "done":
            return
        if status in ("failed", "error", "cancelled"):
            raise RuntimeError(f"task {task} {status}: {t.get('error') or t.get('message') or ''}")
        if time.time() > end:
            raise RuntimeError(f"task {task} not done in {seconds} s ({status})")
        sleep(3)


def measure_quality(call, repo, guid: str, m: int, seconds: int = WAIT_S, sleep=time.sleep) -> None:
    """Measures the model's quality (in the background) and waits for the measurement."""
    from sqlalchemy import text
    call("post", f"/api/v1/models/{guid}/quality/run", {})
    end = time.time() + seconds
    while True:
        with repo.connect() as conn:
            if conn.execute(text("SELECT count(*) FROM rpt.quality_runs WHERE model_id = :m"), {"m": m}).scalar_one():
                return
        if time.time() > end:
            raise RuntimeError(f"no quality measurement in {seconds} s")
        sleep(3)


def find_named(obj, name: str) -> dict | None:
    """The first object named so, anywhere in an answer (a list, or a list inside an object)."""
    if isinstance(obj, dict):
        if obj.get("name") == name and obj.get("id"):
            return obj
        obj = list(obj.values())
    if isinstance(obj, list):
        for x in obj:
            hit = find_named(x, name)
            if hit:
                return hit
    return None


def tag_baseline(call, guid: str) -> str:
    """Tags the model (the gap analysis's baseline; a tag keeps the KPIs): the tag's id."""
    t = call("post", f"/api/v1/models/{guid}/tags?wait=true", {"name": TAG_NAME, "description": "the reports suite"})
    hit = find_named(t, TAG_NAME) or find_named(call("get", f"/api/v1/models/{guid}/tags"), TAG_NAME)
    if not hit:
        raise RuntimeError("the tag is not in the model's tags")
    return str(hit["id"])


def make_gaps(call, guid: str, tag: str, ids: dict[str, str]) -> None:
    """The target: Customer Portal to Production, Mobile App added, Legacy Reports deleted, committed; then the gap
    analysis from the tag to the model now, kept in the model, Retire on the eliminated gap, the gaps as Gap entities."""
    base = f"/api/v1/models/{guid}/content/entities"
    call("patch", f"{base}/{ids['CP']}", {"values": {"Lifecycle": "Production"}})
    call("post", base, {"entity_type": "ApplicationComponent", "name": "Mobile App",
                        "values": {"Owner": "Digital", "Lifecycle": "Plan"}})
    call("delete", f"{base}/{ids['LR']}")
    call("post", f"/api/v1/models/{guid}/changes/commit", {"message": "the reports suite's target"})
    made = call("post", "/api/v1/gaps?wait=true", {"store_in": guid, "name": GAP_NAME, "baseline": {"kind": "tag", "id": tag},
                                                   "target": {"kind": "model", "id": guid}, "template": "all"}, timeout=600)
    wait_task(call, made.get("task"))                  # ?wait=true makes it in the request; a task only if not
    hit = find_named(made, GAP_NAME) or find_named(call("get", f"/api/v1/gaps?model={guid}"), GAP_NAME)
    if not hit:
        raise RuntimeError("the gap analysis is not in the model's gap analyses")
    gap = str(hit["id"])
    one = call("get", f"/api/v1/gaps/{gap}")
    gone = next(i for i in one["items"] if i.get("status") == "eliminated")
    call("patch", f"/api/v1/gaps/{gap}/items/{gone['id']}", {"resolution": "Retire"})
    call("post", f"/api/v1/gaps/{gap}/gap-entities", {})


def run(base: str, token: str, sid: str, repo, record: Record, log=print, today: date | None = None,
        sleep=time.sleep) -> dict[str, int]:
    """Builds the model, reads every report's query for it in its phases, records one result each, deletes the model."""
    from sqlalchemy import text
    today = today or date.today()
    counts = {"passed": 0, "failed": 0}
    results: dict[str, bool] = {}

    def call(method, path, body=None, timeout=120):
        return _call(base, token, method, path, body, timeout)

    def note(name: str, ok: bool, detail: str, ms: int, request: str = "") -> None:
        record(name, "passed" if ok else "failed", detail, ms, request=request)
        counts["passed" if ok else "failed"] += 1

    def read(m: int, these: list[dict]) -> None:
        with repo.connect() as conn:
            for c in these:
                t1 = time.time()
                try:
                    rows = [tuple(r) for r in conn.execute(text(c["sql"]), {"m": m}).all()]
                    ok, detail = compare(rows, c["rows"])
                except Exception as exc:  # noqa: BLE001 - a query that fails is the report failing
                    conn.rollback()
                    ok, detail = False, f"the query failed: {str(exc).splitlines()[0][:300]}"
                results[c["code"]] = ok
                note(f"reports: query {c['code']} {c['title']}", ok, detail, int((time.time() - t1) * 1000),
                     " ".join(c["sql"].split()))

    def not_read(these: list[dict], why: str) -> None:
        for c in these:
            results[c["code"]] = False
            note(f"reports: query {c['code']} {c['title']}", False, why, 0)

    t0 = time.time()
    try:
        made = build(call, sid, today)
    except Exception as exc:  # noqa: BLE001 - said as one failure, then nothing to read
        note("reports: query: the fixed data entered and committed", False,
             f"the fixed data could not be entered: {str(exc).splitlines()[0][:300]}", int((time.time() - t0) * 1000))
        made = None
    if made is not None:          # one return only (SonarQube S3516, the full test of 17 Dec 2026: D1226)
        guid, name, ids = made
        note("reports: query: the fixed data entered and committed", True, name, int((time.time() - t0) * 1000))
        try:
            with repo.connect() as conn:
                m = conn.execute(text("SELECT id FROM core.models WHERE guid = CAST(:g AS uuid)"), {"g": guid}).scalar_one()
            read(m, checks(today))
            try:
                measure_quality(call, repo, guid, m, sleep=sleep)
                read(m, quality_checks())
            except Exception as exc:  # noqa: BLE001
                not_read(quality_checks(), f"the quality measurement did not come: {str(exc).splitlines()[0][:300]}")
            tag = None
            try:
                tag = tag_baseline(call, guid)
                read(m, kpi_checks(today))
            except Exception as exc:  # noqa: BLE001
                not_read(kpi_checks(today), f"the model could not be tagged: {str(exc).splitlines()[0][:300]}")
            try:
                if not tag:
                    raise RuntimeError("no tag to compare with")
                make_gaps(call, guid, tag, ids)
                read(m, gap_checks())
            except Exception as exc:  # noqa: BLE001
                not_read(gap_checks(), f"the gap analysis could not be made: {str(exc).splitlines()[0][:300]}")
            for code, title, ok, detail in audience_checks(results):
                note(f"reports: query {code} {title}", ok, detail, 0)
        finally:
            try:
                call("delete", f"/api/v1/models/{guid}?confirm={urllib.parse.quote(name)}")
            except Exception as exc:  # noqa: BLE001 - the run's clean-up removes what is left
                log(f"reports: query: the fixed data's model was not deleted ({exc}); the run's clean-up removes it")
    return counts
