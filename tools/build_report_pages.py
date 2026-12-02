"""The website's Reports section: one page for every standard report and dashboard (Release 7.1, D779).

The owner, 18 Nov 2026, 17:03: "Have one for reports too but reports will not need screenshots, just describe each
reprort in some detail and how to use it".

    python tools/build_report_pages.py           writes docs/site/reports/*.md from the report catalogue
    python tools/build_report_pages.py --check   says whether they are current (a test runs this)

The pages are made from the same catalogue the app uses (services/api/eax/report_defs.py and report_about.py), so a
new or changed report changes its page: run this, then python tools/build_website.py. Each page also names its
dashboard's charts and columns, read from the dashboards themselves (eax/setup/superset_reports.py), and says how to read
it, what to do about it, what it needs and what it cannot tell you (eax/report_reading.py; R15.3, D1065).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "site" / "reports"
sys.path.insert(0, str(ROOT / "services" / "api"))

from eax import report_about, report_defs, report_reading
from eax.setup import superset_reports

AUDIENCE = {code: (name, group) for code, name, group in report_defs.AUDIENCES}
VIEWS = {v["code"]: v for v in report_defs.VIEWS}
EXECUTIVE = {"ceo", "cfo", "cio", "cto", "coo", "cro", "ciso", "cdo", "cco", "bu_head", "architecture_board", "portfolio_manager"}

FAMILY_WHY = {
    "Standard": "The standard reports answer the questions most architecture practices are asked again and again: what we "
                "have, what it costs, how it depends on what, and where the risks are. They work on any model built on a "
                "metamodel with the matching types and attributes.",
    "TOGAF catalogue": "A catalogue, in the TOGAF Standard's content framework, is a structured list of one kind of building "
                       "block with its key attributes: the reference others check against. This one belongs to the ADM "
                       "phase shown above.",
    "TOGAF matrix": "A matrix, in the TOGAF Standard's content framework, shows how two kinds of building block relate: "
                    "rows of one kind, columns of the other, a mark where they are connected. It answers \"what touches "
                    "what\" at a glance.",
    "View": "Views from the ArchiMate 4 Specification each serve a set of stakeholders and concerns, by showing only the "
            "element and relationship types that matter to them. EA Explorer shows each one from your model as a "
            "catalogue, a matrix, a network and a heat map.",
    "Audience": "An audience dashboard gathers, on one page, the headline charts of the reports one kind of person usually "
                "needs, so they start from what matters to them instead of browsing the whole catalogue.",
    "Gap analysis": "Gap analysis compares a baseline with a target and keeps the differences: the bridge, in ADM phase E, "
                    "from the target architecture to the plan.",
    "Dependency": "Dependency reports follow relationships step by step, upstream and downstream, to show what a change "
                  "would affect and what something relies on.",
    "Data quality": "Data quality reports show how far each model can be trusted, and where to start improving it.",
    "KPI trends": "KPI trends show how each model's key figures move over time, kept on the 1st of every month and at every tag.",
}
FAMILY_TOGAF = {
    "TOGAF catalogue": "A catalogue of the TOGAF content framework (phase: {group}).",
    "TOGAF matrix": "A matrix of the TOGAF content framework (phase: {group}).",
    "View": "An architecture view, addressing stakeholders' concerns; it usually supports the TOGAF artifact named below.",
    "Gap analysis": "ADM phase E, Opportunities and Solutions (gap analysis is also used in phases B to D).",
    "Dependency": "Impact analysis, used in every phase that weighs a change, and in phase H.",
    "Data quality": "Supports every phase: the content framework is only useful if its building blocks are complete and correct.",
    "KPI trends": "Architecture governance and the architecture capability: measuring the repository over time.",
    "Audience": "Stakeholder management: each audience sees the views that address its concerns.",
    "Standard": "Architecture views and catalogues that address common stakeholder concerns, in phases B to F.",
}
CODE = re.compile(r"\b((?:SR|TC|TM|VP|GR|DR|QR|HM|KR)-\d+)\b")


# what a dashboard's column means, in words (R15.3, D1065): the dashboards' own columns, read from their charts
COLUMN = {
    "model_name": "the model", "entity_type": "the entity type", "entity_type_code": "the entity type's code",
    "display_id": "its id in EA Explorer", "name": "its name", "description": "its description", "owner": "who owns it",
    "lifecycle": "its lifecycle (plan, active, phasing out, retired ...)", "criticality": "how critical it is to the business",
    "annual_cost": "what it costs a year", "vendor": "who supplies it", "version": "its version", "hosting": "where it runs",
    "go_live_date": "when it went live", "retirement_date": "when it is to be retired", "end_of_life": "its end-of-life date",
    "architecture_state": "baseline, transition or target", "time_classification": "its TIME (Tolerate, Invest, Migrate, Eliminate)",
    "functional_fit": "how well it does the job (functional fit)", "technical_fit": "how sound it is technically (technical fit)",
    "status": "active or retired", "link": "a link to it in EA Explorer", "open": "Open: go to it in EA Explorer",
    "domain": "its ArchiMate domain (business, application, technology ...)", "level": "its level in the tree",
    "parent": "the element above it", "maturity": "its maturity", "applications": "how many applications support it",
    "data_classification": "its classification (public, internal, confidential, restricted)", "priority": "its priority",
    "roles": "the roles that perform it", "source_name": "where a link starts", "target_name": "where a link ends",
    "source_type": "the type it starts from", "target_type": "the type it ends at", "verb": "how they relate, in words",
    "relationship_type": "the relationship type", "allowed": "whether the metamodel allows it",
    "source_application": "the application a flow starts from", "target_application": "the application a flow goes to",
    "flow": "what flows", "value": "the attribute's value", "count": "how many", "depth": "steps away",
    "dependants": "how many depend on it", "with_no_alternative": "how many of those have no alternative",
    "completeness": "how complete, in %", "similarity": "how alike the names are (0 to 1)",
    "months_to_end_of_life": "months until its end of life", "entities": "how many entities",
}
KIND = {"pivot_table_v2": "a summary table", "table": "a list", "sankey_v2": "a flow diagram", "graph_chart": "a network",
        "treemap_v2": "a treemap", "bubble_v2": "a bubble chart", "echarts_timeseries_bar": "a bar chart over time",
        "echarts_timeseries_line": "a line chart over time"}


def _col(name) -> str:
    if isinstance(name, dict):   # a metric worked out in the chart
        return name.get("label") or "a figure"
    return str(name).replace("_", " ")


def _cols(names) -> str:
    return ", ".join(_col(n) for n in (names or []) if n not in ("model_name",)) or "the model"


def chart_line(c: dict) -> str:
    """One chart of the dashboard, in words: what it is and how it is laid out."""
    p = c["params"] if isinstance(c["params"], dict) else __import__("json").loads(c["params"])
    kind = KIND.get(c["viz_type"], "a chart")
    v = c["viz_type"]
    if v == "pivot_table_v2":
        m = [x for x in (p.get("metrics") or []) if x != "count"]
        how = (f"rows by {_cols(p.get('groupbyRows'))}, columns by {_cols(p.get('groupbyColumns'))}, "
               + (f"showing {_cols(m)}" if m else "counting the entities in each cell"))
    elif v == "table":
        how = f"one row each, with {_cols(p.get('all_columns'))}"
    elif v in ("sankey_v2", "graph_chart"):
        how = f"from {_col(p.get('source'))} to {_col(p.get('target'))}"
    elif v == "treemap_v2":
        how = f"boxes by {_cols(p.get('groupby'))}, sized by {_col(p.get('metric'))}"
    elif v == "bubble_v2":
        how = f"{_col(p.get('x'))} across, {_col(p.get('y'))} up, sized by {_col(p.get('size'))}"
    else:
        how = f"{_col(p.get('x_axis'))} along the bottom, by {_cols(p.get('groupby'))}"
    return f"- **{c['slice_name']}**: {kind}, {how}."


def dashboard(r: dict) -> tuple[list[str], list[str]]:
    """The dashboard's charts, each in words, and the columns its lists hold."""
    try:
        charts = superset_reports.charts_for(r)
    except Exception:  # noqa: BLE001 - a report with no dashboard of its own
        return [], []
    columns: list[str] = []
    for c in charts:
        p = c["params"] if isinstance(c["params"], dict) else __import__("json").loads(c["params"])
        for n in p.get("all_columns") or []:
            if isinstance(n, str) and n not in columns and n != "model_name":
                columns.append(n)
    return [chart_line(c) for c in charts], columns


def slug(code: str) -> str:
    """The page's file name: report-sr-01, report-au-ceo."""
    return "report-" + code.lower().replace("_", "-")


def _types(names: list[str]) -> str:
    return ", ".join(re.sub(r"(?<!^)(?=[A-Z])", " ", n) for n in names)


def _link_codes(text: str, codes: set[str]) -> str:
    return CODE.sub(lambda m: f"[[{slug(m.group(1))}|{m.group(1)}]]" if m.group(1) in codes else m.group(1), text)


def _roles(r: dict) -> str:
    aud = set(r.get("audiences", []))
    roles = ["user"]
    if aud & EXECUTIVE:
        roles.append("executive")
    if aud & {"model_owner", "data_steward"} or r.get("family") == "Data quality":
        roles.append("model-admin")
    if aud & {"it_operations", "internal_audit"}:
        roles.append("system-admin")
    return ", ".join(roles)


def reading_lines(r: dict, codes: set[str], reports: list[dict]) -> list[str]:
    """What good looks like, what to watch for, what to do, what it needs and what it cannot tell you (R15.3)."""
    gathers = [f"{x['code']} {x['title']}" for x in reports
               if r.get("family") == "Audience" and x.get("family") != "Audience" and r.get("audience") in x.get("audiences", [])]
    rd = report_reading.reading(r, VIEWS.get(r.get("view_code")), gathers)
    out = []
    if rd.get("good"):
        out += [f"**What good looks like:** {_link_codes(rd['good'], codes)}", ""]
    if rd.get("watch"):
        out += [f"**What to watch for:** {_link_codes(rd['watch'], codes)}", ""]
    if rd.get("act"):
        out += ["## What to do about it", "", _link_codes(rd["act"], codes), ""]
    if rd.get("needs"):
        out += ["## What it needs", "", _link_codes(rd["needs"], codes), ""]
    if rd.get("cannot"):
        out += ["## What it cannot tell you", "", _link_codes(rd["cannot"], codes), ""]
    return out


def page(r: dict, codes: set[str], reports: list[dict]) -> str:
    """One report's page."""
    about = report_about.about(r)
    family = r.get("family", "Standard")
    who = [AUDIENCE.get(a, (a, ""))[0] for a in r.get("audiences", [])]
    title = r["title"]
    lines = ["---", f"title: {r['code']} {title}", f"summary: {r['about'].split('. From the ArchiMate')[0].rstrip('.')}.",
             f"group: {family}", f"roles: {_roles(r)}", "---", ""]
    detail: list[str] = []   # what it shows beyond its summary (the summary is shown at the top of the page)
    if ". From the ArchiMate" in r["about"]:
        detail += ["From the " + r["about"].split(". From the ", 1)[1], ""]
    elif CODE.search(r["about"]):
        detail += [_link_codes(r["about"], codes), ""]
    if family == "View" and r.get("view_code") in VIEWS:
        v = VIEWS[r["view_code"]]
        detail += [f"**Its concerns:** {v['concerns']}. **For:** {v['stakeholders']}. **Purpose:** {v['purpose']}.", "",
                  f"**Element types shown:** {_types(v['element_types'])}.", "",
                  f"**Relationships shown:** {', '.join(v['relationship_types'])}. The heat map colours by **{v['heat_attribute']}**.", ""]
        if v.get("togaf_artifact"):
            detail += [f"**The TOGAF artifact it supports:** {v['togaf_artifact']}.", ""]
        also = report_defs.VIEW_REPORTS.get(r["view_code"], [])
        if also:
            detail += ["**Reports that go with it:** " + ", ".join(f"[[{slug(c)}|{c}]]" for c in also if c in codes) + ".", ""]
    if family == "TOGAF matrix" and r.get("a_types"):
        detail += [f"**Rows:** {_types(r['a_types'])}. **Columns:** {_types(r['b_types'])}.", ""]
    if family == "Audience":
        aud = r.get("audience")
        inside = [x for x in reports if x.get("family") != "Audience" and aud in x.get("audiences", [])]
        if inside:
            detail += ["**What it gathers:** " + ", ".join(f"[[{slug(x['code'])}|{x['code']} {x['title']}]]" for x in inside) + ".", ""]
    charts, columns = dashboard(r)
    if charts:
        detail += ["**On its dashboard:**", "", *charts, ""]
    if columns:
        detail += ["**The columns of its lists:**", "", "| Column | What it holds |", "| --- | --- |",
                   *[f"| {c.replace('_', ' ')} | {COLUMN.get(c, c.replace('_', ' '))} |" for c in columns], ""]
    if detail:
        lines += ["## What it shows", "", *detail]
    lines += ["## Why it matters", "", FAMILY_WHY.get(family, FAMILY_WHY["Standard"]), "",
              (f"**In TOGAF terms:** {FAMILY_TOGAF.get(family, FAMILY_TOGAF['Standard']).format(group=r.get('group', ''))} "
               "See [[ea-explorer-and-togaf]]."), "",
              "## Who it is for", "", ", ".join(who) + "." if who else "Anyone who reads the model.", "",
              "## How to use it", "", _link_codes(about["use"], codes), "",
              "## How to read it", "", _link_codes(about["read"], codes), "", *reading_lines(r, codes, reports),
              "## Where to find it", "",
              (f"Open a model, **Reports › Reports**, and choose **{title}**; it opens its dashboard for that model. Every "
               "chart can be filtered, and most rows have **Open** to go to the entity in EA Explorer. The same data is in "
               "the model's OData feed for your own tools ([[odata-feeds]])."), ""]
    if r.get("view"):
        lines += [f"For developers and report builders: it reads `{r['view']}`; its dashboard is `{r['slug']}`.", ""]
    lines += ["## Related", "", "- [[views-and-reports]]", "- [[open-a-standard-report]]", "- [[build-your-own-report]]"]
    return "\n".join(lines) + "\n"


def pages() -> dict[str, str]:
    """Every report's page by its file name."""
    reports = report_defs.REPORTS
    codes = {r["code"] for r in reports}
    return {f"{slug(r['code'])}.md": page(r, codes, reports) for r in reports}


def main(argv: list[str]) -> int:
    """Writes the pages (or, with --check, says which are out of date)."""
    made = pages()
    if "--check" in argv:
        stale = [n for n, t in made.items() if not (OUT / n).is_file() or (OUT / n).read_text(encoding="utf-8") != t]
        extra = sorted(p.name for p in OUT.glob("*.md") if p.name not in made) if OUT.is_dir() else []
        for n in stale + extra:
            print(f"  out of date: docs/site/reports/{n}")
        return 1 if stale or extra else 0
    OUT.mkdir(parents=True, exist_ok=True)
    for p in OUT.glob("*.md"):
        if p.name not in made:
            p.unlink()
    for name, text in made.items():
        (OUT / name).write_text(text, encoding="utf-8")
    print(f"{len(made)} report pages in docs/site/reports")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
