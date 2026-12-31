"""API scenarios (D1019; owner, 30 Nov 2026, 16:25: "every screen or workflow needs to call a set of APIs in a sequence to
achieve an action. We want all such scenarios documented and calling the apis as if they were called by a UI, without any
UI ... both positive and negative ... All scenarios create test and remove data ... missing data error messages";
16:30: "When U call an API or do actions on screen do you validate data").

A scenario is what one screen or workflow does, as the calls it makes in order: the lists it reads first, the write, the
read back that shows the change, then the removal and the read that shows it gone. Every scenario makes its own data
(named self_test_<run>_<scenario>) and removes it in its clean-up, which runs even when a step fails; whatever cannot be
removed through the API (a model of its own, if its deletion fails) is recorded as the run's test data, so the end of the
run removes it. The containers it works in are the run's own fixtures: its model, its second model and its project.

Positive scenarios check the data, not only the status: each read back must hold what was sent (shows: the text is in
the answer; has: a field holds exactly that value), and each removal is followed by a read that must not hold it (hides).
Negative scenarios check the refusal: the status (400 for data that is missing or wrong, 404 for what is not there, 409
for a clash, 401/403 for a role that may not), the words of the message (says: "Give the task a title."), and then a read
that shows nothing was saved.

One result per scenario, in the suite "api-scenario": its id, screen and title; failed at the first step that fails,
with that step's request and answer; a clean-up that fails fails the scenario too ("left data behind"). The catalogue is
documented in docs/api-scenarios.md, made from this file: python -m eax.testing.api_scenarios (a test keeps it in step).
"""

from __future__ import annotations

import json
import os
import re
import time
from collections.abc import Callable
from pathlib import Path
from urllib.parse import quote

from .api_writes import call, ident, judge, upload, upload_parts, wait_for

SUITE = "api-scenario"
ZERO = "00000000-0000-0000-0000-000000000000"        # an id nothing has
Record = Callable[..., None]
Register = Callable[[str, str, str], None]
SU, IT, MA, AR, RV, NR = "super-admin", "it-admin", "model-admin", "architect", "report-viewer", "no-role"
PM = "project-manager"      # the run's Project Manager: on its project only, no model role (Release 19.7, D1247)
NOBODY = "nobody"           # a call with no sign-in at all: a calendar application reading a published link


# ---------------------------------------------------------------- the steps' shapes
def st(what: str, method: str, path: str, who: str = SU, body=None, ok=None, **kw) -> dict:
    """One call: what the screen does, the method and path, as whom, the body, the statuses that pass, and what to check
    or keep (shows, hides, has, says, save, save_from, save_at, find, find_key, until, data, register, optional)."""
    return dict(what=what, method=method, path=path, who=who, body=body,
                ok=ok or ({200} if method == "get" else {200, 201}), **kw)


def no(what: str, method: str, path: str, who: str, body=None, also=frozenset({404})) -> dict:
    """A call the role may not make: refused (401 or 403; 404 where what it may not read is not shown to exist)."""
    return dict(what=what, method=method, path=path, who=who, body=body, refused=True, refused_also=set(also))


def bad(what: str, method: str, path: str, body=None, says: str = "", who: str = SU, status=frozenset({400})) -> dict:
    """Data that is missing or wrong: refused with the status and, in the message, the words a person reads."""
    return dict(what=what, method=method, path=path, who=who, body=body, ok=set(status), says=says, refusal=True)


def mc(what: str, tool: str, args: dict, who: str = SU, confirm: bool = False, **kw) -> dict:
    """One MCP tool call, as an AI client makes it (JSON-RPC tools/call on /mcp, D1345): for what the screens only read
    and the person's AI changes (scenario planning). confirm: a tool that previews first is called again with the confirm
    token its preview gave, as the AI does after the person's yes. A tool's own refusal ({"error": ...}) answers 400."""
    return {"what": what, "method": "mcp", "path": tool, "who": who, "body": args, "mcp": tool, "confirm": confirm,
            "ok": {200}, **kw}


def mbad(what: str, tool: str, args: dict, says: str = "", who: str = SU, confirm: bool = False) -> dict:
    """An MCP tool call that must be refused in words (its {"error": ...}), and so change nothing."""
    return dict(what=what, method="mcp", path=tool, who=who, body=args, mcp=tool, confirm=confirm, ok={400}, says=says,
                refusal=True)


def gone(what: str, path: str, text: str, who: str = SU) -> dict:
    """The list read again does not hold it (removed, or never saved)."""
    return st(what, "get", path, who, hides=text)


# ---------------------------------------------------------------- the catalogue
def own_model(t: str, key: str = "own", suffix: str = "model") -> tuple[list[dict], list[dict]]:
    """A model of the scenario's own (New model › from scratch, on the ArchiMate 4 root), and its removal: committed,
    deleted with its name typed, then shown gone. key: the {name} later steps use for it; suffix: its name's end."""
    name = f"{t}_{suffix}"
    one = "a second model" if key != "own" else "a model"
    setup = [
        st("the New model dialog lists the root metamodels: the ArchiMate 4 one", "get", "/api/v1/models", save="root",
           find={"kind": "template", "name": "ArchiMate 4*"}, optional=True),
        st(f"make {one} from it, its metamodel only", "post", "/api/v1/models",
           body={"kind": "project", "name": name, "source": "{root}", "copy": "metamodel", "icon": "building", "wait": True,
                 "description": "made by an API scenario"}, ok={200, 201}, save=key, register="model", timeout=600),
        st("open it: the model page reads it", "get", f"/api/v1/models/{{{key}}}", shows=name),
    ]
    cleanup = [
        st("commit what is pending (none may be left before a delete)", "post", f"/api/v1/models/{{{key}}}/changes/commit",
           body={"message": f"{t} done"}, ok={200, 201, 409}),
        st("delete the model, its name typed to confirm", "delete", f"/api/v1/models/{{{key}}}?confirm={name}", ok={200, 204}),
        st("the model is gone", "get", f"/api/v1/models/{{{key}}}", ok={404}),
    ]
    return setup, cleanup


# the EA capability template's suggested key questions as the wizard sends them (D1262): each with the suggestion's key
EA_QUESTIONS = [{"question": q["question"], "asked_by": q["asked_by"], "approach": q["approach"], "views": [], "template_key": q["key"]}
                for t in json.loads((Path(__file__).resolve().parents[1] / "seed" / "project_templates.json").read_text(encoding="utf-8"))["templates"]
                if t["code"] == "ea-capability" for q in t.get("key_questions") or []]
FIRST_ADMIN = (os.environ.get("EAX_FIRST_ADMIN_USER") or "eaadmin").strip().lower()   # a person always in Keycloak (D1046)


def catalogue(ids: dict[str, str]) -> list[dict]:
    """Every scenario: id, screen, title, kind (positive or negative), about, needs (the run's fixtures it works in),
    steps and clean-up. Unit tested: unique ids, every placeholder filled by an earlier step, every name the run's own."""
    sid = ids.get("sid", "run")
    m, other, p = ids.get("model") or "", ids.get("other_model") or "", ids.get("project") or ""
    M, b = f"/api/v1/models/{m}", f"/api/v1/projects/{p}"
    nowhere = f"https://self-test-{sid}.invalid"
    out: list[dict] = []

    def sc(code: str, screen: str, title: str, kind: str, about: str, steps: list[dict], cleanup: list[dict] | None = None,
           needs: tuple[str, ...] = (), kept: str = "", risky: bool = False) -> None:
        """kept: what the API cannot delete, recorded as the run's test data and removed at the run's end; risky: only
        in a run with the risky suite (--risky, D927: a laptop or an installation marked as a test one)."""
        out.append(dict(id=code, screen=screen, title=title, kind=kind, about=about, steps=steps, cleanup=cleanup or [],
                        needs=list(needs), kept=kept, risky=risky))

    def T(code: str) -> str:
        return f"self_test_{sid}_{code.lower().replace('-', '')}"

    # ======================================================= models
    t = T("AS-01")
    setup, clean = own_model(t)
    sc("AS-01", "Models", "make a model from scratch, find it in the list, delete it", "positive",
       "The New model dialog: the root metamodels listed, a model made from ArchiMate 4, opened; then Model Admin › "
       "Delete with the name typed, and the list read again.",
       setup + [st("the models list holds it", "get", "/api/v1/models", shows=f"{t}_model"),
                st("its metamodel came with it", "get", "/api/v1/models/{own}/metamodel-spec", shows="entity_types")],
       clean + [gone("the models list no longer holds it", "/api/v1/models", f"{t}_model")])
    t = T("AS-02")
    sc("AS-02", "Models", "a new model with missing or wrong data is refused, nothing made", "negative",
       "The New model dialog sent without a name, with a field it does not take, and by someone who may not make models.",
       [bad("no name", "post", "/api/v1/models", {"kind": "project"}, "Name is needed", status={422}),   # a field the form needs: 422 (D1030)
        bad("a field the form does not take", "post", "/api/v1/models",
            {"kind": "project", "name": f"{t}_never", "no_such_field": 1}, "not something this form takes",
            status={422}),                                       # a field it does not take: 422 too (run 9, D1046)
        no("a Report Viewer makes a model", "post", "/api/v1/models", RV,
           {"kind": "project", "name": f"{t}_never", "source": m, "copy": "metamodel", "wait": True}),
        gone("the models list holds none of them", "/api/v1/models", f"{t}_never")])
    t = T("AS-03")
    setup, clean = own_model(t)
    sc("AS-03", "Models", "deleting a model needs its name typed exactly, and the right role", "negative",
       "Model Admin › Delete with the wrong name typed, and asked for by an Architect: refused, the model still there.",
       setup + [bad("the wrong name typed", "delete", "/api/v1/models/{own}?confirm=not-its-name", None,
                    "Type the model's name exactly"),
                no("an Architect deletes it", "delete", f"/api/v1/models/{{own}}?confirm={t}_model", AR, also={404}),
                st("the model is still there", "get", "/api/v1/models/{own}", shows=f"{t}_model")],
       clean)
    sc("AS-04", "Models", "a model that does not exist", "negative",
       "A link to a model that is not there (deleted, or never was): the page and Delete answer 404.",
       [st("open it", "get", f"/api/v1/models/{ZERO}", ok={404}),
        st("its metamodel", "get", f"/api/v1/models/{ZERO}/metamodel-spec", ok={404}),
        st("delete it", "delete", f"/api/v1/models/{ZERO}?confirm=nothing", ok={404})])

    # ======================================================= model content
    t = T("AS-05")
    setup, clean = own_model(t)
    sc("AS-05", "Model content", "add an application, change it, remove it", "positive",
       "The entity form: the form for the type read, an application saved, read back, its description changed and read "
       "back, then deleted and the type's list read again.",
       setup + [
           st("the form for applications", "get", "/api/v1/models/{own}/forms/ApplicationComponent"),
           st("save the application", "post", "/api/v1/models/{own}/content/entities",
              body={"entity_type": "ApplicationComponent", "name": f"{t} claims portal", "description": "first words"},
              save="ent"),
           st("open it: the name and description saved", "get", "/api/v1/models/{own}/entities/{ent}",
              has={"name": f"{t} claims portal", "description": "first words"}),
           st("change its description", "patch", "/api/v1/models/{own}/content/entities/{ent}",
              body={"description": "changed words"}, ok={200}),
           st("open it again: the new description", "get", "/api/v1/models/{own}/entities/{ent}",
              has={"description": "changed words"}),
           # the type's list is the committed model: commit first, as the person does from the changes bar (D1030)
           st("commit it", "post", "/api/v1/models/{own}/changes/commit", body={"message": f"{t} saved"}, ok={200, 201}),
           st("the applications list holds it", "get", "/api/v1/models/{own}/entities?type=ApplicationComponent&limit=500",
              shows=f"{t} claims portal"),
           st("delete it", "delete", "/api/v1/models/{own}/content/entities/{ent}", ok={200, 204}),
           st("commit the delete", "post", "/api/v1/models/{own}/changes/commit", body={"message": f"{t} removed"},
              ok={200, 201}),
           gone("the applications list no longer holds it", "/api/v1/models/{own}/entities?type=ApplicationComponent&limit=500",
                f"{t} claims portal")],
       clean)
    t = T("AS-06")
    setup, clean = own_model(t)
    sc("AS-06", "Model content", "relate two applications, read the relationship, remove both", "positive",
       "The relationships tab: two applications, an Association between them read back with its two ends, then removed.",
       setup + [
           st("the first application", "post", "/api/v1/models/{own}/content/entities",
              body={"entity_type": "ApplicationComponent", "name": f"{t} portal"}, save="a"),
           st("the second application", "post", "/api/v1/models/{own}/content/entities",
              body={"entity_type": "ApplicationComponent", "name": f"{t} ledger"}, save="b"),
           st("what the first may relate to", "get", "/api/v1/models/{own}/content/entities/{a}/relationship-options"),
           st("relate them", "post", "/api/v1/models/{own}/content/relationships",
              body={"relationship_type": "Association", "source": "{a}", "target": "{b}"}, save="rel"),
           st("the relationship, read back, names both ends", "get", "/api/v1/models/{own}/content/relationships/{rel}",
              shows=[f"{t} portal", f"{t} ledger"]),
           st("the first application lists it", "get", "/api/v1/models/{own}/entities/{a}", shows=f"{t} ledger"),
           st("remove the relationship", "delete", "/api/v1/models/{own}/content/relationships/{rel}", ok={200, 204}),
           st("the first application no longer lists it", "get", "/api/v1/models/{own}/entities/{a}", hides=f"{t} ledger"),
           st("remove the first", "delete", "/api/v1/models/{own}/content/entities/{a}", ok={200, 204}),
           st("remove the second", "delete", "/api/v1/models/{own}/content/entities/{b}", ok={200, 204})],
       clean)
    t = T("AS-07")
    setup, clean = own_model(t)
    sc("AS-07", "Model content", "an entity with missing or wrong data is refused, nothing saved", "negative",
       "The entity form sent with no name, a type the metamodel does not have, a change to an entity that is not there, "
       "and a relationship to nothing.",
       setup + [
           bad("no name", "post", "/api/v1/models/{own}/content/entities", {"entity_type": "ApplicationComponent"},
               "Give the entity a name."),
           bad("a type the metamodel does not have", "post", "/api/v1/models/{own}/content/entities",
               {"entity_type": "NoSuchType", "name": f"{t} never"}, "No entity type", status={404}),
           bad("change an entity that is not there", "patch", f"/api/v1/models/{{own}}/content/entities/{ZERO}",
               {"description": "x"}, status={404}),
           st("one application to relate from", "post", "/api/v1/models/{own}/content/entities",
              body={"entity_type": "ApplicationComponent", "name": f"{t} lonely"}, save="a"),
           bad("a relationship to an entity that is not there", "post", "/api/v1/models/{own}/content/relationships",
               {"relationship_type": "Association", "source": "{a}", "target": ZERO}, status={400, 404}),
           gone("nothing named 'never' was saved", "/api/v1/models/{own}/entities?type=ApplicationComponent&limit=500",
                f"{t} never")],
       [st("remove the application", "delete", "/api/v1/models/{own}/content/entities/{a}", ok={200, 204})] + clean)
    sc("AS-08", "Model content", "roles that may not change content are refused", "negative",
       "The run's model, as its Report Viewer, History Viewer and someone with no role: the save is refused and nothing "
       "is made.",
       [no("a Report Viewer saves an application", "post", f"{M}/content/entities", RV,
           {"entity_type": "ApplicationComponent", "name": f"{T('AS-08')} never"}),
        no("a History Viewer saves one", "post", f"{M}/content/entities", "history-viewer",
           {"entity_type": "ApplicationComponent", "name": f"{T('AS-08')} never"}),
        no("someone with no role saves one", "post", f"{M}/content/entities", NR,
           {"entity_type": "ApplicationComponent", "name": f"{T('AS-08')} never"}),
        gone("the applications list holds none", f"{M}/entities?type=ApplicationComponent&limit=500", f"{T('AS-08')} never",
             MA)], needs=("model",))

    # ======================================================= model tags, KPIs, report designs, saved views
    t = T("AS-09")
    setup, clean = own_model(t)
    sc("AS-09", "Model tags", "tag a model, describe it, download it, compare it with now, remove it", "positive",
       "Model › Tags: a tag made at once, described and read back, downloaded, compared with the model as it is now, "
       "removed and the tags read again.",
       setup + [
           st("tag the model", "post", "/api/v1/models/{own}/tags?wait=true", body={"name": f"{t} baseline"},
              ok={200, 201, 202}, save="tag"),
           st("describe the tag", "patch", "/api/v1/models/{own}/tags/{tag}", body={"description": "the scenario's tag"},
              ok={200}),
           st("the tags list holds it, described", "get", "/api/v1/models/{own}/tags",
              shows=[f"{t} baseline", "the scenario's tag"]),
           st("download it", "get", "/api/v1/models/{own}/tags/{tag}/download"),
           st("compare it with the model now", "post", "/api/v1/compare?wait=true",
              body={"left": {"kind": "tag", "id": "{tag}"}, "right": {"kind": "model", "id": "{own}"}}, ok={200}),
           st("remove the tag", "delete", "/api/v1/models/{own}/tags/{tag}", ok={200, 204}),
           gone("the tags list no longer holds it", "/api/v1/models/{own}/tags", f"{t} baseline")],
       clean)
    t = T("AS-10")
    sc("AS-10", "Model tags", "a tag with no name, by a role that may not, or that is not there", "negative",
       "Model › Tags sent with no name, by a Report Viewer, and a tag removed that does not exist.",
       [bad("no name", "post", f"{M}/tags?wait=true", {"name": ""}, "Give the tag a name", who=MA),
        no("a Report Viewer tags the model", "post", f"{M}/tags?wait=true", RV, {"name": f"{t} never"}),
        st("remove a tag that is not there", "delete", f"{M}/tags/{ZERO}", MA, ok={404}),
        gone("the tags list holds none", f"{M}/tags", f"{t} never", MA)], needs=("model",))
    t = T("AS-11")
    setup, clean = own_model(t)
    sc("AS-11", "Model KPIs", "add a KPI, rename it, read it in the trends, stop keeping it", "positive",
       "Model › KPIs: a count of applications added, renamed, read back in the trends with its new name, then removed.",
       setup + [
           st("add the KPI", "post", "/api/v1/models/{own}/kpis/definitions",
              body={"name": f"{t} applications", "kind": "count", "entity_type_code": "ApplicationComponent",
                    "description": "made by an API scenario"}, save="kpi"),
           st("rename it", "put", "/api/v1/models/{own}/kpis/definitions/{kpi}",
              body={"name": f"{t} applications kept", "kind": "count", "entity_type_code": "ApplicationComponent"}, ok={200}),
           st("the trends hold the new name", "get", "/api/v1/models/{own}/kpis", shows=f"{t} applications kept"),
           st("stop keeping it", "post", "/api/v1/models/{own}/kpis/definitions/{kpi}/delete", ok={200}),
           bad("stopping it again: it is no longer kept", "post", "/api/v1/models/{own}/kpis/definitions/{kpi}/delete",
               None, "No such KPI on this model.", status={404})],
       clean)
    t = T("AS-12")
    setup, clean = own_model(t)
    sc("AS-12", "Model KPIs", "a KPI with missing or wrong data is refused, nothing kept", "negative",
       "Model › KPIs › Add sent with no name, a kind that is not one, no entity type; and by a Report Viewer.",
       setup + [
           bad("no name", "post", "/api/v1/models/{own}/kpis/definitions",
               {"kind": "count", "entity_type_code": "ApplicationComponent"}, "Give the KPI a name"),
           bad("a kind that is not one", "post", "/api/v1/models/{own}/kpis/definitions",
               {"name": f"{t} never", "kind": "average", "entity_type_code": "ApplicationComponent"}, "A KPI is a count or a sum."),
           bad("no entity type", "post", "/api/v1/models/{own}/kpis/definitions",
               {"name": f"{t} never", "kind": "count"}, "Choose the entity type"),
           no("a Report Viewer adds one", "post", f"{M}/kpis/definitions", RV,
              {"name": f"{t} never", "kind": "count", "entity_type_code": "ApplicationComponent"}),
           gone("the trends hold none", "/api/v1/models/{own}/kpis", f"{t} never")],
       clean, needs=("model",))
    t = T("AS-13")
    spec = {"entity_type": "{rdtype}", "columns": ["name"]}
    sc("AS-13", "Report designer", "design a report, preview it, keep it, rename it, delete it", "positive",
       "Reports › Designer, as the run model's Architect: a type the designer offers, a preview, the design kept, renamed "
       "and read back, then deleted.",
       [st("the designer lists the types it offers", "get", f"{M}/report-designer", AR, save="rdtype",
           find={"code": "ApplicationComponent", "has_view": True}, find_key="code"),
        st("preview the design", "post", f"{M}/report-designs/preview", AR, {"spec": spec}, ok={200}),
        st("keep it", "post", f"{M}/report-designs", AR, {"name": f"{t} design", "spec": spec}, save="design"),
        st("rename it", "put", f"{M}/report-designs/{{design}}", AR, {"name": f"{t} design renamed", "spec": spec}, ok={200}),
        st("the designer lists it renamed", "get", f"{M}/report-designer", AR, shows=f"{t} design renamed")],
       [st("delete it", "post", f"{M}/report-designs/{{design}}/delete", AR, ok={200}),
        gone("the designer no longer lists it", f"{M}/report-designer", f"{t} design renamed", AR)], needs=("model",))
    t = T("AS-14")
    sc("AS-14", "Report designer", "a design with no name, and another's design changed, are refused", "negative",
       "Reports › Designer › Keep with no name; and a Report Viewer changing the Architect's design.",
       [st("the designer lists the types it offers", "get", f"{M}/report-designer", AR, save="rdtype",
           find={"code": "ApplicationComponent", "has_view": True}, find_key="code"),
        bad("keep it with no name", "post", f"{M}/report-designs", {"name": "", "spec": spec}, "Give the report a name", who=AR),
        st("the Architect keeps one", "post", f"{M}/report-designs", AR, {"name": f"{t} design", "spec": spec}, save="design"),
        no("a Report Viewer renames it", "put", f"{M}/report-designs/{{design}}", RV, {"name": f"{t} taken", "spec": spec}),
        st("its name is unchanged", "get", f"{M}/report-designer", AR, shows=f"{t} design", hides=f"{t} taken")],
       [st("delete it", "post", f"{M}/report-designs/{{design}}/delete", AR, ok={200})], needs=("model",))
    t = T("AS-15")
    sc("AS-15", "Saved views", "save a grid view, rename it, make it a favourite, delete it", "positive",
       "A grid's Save view and the star: a view saved, renamed and read back, starred and unstarred, deleted.",
       [st("save the grid's view", "post", "/api/v1/me/saved-views",
           body={"name": f"{t} view", "view_kind": "entity_grid", "model": m, "target": "ApplicationComponent", "config": {}},
           save="view"),
        st("rename it", "post", "/api/v1/me/saved-views",
           body={"id": "{view}", "name": f"{t} view renamed", "view_kind": "entity_grid", "config": {}}, ok={200}),
        st("the grid's views hold the new name", "get", f"/api/v1/me/saved-views?model={m}&kind=entity_grid",
           shows=f"{t} view renamed"),
        st("star it", "post", "/api/v1/me/favourites", body={"kind": "view", "id": "{view}", "favourite": True,
                                                            "label": f"{t} view"}, ok={200}),
        st("the favourites hold it", "get", "/api/v1/me/favourites", shows=f"{t} view"),
        st("unstar it", "post", "/api/v1/me/favourites", body={"kind": "view", "id": "{view}", "favourite": False,
                                                              "label": ""}, ok={200}),
        gone("the favourites no longer hold it", "/api/v1/me/favourites", f"{t} view")],
       [st("delete the view", "delete", "/api/v1/me/saved-views/{view}", ok={200, 204}),
        gone("the grid's views no longer hold it", f"/api/v1/me/saved-views?model={m}&kind=entity_grid", f"{t} view")],
       needs=("model",))
    t = T("AS-16")
    sc("AS-16", "Saved views", "someone else's saved view cannot be deleted", "negative",
       "A view saved by one person; another (an Architect) asks to delete it: refused, the view still there.",
       [st("save a view", "post", "/api/v1/me/saved-views",
           body={"name": f"{t} view", "view_kind": "entity_grid", "model": m, "target": "ApplicationComponent", "config": {}},
           save="view"),
        no("an Architect deletes it", "delete", "/api/v1/me/saved-views/{view}", AR),
        st("it is still there", "get", f"/api/v1/me/saved-views?model={m}&kind=entity_grid", shows=f"{t} view")],
       [st("its owner deletes it", "delete", "/api/v1/me/saved-views/{view}", ok={200, 204})], needs=("model",))

    # ======================================================= loads and backups of a model
    t = T("AS-17")
    sc("AS-17", "Sheets and loads", "load an Excel file, preview it, map its columns, delete it before it is added",
       "positive",
       "Model › Load from Excel, as the run model's Architect: the file uploaded, its preview waited for, its columns "
       "mapped, the loads listed, then the load deleted: nothing reaches the model.",
       [st("upload the file", "post", f"{M}/loads", AR, ok={200, 201, 202}, data="deliveries/good.xlsx", save="load",
           save_from="load.id"),
        st("its preview is ready", "get", "/api/v1/loads/{load}", AR,
           until={"path": "/api/v1/loads/{load}", "status": ["previewed"], "seconds": 300}),
        st("map its columns as they are", "post", "/api/v1/loads/{load}/mapping", AR, {"mapping": {}}, ok={200, 202}),
        st("the model's loads list it", "get", f"{M}/loads", AR, shows="{load}")],
       [st("delete the load before it is added", "delete", "/api/v1/loads/{load}", AR, ok={200, 204}),
        st("the load is gone", "get", "/api/v1/loads/{load}", AR, ok={404})], needs=("model",))
    sc("AS-18", "Sheets and loads", "a load deleted by someone who may not, or that is not there", "negative",
       "A Report Viewer deletes the Architect's load; a load that does not exist is opened and deleted.",
       [st("the Architect uploads a file", "post", f"{M}/loads", AR, ok={200, 201, 202}, data="deliveries/good.xlsx",
           save="load", save_from="load.id"),
        no("a Report Viewer deletes it", "delete", "/api/v1/loads/{load}", RV),
        st("it is still there", "get", "/api/v1/loads/{load}", AR),
        st("open a load that is not there", "get", f"/api/v1/loads/{ZERO}", AR, ok={404}),
        st("delete a load that is not there", "delete", f"/api/v1/loads/{ZERO}", AR, ok={404})],
       [st("the Architect deletes it", "delete", "/api/v1/loads/{load}", AR, ok={200, 204})], needs=("model",))
    t = T("AS-19")
    sc("AS-19", "Model backups", "back a model up, pin it, unpin it, delete the backup", "positive",
       "Model › Backups, as its Model Admin: a backup made in the background and followed to its end, found in the list, "
       "pinned and unpinned (read back each time), deleted.",
       [st("back the model up", "post", f"{M}/backups", MA, {"note": t}, ok={200, 202}, save="task", save_at="task",
           until={"path": "/api/v1/tasks/{task}", "status": ["done"], "seconds": 300}),
        st("the backups list it", "get", f"{M}/backups", MA, save="file", find={"where": "model"}, find_key="file"),
        st("pin it", "post", f"{M}/backups/{{file}}/pin", MA, {"pinned": True}, ok={200}),
        st("it reads back pinned", "get", f"{M}/backups", MA, finds={"file": "{file}", "pinned": True}),
        st("unpin it", "post", f"{M}/backups/{{file}}/pin", MA, {"pinned": False}, ok={200}),
        st("it reads back unpinned", "get", f"{M}/backups", MA, finds={"file": "{file}", "pinned": False})],
       [st("delete the backup", "post", f"{M}/backups/{{file}}/delete", MA, ok={200}),
        gone("the backups list no longer holds it", f"{M}/backups", "{file}", MA)], needs=("model",))
    sc("AS-20", "Model backups", "a backup asked for by a role that may not", "negative",
       "Model › Backups › Back up now, as the model's Report Viewer and as someone with no role: refused.",
       [no("a Report Viewer backs it up", "post", f"{M}/backups", RV, {"note": T("AS-20")}),
        no("someone with no role backs it up", "post", f"{M}/backups", NR, {"note": T("AS-20")}),
        gone("no backup with the scenario's note", f"{M}/backups", T("AS-20"), MA)], needs=("model",))

    # ======================================================= the project workspace (the run's project)
    def ptask():
        t = T("AS-21")
        sc("AS-21", "Project › Tasks", "add a task, move it to Done, delete it", "positive",
           "The project's Tasks tab, as its Architect: the tasks listed, one added and read back, its status changed "
           "and read back, then deleted and the list read again.",
           [st("the tasks tab lists the tasks", "get", f"{b}/tasks", AR),
            st("add a task", "post", f"{b}/tasks", AR, {"title": f"{t} task", "notes_html": "<p>first</p>"}, save="task"),
            st("the list holds it, To do", "get", f"{b}/tasks", AR, finds={"title": f"{t} task"}),
            st("move it to Done", "put", f"{b}/tasks/{{task}}", AR, {"status": "Done"}, ok={200}),
            st("the list holds it Done", "get", f"{b}/tasks", AR, finds={"title": f"{t} task", "status": "Done"})],
           [st("delete it", "delete", f"{b}/tasks/{{task}}", SU, ok={200, 204}),
            gone("the list no longer holds it", f"{b}/tasks", f"{t} task", AR)], needs=("project",))
        t = T("AS-22")
        sc("AS-22", "Project › Tasks", "a task or status with missing data, or by the Stakeholder, is refused", "negative",
           "The Tasks tab's Add sent with no title, a status of the project's own with no name, and a task added by the "
           "project's Stakeholder (who only reads).",
           [bad("a task with no title", "post", f"{b}/tasks", {"notes_html": "<p>x</p>"}, "Give the task a title.", who=AR),
            bad("a status with no name", "post", f"{b}/task-statuses", {"name": "  "}, "Give the status a name.", who=AR),
            no("the Stakeholder adds a task", "post", f"{b}/tasks", RV, {"title": f"{t} never"}),
            gone("the list holds none", f"{b}/tasks", f"{t} never", AR)], needs=("project",))
    ptask()
    t = T("AS-23")
    sc("AS-23", "Project › Stakeholders", "add a stakeholder, note a discussion, change both, remove them", "positive",
       "The stakeholder matrix: a stakeholder added and read back with its power and interest, its interest changed, a "
       "discussion noted and renamed, then the note and the stakeholder removed.",
       [st("the matrix lists the stakeholders", "get", f"{b}/stakeholders", AR),
        st("add a stakeholder", "post", f"{b}/stakeholders", AR,
           {"name": f"{t} claims office", "power": "High", "interest": "Low", "concerns": "turnaround"}, save="sh"),
        st("the matrix holds it, High power, Low interest", "get", f"{b}/stakeholders", AR,
           finds={"name": f"{t} claims office", "power": "H", "interest": "L"}),   # levels listed as letters (D1030)
        st("raise its interest", "put", f"{b}/stakeholders/{{sh}}", AR, {"interest": "High"}, ok={200}),
        st("the matrix holds it, High interest", "get", f"{b}/stakeholders", AR,
           finds={"name": f"{t} claims office", "interest": "H"}),
        st("note a discussion", "post", f"{b}/stakeholders/{{sh}}/notes", AR, {"title": f"{t} kick-off", "html": "<p>agreed</p>"},
           save="note"),
        st("rename the note", "put", f"{b}/stakeholder-notes/{{note}}", AR, {"title": f"{t} kick-off, held"}, ok={200}),
        st("the stakeholder's notes hold the new title", "get", f"{b}/stakeholders/{{sh}}/notes", AR, shows=f"{t} kick-off, held")],
       [st("delete the note", "delete", f"{b}/stakeholder-notes/{{note}}", SU, ok={200, 204}),
        st("take the stakeholder out", "delete", f"{b}/stakeholders/{{sh}}", SU, ok={200, 204}),
        gone("the matrix no longer holds it", f"{b}/stakeholders", f"{t} claims office", AR)], needs=("project",))
    t = T("AS-24")
    sc("AS-24", "Project › Stakeholders", "a stakeholder with no name, or added by the Stakeholder, is refused", "negative",
       "The matrix's Add sent with no name; and by the project's Stakeholder.",
       [bad("no name", "post", f"{b}/stakeholders", {"power": "High"}, "Give the stakeholder a name", who=AR),
        no("the Stakeholder adds one", "post", f"{b}/stakeholders", RV, {"name": f"{t} never"}),
        gone("the matrix holds none", f"{b}/stakeholders", f"{t} never", AR)], needs=("project",))
    t = T("AS-25")
    sc("AS-25", "Project › Key questions", "ask, answer, accept, open again, remove", "positive",
       "Key questions: asked by the Architect and read back, answered with a link, accepted by the project's Stakeholder "
       "(read back as accepted), opened again, removed.",
       [st("ask a key question", "post", f"{b}/key-questions", AR, {"question": f"{t} which claims system stays?"},
           save="kq"),
        st("the key questions hold it", "get", f"{b}/key-questions", AR, shows=f"{t} which claims system stays?"),
        st("the project page holds it too", "get", b, AR, shows=f"{t} which claims system stays?"),
        st("answer it, pointing to a page", "post", f"{b}/key-questions/{{kq}}/answer", AR,
           {"answer": "<p>the portal stays</p>", "links": [{"url": "#/projects", "label": "the projects"}]}, ok={200}),
        st("the answer reads back", "get", f"{b}/key-questions", AR, shows="the portal stays"),
        st("the Stakeholder accepts it", "post", f"{b}/key-questions/{{kq}}/decide", RV,
           {"decision": "accepted", "note": f"{t} accepted"}, ok={200}),
        st("it reads back accepted", "get", f"{b}/key-questions", AR, shows=f"{t} accepted"),
        st("open it again", "post", f"{b}/key-questions/{{kq}}/reopen", AR, {"note": "more to say"}, ok={200})],
       [st("remove it", "delete", f"{b}/key-questions/{{kq}}", SU, ok={200, 204}),
        gone("the key questions no longer hold it", f"{b}/key-questions", f"{t} which claims system stays?", AR)],
       needs=("project",))
    t = T("AS-26")
    sc("AS-26", "Project › Key questions", "an empty question, or one asked by the Stakeholder, is refused", "negative",
       "Key questions › Ask with nothing written; and asked by the project's Stakeholder.",
       [bad("nothing written", "post", f"{b}/key-questions", {"question": "   "}, "Write the question.", who=AR),
        no("the Stakeholder asks one", "post", f"{b}/key-questions", RV, {"question": f"{t} never"}),
        gone("the key questions hold none", f"{b}/key-questions", f"{t} never", AR)], needs=("project",))
    t = T("AS-27")
    sc("AS-27", "Project › Canvases", "make a canvas, add an item, copy it, compare, export, remove", "positive",
       "Business Model Canvas: a canvas made and described, an item added to Key partners and changed, a working copy "
       "made and compared with it, exported for draw.io, then all removed.",
       [st("make a canvas", "post", f"{b}/canvases", AR, {"name": f"{t} canvas", "kind": "current"}, save="cv"),
        st("describe it", "put", f"{b}/canvases/{{cv}}", AR, {"description": "the claims business today"}, ok={200}),
        st("add a key partner", "post", f"{b}/canvases/{{cv}}/items", AR, {"block": "key_partners", "text": f"{t} reinsurer"},
           save="item"),
        st("the canvases hold it, described", "get", f"{b}/canvases", AR, shows=[f"{t} canvas", "the claims business today"]),
        st("change the item's note", "put", f"{b}/canvas-items/{{item}}", AR, {"note": "two of them"}, ok={200}),
        st("make a working copy", "post", f"{b}/canvases/{{cv}}/copy", AR, {"kind": "working"}, save="cv2"),
        st("compare the two", "get", f"{b}/canvases/{{cv}}/compare/{{cv2}}", AR),
        st("export it for draw.io", "get", f"{b}/canvases/{{cv}}/export?format=drawio", AR)],
       [st("remove the item", "delete", f"{b}/canvas-items/{{item}}", SU, ok={200, 204}),
        st("remove the working copy", "delete", f"{b}/canvases/{{cv2}}", SU, ok={200, 204}),
        st("remove the canvas", "delete", f"{b}/canvases/{{cv}}", SU, ok={200, 204}),
        gone("the canvases no longer hold it", f"{b}/canvases", f"{t} canvas", AR)], needs=("project",))
    t = T("AS-28")
    sc("AS-28", "Project › Canvases", "canvases with missing data, a clash, a wrong export, and none there", "negative",
       "A canvas with no name, a second with the same name, an item with no block or no text, an export in a format it "
       "does not make, a canvas that is not there, and one made by the Stakeholder.",
       [bad("no name", "post", f"{b}/canvases", {"kind": "current"}, "Name the canvas.", who=AR),
        st("one canvas", "post", f"{b}/canvases", AR, {"name": f"{t} canvas", "kind": "current"}, save="cv"),
        bad("a second with the same name", "post", f"{b}/canvases", {"name": f"{t} canvas", "kind": "current"},
            "already", who=AR, status={409}),
        bad("an item with no block", "post", f"{b}/canvases/{{cv}}/items", {"text": "x"}, "Choose the block.", who=AR),
        bad("an item with no text", "post", f"{b}/canvases/{{cv}}/items", {"block": "key_partners"}, "Write the item.", who=AR),
        bad("export as svg", "get", f"{b}/canvases/{{cv}}/export?format=svg", None, "Export as pdf, pptx or drawio.", who=AR),
        bad("a canvas that is not there", "put", f"{b}/canvases/{ZERO}", {"description": "x"}, "No such canvas",
            who=AR, status={404}),
        no("the Stakeholder makes one", "post", f"{b}/canvases", RV, {"name": f"{t} never", "kind": "current"}),
        gone("no second canvas and none of the Stakeholder's", f"{b}/canvases", f"{t} never", AR)],
       [st("remove the canvas", "delete", f"{b}/canvases/{{cv}}", SU, ok={200, 204})], needs=("project",))
    t = T("AS-29")
    sc("AS-29", "Project › Journeys", "map a journey: a persona, a stage, a step; copy, compare, export, remove",
       "positive",
       "Customer journey map: a journey made and given a persona, a stage and a step (with its emotion) added and "
       "changed, a working copy compared, exported for draw.io, then all removed.",
       [st("make a journey", "post", f"{b}/journeys", AR, {"name": f"{t} claim journey"}, save="j"),
        st("give it a persona", "put", f"{b}/journeys/{{j}}", AR, {"persona": "a policyholder"}, ok={200}),
        st("add a stage", "post", f"{b}/journeys/{{j}}/stages", AR, {"name": f"{t} report the loss"}, save="stage"),
        st("add a step to it, unhappy", "post", f"{b}/journeys/{{j}}/items", AR,
           {"stage": "{stage}", "part": "step", "text": f"{t} phones the call centre", "score": -1}, save="step"),
        st("the journeys hold it with its persona", "get", f"{b}/journeys", AR, shows=[f"{t} claim journey", "a policyholder"]),
        st("change the step's note", "put", f"{b}/journey-items/{{step}}", AR, {"note": "waits 20 minutes"}, ok={200}),
        st("make a working copy", "post", f"{b}/journeys/{{j}}/copy", AR, {"kind": "working"}, save="j2"),
        st("compare the two", "get", f"{b}/journeys/{{j}}/compare/{{j2}}", AR),
        st("export it for draw.io", "get", f"{b}/journeys/{{j}}/export?format=drawio", AR)],
       [st("remove the step", "delete", f"{b}/journey-items/{{step}}", SU, ok={200, 204}),
        st("remove the stage", "delete", f"{b}/journey-stages/{{stage}}", SU, ok={200, 204}),
        st("remove the working copy", "delete", f"{b}/journeys/{{j2}}", SU, ok={200, 204}),
        st("remove the journey", "delete", f"{b}/journeys/{{j}}", SU, ok={200, 204}),
        gone("the journeys no longer hold it", f"{b}/journeys", f"{t} claim journey", AR)], needs=("project",))
    t = T("AS-30")
    sc("AS-30", "Project › Journeys", "journeys with missing data, a clash, an emotion out of range, and none there",
       "negative",
       "A journey with no name, a second with the same name, a stage with no name, a step whose emotion is 5 or a word, "
       "a journey that is not there, and one made by the Stakeholder.",
       [bad("no name", "post", f"{b}/journeys", {}, "Name the journey.", who=AR),
        st("one journey", "post", f"{b}/journeys", AR, {"name": f"{t} journey"}, save="j"),
        bad("a second with the same name", "post", f"{b}/journeys", {"name": f"{t} journey"}, "already", who=AR, status={409}),
        bad("a stage with no name", "post", f"{b}/journeys/{{j}}/stages", {"name": ""}, "Name the stage.", who=AR),
        st("one stage", "post", f"{b}/journeys/{{j}}/stages", AR, {"name": f"{t} stage"}, save="stage"),
        bad("a step whose emotion is 5", "post", f"{b}/journeys/{{j}}/items",
            {"stage": "{stage}", "part": "step", "text": "x", "score": 5}, "The emotion is from -2", who=AR),
        bad("a step whose emotion is a word", "post", f"{b}/journeys/{{j}}/items",
            {"stage": "{stage}", "part": "step", "text": "x", "score": "sad"}, "whole number", who=AR),
        bad("a journey that is not there", "put", f"{b}/journeys/{ZERO}", {"persona": "x"}, "No such journey",
            who=AR, status={404}),
        no("the Stakeholder makes one", "post", f"{b}/journeys", RV, {"name": f"{t} never"}),
        gone("none of the refused ones were saved", f"{b}/journeys", f"{t} never", AR)],
       [st("remove the stage", "delete", f"{b}/journey-stages/{{stage}}", SU, ok={200, 204}),
        st("remove the journey", "delete", f"{b}/journeys/{{j}}", SU, ok={200, 204})], needs=("project",))
    t = T("AS-31")
    sc("AS-31", "Project › Principles", "add an area and a principle, change it, remove both", "positive",
       "Principles: an area added, a principle in it with its statement, its rationale changed and read back on the "
       "project page, then the principle and the area removed.",
       [st("add an area", "post", f"{b}/principle-areas", AR, {"name": f"{t} data"}, ok={200}),
        st("add a principle in it", "post", f"{b}/principles", AR,
           {"name": f"{t} one source of truth", "area": f"{t} data", "statement": "<p>each fact kept once</p>"}, save="pr"),
        st("change its rationale", "put", f"{b}/principles/{{pr}}", AR,
           {"name": f"{t} one source of truth", "rationale": "<p>fewer reconciliations</p>"}, ok={200}),
        st("the project page holds it with its rationale", "get", b, AR,
           shows=[f"{t} one source of truth", "fewer reconciliations"])],
       [st("remove the principle", "delete", f"{b}/principles/{{pr}}", SU, ok={200, 204}),
        st("remove the area", "post", f"{b}/principle-areas", AR, {"name": f"{t} data", "remove": True}, ok={200}),
        gone("the project page no longer holds either", b, f"{t} one source of truth", AR)], needs=("project",))
    t = T("AS-32")
    sc("AS-32", "Project › Principles", "a principle with no name, or added by the Stakeholder, is refused", "negative",
       "Principles › Add with no name; and by the project's Stakeholder.",
       [bad("no name", "post", f"{b}/principles", {"statement": "<p>x</p>"}, "Give the principle a name.", who=AR),
        no("the Stakeholder adds one", "post", f"{b}/principles", RV, {"name": f"{t} never"}),
        gone("the project page holds none", b, f"{t} never", AR)], needs=("project",))
    t = T("AS-33")
    sc("AS-33", "Project › Standards", "add a standard, make it Active, take it out", "positive",
       "Standards: one added and read back, its status and source changed and read back, then taken out.",
       [st("the standards listed", "get", f"{b}/standards", AR),
        st("add a standard", "post", f"{b}/standards", AR, {"name": f"{t} TLS 1.3", "area": "Technology"}, save="std"),
        st("make it Active", "put", f"{b}/standards/{{std}}", AR,
           {"name": f"{t} TLS 1.3", "status": "Active", "source": "security office"}, ok={200}),
        st("the standards hold it, Active", "get", f"{b}/standards", AR,
           finds={"name": f"{t} TLS 1.3", "status": "Active"})],
       [st("take it out", "delete", f"{b}/standards/{{std}}", SU, ok={200, 204}),
        gone("the standards no longer hold it", f"{b}/standards", f"{t} TLS 1.3", AR)], needs=("project",))
    t = T("AS-34")
    sc("AS-34", "Project › Standards", "a standard with no name, or added by the Stakeholder, is refused", "negative",
       "Standards › Add with no name; and by the project's Stakeholder.",
       [bad("no name", "post", f"{b}/standards", {"area": "Technology"}, "Give the standard a name.", who=AR),
        no("the Stakeholder adds one", "post", f"{b}/standards", RV, {"name": f"{t} never"}),
        gone("the standards hold none", f"{b}/standards", f"{t} never", AR)], needs=("project",))
    t = T("AS-35")
    sc("AS-35", "Project › Organisation", "add a person, change their role, take them out", "positive",
       "The project organisation: a person added as Reviewer, made Lead reviewer and read back, then taken out.",
       [st("add a person", "post", f"{b}/organisation", AR, {"name": f"{t} Thandi", "role": "Reviewer"}, save="who"),
        st("the organisation holds them as Reviewer", "get", f"{b}/organisation", AR,
           finds={"name": f"{t} Thandi", "role": "Reviewer"}),
        st("make them Lead reviewer", "put", f"{b}/organisation/{{who}}", AR, {"name": f"{t} Thandi", "role": "Lead reviewer"},
           ok={200}),
        st("the organisation holds them as Lead reviewer", "get", f"{b}/organisation", AR,
           finds={"name": f"{t} Thandi", "role": "Lead reviewer"})],
       [st("take them out", "delete", f"{b}/organisation/{{who}}", SU, ok={200, 204}),
        gone("the organisation no longer holds them", f"{b}/organisation", f"{t} Thandi", AR)], needs=("project",))
    t = T("AS-36")
    sc("AS-36", "Project › Organisation", "a person with no name, or added by the Stakeholder, is refused", "negative",
       "Organisation › Add with no name; and by the project's Stakeholder.",
       [bad("no name", "post", f"{b}/organisation", {"role": "Reviewer"}, "Give the person's name.", who=AR),
        no("the Stakeholder adds one", "post", f"{b}/organisation", RV, {"name": f"{t} never"}),
        gone("the organisation holds none", f"{b}/organisation", f"{t} never", AR)], needs=("project",))
    t = T("AS-37")
    sc("AS-37", "Project › Governance", "log a risk, change it, send it for approval, read its history, take it out",
       "positive",
       "The governance log: a risk logged and read back, its owner changed and read back, sent for approval (409 when "
       "nobody signs off in the project), its history read, taken out; and a kind of record of the project's own added "
       "and removed.",
       [st("log a risk", "post", f"{b}/governance", AR, {"kind": "Risk", "title": f"{t} vendor exit"}, save="rec"),
        st("give it an owner", "put", f"{b}/governance/{{rec}}", AR, {"owner": f"{t} owner"}, ok={200}),
        st("the log holds it with its owner", "get", f"{b}/governance", AR, shows=[f"{t} vendor exit", f"{t} owner"]),
        st("send it for approval", "post", f"{b}/governance/{{rec}}/approval", AR, {"action": "send", "note": t},
           ok={200, 409}),
        st("its history", "get", f"{b}/governance/{{rec}}/history", AR),
        st("add a kind of record", "post", f"{b}/governance", AR, {"new_kind": {"name": f"{t} kind"}}, ok={200, 201}),
        st("the log offers the kind", "get", f"{b}/governance", AR, shows=f"{t} kind"),
        st("remove the kind", "post", f"{b}/governance", AR, {"remove_kind": f"{t} kind"}, ok={200, 201})],
       [st("take the risk out", "delete", f"{b}/governance/{{rec}}", SU, ok={200, 204}),
        gone("the log no longer holds it", f"{b}/governance", f"{t} vendor exit", AR)], needs=("project",))
    t = T("AS-38")
    sc("AS-38", "Project › Governance", "a record with no title or a kind not offered, or by the Stakeholder", "negative",
       "The governance log's Add with no title, with a kind the project does not have, and by the Stakeholder.",
       [bad("no title", "post", f"{b}/governance", {"kind": "Risk"}, "Give the record a title.", who=AR),
        bad("a kind that is not one", "post", f"{b}/governance", {"kind": f"{t} nonsense", "title": f"{t} never"},
            "The kind is one of", who=AR),
        no("the Stakeholder logs one", "post", f"{b}/governance", RV, {"kind": "Risk", "title": f"{t} never"}),
        gone("the log holds none", f"{b}/governance", f"{t} never", AR)], needs=("project",))
    t = T("AS-39")
    sc("AS-39", "Project › Calendar", "add an event, change it, download the calendar, delete it", "positive",
       "The project calendar: an event added and read back on its day, its notes changed and read back, the calendar "
       "downloaded as an .ics file holding it, then deleted.",
       [st("add an event", "post", f"/api/v1/calendars/{p}", AR, {"topic": f"{t} design review", "starts_on": "2026-12-01"},
           save="ev"),
        st("the calendar holds it on its day", "get", f"/api/v1/calendars/{p}", AR,
           finds={"topic": f"{t} design review", "starts_on": "2026-12-01"}),
        st("change its notes", "put", f"/api/v1/calendars/{p}/events/{{ev}}", AR, {"notes": f"{t} bring the gaps"}, ok={200}),
        st("the calendar holds the notes", "get", f"/api/v1/calendars/{p}", AR, shows=f"{t} bring the gaps"),
        st("download it as a calendar file", "get", f"/api/v1/calendars/{p}/ics", AR, shows=f"{t} design review")],
       [st("delete it", "delete", f"/api/v1/calendars/{p}/events/{{ev}}", SU, ok={200, 204}),
        gone("the calendar no longer holds it", f"/api/v1/calendars/{p}", f"{t} design review", AR)], needs=("project",))
    t = T("AS-40")
    sc("AS-40", "Project › Calendar", "an event with no topic, or added by the Stakeholder, is refused", "negative",
       "The calendar's Add with no topic; and by the project's Stakeholder.",
       [bad("no topic", "post", f"/api/v1/calendars/{p}", {"starts_on": "2026-12-01"}, "Give the event a topic.", who=AR),
        no("the Stakeholder adds one", "post", f"/api/v1/calendars/{p}", RV, {"topic": f"{t} never", "starts_on": "2026-12-01"}),
        gone("the calendar holds none", f"/api/v1/calendars/{p}", f"{t} never", AR)], needs=("project",))
    t = T("AS-41")
    sc("AS-41", "Project › Tracking sheets", "make a sheet, describe it, download it, delete it", "positive",
       "Tracking sheets: one made with two columns and read back, described, downloaded as Excel, deleted.",
       [st("make a sheet", "post", f"/api/v1/tracking-sheets/{p}", AR, {"name": f"{t} actions", "columns": ["Name", "Owner"]},
           save="sheet"),
        st("read it: its name and columns", "get", f"/api/v1/tracking-sheets/{p}/{{sheet}}", AR,
           shows=[f"{t} actions", "Owner"]),
        st("describe it", "put", f"/api/v1/tracking-sheets/{p}/{{sheet}}", AR, {"description": f"{t} weekly"}, ok={200}),
        st("it reads back described", "get", f"/api/v1/tracking-sheets/{p}/{{sheet}}", AR, shows=f"{t} weekly"),
        st("download it as Excel", "get", f"/api/v1/tracking-sheets/{p}/{{sheet}}/xlsx", AR)],
       [st("delete it", "delete", f"/api/v1/tracking-sheets/{p}/{{sheet}}", SU, ok={200, 204}),
        gone("the sheets no longer hold it", f"/api/v1/tracking-sheets/{p}", f"{t} actions", AR)], needs=("project",))
    t = T("AS-42")
    sc("AS-42", "Project › Tracking sheets", "a sheet with no name, or made by the Stakeholder, is refused", "negative",
       "Tracking sheets › New with no name; and by the project's Stakeholder.",
       [bad("no name", "post", f"/api/v1/tracking-sheets/{p}", {"columns": ["Name"]}, "Give the sheet a name.", who=AR),
        no("the Stakeholder makes one", "post", f"/api/v1/tracking-sheets/{p}", RV, {"name": f"{t} never"}),
        gone("the sheets hold none", f"/api/v1/tracking-sheets/{p}", f"{t} never", AR)], needs=("project",))
    t = T("AS-43")
    sc("AS-43", "Project › Repository", "tag the repository, upload a file, rename it, replace it, zip, remove",
       "positive",
       "The project repository: a tag made and read, a file uploaded and listed, renamed and read back, replaced with a "
       "second version, the documents' zip made in the background, then the file and the tag removed.",
       [st("tag the repository", "post", f"{b}/repo-tags", AR, {"name": f"{t} tag"}, save="tag"),
        st("read the tag", "get", f"{b}/repo-tags/{{tag}}", AR, shows=f"{t} tag"),
        st("upload a file", "post", f"{b}/other-uploads", AR, ok={200, 201}, data="deliveries/good.xlsx", save="up",
           save_from="uploads.0.id"),
        st("name it", "put", f"{b}/other-uploads/{{up}}", AR, {"title": f"{t} file"}, ok={200}),
        st("the uploads hold it by its name", "get", f"{b}/other-uploads", AR, shows=f"{t} file"),
        st("replace it with a second version", "post", f"{b}/other-uploads/{{up}}/replace", AR, ok={200, 201},
           data="uploads/document-v2.pdf"),
        st("the documents' zip, in the background", "get", f"{b}/repo-zip?background=true", AR, ok={200, 202}, save="ztask",
           save_at="task", until={"path": "/api/v1/tasks/{ztask}", "status": ["done"], "seconds": 300})],
       [st("delete the file", "delete", f"{b}/other-uploads/{{up}}", SU, ok={200, 204}),
        gone("the uploads no longer hold it", f"{b}/other-uploads", f"{t} file", AR),
        st("remove the tag", "delete", f"{b}/repo-tags/{{tag}}", SU, ok={200, 204}),
        st("the tag is gone", "get", f"{b}/repo-tags/{{tag}}", AR, ok={404})], needs=("project",))
    t = T("AS-44")
    sc("AS-44", "Project › Repository", "a tag by the Stakeholder, and a tag or file that is not there", "negative",
       "The repository's Tag by the project's Stakeholder; a tag and an upload that do not exist.",
       [no("the Stakeholder tags it", "post", f"{b}/repo-tags", RV, {"name": f"{t} never"}),
        st("a tag that is not there", "get", f"{b}/repo-tags/{ZERO}", AR, ok={404}),
        st("rename an upload that is not there", "put", f"{b}/other-uploads/{ZERO}", AR, {"title": f"{t} never"}, ok={404})],
       needs=("project",))
    t = T("AS-45")
    sc("AS-45", "Project › Placeholder views", "add a placeholder view, rename it, remove it", "positive",
       "Views › Add a placeholder: added and read back on the project page, renamed and read back, removed.",
       [st("add a placeholder view", "post", f"{b}/placeholder-views", AR,
           {"name": f"{t} target state", "kind": "text", "description": "to be drawn"}, ok={200, 201}, save="ph",
           save_from="code"),
        st("the project page holds it", "get", b, AR, shows=f"{t} target state"),
        st("rename it", "put", f"{b}/placeholder-views/{{ph}}", AR, {"name": f"{t} target state 2028"}, ok={200}),
        st("the project page holds the new name", "get", b, AR, shows=f"{t} target state 2028")],
       [st("remove it", "delete", f"{b}/placeholder-views/{{ph}}", AR, ok={200, 204}),
        gone("the project page no longer holds it", b, f"{t} target state", AR)], needs=("project",))
    sc("AS-46", "Project › Placeholder views", "a placeholder view added by the Stakeholder is refused", "negative",
       "Views › Add a placeholder, as the project's Stakeholder.",
       [no("the Stakeholder adds one", "post", f"{b}/placeholder-views", RV, {"name": f"{T('AS-46')} never", "kind": "text"}),
        gone("the project page holds none", b, f"{T('AS-46')} never", AR)], needs=("project",))
    t = T("AS-47")
    sc("AS-47", "Project › Reference", "add a folder to Reference, read it, take it away", "positive",
       "Reference: a folder added and read back, then taken away and Reference read again.",
       [st("add a folder", "post", f"{b}/reference/folders", AR, {"path": f"{t} regulations"}, ok={200, 201}, save="folder",
           save_from="folder"),
        st("Reference holds it", "get", f"{b}/reference", AR, shows=f"{t} regulations")],
       [st("take it away", "post", f"{b}/reference/folders", AR, {"path": "{folder}", "delete": True}, ok={200, 201}),
        gone("Reference no longer holds it", f"{b}/reference", f"{t} regulations", AR)], needs=("project",))
    sc("AS-48", "Project › Reference", "a folder added by the Stakeholder is refused", "negative",
       "Reference › Add a folder, as the project's Stakeholder.",
       [no("the Stakeholder adds one", "post", f"{b}/reference/folders", RV, {"path": f"{T('AS-48')} never"}),
        gone("Reference holds none", f"{b}/reference", f"{T('AS-48')} never", AR)], needs=("project",))

    # ======================================================= administration
    t = T("AS-49")
    sc("AS-49", "Admin › Webhooks", "add a webhook (off), rename it, read its deliveries, delete it", "positive",
       "System Admin › Webhooks: one added switched off (its address never resolves), renamed and read back, its "
       "deliveries read, deleted.",
       [st("add a webhook, switched off", "post", "/api/v1/admin/webhooks",
           body={"name": f"{t} hook", "url": f"{nowhere}/hook", "kinds": [], "enabled": False}, save="hook"),
        st("the webhooks hold it, off", "get", "/api/v1/admin/webhooks", finds={"name": f"{t} hook", "enabled": False}),
        st("rename it", "patch", "/api/v1/admin/webhooks/{hook}", body={"name": f"{t} hook renamed"}, ok={200}),
        st("the webhooks hold the new name", "get", "/api/v1/admin/webhooks", shows=f"{t} hook renamed"),
        st("its deliveries (none)", "get", "/api/v1/admin/webhooks/{hook}/deliveries")],
       [st("delete it", "delete", "/api/v1/admin/webhooks/{hook}", ok={200, 204}),
        gone("the webhooks no longer hold it", "/api/v1/admin/webhooks", f"{t} hook")])
    t = T("AS-50")
    sc("AS-50", "Admin › Webhooks", "a webhook with missing or wrong data, or by an Architect, is refused", "negative",
       "Webhooks › Add with no name, an address that is not a web address, a kind of event that is not one; and by an "
       "Architect.",
       [bad("no name", "post", "/api/v1/admin/webhooks", {"url": f"{nowhere}/hook"}, "Give the webhook a name."),
        bad("an address that is not a web address", "post", "/api/v1/admin/webhooks",
            {"name": f"{t} never", "url": "ftp://nowhere"}, "The address starts with https://"),
        bad("a kind of event that is not one", "post", "/api/v1/admin/webhooks",
            {"name": f"{t} never", "url": f"{nowhere}/hook", "kinds": ["no.such.kind"]}, "Unknown kinds"),
        no("an Architect adds one", "post", "/api/v1/admin/webhooks", AR, {"name": f"{t} never", "url": f"{nowhere}/no"}),
        gone("the webhooks hold none", "/api/v1/admin/webhooks", f"{t} never")])
    t = T("AS-51")
    sc("AS-51", "Admin › Sites", "add a site, change its note, remove it", "positive",
       "The sites list (Farm): a site added (an address that never resolves) and read back, its note changed and read "
       "back, removed.",
       [st("add a site", "post", "/api/v1/sites", body={"name": f"{t} site", "url": nowhere, "note": "first"}, save="site"),
        st("the sites hold it", "get", "/api/v1/sites", finds={"name": f"{t} site", "url": nowhere}),
        st("change its note", "put", "/api/v1/sites/{site}", body={"note": f"{t} the DR site"}, ok={200}),
        st("the sites hold the new note", "get", "/api/v1/sites", shows=f"{t} the DR site")],
       [st("remove it", "delete", "/api/v1/sites/{site}", ok={200, 204}),
        gone("the sites no longer hold it", "/api/v1/sites", f"{t} site")])
    t = T("AS-52")
    sc("AS-52", "Admin › Sites", "a site with missing or wrong data, not there, or by an Architect", "negative",
       "Sites › Add with no name and with an address that is not one; a site that does not exist; and by an Architect.",
       [bad("no name", "post", "/api/v1/sites", {"url": nowhere}, "Give the site a name"),
        bad("an address that is not one", "post", "/api/v1/sites", {"name": f"{t} never", "url": "not an address"},
            "The address is the site's web address"),
        bad("a site that is not there", "put", f"/api/v1/sites/{ZERO}", {"note": "x"}, "No such site.", status={404}),
        no("an Architect adds one", "post", "/api/v1/sites", AR, {"name": f"{t} never", "url": f"{nowhere}/no"}),
        gone("the sites hold none", "/api/v1/sites", f"{t} never")])
    t = T("AS-53")
    sc("AS-53", "Admin › Alerting", "add a check of your own, change its levels, silence it, remove it", "positive",
       "System Admin › Alerting: a SQL check added and read back with its levels, the levels changed, silenced for a "
       "minute, removed.",
       [st("add a check", "post", "/api/v1/admin/alerting/custom",
           body={"key": f"{t}", "name": f"{t} check", "kind": "sql", "target": "SELECT 1", "warning": 5, "critical": 10},
           ok={200}),
        st("the alerting page holds it", "get", "/api/v1/admin/alerting", shows=f"{t} check"),
        st("change its levels", "post", f"/api/v1/admin/alerting/custom:{t}/config", body={"warning": 6, "critical": 12},
           ok={200}),
        st("silence it for a minute", "post", "/api/v1/admin/alerting/silence",
           body={"key": f"custom:{t}", "minutes": 1, "reason": "an API scenario"}, ok={200})],
       [st("remove it", "post", f"/api/v1/admin/alerting/custom:{t}/delete", body={}, ok={200}),
        gone("the alerting page no longer holds it", "/api/v1/admin/alerting", f"{t} check")])
    sc("AS-54", "Admin › Alerting", "a check added by an Architect is refused", "negative",
       "Alerting › Add a check, as an Architect.",
       [no("an Architect adds one", "post", "/api/v1/admin/alerting/custom", AR,
           {"key": T("AS-54"), "name": f"{T('AS-54')} never", "kind": "sql", "target": "SELECT 1"}),
        gone("the alerting page holds none", "/api/v1/admin/alerting", f"{T('AS-54')} never")])
    t = T("AS-55")
    sc("AS-55", "Admin › Role mappings", "map a Keycloak role to Auditor, take it away", "positive",
       "Access › Role mappings: a Keycloak role nobody has mapped to Auditor and read back, then taken away.",
       [st("map the role", "post", "/api/v1/role-mappings", body={"keycloak_role": f"{t}_role", "app_role": "auditor"},
           ok={200, 201}, save="map"),
        st("the mappings hold it, to Auditor", "get", "/api/v1/role-mappings",
           finds={"keycloak_role": f"{t}_role", "app_role": "auditor"})],
       [st("take it away", "delete", "/api/v1/role-mappings/{map}", ok={200, 204}),
        gone("the mappings no longer hold it", "/api/v1/role-mappings", f"{t}_role")])
    t = T("AS-56")
    sc("AS-56", "Admin › Role mappings", "a mapping to a role that is not one, or by an Architect, is refused",
       "negative",
       "Role mappings › Add to an application role that does not exist; and by an Architect.",
       [bad("a role that is not one", "post", "/api/v1/role-mappings", {"keycloak_role": f"{t}_role", "app_role": "wizard"},
            "is not a global role"),
        no("an Architect maps one", "post", "/api/v1/role-mappings", AR, {"keycloak_role": f"{t}_role", "app_role": "auditor"}),
        gone("the mappings hold none", "/api/v1/role-mappings", f"{t}_role")])
    t = T("AS-57")
    sc("AS-57", "Admin › API harness", "call the API as yourself, save a case, delete it", "positive",
       "Self-test › API harness: one call made, a case saved and read back, deleted.",
       [st("one call as yourself", "post", "/api/v1/admin/api-harness/call",
           body={"method": "get", "path": "/api/v1/me", "as": "me"}, ok={200}),
        st("save a case", "post", "/api/v1/admin/api-harness/cases",
           body={"name": f"{t} case", "method": "get", "path": "/api/v1/me", "as": "super-admin", "expect_status": 200},
           save="case"),
        st("the cases hold it", "get", "/api/v1/admin/api-harness/cases", finds={"name": f"{t} case", "path": "/api/v1/me"})],
       [st("delete it", "delete", "/api/v1/admin/api-harness/cases/{case}", ok={200, 204}),
        gone("the cases no longer hold it", "/api/v1/admin/api-harness/cases", f"{t} case")])
    sc("AS-58", "Admin › API harness", "the harness used by an Architect is refused", "negative",
       "API harness › Call and Save case, as an Architect.",
       [no("an Architect makes a call", "post", "/api/v1/admin/api-harness/call", AR, {"method": "get", "path": "/api/v1/me"}),
        no("an Architect saves a case", "post", "/api/v1/admin/api-harness/cases", AR,
           {"name": f"{T('AS-58')} never", "method": "get", "path": "/api/v1/me"}),
        gone("the cases hold none", "/api/v1/admin/api-harness/cases", f"{T('AS-58')} never")])

    # ======================================================= people's own work
    t = T("AS-59")
    sc("AS-59", "Service desk", "raise a request, comment, add a file, set its priority, cancel it", "positive",
       "Service desk, as an Architect: a request raised and read back, a comment and a file added and read back, its "
       "priority set by the desk and read back, then cancelled by the one who asked (requests are never deleted: "
       "cancelled is where a test's ends, and it is listed as cancelled).",
       [st("raise a request", "post", "/api/v1/service-desk/tickets", AR,
           {"type": "other", "title": f"{t} request", "priority": "low", "fields": {"what": f"{t}: nothing, a test"}},
           ok={200, 201}, save="ticket", save_from="id"),
        st("read it: the title and priority", "get", "/api/v1/service-desk/tickets/{ticket}", AR,
           has={"title": f"{t} request", "priority": "low"}),
        st("comment on it", "post", "/api/v1/service-desk/tickets/{ticket}/comment", AR, {"note": f"{t} comment"},
           ok={200, 201}),
        st("add a file", "post", "/api/v1/service-desk/tickets/{ticket}/files", AR, ok={200, 201},
           data="deliveries/good.xlsx", save="file", save_from="id"),
        st("it reads back with the comment and the file", "get", "/api/v1/service-desk/tickets/{ticket}", AR,
           shows=[f"{t} comment", "good.xlsx"]),
        st("download the file", "get", "/api/v1/service-desk/tickets/{ticket}/files/{file}", AR),
        st("the desk sets its priority", "post", "/api/v1/service-desk/tickets/{ticket}/priority", body={"priority": "normal"},
           ok={200}),
        st("it reads back at normal priority", "get", "/api/v1/service-desk/tickets/{ticket}", AR,
           has={"priority": "normal"})],
       [st("cancel it", "post", "/api/v1/service-desk/tickets/{ticket}/cancel", AR, {"note": f"{t}: done with"}, ok={200}),
        st("it reads back cancelled", "get", "/api/v1/service-desk/tickets/{ticket}", AR, has={"status": "cancelled"})])
    t = T("AS-60")
    sc("AS-60", "Service desk", "a request with a wrong priority or type, or cancelled by another, is refused",
       "negative",
       "Service desk › Raise with a priority that is not one and a type that does not exist; and a Report Viewer "
       "cancelling an Architect's request.",
       [bad("a priority that is not one", "post", "/api/v1/service-desk/tickets",
            {"type": "other", "title": f"{t} never", "priority": "urgent!", "fields": {"what": "x"}}, "priority: one of",
            who=AR),
        bad("a type that does not exist", "post", "/api/v1/service-desk/tickets",
            {"type": "no-such-type", "title": f"{t} never"}, "No request type", who=AR, status={404}),
        st("the Architect raises one", "post", "/api/v1/service-desk/tickets", AR,
           {"type": "other", "title": f"{t} request", "priority": "low", "fields": {"what": f"{t}: a test"}},
           ok={200, 201}, save="ticket", save_from="id"),
        no("a Report Viewer cancels it", "post", "/api/v1/service-desk/tickets/{ticket}/cancel", RV, {"note": "no"}),
        st("it is not cancelled", "get", "/api/v1/service-desk/tickets/{ticket}", AR, hides='"status": "cancelled"'),
        gone("none of the refused ones was raised", "/api/v1/service-desk/tickets?view=mine&status=all", f"{t} never", AR)],
       [st("the Architect cancels it", "post", "/api/v1/service-desk/tickets/{ticket}/cancel", AR, {"note": "done"},
           ok={200})])
    t = T("AS-61")
    sc("AS-61", "Surveys", "draft a survey, delete it", "positive",
       "Surveys › New: a draft made and read back in the list, then deleted.",
       [st("make a draft", "post", "/api/v1/surveys", body={"title": f"{t} survey", "description": "an API scenario"},
           save="survey"),
        st("the surveys hold it", "get", "/api/v1/surveys", shows=f"{t} survey")],
       [st("delete it", "delete", "/api/v1/surveys/{survey}", ok={200, 204}),
        gone("the surveys no longer hold it", "/api/v1/surveys", f"{t} survey")])
    t = T("AS-62")
    sc("AS-62", "Surveys", "a survey with no title, or by a Report Viewer, is refused", "negative",
       "Surveys › New with no title; and by a Report Viewer.",
       [bad("no title", "post", "/api/v1/surveys", {"description": "x"}, "Give the survey a title."),
        no("a Report Viewer makes one", "post", "/api/v1/surveys", RV, {"title": f"{t} never"}),
        gone("the surveys hold none", "/api/v1/surveys", f"{t} never")])
    sc("AS-63", "Admin › Background jobs", "ask the job runner for a heartbeat and follow it to its end", "positive",
       "System Admin › Jobs: a heartbeat job queued and followed until it has succeeded (it makes nothing to remove).",
       [st("queue a heartbeat", "post", "/api/v1/jobs/heartbeat", body={"note": T("AS-63")}, ok={200, 202}, save="job",
           save_from="job_id", until={"path": "/api/v1/jobs/{job}", "status": ["succeeded"], "seconds": 300}),
        st("the job reads back succeeded", "get", "/api/v1/jobs/{job}", has={"status": "succeeded"})])
    sc("AS-64", "Admin", "administration pages used by an Architect are refused", "negative",
       "Settings, job slots, the database's upkeep and the SQL window, each asked for by an Architect: refused, nothing "
       "changed.",
       [no("save the settings", "put", "/api/v1/admin/settings", AR, {}),
        no("change the job slots", "put", "/api/v1/jobs/slots", AR, {}),
        no("check every database", "post", "/api/v1/admin/db-maintenance/check", AR, {}),
        no("run a query in the SQL window", "post", "/api/v1/sql/query", AR, {"database": "", "sql": "SELECT 1"})])
    sc("AS-65", "Admin › Database upkeep", "previews of a table and a session that are not there", "negative",
       "Database upkeep › Compact and Stop session, previewed for a table and a session that do not exist: refused "
       "with a reason, nothing compacted or stopped.",
       [bad("compact a table that is not there", "post", "/api/v1/admin/db-maintenance/compact-preview",
            {"database": f"{T('AS-65')}", "table": "none"}),
        bad("stop a session that is not there", "post", "/api/v1/admin/db-maintenance/stop-preview", {"pid": 0})])
    if other:
        OM = f"/api/v1/models/{other}"
        arch = f"svc-self-test-{sid}-architect"
        sc("AS-66", "Model › People", "give someone a role on a model, then take it away", "positive",
           "Model › People: the run's Architect given Report Viewer on the run's second model and read back, then the "
           "role taken away and the people read again.",
           [st("give the role", "post", f"{OM}/people", body={"username": arch, "role": "report-viewer"}, ok={200, 201}),
            st("the people hold them as Report Viewer", "get", f"{OM}/people", finds={"username": arch, "role": "report-viewer"})],
           [st("take the role away", "delete", f"{OM}/people/{arch}?role=report-viewer", ok={200, 204}),
            st("the people no longer hold them with it", "get", f"{OM}/people",
               nofinds={"username": arch, "role": "report-viewer"})], needs=("other_model",))
        sc("AS-67", "Model › People", "a role given by an Architect is refused", "negative",
           "Model › People › Add, as an Architect who is not its Model Admin.",
           [no("an Architect gives a role", "post", f"{OM}/people", AR, {"username": arch, "role": "report-viewer"}),
            st("the people do not hold it", "get", f"{OM}/people", nofinds={"username": arch, "role": "report-viewer"})],
           needs=("other_model",))
    # ======================================================= batch 2 (owner, 30 Nov 2026, 16:46: "go ahead and do the
    # scenarios where data can not be deleted ... Touch shared data"): what the API cannot delete is recorded as the run's
    # test data and removed at its end (kept); what touches the installation's own settings runs only with --risky (D927)
    t = T("AS-68")
    pname = f"{t} project"
    sc("AS-68", "Projects", "make a project from scratch with a model of its own, and open it", "positive",
       "Projects › New project, from scratch: the root metamodels listed, the project made in the background and followed "
       "to its end, found in the projects list, opened with its own model. The API has no delete for a project: it and its "
       "model are recorded as the run's test data and removed at the run's end.",
       [st("the wizard lists the root metamodels: the ArchiMate 4 one", "get", "/api/v1/models", save="root",
           find={"kind": "template", "name": "ArchiMate 4*"}, optional=True),
        st("make the project", "post", "/api/v1/projects",
           body={"name": pname, "purpose": "project", "description": "made by an API scenario",
                 "models": [{"how": "created", "start": "empty", "from": "{root}", "name": f"{t} project model",
                             "role": "current", "home": True}], "members": [], "views": [], "items": []},
           ok={200, 201, 202}, save="ptask", save_at="task", timeout=600,
           until={"path": "/api/v1/tasks/{ptask}", "status": ["done"], "seconds": 600}),
        st("the projects list holds it", "get", "/api/v1/projects?test_data=1", save="proj", find={"name": pname},
           register="project"),                           # the list gives a project's guid as its id (D1030)
        st("open it: its name and its own model", "get", "/api/v1/projects/{proj}", shows=[pname, f"{t} project model"],
           save="pmodel", find={"name": f"{t} project model"}, register="model"),
        st("its model opens", "get", "/api/v1/models/{pmodel}", shows=f"{t} project model")],
       kept="the project and its model (no delete in the API; removed with the run's test data)")
    t = T("AS-69")
    sc("AS-69", "Projects", "a project with no name, and one that is not there", "negative",
       "Projects › New project sent with no name; a project that does not exist opened.",
       [bad("no name", "post", "/api/v1/projects", {"purpose": "project"}, "Give the project a name"),
        st("open a project that is not there", "get", f"/api/v1/projects/{ZERO}", ok={404}),
        gone("the projects list holds none named so", "/api/v1/projects?test_data=1", f"{t} never")])
    t = T("AS-70")
    setup, clean = own_model(t)
    sc("AS-70", "Imports", "add an import source, deliver a file, accept it, undo it", "positive",
       "Model › Imports, in a model of the scenario's own: a source added and read back, a delivery uploaded and its "
       "preview waited for, accepted (committed as the load) and read back added, then undone and read back undone. The "
       "source has no delete: it goes with the model.",
       setup + [
           st("add an import source", "post", "/api/v1/models/{own}/import-sources",
              body={"name": f"{t} CMDB", "description": "made by an API scenario"}, save="src"),
           st("the model's sources hold it", "get", "/api/v1/models/{own}/import-sources", shows=f"{t} CMDB"),
           st("deliver a file", "post", "/api/v1/import-sources/{src}/deliveries", ok={200, 201, 202},
              data="deliveries/good.xlsx", save="load", save_at="load",
              until={"path": "/api/v1/loads/{load}", "status": ["previewed"], "seconds": 300}),
           st("accept it", "post", "/api/v1/loads/{load}/accept", body={}, ok={200, 202},
              until={"path": "/api/v1/loads/{load}", "status": ["added"], "seconds": 300}),
           st("it reads back added", "get", "/api/v1/loads/{load}", has={"status": "added"}),
           st("undo it", "post", "/api/v1/loads/{load}/undo", body={}, ok={200}),
           st("it reads back undone", "get", "/api/v1/loads/{load}", has={"status": "undone"})],
       clean)
    t = T("AS-71")
    setup, clean = own_model(t)
    sc("AS-71", "Imports", "a source with no name, a delivery accepted twice, by a role that may not", "negative",
       "Model › Imports: a source added with no name; a delivery accepted, then accepted again; and accepted by a Report "
       "Viewer.",
       setup + [
           bad("a source with no name", "post", "/api/v1/models/{own}/import-sources", {"description": "x"},
               "Give the source a name"),
           st("add a source", "post", "/api/v1/models/{own}/import-sources", body={"name": f"{t} CMDB"}, save="src"),
           st("deliver a file", "post", "/api/v1/import-sources/{src}/deliveries", ok={200, 201, 202},
              data="deliveries/good.xlsx", save="load", save_at="load",
              until={"path": "/api/v1/loads/{load}", "status": ["previewed"], "seconds": 300}),
           no("a Report Viewer accepts it", "post", "/api/v1/loads/{load}/accept", RV, {}),
           st("it is still waiting", "get", "/api/v1/loads/{load}", has={"status": "previewed"}),
           st("accept it", "post", "/api/v1/loads/{load}/accept", body={}, ok={200, 202},
              until={"path": "/api/v1/loads/{load}", "status": ["added"], "seconds": 300}),
           bad("accept it again", "post", "/api/v1/loads/{load}/accept", {}, "already accepted", status={409}),
           st("undo it", "post", "/api/v1/loads/{load}/undo", body={}, ok={200})],
       clean)
    t = T("AS-72")
    setup, clean = own_model(t)
    sc("AS-72", "Metamodel drafts", "draft changes, comment, send back, resubmit, apply", "positive",
       "Metamodel › Drafts, for a model of the scenario's own: a draft made and read back, commented, sent back by the "
       "approver, resubmitted, then applied in the background (one new metamodel version) and read back. A draft has no "
       "delete: it goes with the model.",
       setup + [
           st("draft changes to the model's metamodel", "post", "/api/v1/metamodel-drafts",
              body={"kind": "changes", "target": "{own}", "name": f"{t} draft"}, save="draft"),
           st("read the draft", "get", "/api/v1/metamodel-drafts/{draft}", shows=f"{t} draft"),
           st("comment on it", "post", "/api/v1/metamodel-drafts/{draft}/comments", body={"body": f"{t} a comment"},
              ok={200, 201}),
           st("the draft holds the comment", "get", "/api/v1/metamodel-drafts/{draft}", shows=f"{t} a comment"),
           st("send it back for changes", "post", "/api/v1/metamodel-drafts/{draft}/send-back", body={"note": f"{t} back"},
              ok={200}),
           st("resubmit it", "post", "/api/v1/metamodel-drafts/{draft}/resubmit", body={"note": ""}, ok={200}),
           st("apply it, in the background", "post", "/api/v1/metamodel-drafts/{draft}/apply",
              body={"version_label": f"{t}", "description": "applied by an API scenario"}, ok={200, 202}, save="atask",
              save_at="task", until={"path": "/api/v1/tasks/{atask}", "status": ["done"], "seconds": 300}),
           st("the model's metamodel reads", "get", "/api/v1/models/{own}/metamodel-spec", shows="entity_types")],
       clean)
    t = T("AS-73")
    setup, clean = own_model(t)
    sc("AS-73", "Metamodel drafts", "a draft rejected, opened again and rejected for good; one by a role that may not",
       "negative",
       "Metamodel › Drafts: a draft rejected with its reason, opened again, rejected for good (read back each time); and a "
       "draft started by a Report Viewer for the run's model.",
       setup + [
           st("draft changes", "post", "/api/v1/metamodel-drafts", body={"kind": "changes", "target": "{own}",
                                                                          "name": f"{t} draft"}, save="draft"),
           st("reject it", "post", "/api/v1/metamodel-drafts/{draft}/reject", body={"reason": f"{t} not now"}, ok={200}),
           st("the draft reads back with the reason", "get", "/api/v1/metamodel-drafts/{draft}", shows=f"{t} not now"),
           st("open it again", "post", "/api/v1/metamodel-drafts/{draft}/reopen", body={"note": ""}, ok={200}),
           st("reject it for good", "post", "/api/v1/metamodel-drafts/{draft}/reject", body={"reason": f"{t} no"}, ok={200}),
           no("a Report Viewer drafts the run's model", "post", "/api/v1/metamodel-drafts", RV,
              {"kind": "changes", "target": m, "name": f"{t} never"})],
       clean, needs=("model",))
    t = T("AS-74")
    setup, clean = own_model(t)
    sc("AS-74", "Gap analysis", "compare the run's model with one of your own, look into it, compare again, download, delete",
       "positive",
       "Analyses › Gap analysis: the run's second model against a model of the scenario's own, kept in the scenario's "
       "model, made in the background; found, opened, its work packages read, compared again and downloaded as Excel, "
       "then deleted and the list read again.",
       setup + [
           st("make the gap analysis", "post", "/api/v1/gaps",
              body={"store_in": "{own}", "name": f"{t} gap", "baseline": {"kind": "model", "id": other},
                    "target": {"kind": "model", "id": "{own}"}, "template": "all"}, ok={200, 201, 202}, save="gtask",
              save_at="task", until={"path": "/api/v1/tasks/{gtask}", "status": ["done"], "seconds": 300}),
           st("the gap analyses list it", "get", "/api/v1/gaps?model={own}", save="gap", find={"name": f"{t} gap"}),
           st("open it", "get", "/api/v1/gaps/{gap}", shows=f"{t} gap"),
           st("the work packages it suggests", "get", "/api/v1/gaps/{gap}/migration-plan?by=domain"),
           st("compare it again, in the background", "post", "/api/v1/gaps/{gap}/refresh", body={}, ok={200, 202},
              save="rtask", save_at="task", until={"path": "/api/v1/tasks/{rtask}", "status": ["done"], "seconds": 300}),
           st("download it as Excel, in the background", "get", "/api/v1/gaps/{gap}/download?background=true&format=xlsx",
              ok={200, 202}, save="xtask", save_at="task",
              until={"path": "/api/v1/tasks/{xtask}", "status": ["done"], "seconds": 300})],
       [st("delete it", "delete", "/api/v1/gaps/{gap}", ok={200, 204}),
        gone("the gap analyses no longer list it", "/api/v1/gaps?model={own}", f"{t} gap")] + clean,
       needs=("other_model",))
    t = T("AS-75")
    sc("AS-75", "Gap analysis", "a gap analysis with no name, or by someone with no role", "negative",
       "Analyses › New gap analysis with no name; and by someone with no role on the models.",
       [bad("no name", "post", "/api/v1/gaps", {"store_in": m, "baseline": {"kind": "model", "id": other},
                                                 "target": {"kind": "model", "id": m}}, "Name is needed", status={422}),
        no("someone with no role makes one", "post", "/api/v1/gaps", NR,
           {"store_in": m, "name": f"{t} never", "baseline": {"kind": "model", "id": other},
            "target": {"kind": "model", "id": m}}),
        gone("the gap analyses list none", f"/api/v1/gaps?model={m}", f"{t} never")], needs=("model", "other_model"))
    t = T("AS-76")
    setup, clean = own_model(t)
    sc("AS-76", "Common analysis", "find what two models have in common, compare again, download, delete", "positive",
       "Analyses › Common analysis: the run's second model and a model of the scenario's own, kept in the scenario's "
       "model, made in the background; found, compared again, downloaded as Word, deleted.",
       setup + [
           # an application on both sides: only a type two sides have is compared by default (D1030)
           st("an application in the scenario's model", "post", "/api/v1/models/{own}/content/entities",
              body={"entity_type": "ApplicationComponent", "name": f"{t} shared app"}, save="capp"),
           st("commit it", "post", "/api/v1/models/{own}/changes/commit", body={"message": f"{t} for the common analysis"},
              ok={200, 201}),
           st("make the common analysis", "post", "/api/v1/commons",
              body={"store_in": "{own}", "name": f"{t} common", "sides": [{"kind": "model", "id": other},
                                                                          {"kind": "model", "id": "{own}"}]},
              ok={200, 201, 202}, save="ctask", save_at="task",
              until={"path": "/api/v1/tasks/{ctask}", "status": ["done"], "seconds": 300}),
           st("the common analyses list it", "get", "/api/v1/commons?model={own}", save="com", find={"name": f"{t} common"}),
           st("compare it again, in the background", "post", "/api/v1/commons/{com}/refresh", body={}, ok={200, 202},
              save="rtask", save_at="task", until={"path": "/api/v1/tasks/{rtask}", "status": ["done"], "seconds": 300}),
           st("download it as Word, in the background", "get", "/api/v1/commons/{com}/download?background=true&format=docx",
              ok={200, 202}, save="dtask", save_at="task",
              until={"path": "/api/v1/tasks/{dtask}", "status": ["done"], "seconds": 300})],
       [st("delete it", "delete", "/api/v1/commons/{com}", ok={200, 204}),
        gone("the common analyses no longer list it", "/api/v1/commons?model={own}", f"{t} common")] + clean,
       needs=("other_model",))
    t = T("AS-77")
    sc("AS-77", "Common analysis", "a common analysis with no name, or by someone with no role", "negative",
       "Analyses › New common analysis with no name; and by someone with no role on the models.",
       [bad("no name", "post", "/api/v1/commons", {"store_in": m, "sides": [{"kind": "model", "id": other},
                                                                          {"kind": "model", "id": m}]},
            "Give the common analysis a name"),
        no("someone with no role makes one", "post", "/api/v1/commons", NR,
           {"store_in": m, "name": f"{t} never", "sides": [{"kind": "model", "id": other}, {"kind": "model", "id": m}]}),
        gone("the common analyses list none", f"/api/v1/commons?model={m}", f"{t} never")], needs=("model", "other_model"))
    t = T("AS-78")
    s1, c1 = own_model(t)
    s2, c2 = own_model(t, key="src", suffix="source")
    sc("AS-78", "Model › Merge", "merge another model into yours: plan, apply, and find its content", "positive",
       "Model Admin › Merge, between two models of the scenario's own: an application saved and committed in the source, "
       "the merge planned (nothing changes yet), applied as one commit, and the application then read in the target.",
       s1 + s2 + [
           st("an application in the source", "post", "/api/v1/models/{src}/content/entities",
              body={"entity_type": "ApplicationComponent", "name": f"{t} merged app"}, save="app"),
           st("commit it", "post", "/api/v1/models/{src}/changes/commit", body={"message": f"{t} for the merge"},
              ok={200, 201}),
           st("plan the merge (nothing changes yet)", "post", "/api/v1/models/{own}/merges?wait=true",
              body={"source_model": "{src}"}, ok={200}, save="merge", save_from="id"),
           gone("the target does not hold it yet", "/api/v1/models/{own}/entities?type=ApplicationComponent&limit=500",
                f"{t} merged app"),
           st("apply it", "post", "/api/v1/models/{own}/merges/{merge}/apply?wait=true", body={"add_metamodel": True},
              ok={200}),
           st("the target holds the application", "get",
              "/api/v1/models/{own}/entities?type=ApplicationComponent&limit=500", shows=f"{t} merged app")],
       c2 + c1)
    t = T("AS-79")
    setup, clean = own_model(t)
    sc("AS-79", "Model › Merge", "a merge with nothing named, by a role that may not, and one that is not there", "negative",
       "Model Admin › Merge sent with no model and no file; planned by a Report Viewer; a merge that does not exist "
       "applied.",
       setup + [
           bad("no model and no file", "post", "/api/v1/models/{own}/merges", {}, "give source_model"),
           no("a Report Viewer plans one", "post", f"{M}/merges?wait=true", RV, {"source_model": other}),
           bad("apply a merge that is not there", "post", f"/api/v1/models/{{own}}/merges/{ZERO}/apply?wait=true",
               {"add_metamodel": True}, status={400, 404, 409})],
       clean, needs=("model", "other_model"))
    t = T("AS-80")
    setup, clean = own_model(t)
    sc("AS-80", "Model › Publishing", "ask for a draft model to be published, approve it", "positive",
       "Model › Publishing, for a model of the scenario's own: a draft at first; publishing asked for and read back "
       "waiting; approved by a Super Admin and read back published (no longer a draft).",
       setup + [
           st("it is a draft", "get", "/api/v1/models/{own}/publishing", has={"draft": True}),
           st("ask for it to be published", "post", "/api/v1/models/{own}/request-publish", body={"note": f"{t} ready"},
              ok={200}),
           st("it reads back waiting", "get", "/api/v1/models/{own}/publishing", has={"state": "requested"}),
           st("approve it", "post", "/api/v1/models/{own}/publish", body={"note": f"{t} approved"}, ok={200}),
           st("it reads back published", "get", "/api/v1/models/{own}/publishing", has={"draft": False})],
       clean)
    t = T("AS-81")
    setup, clean = own_model(t)
    sc("AS-81", "Model › Publishing", "approved before it was asked for, asked twice, and asked by a role that may not",
       "negative",
       "Model › Publishing: approved while still a draft no one asked for; asked for twice; withdrawn; and asked for by "
       "a Report Viewer.",
       setup + [
           bad("approve it before anyone asked", "post", "/api/v1/models/{own}/publish", {"note": ""},
               "request publishing first", status={409}),
           st("ask for it to be published", "post", "/api/v1/models/{own}/request-publish", body={"note": t}, ok={200}),
           bad("ask again", "post", "/api/v1/models/{own}/request-publish", {"note": t}, "already waiting", status={409}),
           st("withdraw the request", "post", "/api/v1/models/{own}/withdraw-publish-request", body={"note": t}, ok={200}),
           st("it reads back a draft again", "get", "/api/v1/models/{own}/publishing", has={"draft": True}),
           no("a Report Viewer asks for the run's model", "post", f"{M}/request-publish", RV, {"note": t},
              also={404, 409})],
       clean, needs=("model",))
    t = T("AS-82")
    setup, clean = own_model(t)
    sc("AS-82", "Model › Restore", "back a model up, change it, put it back over itself from the backup", "positive",
       "Model › Backups and Restore, for a model of the scenario's own: an application kept, a backup made, a second "
       "application added after it, then the model put back over itself from the backup (in the background): the first "
       "is there, the second is not. The backup is deleted.",
       setup + [
           st("an application to keep", "post", "/api/v1/models/{own}/content/entities",
              body={"entity_type": "ApplicationComponent", "name": f"{t} kept app"}, save="a"),
           st("commit it", "post", "/api/v1/models/{own}/changes/commit", body={"message": f"{t} kept"}, ok={200, 201}),
           st("back the model up", "post", "/api/v1/models/{own}/backups", body={"note": t}, ok={200, 202}, save="btask",
              save_at="task", until={"path": "/api/v1/tasks/{btask}", "status": ["done"], "seconds": 300}),
           st("the backups list it", "get", "/api/v1/models/{own}/backups", save="file", find={"where": "model"},
              find_key="file"),
           st("an application added after the backup", "post", "/api/v1/models/{own}/content/entities",
              body={"entity_type": "ApplicationComponent", "name": f"{t} later app"}, save="b"),
           st("commit it", "post", "/api/v1/models/{own}/changes/commit", body={"message": f"{t} later"}, ok={200, 201}),
           st("put the model back over itself", "post", "/api/v1/admin/backups/restore-model",
              body={"where": "model", "model": "{own}", "file": "{file}", "mode": "over", "confirm": f"{t}_model"},
              ok={200, 202}, save="rtask", until={"path": "/api/v1/tasks/{rtask}", "status": ["done"], "seconds": 600}),
           st("the application kept is there", "get", "/api/v1/models/{own}/entities?type=ApplicationComponent&limit=500",
              shows=f"{t} kept app", hides=f"{t} later app")],
       [st("delete the backup", "post", "/api/v1/models/{own}/backups/{file}/delete", ok={200})] + clean)
    t = T("AS-83")
    setup, clean = own_model(t)
    sc("AS-83", "Model › Restore", "a restore over a model with the wrong name typed, or by a role that may not", "negative",
       "Model › Restore over itself with the wrong name typed; and the run model's backup put back by its Report Viewer.",
       setup + [
           st("back the model up", "post", "/api/v1/models/{own}/backups", body={"note": t}, ok={200, 202}, save="btask",
              save_at="task", until={"path": "/api/v1/tasks/{btask}", "status": ["done"], "seconds": 300}),
           st("the backups list it", "get", "/api/v1/models/{own}/backups", save="file", find={"where": "model"},
              find_key="file"),
           bad("the wrong name typed", "post", "/api/v1/admin/backups/restore-model",
               {"where": "model", "model": "{own}", "file": "{file}", "mode": "over", "confirm": "not-its-name"},
               "Type the model's name"),
           no("a Report Viewer puts it back", "post", "/api/v1/admin/backups/restore-model", RV,
              {"where": "model", "model": "{own}", "file": "{file}", "mode": "over", "confirm": f"{t}_model"})],
       [st("delete the backup", "post", "/api/v1/models/{own}/backups/{file}/delete", ok={200})] + clean)
    sc("AS-84", "Admin › Settings transfer", "export the settings, compare them, take the same ones in", "positive",
       "System Admin › Settings transfer, touching the installation's own settings: the application settings exported, "
       "compared with the installation (nothing differs), and taken in again as they are; the settings read before and "
       "after are the same. Only with the risky suite (--risky: a laptop or a test installation, D927).",
       [st("the settings as they are", "get", "/api/v1/admin/settings", save="before", save_whole=True),
        st("export the application settings", "post", "/api/v1/admin/settings-transfer/export",
           body={"parts": ["application"]}, ok={200}, save="file", save_whole=True),
        st("compare the file with the installation", "post", "/api/v1/admin/settings-transfer/preview",
           body={"file": "{file}"}, ok={200}),
        st("take the same settings in", "post", "/api/v1/admin/settings-transfer/import",
           body={"file": "{file}", "picks": {"application": "all"}}, ok={200}),
        st("the settings read the same as before", "get", "/api/v1/admin/settings", same_as="before")], risky=True)
    sc("AS-85", "Admin › Settings transfer", "a settings file that is not one, or taken in by a role that may not",
       "negative",
       "Settings transfer › Import with an empty file, and by an Architect: refused, nothing changed. Only with the risky "
       "suite (--risky).",
       [st("the settings as they are", "get", "/api/v1/admin/settings", save="before", save_whole=True),
        bad("an empty file", "post", "/api/v1/admin/settings-transfer/import", {"file": "{}", "picks": {"application": "all"}},
            status={400, 409, 422}),
        no("an Architect takes settings in", "post", "/api/v1/admin/settings-transfer/import", AR,
           {"file": "{}", "picks": {"application": "all"}}),
        st("the settings read the same as before", "get", "/api/v1/admin/settings", same_as="before")], risky=True)
    # ======================================================= batch 3 (owner, 30 Nov 2026, 17:19: "Yes, write batch 3")
    adr, disp = "Architecture Decision Record", "Dispensation"
    adr_fields = {"context": "the claims platforms overlap", "options": "keep both; keep one", "decision": "keep one",
                  "rationale": "one source of truth", "consequences": "a migration"}
    disp_fields = {"waived": "TLS 1.3 everywhere", "systems": "the legacy ledger", "justification": "vendor end of life",
                   "risks": "older ciphers", "remediation": "replace the ledger"}
    soon = (__import__("datetime").date.today() + __import__("datetime").timedelta(days=10)).isoformat()
    t = T("AS-86")
    sc("AS-86", "Governance Log", "log a decision record, fill it in, accept it, read its history", "positive",
       "The organisation's Governance Log: the templates read, an ADR logged and read back numbered ADR-<year>-<n>, its "
       "fields filled in, accepted by the Architecture Board (a Super Admin here) and read back Accepted, its history read. "
       "The log has no delete: the record is removed with the run's test data.",
       [st("the ADR's and the dispensation's forms", "get", "/api/v1/governance/templates", shows=[adr, disp]),
        st("log a decision record", "post", "/api/v1/governance", body={"kind": adr, "title": f"{t} one claims system",
                                                                       "owner": f"{t} owner"}, ok={201}, save="rec"),
        st("the log holds it, numbered", "get", "/api/v1/governance", finds={"title": f"{t} one claims system"},
           shows="ADR-"),
        st("fill in its fields", "put", "/api/v1/governance/{rec}", body={"record_type": "Architecture", "fields": adr_fields},
           ok={200}),
        st("accept it", "post", "/api/v1/governance/{rec}/decision", body={"action": "accept", "comment": f"{t} agreed"},
           ok={200}),
        st("the log holds it Accepted", "get", "/api/v1/governance",
           finds={"title": f"{t} one claims system", "status": "Accepted"}),
        st("its history", "get", "/api/v1/governance/{rec}/history", shows=f"{t} agreed")],
       kept="the decision record (the log has no delete; removed with the run's test data)")
    t = T("AS-87")
    sc("AS-87", "Governance Log", "a record accepted before its fields, a dispensation with no end date, by an Architect",
       "negative",
       "Governance Log: an ADR accepted before its template is filled in (refused, naming what is missing); a dispensation "
       "logged with no expiry date; an ADR logged by an Architect.",
       [st("log a decision record", "post", "/api/v1/governance", body={"kind": adr, "title": f"{t} half done"}, ok={201},
           save="rec"),
        bad("accept it before its fields", "post", "/api/v1/governance/{rec}/decision", {"action": "accept", "comment": "x"},
            "record type", status={400, 409}),
        st("it is not Accepted", "get", "/api/v1/governance", nofinds={"title": f"{t} half done", "status": "Accepted"}),
        bad("a dispensation with no end date", "post", "/api/v1/governance",
            {"kind": disp, "title": f"{t} never", "status": "Accepted"}, "expiry"),
        no("an Architect logs one", "post", "/api/v1/governance", AR, {"kind": adr, "title": f"{t} never"}),
        gone("none of the refused ones is in the log", "/api/v1/governance", f"{t} never")],
       kept="the decision record (the log has no delete; removed with the run's test data)")
    t = T("AS-88")
    sc("AS-88", "Governance Log", "a dispensation ending soon is listed", "positive",
       "Governance Log › Dispensation: logged with its fields and an end date ten days away, accepted, then listed as "
       "ending soon; the organisation's report, which leaves test data out, does not show it.",
       [st("log a dispensation", "post", "/api/v1/governance",
           body={"kind": disp, "title": f"{t} ledger waiver", "owner": f"{t} owner", "sponsor": f"{t} sponsor",
                 "fields": disp_fields, "expires_on": soon}, ok={201}, save="rec"),
        st("accept it", "post", "/api/v1/governance/{rec}/decision", body={"action": "accept", "comment": f"{t} ok"},
           ok={200}),
        st("it is listed as ending soon", "get", "/api/v1/governance/ending-soon", finds={"id": "{rec}"}),
        # the organisation's report leaves the self-test's records out, by design (decisions.report_rows; D1030)
        st("the organisation's report leaves the test's record out", "get", "/api/v1/governance/report",
           hides=f"{t} ledger waiver")],
       kept="the dispensation (the log has no delete; removed with the run's test data)")
    t = T("AS-89")
    sc("AS-89", "Enterprise discovery", "set up a discovery project, add sources, change it, remove both", "positive",
       "Enterprise discovery › New project into the run's model: set up and read back with its schedule, two sources "
       "added and read back, its purpose changed and read back, a source removed, then the project deleted and shown "
       "gone (404).",
       [st("set up the project", "post", "/api/v1/discovery-projects",
           body={"name": f"{t} discovery", "target_model": m, "purpose": "an API scenario", "read_default": "new",
                 "gone_default": "mark", "schedule": "daily", "schedule_time": "02:00"}, ok={201}, save="dp"),
        st("it reads back with its schedule", "get", "/api/v1/discovery-projects/{dp}",
           has={"name": f"{t} discovery", "schedule": "daily"}),
        st("add a Git repository", "post", "/api/v1/discovery-projects/{dp}/sources",
           body={"kind": "git", "name": f"{t} repository", "location": "https://git.example.com/claims.git",
                 "include": "README files", "sign_in": "key"}, ok={201}, save="src"),
        st("add a SharePoint site", "post", "/api/v1/discovery-projects/{dp}/sources",
           body={"kind": "sharepoint", "name": f"{t} site", "location": "https://example.sharepoint.com/sites/claims",
                 "sign_in": "sso", "attachments": False}, ok={201}, save="src2"),
        st("the project holds both", "get", "/api/v1/discovery-projects/{dp}", shows=[f"{t} repository", f"{t} site"]),
        st("change its purpose", "put", "/api/v1/discovery-projects/{dp}", body={"purpose": f"{t} weekly look"}, ok={200}),
        st("it reads back changed", "get", "/api/v1/discovery-projects/{dp}", has={"purpose": f"{t} weekly look"}),
        st("remove the site", "delete", "/api/v1/discovery-projects/{dp}/sources/{src2}", ok={200, 204}),
        st("the project no longer holds it", "get", "/api/v1/discovery-projects/{dp}", hides=f"{t} site")],
       [st("delete the project", "delete", "/api/v1/discovery-projects/{dp}", ok={200, 204}),
        st("it is gone", "get", "/api/v1/discovery-projects/{dp}", ok={404})], needs=("model",))
    t = T("AS-90")
    sc("AS-90", "Enterprise discovery", "a project with missing or wrong data, or by an Architect", "negative",
       "Enterprise discovery › New project with no name, no target model, a time that is not one; and by an Architect "
       "(no Discovery Admin role).",
       [bad("no name", "post", "/api/v1/discovery-projects", {"target_model": m}, "Give the discovery project a name."),
        bad("no target model", "post", "/api/v1/discovery-projects", {"name": f"{t} never"}, "Choose the target model"),
        bad("a time that is not one", "post", "/api/v1/discovery-projects",
            {"name": f"{t} never", "target_model": m, "schedule": "daily", "schedule_time": "25:99"}, "The time is HH:MM"),
        no("an Architect sets one up", "post", "/api/v1/discovery-projects", AR, {"name": f"{t} never", "target_model": m},
           also=frozenset()),
        gone("none was set up", "/api/v1/discovery-projects", f"{t} never")], needs=("model",))
    t = T("AS-91")
    setup, clean = own_model(t)
    sc("AS-91", "Data quality", "add a naming rule, preview it, find it on the quality page, delete it", "positive",
       "Data quality › Rules, in a model of the scenario's own: a naming rule for applications previewed, kept and read "
       "back on the model's quality page, then deleted and the page read again.",
       setup + [
           st("preview the rule", "post", "/api/v1/models/{own}/quality/rules/preview",
              body={"code": "SC-91", "name": f"{t} names", "kind": "naming", "entity_type": "ApplicationComponent",
                    "spec": {"pattern": ".+"}}, ok={200}),
           st("keep it", "post", "/api/v1/models/{own}/quality/rules",
              body={"code": "SC-91", "name": f"{t} names", "kind": "naming", "entity_type": "ApplicationComponent",
                    "spec": {"pattern": ".+"}, "severity": "warning", "enabled": True}, ok={200, 201}),
           st("the quality page holds it", "get", "/api/v1/models/{own}/quality", shows=f"{t} names"),
           st("delete it", "post", "/api/v1/models/{own}/quality/rules/SC-91/delete", ok={200}),
           gone("the quality page no longer holds it", "/api/v1/models/{own}/quality", f"{t} names")],
       clean)
    t = T("AS-92")
    setup, clean = own_model(t)
    sc("AS-92", "Data quality", "a rule with a wrong code or no name, or by an Architect", "negative",
       "Data quality › Rules › Add with a code that is not one and with no name; and by an Architect on the run's model.",
       setup + [
           bad("a code that is not one", "post", "/api/v1/models/{own}/quality/rules",
               {"code": "nope", "name": f"{t} never", "kind": "naming", "entity_type": "ApplicationComponent",
                "spec": {"pattern": ".+"}}, "Give the rule a code like QR-01"),
           bad("no name", "post", "/api/v1/models/{own}/quality/rules",
               {"code": "SC-92", "kind": "naming", "entity_type": "ApplicationComponent", "spec": {"pattern": ".+"}},
               "Give the rule a name"),
           no("an Architect adds one", "post", f"{M}/quality/rules", AR,
              {"code": "SC-92", "name": f"{t} never", "kind": "naming", "entity_type": "ApplicationComponent",
               "spec": {"pattern": ".+"}}),
           gone("the quality page holds none", "/api/v1/models/{own}/quality", f"{t} never")],
       clean, needs=("model",))
    t = T("AS-93")
    sc("AS-93", "Project › Monte Carlo", "make a study, describe it, delete it", "positive",
       "Monte Carlo studies in the run's project, as its Architect: a roadmap study made and read back, its question "
       "changed and read back, then deleted and shown gone.",
       [st("make a roadmap study", "post", f"{b}/monte-carlo", AR,
           {"name": f"{t} delivery date", "kind": "roadmap", "question": f"{t} when do we finish?"}, ok={200, 201}, save="study"),
        st("the studies hold it", "get", f"{b}/monte-carlo", AR, shows=f"{t} delivery date"),
        st("change its question", "put", f"{b}/monte-carlo/{{study}}", AR, {"question": f"{t} by March?"}, ok={200}),
        st("it reads back changed", "get", f"{b}/monte-carlo/{{study}}", AR, shows=f"{t} by March?")],
       [st("delete it", "delete", f"{b}/monte-carlo/{{study}}", SU, ok={200, 204}),
        st("it is gone", "get", f"{b}/monte-carlo/{{study}}", AR, ok={404}),
        gone("the studies no longer hold it", f"{b}/monte-carlo", f"{t} delivery date", AR)], needs=("project",))
    t = T("AS-94")
    sc("AS-94", "Project › Monte Carlo", "a study with no name, a wrong kind, a clash, no inputs, or by the Stakeholder",
       "negative",
       "Monte Carlo › New study with no name and with a kind that is not one; a second with the same name; a run with no "
       "inputs; and a study made by the project's Stakeholder.",
       [bad("no name", "post", f"{b}/monte-carlo", {"kind": "roadmap"}, "Give the study a name.", who=AR),
        bad("a kind that is not one", "post", f"{b}/monte-carlo", {"name": f"{t} never", "kind": "magic"},
            "A study's kind is one of", who=AR),
        st("one study", "post", f"{b}/monte-carlo", AR, {"name": f"{t} study", "kind": "risk"}, ok={200, 201}, save="study"),
        bad("a second with the same name", "post", f"{b}/monte-carlo", {"name": f"{t} study", "kind": "risk"},
            "already has a study", who=AR, status={409}),
        bad("run it with no inputs", "post", f"{b}/monte-carlo/{{study}}/run", {}, "has no inputs yet", who=AR),
        no("the Stakeholder makes one", "post", f"{b}/monte-carlo", RV, {"name": f"{t} never", "kind": "risk"}),
        gone("none of the refused ones was made", f"{b}/monte-carlo", f"{t} never", AR)],
       [st("delete the study", "delete", f"{b}/monte-carlo/{{study}}", SU, ok={200, 204})], needs=("project",))
    sc("AS-95", "Project › Agile", "sprints and a backlog in a project that is not Agile", "negative",
       "Agile › Backlog and Plan a sprint, in the run's project (made from another template): refused in words, nothing "
       "added.",
       [bad("add to the backlog", "post", f"{b}/agile/backlog", {"title": f"{T('AS-95')} never"}, "is not an Agile project",
            who=AR, status={409}),
        bad("plan a sprint", "post", f"{b}/agile/sprints", {"goal": f"{T('AS-95')} never"}, "is not an Agile project",
            who=AR, status={409}),
        bad("read the board", "get", f"{b}/agile", None, "is not an Agile project", who=AR, status={409})],
       needs=("project",))
    t = T("AS-96")                                       # the catalogue is /views (D1030: was written as /viewpoints)
    code = f"ST-{sid.upper()[:12]}"
    sc("AS-96", "Viewpoints", "add a viewpoint of your own, change it, delete it", "positive",
       "The viewpoint catalogue: one of the organisation's own added (a code the run owns), read back with its element "
       "types, its purpose changed and read back, then deleted and shown gone (404).",
       [st("the catalogue lists the built-in ones", "get", "/api/v1/views", shows='"is_builtin": true'),
        st("add a viewpoint", "post", "/api/v1/views",
           body={"code": code, "name": f"{t} claims landscape", "element_types": ["ApplicationComponent"],
                 "purpose": "an API scenario"}, ok={200, 201}),
        st("it reads back", "get", f"/api/v1/views/{code}", has={"name": f"{t} claims landscape"},
           shows="ApplicationComponent"),
        st("change its purpose", "put", f"/api/v1/views/{code}",
           body={"code": code, "name": f"{t} claims landscape", "element_types": ["ApplicationComponent"],
                 "purpose": f"{t} for the board"}, ok={200}),
        st("it reads back changed", "get", f"/api/v1/views/{code}", has={"purpose": f"{t} for the board"})],
       [st("delete it", "delete", f"/api/v1/views/{code}", ok={200, 204}),
        st("it is gone", "get", f"/api/v1/views/{code}", ok={404})])
    t = T("AS-97")
    code2 = f"ST-{sid.upper()[:10]}-2"
    sc("AS-97", "Viewpoints", "a viewpoint with a built-in code, no element types, a clash, or by an Architect",
       "negative",
       "The viewpoint catalogue › Add with a code of the built-in ones, with no element types, twice with the same code, "
       "and by an Architect (not a Library Admin).",
       [bad("a built-in code", "post", "/api/v1/views", {"code": "VP-99", "name": f"{t} never",
                                                             "element_types": ["ApplicationComponent"]},
            "belong to the built-in views"),
        bad("no element types", "post", "/api/v1/views", {"code": code2, "name": f"{t} never", "element_types": []},
            "Choose at least one element type."),
        st("one viewpoint", "post", "/api/v1/views", body={"code": code2, "name": f"{t} one",
                                                                "element_types": ["ApplicationComponent"]}, ok={200, 201}),
        bad("the same code again", "post", "/api/v1/views", {"code": code2, "name": f"{t} two",
                                                                  "element_types": ["ApplicationComponent"]},
            "There is already a view", status={409}),
        no("an Architect adds one", "post", "/api/v1/views", AR,
           {"code": f"ST-{sid.upper()[:10]}-3", "name": f"{t} never", "element_types": ["ApplicationComponent"]}),
        gone("none of the refused ones is in the catalogue", "/api/v1/views", f"{t} never")],
       [st("delete the one made", "delete", f"/api/v1/views/{code2}", ok={200, 204})])
    t = T("AS-98")
    setup, clean = own_model(t)
    sc("AS-98", "Archive", "archive a model, find it in the archive, download it, purge it", "positive",
       "Model Admin › Archive, for a model of the scenario's own: archived in the background, gone from the working models, "
       "listed in the archive, its backup file downloaded, then purged for good (DELETE typed) and gone from the archive.",
       setup + [
           st("what refers to it (nothing)", "get", "/api/v1/models/{own}/archive/references"),
           st("archive it", "post", "/api/v1/models/{own}/archive", body={"state": "archived", "note": t}, ok={200, 202},
              save="atask", save_at="task", until={"path": "/api/v1/tasks/{atask}", "status": ["done"], "seconds": 600}),
           st("it is no longer a working model", "get", "/api/v1/models/{own}", ok={404}),
           st("the archive lists it", "get", "/api/v1/archive", save="arch", find={"name": f"{t}_model"}),
           st("download its backup file", "get", "/api/v1/archive/{arch}/download"),
           st("purge it for good", "post", "/api/v1/archive/{arch}/purge", body={"confirm": "DELETE"}, ok={200}),
           gone("the archive no longer lists it", "/api/v1/archive?deleted=1", f"{t}_model")],
       [st("if it was never archived: delete the model", "delete", f"/api/v1/models/{{own}}?confirm={t}_model",
           ok={200, 204, 404}),
        st("no working model is left", "get", "/api/v1/models/{own}", ok={404})])
    t = T("AS-99")
    setup, clean = own_model(t)
    sc("AS-99", "Archive", "archive asked wrongly, purge without DELETE, by a role that may not", "negative",
       "Model Admin › Archive sent with a state that is not one; a purge of an archived model without DELETE typed; and "
       "the run's model archived by its Report Viewer.",
       setup + [
           bad("a state that is not one", "post", "/api/v1/models/{own}/archive", {"state": "hidden"}, "Say what to do",
               status={422}),
           no("a Report Viewer archives the run's model", "post", f"{M}/archive", RV, {"state": "archived"}),
           st("archive it", "post", "/api/v1/models/{own}/archive", body={"state": "archived", "note": t}, ok={200, 202},
              save="atask", save_at="task", until={"path": "/api/v1/tasks/{atask}", "status": ["done"], "seconds": 600}),
           st("the archive lists it", "get", "/api/v1/archive", save="arch", find={"name": f"{t}_model"}),
           bad("purge it without DELETE typed", "post", "/api/v1/archive/{arch}/purge", {"confirm": "yes"},
               "Type DELETE to confirm"),
           st("it is still in the archive", "get", "/api/v1/archive", shows=f"{t}_model")],
       [st("purge it", "post", "/api/v1/archive/{arch}/purge", body={"confirm": "DELETE"}, ok={200}),
        st("if it was never archived: delete the model", "delete", f"/api/v1/models/{{own}}?confirm={t}_model",
           ok={200, 204, 404})], needs=("model",))
    rv_user = f"svc-self-test-{sid}-report-viewer"
    t = T("AS-100")                                      # requests are each person's own: /me/requests (D1030)
    sc("AS-100", "Requests", "send a request to someone, they comment and close it", "positive",
       "Requests between two people: the run's Architect sends one to its Report Viewer and reads it in their sent box; "
       "the receiver finds it, comments, moves it to done with a note; the sender reads it done with the comment. "
       "Requests are never deleted: done is where they end.",
       [st("send a request", "post", "/api/v1/me/requests", AR, {"to": rv_user, "subject": f"{t} review the roadmap",
                                                              "body": "by Friday please"}, ok={200, 201}, save="req"),
        st("the sender's box holds it", "get", "/api/v1/me/requests?box=sent&status=all", AR, shows=f"{t} review the roadmap"),
        st("the receiver's box holds it", "get", "/api/v1/me/requests?box=received&status=all", RV,
           shows=f"{t} review the roadmap"),
        st("the receiver comments", "post", "/api/v1/me/requests/{req}/comments", RV, {"body": f"{t} on it"}, ok={200, 201}),
        st("the receiver closes it, done", "post", "/api/v1/me/requests/{req}/status", RV,
           {"status": "done", "note": f"{t} reviewed"}, ok={200}),
        st("the sender reads it done, with the comment", "get", "/api/v1/me/requests/{req}", AR,
           shows=[f"{t} on it", f"{t} reviewed"])],
       kept="the request, done (requests are never deleted: done is where they end)")
    t = T("AS-101")
    sc("AS-101", "Requests", "a request with no subject or to no one known; moved along by the wrong person", "negative",
       "Requests › Send with no subject and to someone EA Explorer does not know; the sender moving it to done; the "
       "receiver closing it without a note.",
       [bad("no subject", "post", "/api/v1/me/requests", {"to": rv_user, "body": "x"}, "Give the request a subject.", who=AR),
        bad("to someone not known", "post", "/api/v1/me/requests", {"to": f"nobody-{sid}", "subject": f"{t} never"},
            "is not someone EA Explorer knows", who=AR, status={404}),
        st("send one", "post", "/api/v1/me/requests", AR, {"to": rv_user, "subject": f"{t} request", "body": "x"},
           ok={200, 201}, save="req"),
        bad("the sender marks it done", "post", "/api/v1/me/requests/{req}/status", {"status": "done", "note": "x"},
            "Only the person it was sent to", who=AR, status={403}),
        bad("the receiver closes it with no note", "post", "/api/v1/me/requests/{req}/status", {"status": "done"},
            "a note is needed", who=RV),
        gone("none of the refused ones was sent", "/api/v1/me/requests?box=sent&status=all", f"{t} never", AR)],
       [st("the receiver closes it", "post", "/api/v1/me/requests/{req}/status", RV, {"status": "declined", "note": "a test"},
           ok={200})])
    sc("AS-102", "Admin › People", "the people list for an administrator, refused for an Architect", "negative",
       "Access › People: read by a Super Admin (the run's own accounts are in it), and asked for by an Architect: refused.",
       # the list is the people in Keycloak: the run's accounts are service accounts with tokens, not people (run 9,
       # D1046), so the first administrator (EAX_FIRST_ADMIN_USER, made at the first start) is searched for, as the box does
       [st("a Super Admin finds the first administrator", "get", f"/api/v1/people?search={FIRST_ADMIN}",
           finds={"username": FIRST_ADMIN}),
        no("an Architect reads it", "get", "/api/v1/people", AR)])
    # ======================================================= the calendar published to a link (owner, 30 Nov 2026, 17:27:
    # "Ensure that calendar test actually adds events and then those are published to URL. After that add more and then
    # it's updated again")
    t = T("AS-103")
    cal = f"/api/v1/calendars/{p}"
    sc("AS-103", "Project › Calendar", "events published to a calendar link, then more added and changed: the link follows",
       "positive",
       "The project calendar's Subscribe link, as a calendar application reads it (no sign-in: the link is the key). The "
       "Architect takes the link; an all-day event is added and the link, read with no sign-in, holds it (its date and "
       "notes); two more are added (one at a time of day, one repeating weekly) and the link holds all three, the time "
       "and the repeat rule; one is renamed, one occurrence is left out and one is deleted, and the link follows each "
       "change; the link is renewed: the old one stops (404), the new one holds the calendar.",
       [st("take the calendar's link", "post", f"{cal}/feed", AR, {}, ok={200}, save="feed", save_from="path"),
        st("add an all-day event", "post", cal, AR,
           {"topic": f"{t} design review", "starts_on": "2026-12-01", "notes": f"{t} bring the gaps"}, ok={200, 201},
           save="ev1"),
        st("the link, read with no sign-in, holds it", "get", "{feed}", NOBODY,
           shows=["BEGIN:VCALENDAR", f"SUMMARY:{t} design review", "DTSTART;VALUE=DATE:20261201",
                  f"DESCRIPTION:{t} bring the gaps"]),
        st("add an event at a time of day", "post", cal, AR,
           {"topic": f"{t} board", "starts_on": "2026-12-02", "at_time": "09:30", "minutes": 45}, ok={200, 201},
           save="ev2"),
        st("add a weekly event, Mondays and Wednesdays, four times", "post", cal, AR,
           {"topic": f"{t} stand-up", "starts_on": "2026-12-07", "repeat": "weekly", "weekdays": [0, 2], "times": 4},
           ok={200, 201}, save="ev3"),
        st("the link holds all three, the time and the repeat", "get", "{feed}", NOBODY,
           shows=[f"SUMMARY:{t} design review", f"SUMMARY:{t} board", "DTSTART:20261202T093000",
                  "DTEND:20261202T101500", f"SUMMARY:{t} stand-up", "RRULE:FREQ=WEEKLY;BYDAY=MO,WE;COUNT=4"]),
        st("rename the first", "put", f"{cal}/events/{{ev1}}", AR, {"topic": f"{t} architecture review"}, ok={200}),
        st("leave one stand-up out", "put", f"{cal}/events/{{ev3}}", AR, {"skip": "2026-12-09"}, ok={200}),
        st("delete the board", "delete", f"{cal}/events/{{ev2}}", SU, ok={200, 204}),
        st("the link follows: renamed, one left out, one gone", "get", "{feed}", NOBODY,
           shows=[f"SUMMARY:{t} architecture review", f"SUMMARY:{t} stand-up", "EXDATE;VALUE=DATE:20261209"],
           hides=[f"SUMMARY:{t} design review", f"SUMMARY:{t} board"]),
        st("renew the link", "post", f"{cal}/feed", AR, {"renew": True}, ok={200}, save="feed2", save_from="path"),
        bad("the old link stops", "get", "{feed}", None, "No such calendar link", who=NOBODY, status={404}),
        st("the new link holds the calendar", "get", "{feed2}", NOBODY,
           shows=[f"SUMMARY:{t} architecture review", f"SUMMARY:{t} stand-up"])],
       [st("delete the first event", "delete", f"{cal}/events/{{ev1}}", SU, ok={200, 204}),
        st("delete the board, if it is still there", "delete", f"{cal}/events/{{ev2}}", SU, ok={200, 204, 404}),
        st("delete the stand-up", "delete", f"{cal}/events/{{ev3}}", SU, ok={200, 204}),
        st("the link holds none of them", "get", "{feed2}", NOBODY, hides=[f"SUMMARY:{t} architecture review",
                                                                         f"SUMMARY:{t} stand-up"]),
        gone("the calendar holds none of them", cal, f"{t} stand-up", AR)], needs=("project",))
    t = T("AS-104")
    sc("AS-104", "Project › Calendar", "a link that is not one, a link for someone not on the project, wrong event data",
       "negative",
       "Subscribe links and events: a link that does not exist read with no sign-in; a link asked for by someone with no "
       "role in the project; an event with no date, a time that is not one, and one ending before it starts.",
       [bad("a link that does not exist", "get", f"/api/v1/calendar-feed/self-test-{sid}-nothing.ics", None,
            "No such calendar link", who=NOBODY, status={404}),
        no("someone not on the project asks for its link", "post", f"{cal}/feed", NR, {}),
        bad("an event with no date", "post", cal, {"topic": f"{t} never"}, "Give the event a date.", who=AR),
        bad("a time that is not one", "post", cal, {"topic": f"{t} never", "starts_on": "2026-12-01", "at_time": "late"},
            "The time is HH:MM.", who=AR),
        bad("a repeat that ends before it starts", "post", cal,
            {"topic": f"{t} never", "starts_on": "2026-12-10", "repeat": "daily", "until_on": "2026-12-01"},
            "It cannot end before it starts.", who=AR),
        gone("none of them is in the calendar", cal, f"{t} never", AR)], needs=("project",))
    # ======================================================= the organisation's calendar (owner, 30 Nov 2026, 17:30:
    # "Test org wide calendar too"): kept by Super Admins, read by everyone; its events are the run's own (named so),
    # deleted at the end, and left ones are removed by the purge
    t = T("AS-105")
    org = "/api/v1/calendars/org"
    sc("AS-105", "Organisation calendar", "events published to the organisation's calendar link, then more added and changed",
       "positive",
       "The organisation's calendar (Super Admins keep it, everyone reads it): an Architect takes its Subscribe link; a "
       "Super Admin adds an all-day event and the link, read with no sign-in, holds it; a timed and a monthly event are "
       "added and the link holds all three; one is renamed and one deleted and the link follows; the calendar, read by "
       "the Architect, lists them; the clean-up deletes them and the link then holds none.",
       [st("an Architect takes the organisation calendar's link", "post", f"{org}/feed", AR, {}, ok={200}, save="feed",
           save_from="path"),
        st("a Super Admin adds an all-day event", "post", org, SU,
           {"topic": f"{t} quarterly planning", "starts_on": "2026-12-03", "notes": f"{t} all architects"}, ok={200, 201},
           save="ev1"),
        st("the link, read with no sign-in, holds it", "get", "{feed}", NOBODY,
           shows=["X-WR-CALNAME:Organisation calendar", f"SUMMARY:{t} quarterly planning", "DTSTART;VALUE=DATE:20261203",
                  f"DESCRIPTION:{t} all architects"]),
        st("add an event at a time of day", "post", org, SU,
           {"topic": f"{t} town hall", "starts_on": "2026-12-04", "at_time": "14:00", "minutes": 90}, ok={200, 201},
           save="ev2"),
        st("add a monthly event, three times", "post", org, SU,
           {"topic": f"{t} board", "starts_on": "2026-12-10", "repeat": "monthly", "times": 3}, ok={200, 201}, save="ev3"),
        st("the link holds all three, the time and the repeat", "get", "{feed}", NOBODY,
           shows=[f"SUMMARY:{t} quarterly planning", f"SUMMARY:{t} town hall", "DTSTART:20261204T140000",
                  "DTEND:20261204T153000", f"SUMMARY:{t} board", "RRULE:FREQ=MONTHLY;COUNT=3"]),
        st("the calendar, read by the Architect, lists them", "get", org, AR,
           shows=[f"{t} quarterly planning", f"{t} town hall", f"{t} board"]),
        st("rename the first", "put", f"{org}/events/{{ev1}}", SU, {"topic": f"{t} annual planning"}, ok={200}),
        st("delete the town hall", "delete", f"{org}/events/{{ev2}}", SU, ok={200, 204}),
        st("the link follows: renamed, one gone", "get", "{feed}", NOBODY,
           shows=[f"SUMMARY:{t} annual planning", f"SUMMARY:{t} board"],
           hides=[f"SUMMARY:{t} quarterly planning", f"SUMMARY:{t} town hall"])],
       [st("delete the first event", "delete", f"{org}/events/{{ev1}}", SU, ok={200, 204}),
        st("delete the town hall, if it is still there", "delete", f"{org}/events/{{ev2}}", SU, ok={200, 204, 404}),
        st("delete the board", "delete", f"{org}/events/{{ev3}}", SU, ok={200, 204}),
        st("the link holds none of them", "get", "{feed}", NOBODY, hides=[f"SUMMARY:{t} annual planning",
                                                                        f"SUMMARY:{t} board"]),
        gone("the organisation calendar holds none of them", org, f"{t} board", AR)])
    t = T("AS-106")
    sc("AS-106", "Organisation calendar", "only Super Admins keep the organisation's calendar", "negative",
       "The organisation's calendar: an Architect adds an event, and changes and deletes a Super Admin's: each refused in "
       "words, nothing changed; an event with no topic.",
       [bad("an Architect adds an event", "post", org, {"topic": f"{t} never", "starts_on": "2026-12-03"},
            "kept by Super Admins", who=AR, status={403}),
        st("a Super Admin adds one", "post", org, SU, {"topic": f"{t} kept", "starts_on": "2026-12-05"}, ok={200, 201},
           save="ev"),
        bad("an Architect renames it", "put", f"{org}/events/{{ev}}", {"topic": f"{t} taken"}, "kept by Super Admins",
            who=AR, status={403}),
        bad("an Architect deletes it", "delete", f"{org}/events/{{ev}}", None, "kept by Super Admins", who=AR,
            status={403}),
        st("it is unchanged", "get", org, AR, shows=f"{t} kept", hides=f"{t} taken"),
        bad("an event with no topic", "post", org, {"starts_on": "2026-12-05"}, "Give the event a topic."),
        gone("none of the refused ones is in the calendar", org, f"{t} never", AR)],
       [st("delete it", "delete", f"{org}/events/{{ev}}", SU, ok={200, 204})])
    # ======================================================= Documents' OCR (owner, 30 Nov 2026, 17:42: "Add a test to turn
    # on OCR check it's working for 2-3 min and then turn it off")
    t = T("AS-107")
    ocr = "/api/v1/documents-ocr"
    sc("AS-107", "Admin › Documents OCR", "turn OCR on, watch it work for two and a half minutes, turn it off", "positive",
       "System Admin › Settings › Documents: read scanned pages (OCR), touching the whole installation (the self-test runs "
       "on non-production installations only). OCR is off to start with (when it is already on, the scenario leaves it "
       "and is skipped). A PDF is uploaded to the run's project so Documents has a document to read; OCR switched on; "
       "the status (what everyone sees) reads on and working; it is then read every 30 seconds for 150 seconds: each "
       "read on, running or done, and its last check must move (the minute job is following it); OCR switched off; the "
       "status reads off with nothing waiting. The clean-up switches it off whatever happened, and deletes the PDF.",
       [st("OCR's status, as everyone sees it", "get", ocr, skip_if={"on": True},
           skip_why="OCR was already on: the scenario leaves it as it is"),
        st("a PDF for Documents to read", "post", f"{b}/other-uploads", AR, ok={200, 201}, data="uploads/document-v2.pdf",
           save="up", save_from="uploads.0.id"),
        st("name it", "put", f"{b}/other-uploads/{{up}}", AR, {"title": f"{t} scan"}, ok={200}),
        st("switch OCR on", "put", "/api/v1/admin/settings", body={"documents_ocr": True}, ok={200},
           shows="OCR is being switched on", has={"values.documents_ocr": True}),
        st("the settings hold it on", "get", "/api/v1/admin/settings",
           finds={"key": "documents_ocr", "value": True}),
        st("the status reads on and working", "get", ocr, has={"on": True}, one_of={"state": ["running", "done"]},
           at_least={"documents": 1}, poll={"seconds": 180, "every": 10}),
        # poll first: each API worker keeps its own copy of the settings for 15 seconds, so a read just after the switch
        # can still say off (26 Dec 2026: "step 7 ...: 200, but on is False", 10 s after it was switched on; D1282)
        st("it keeps working: read every 30 seconds for 150 seconds", "get", ocr, has={"on": True},
           one_of={"state": ["running", "done", "parked"]}, poll={"seconds": 60, "every": 5},
           watch={"seconds": 150, "every": 30, "advances": "checked_at"}),
        st("switch OCR off", "put", "/api/v1/admin/settings", body={"documents_ocr": False}, ok={200},
           shows="OCR is being switched off"),
        st("the status reads off, nothing waiting", "get", ocr, has={"on": False, "state": "off", "waiting": 0},
           poll={"seconds": 180, "every": 10})],
       [st("OCR off, whatever happened", "put", "/api/v1/admin/settings", body={"documents_ocr": False}, ok={200}),
        st("the settings hold it off", "get", "/api/v1/admin/settings",
           finds={"key": "documents_ocr", "value": False}),
        st("delete the PDF", "delete", f"{b}/other-uploads/{{up}}", SU, ok={200, 204}),
        gone("the project's uploads no longer hold it", f"{b}/other-uploads", f"{t} scan", AR)], needs=("project",))
    t = T("AS-108")
    sc("AS-108", "Admin › Documents OCR", "OCR switched by an Architect, or set to a value that is not on or off", "negative",
       "System Admin › Settings › Documents' OCR: switched on by an Architect, and sent as 'maybe': refused, OCR still "
       "off (skipped when it is already on).",
       [st("OCR's status", "get", ocr, skip_if={"on": True}, skip_why="OCR was already on: the scenario leaves it as it is"),
        no("an Architect switches it on", "put", "/api/v1/admin/settings", AR, {"documents_ocr": True}),
        bad("a value that is not on or off", "put", "/api/v1/admin/settings", {"documents_ocr": "maybe"}, "on or off"),
        # polled: AS-107, just before, switches OCR off, and an API worker can keep its settings copy (15 seconds,
        # D1046) for that long: "on" from that copy is the switch being seen late, not the refusals let through (the
        # server, 30 Dec 2026, 09:45:02: "step 4 ...: 200, but on is True", the same second AS-107 ended; D1359, as D1282)
        st("it is still off", "get", ocr, has={"on": False}, poll={"seconds": 45, "every": 5}),
        st("the settings hold it off", "get", "/api/v1/admin/settings",
           finds={"key": "documents_ocr", "value": False})])
    t = T("AS-109")
    sc("AS-109", "Project › Operating models", "an operating model: items in its areas, a target state, the gaps made tasks, "
       "exported, removed", "positive",
       "Operating models (Release 17, D1109): one made from the starter, a team and a lane's step added, a target state "
       "copied from the current one and changed, the gaps between them read and one made a task, exported as PNG, then "
       "removed with the task.",
       [st("make one from the starter", "post", f"{b}/operating-models", AR, {"name": f"{t} claims operations", "template": "starter"},
           save="om"),
        st("its current state", "get", f"{b}/operating-models/{{om}}", AR, save="cur", save_from="states.0.id"),
        st("add a team to the current state", "post", f"{b}/operating-model-states/{{cur}}", AR,
           {"area": "teams", "name": f"{t} triage team", "count": "4", "does": "Sorts claims"}, save="team"),
        st("add a target state, a copy of the current one", "post", f"{b}/operating-models/{{om}}/states", AR,
           {"kind": "target", "from": "{cur}"}, save="tgt"),
        st("the team has 6 people in the target", "put", f"{b}/operating-model-states/{{tgt}}/teams/{{team}}", AR,
           {"count": "6"}, ok={200}),
        st("the operating models hold it", "get", f"{b}/operating-models", AR, shows=[f"{t} claims operations", "Target state"]),
        st("the gaps say the team changed", "get", f"{b}/operating-models/{{om}}/gaps?from={{cur}}&to={{tgt}}", AR,
           shows=[f"{t} triage team (6)"]),
        st("the gap made a task", "post", f"{b}/operating-models/{{om}}/tasks", AR,
           {"from": "{cur}", "to": "{tgt}", "keys": ["teams:{team}"]}, ok={200}),
        st("the tasks hold it (the run's project goes at the end, with its tasks)", "get", f"{b}/tasks", AR, shows=[f"{t} triage team"]),
        st("export the target as PNG", "get", f"{b}/operating-models/{{om}}/export?format=png&state={{tgt}}&compare={{cur}}", AR)],
       [st("remove the operating model", "delete", f"{b}/operating-models/{{om}}", SU, ok={200, 204}),
        gone("the operating models no longer hold it", f"{b}/operating-models", f"{t} claims operations", AR)], needs=("project",))
    t = T("AS-110")
    sc("AS-110", "Project › Operating models", "operating models with missing data, a clash, a cadence or a count that is "
       "wrong, and a second target", "negative",
       "An operating model with no name, a second with the same name, an item with no area or no name, a team whose people "
       "are a word, a forum met 'sometimes', a second target state, and one made by the Stakeholder.",
       [bad("no name", "post", f"{b}/operating-models", {}, "Name the operating model.", who=AR),
        st("one operating model", "post", f"{b}/operating-models", AR, {"name": f"{t} model"}, save="om"),
        st("its current state", "get", f"{b}/operating-models/{{om}}", AR, save="cur", save_from="states.0.id"),
        bad("a second with the same name", "post", f"{b}/operating-models", {"name": f"{t} model"}, "already", who=AR, status={409}),
        bad("an item with no area", "post", f"{b}/operating-model-states/{{cur}}", {"name": f"{t} x"}, "Choose the area", who=AR),
        bad("a team with no name", "post", f"{b}/operating-model-states/{{cur}}", {"area": "teams"}, "Write the team first", who=AR),
        bad("a team of 'many' people", "post", f"{b}/operating-model-states/{{cur}}", {"area": "teams", "name": f"{t} x", "count": "many"},
            "whole number", who=AR),
        bad("a forum met sometimes", "post", f"{b}/operating-model-states/{{cur}}",
            {"area": "forums", "name": f"{t} x", "cadence": "sometimes"}, "The cadence is one of", who=AR),
        st("a target state", "post", f"{b}/operating-models/{{om}}/states", AR, {"kind": "target"}),
        bad("a second target state", "post", f"{b}/operating-models/{{om}}/states", {"kind": "target", "name": f"{t} again"},
            "already", who=AR, status={409}),
        no("the Stakeholder makes one", "post", f"{b}/operating-models", RV, {"name": f"{t} never"}),
        gone("none of the refused ones were saved", f"{b}/operating-models", f"{t} never", AR)],
       [st("remove the operating model", "delete", f"{b}/operating-models/{{om}}", SU, ok={200, 204})], needs=("project",))
    # ======================================================= industry packs from GitHub (D1118, D1119)
    sample = "sample-dummy-industry-pack"
    t = T("AS-111")
    sc("AS-111", "Model library › Industry packs from GitHub", "the sample pack checked for, installed with its model, "
       "shown in the library, removed", "positive",
       "Industry packs from GitHub (D1118, D1119): Check for packs reads EA Explorer's own repository and finds the sample "
       "dummy pack; Install puts its files in the library's tiles and its model package in the library as a reference "
       "model; then the pack is removed (its model withdrawn, never deleted). Needs this server to reach GitHub.",
       [st("check EA Explorer's own repository for packs", "post", "/api/v1/industry-packs/check", SU, {},
           shows=[sample, "Sample dummy industry pack"], timeout=300),   # it reads every pack's file from GitHub (D1379)
        st("install the sample pack (or again over itself)", "post", "/api/v1/industry-packs/install", SU,
           {"source": "ea-explorer", "pack": sample}, ok={200}, shows=["Sample dummy industry pack"], timeout=600),
        st("the library's packs hold it, from GitHub", "get", "/api/v1/industry-packs", AR, shows=["Sample dummy industry pack"]),
        st("its tiles hold its files", "get", f"/api/v1/industry-packs/{sample}", AR, shows=["Read me first", "Sample guide"]),
        st("its model is in the library", "get", "/api/v1/models", AR, shows=["Sample dummy industry model"])],
       [st("remove the pack (its model withdrawn)", "delete", f"/api/v1/industry-packs/installed/{sample}", SU, ok={200},
           timeout=300),
        gone("the library's packs no longer hold it", "/api/v1/industry-packs", "Sample dummy industry pack", AR)])
    t = T("AS-112")
    sc("AS-112", "Model library › Industry packs from GitHub", "a source that is not GitHub, EA Explorer's own removed, a "
       "pack or source that is not there, and an Architect at it", "negative",
       "A source at another site, EA Explorer's own repository removed, a pack with a name no pack has, one from a source "
       "that is not there, and an Architect adding a source or checking for packs: each refused, nothing added.",
       [bad("a source that is not on GitHub", "post", "/api/v1/industry-packs/sources",
            {"url": f"https://gitlab.com/acme/{t}"}, "GitHub repository's address"),
        no("an Architect adds a source", "post", "/api/v1/industry-packs/sources", AR, {"url": f"https://github.com/acme/{t}"}),
        no("an Architect checks for packs", "post", "/api/v1/industry-packs/check", AR, {}),
        bad("EA Explorer's own repository removed", "delete", "/api/v1/industry-packs/sources/ea-explorer", None,
            "cannot be removed", status={409}),
        bad("a pack with a name no pack has", "post", "/api/v1/industry-packs/install",
            {"source": "ea-explorer", "pack": "Not A Pack"}, "No such pack", status={404}),
        bad("a pack from a source that is not there", "post", "/api/v1/industry-packs/install",
            {"source": "nowhere", "pack": sample}, "No such source", status={404}),
        gone("no source was added", "/api/v1/industry-packs/sources", t)])
    # ======================================================= 19.6: workflows (D1213; owner, 16 Dec 2026, 12:23: "do complex
    # workflows"): two people changing the same thing, a child merged back into its parent, the metamodel pushed down
    # the family, a gap analysis with real differences. Every model is the scenario's own (a child and a grandchild made
    # from it are removed first); the second person is the run's Committer (or Architect), given a role on it.
    CO = "committer"
    co_user, ar_user = f"svc-self-test-{sid}-committer", f"svc-self-test-{sid}-architect"

    def person(who_user: str, role: str, key: str = "own") -> dict:
        return st(f"give the run's {role.replace('-', ' ')} a role on the model", "post", f"/api/v1/models/{{{key}}}/people",
                  body={"username": who_user, "role": role}, ok={200, 201})

    def app(t: str, name: str, words: str, key: str = "own", save: str = "ent") -> list[dict]:
        """An application saved and committed by the model's admin (the scenario's Super Admin)."""
        return [st(f"an application, {name}", "post", f"/api/v1/models/{{{key}}}/content/entities",
                   body={"entity_type": "ApplicationComponent", "name": f"{t} {name}", "description": words}, save=save),
                st("commit it", "post", f"/api/v1/models/{{{key}}}/changes/commit", body={"message": f"{t} {name}"},
                   ok={200, 201})]

    def child(t: str, key: str = "kid", of: str = "own", suffix: str = "child") -> tuple[list[dict], list[dict]]:
        """A child of a model of the scenario's own (New model › derive and keep the parent-child link), with its
        content, and its removal (unfrozen first when a step froze it)."""
        name = f"{t}_{suffix}"
        setup = [st(f"make a {suffix} of it, with its content (it merges back into it)", "post", "/api/v1/models",
                    body={"kind": "project", "name": name, "parent": f"{{{of}}}", "copy": "content", "icon": "building",
                          "wait": True, "description": "made by an API scenario"}, ok={200, 201}, save=key, register="model",
                    timeout=600),
                 st(f"the {suffix} names its parent", "get", f"/api/v1/models/{{{key}}}", shows=name)]
        cleanup = [st(f"unfreeze the {suffix} if a step froze it", "post", f"/api/v1/models/{{{key}}}/unfreeze", ok={200, 409}),
                   st("commit what is pending", "post", f"/api/v1/models/{{{key}}}/changes/commit",
                      body={"message": f"{t} done"}, ok={200, 201, 409}),
                   st(f"delete the {suffix}, its name typed", "delete", f"/api/v1/models/{{{key}}}?confirm={name}", ok={200, 204}),
                   st(f"the {suffix} is gone", "get", f"/api/v1/models/{{{key}}}", ok={404})]
        return setup, cleanup

    def in_child(t: str, name: str, key: str = "kid", save: str = "kx") -> dict:
        return st(f"the child's copy of {name}", "get", f"/api/v1/models/{{{key}}}/entity-list?type=ApplicationComponent&limit=500",
                  save=save, find={"name": f"{t} {name}"})

    def clash(t: str, other_words: str, who_else: str = CO) -> list[dict]:
        """The admin changes the description, the other person changes it differently and commits first; the admin's
        commit then clashes, field by field."""
        return [st("the admin changes the description (not committed)", "patch", "/api/v1/models/{own}/content/entities/{ent}",
                   body={"description": "the admin's words"}, ok={200}),
                st("the other person changes it differently", "patch", "/api/v1/models/{own}/content/entities/{ent}", who_else,
                   {"description": other_words}, ok={200}),
                st("the other person commits first", "post", "/api/v1/models/{own}/changes/commit", who_else,
                   {"message": f"{t} first"}, ok={200, 201}),
                st("the admin's commit clashes: each field, theirs and mine", "post", "/api/v1/models/{own}/changes/commit",
                   body={"message": f"{t} second"}, ok={409}, shows=["Someone else committed a different value", other_words,
                                                                    "the admin's words"],
                   save="chg", find={"kind": "fields"}, find_key="change")]

    for code, how, resolution, kept in (
            ("AS-113", "theirs kept", {"fields": {"description": "theirs"}}, "the committer's words"),
            ("AS-114", "mine kept", "mine", "the admin's words"),
            ("AS-115", "a value agreed", {"fields": {"description": {"value": "the agreed words"}}}, "the agreed words")):
        t = T(code)
        setup, clean = own_model(t)
        sc(code, "Model › Commits", f"two people change the same field: the second commit clashes, {how}", "positive",
           "The Changes tab, two people at once: the model's admin and its Committer both change an application's "
           f"description; the Committer commits first; the admin's commit comes back as a clash naming the field, both "
           f"values and the starting one; resolved ({how}) and committed; the application then holds {kept}.",
           setup + [person(co_user, "committer"), *app(t, "app", "first words"), *clash(t, "the committer's words"),
                    st(f"commit again, resolved: {how}", "post", "/api/v1/models/{own}/changes/commit",
                       body={"message": f"{t} resolved", "resolutions": {"{chg}": resolution}}, ok={200, 201}),
                    st("the application holds what was chosen", "get", "/api/v1/models/{own}/entities/{ent}",
                       has={"description": kept})],
           clean)
    t = T("AS-116")
    setup, clean = own_model(t)
    sc("AS-116", "Model › Commits", "a clash skipped: the admin's change is dropped, the other person's stands", "positive",
       "The same clash, resolved by skipping the admin's change: the commit goes through without it, the application keeps "
       "the Committer's words and nothing of the admin's is left uncommitted.",
       setup + [person(co_user, "committer"), *app(t, "app", "first words"), *clash(t, "the committer's words"),
                st("commit again, the clashing change skipped", "post", "/api/v1/models/{own}/changes/commit",
                   body={"message": f"{t} skipped", "resolutions": {"{chg}": "skip"}}, ok={200, 201}),
                st("the application keeps the committer's words", "get", "/api/v1/models/{own}/entities/{ent}",
                   has={"description": "the committer's words"}),
                gone("nothing of the admin's is left uncommitted", "/api/v1/models/{own}/changes", "the admin's words")],
       clean)
    t = T("AS-117")
    setup, clean = own_model(t)
    sc("AS-117", "Model › Commits", "edit against delete: the application was deleted meanwhile, the edit is skipped",
       "positive",
       "The admin changes an application while the Committer deletes it and commits; the admin's commit comes back saying "
       "it was deleted since, with skip as the only choice; skipped, and the application stays deleted.",
       setup + [person(co_user, "committer"), *app(t, "app", "first words"),
                st("the admin changes it (not committed)", "patch", "/api/v1/models/{own}/content/entities/{ent}",
                   body={"description": "the admin's words"}, ok={200}),
                st("the Committer deletes it", "delete", "/api/v1/models/{own}/content/entities/{ent}", CO, ok={200, 204}),
                st("and commits", "post", "/api/v1/models/{own}/changes/commit", CO, {"message": f"{t} deleted"},
                   ok={200, 201}),
                st("the admin's commit: it was deleted since", "post", "/api/v1/models/{own}/changes/commit",
                   body={"message": f"{t} edit"}, ok={409}, shows="deleted since", save="chg", find={"kind": "gone"},
                   find_key="change"),
                st("commit again, the edit skipped", "post", "/api/v1/models/{own}/changes/commit",
                   body={"message": f"{t} skipped", "resolutions": {"{chg}": "skip"}}, ok={200, 201}),
                st("the application stays deleted", "get", "/api/v1/models/{own}/entities/{ent}", ok={404})],
       clean)
    t = T("AS-118")
    setup, clean = own_model(t)
    sc("AS-118", "Model › Commits", "delete against edit: changed meanwhile, the delete is kept on purpose", "positive",
       "The admin deletes an application while the Committer changes it and commits; the admin's delete comes back saying "
       "it was changed since, with the field changed; the admin keeps the delete (mine) and the application is gone.",
       setup + [person(co_user, "committer"), *app(t, "app", "first words"),
                st("the admin deletes it (not committed)", "delete", "/api/v1/models/{own}/content/entities/{ent}",
                   ok={200, 204}),
                st("the Committer changes it", "patch", "/api/v1/models/{own}/content/entities/{ent}", CO,
                   {"description": "the committer's words"}, ok={200}),
                st("and commits", "post", "/api/v1/models/{own}/changes/commit", CO, {"message": f"{t} changed"},
                   ok={200, 201}),
                st("the admin's delete: changed by someone else since", "post", "/api/v1/models/{own}/changes/commit",
                   body={"message": f"{t} delete"}, ok={409}, shows=["changed by someone else", "the committer's words"],
                   save="chg", find={"kind": "changed"}, find_key="change"),
                st("commit again, the delete kept", "post", "/api/v1/models/{own}/changes/commit",
                   body={"message": f"{t} deleted", "resolutions": {"{chg}": "mine"}}, ok={200, 201}),
                st("the application is gone", "get", "/api/v1/models/{own}/entities/{ent}", ok={404})],
       clean)
    t = T("AS-119")
    setup, clean = own_model(t)
    sc("AS-119", "Model › Commits", "a relationship to an application deleted meanwhile cannot be added", "positive",
       "The admin relates two applications while the Committer deletes the second and commits; the admin's commit says the "
       "relationship cannot be added; skipped, the first application has no relationship to it.",
       setup + [person(co_user, "committer"), *app(t, "portal", "one"), *app(t, "ledger", "two", save="b"),
                st("the admin relates them (not committed)", "post", "/api/v1/models/{own}/content/relationships",
                   body={"relationship_type": "Association", "source": "{ent}", "target": "{b}"}, ok={200, 201}),
                st("the Committer deletes the ledger", "delete", "/api/v1/models/{own}/content/entities/{b}", CO, ok={200, 204}),
                st("and commits", "post", "/api/v1/models/{own}/changes/commit", CO, {"message": f"{t} deleted"},
                   ok={200, 201}),
                st("the admin's commit: the relationship cannot be added", "post", "/api/v1/models/{own}/changes/commit",
                   body={"message": f"{t} relate"}, ok={409}, shows="cannot be added", save="chg", find={"kind": "gone"},
                   find_key="change"),
                st("commit again, the relationship skipped", "post", "/api/v1/models/{own}/changes/commit",
                   body={"message": f"{t} skipped", "resolutions": {"{chg}": "skip"}}, ok={200, 201}),
                st("the portal relates to nothing gone", "get", "/api/v1/models/{own}/entities/{ent}", hides=f"{t} ledger")],
       clean)
    t = T("AS-120")
    setup, clean = own_model(t)
    sc("AS-120", "Model › Commits", "both make the same application: two are committed, found as duplicates, merged into one",
       "positive",
       "The admin and the Committer each make an application with the same name, and each commits (making is never a "
       "clash); Improve data quality then finds the pair, and merging keeps one: the other's old id leads to it (D361) "
       "and the pair is no longer listed.",
       setup + [person(co_user, "committer"),
                st("the admin makes it", "post", "/api/v1/models/{own}/content/entities",
                   body={"entity_type": "ApplicationComponent", "name": f"{t} same"}, save="a"),
                st("the Committer makes one with the same name", "post", "/api/v1/models/{own}/content/entities", CO,
                   {"entity_type": "ApplicationComponent", "name": f"{t} same"}, save="b"),
                st("the Committer commits", "post", "/api/v1/models/{own}/changes/commit", CO, {"message": f"{t} theirs"},
                   ok={200, 201}),
                st("the admin commits: no clash", "post", "/api/v1/models/{own}/changes/commit", body={"message": f"{t} mine"},
                   ok={200, 201}),
                st("the likely duplicates hold the pair", "get", "/api/v1/models/{own}/duplicates", shows=f"{t} same"),
                st("merge them into the admin's", "post", "/api/v1/models/{own}/duplicates/merge",
                   body={"keep": "{a}", "others": ["{b}"]}, ok={200, 201}),
                st("the one kept is there", "get", "/api/v1/models/{own}/entities/{a}", has={"name": f"{t} same"}),
                st("the other's old id now leads to the one kept", "get", "/api/v1/models/{own}/entities/{b}",
                   has={"id": "{a}"}),
                gone("they are no longer listed as duplicates", "/api/v1/models/{own}/duplicates", f"{t} same")],
       clean)
    t = T("AS-121")
    setup, clean = own_model(t)
    sc("AS-121", "Model › Commits", "an Architect asks for a commit, the committer rejects it with a reason", "positive",
       "An Architect, who may change but not commit, changes an application and asks for a commit with a note; the admin "
       "reads the request and rejects it with a reason; the application keeps its first words.",
       setup + [person(ar_user, "architect"), *app(t, "app", "first words"),
                st("the Architect changes it", "patch", "/api/v1/models/{own}/content/entities/{ent}", AR,
                   {"description": "the architect's words"}, ok={200}),
                st("and asks for a commit", "post", "/api/v1/models/{own}/changes/request", AR, {"note": f"{t} please"},
                   ok={200, 201}, save="set", save_from="requested"),
                st("the admin sees the request", "get", "/api/v1/models/{own}/changes", shows=[f"{t} please", f"{t} app"]),
                st("and rejects it, saying why", "post", "/api/v1/models/{own}/changes/reject",
                   body={"set": "{set}", "note": f"{t} not now"}, ok={200, 201}, has={"rejected": 1}),
                st("the application keeps its first words", "get", "/api/v1/models/{own}/entities/{ent}",
                   has={"description": "first words"})],
       clean)
    t = T("AS-122")
    setup, clean = own_model(t)
    sc("AS-122", "Model › Commits", "a clash is not committed until resolved; an Architect cannot commit; nothing to ask for",
       "negative",
       "The clash sent again with no resolution is refused again and nothing changes; an Architect committing is refused; "
       "asking for a commit with no changes says there are none.",
       setup + [person(co_user, "committer"), person(ar_user, "architect"), *app(t, "app", "first words"),
                *clash(t, "the committer's words"),
                bad("the same commit, no resolution", "post", "/api/v1/models/{own}/changes/commit",
                    {"message": f"{t} again"}, "clash with what was committed", status={409}),
                st("what is committed is the committer's words still (read by the Committer: the admin sees their own pending "
                   "words over it)", "get", "/api/v1/models/{own}/entities/{ent}", CO, has={"description": "the committer's words"}),
                no("an Architect commits", "post", "/api/v1/models/{own}/changes/commit", AR, {"message": f"{t} never"}),
                bad("an Architect asks for a commit with nothing changed", "post", "/api/v1/models/{own}/changes/request",
                    {"note": f"{t} nothing"}, "no uncommitted changes", who=AR, status={404})],
       clean)

    # ---- a child merged back into its parent (merge requests, D422 to D425)
    def merge_done(t: str, choice: str) -> list[dict]:
        return [st("merge what is accepted into the parent (one commit, tagged first)", "post",
                   "/api/v1/merge-requests/{mr}/merge?wait=true", body={}, ok={200, 201}),
                st(f"the child's admin closes it: {choice}", "post", "/api/v1/merge-requests/{mr}/finish?wait=true",
                   body={"choice": choice, "note": f"{t} {choice}"}, ok={200, 201},
                   **({"shows": "is frozen"} if choice == "freeze" else {"has": {"after": "refreshed"}})),
                st("the request is closed", "get", "/api/v1/merge-requests/{mr}", has={"status": "closed"})]

    def send(t: str) -> dict:
        return st("send the child for merge into its parent", "post", "/api/v1/models/{kid}/merge-requests?wait=true",
                  body={"note": f"{t} please merge"}, ok={200, 201}, save="mr", save_from="id")

    t = T("AS-123")
    s1, c1 = own_model(t)
    s2, c2 = child(t)
    sc("AS-123", "Model › Merge requests", "a field changed only in the child is merged into the parent, the child refreshed",
       "positive",
       "Merge to parent: an application in the parent, a child made from it; the child changes the description (the "
       "parent does not); the preview shows it, the request is sent, the change is pre-accepted and merged; the parent "
       "then holds the child's words, and the child is refreshed from the parent.",
       s1 + [*app(t, "app", "first words")] + s2 + [
           in_child(t, "app"),
           st("the child changes the description", "patch", "/api/v1/models/{kid}/content/entities/{kx}",
              body={"description": "the child's words"}, ok={200}),
           st("and commits", "post", "/api/v1/models/{kid}/changes/commit", body={"message": f"{t} child"}, ok={200, 201}),
           st("the preview shows the change, no conflict", "get", "/api/v1/models/{kid}/merge-requests/preview",
              shows="the child's words", has={"counts.conflicts": 0}),
           send(t), *merge_done(t, "refresh"),
           st("the parent holds the child's words", "get", "/api/v1/models/{own}/entities/{ent}",
              has={"description": "the child's words"})],
       c2 + c1)
    t = T("AS-124")
    s1, c1 = own_model(t)
    s2, c2 = child(t)
    sc("AS-124", "Model › Merge requests", "a field changed in both is a conflict: decided for the child, merged, child frozen",
       "positive",
       "The child and the parent both change the same description after the child was made; sent for merge it is a "
       "conflict; the merge is refused until it is decided; accepted, the parent takes the child's value; the child is "
       "then frozen.",
       s1 + [*app(t, "app", "first words")] + s2 + [
           in_child(t, "app"),
           st("the child changes it", "patch", "/api/v1/models/{kid}/content/entities/{kx}",
              body={"description": "the child's words"}, ok={200}),
           st("commit in the child", "post", "/api/v1/models/{kid}/changes/commit", body={"message": f"{t} child"},
              ok={200, 201}),
           st("the parent changes it too", "patch", "/api/v1/models/{own}/content/entities/{ent}",
              body={"description": "the parent's words"}, ok={200}),
           st("commit in the parent", "post", "/api/v1/models/{own}/changes/commit", body={"message": f"{t} parent"},
              ok={200, 201}),
           send(t),
           st("the request holds the conflict, both values", "get", "/api/v1/merge-requests/{mr}",
              shows=["the child's words", "the parent's words"], save="chg",
              find={"kind": "update", "conflict": True}, find_key="id"),
           bad("merge before it is decided", "post", "/api/v1/merge-requests/{mr}/merge?wait=true", {},
               "Decide every conflict first", status={409}),
           st("accept the child's value", "post", "/api/v1/merge-requests/{mr}/decisions",
              body={"decisions": {"{chg}": {"accept": True}}}, ok={200, 201}, has={"undecided": 0}),
           *merge_done(t, "freeze"),
           st("the parent holds the child's words", "get", "/api/v1/models/{own}/entities/{ent}",
              has={"description": "the child's words"}),
           bad("the frozen child cannot be changed", "patch", "/api/v1/models/{kid}/content/entities/{kx}",
               {"description": "after the freeze"}, "", status={403, 409, 423})],
       c2 + c1)
    t = T("AS-125")
    s1, c1 = own_model(t)
    s2, c2 = child(t)
    sc("AS-125", "Model › Merge requests", "a conflict rejected with a reason: the parent keeps its value", "positive",
       "The same conflict, rejected: a rejection without a reason is refused; with one it is kept in the request; merged, "
       "the parent keeps its own words.",
       s1 + [*app(t, "app", "first words")] + s2 + [
           in_child(t, "app"),
           st("the child changes it", "patch", "/api/v1/models/{kid}/content/entities/{kx}",
              body={"description": "the child's words"}, ok={200}),
           st("commit in the child", "post", "/api/v1/models/{kid}/changes/commit", body={"message": f"{t} child"},
              ok={200, 201}),
           st("the parent changes it too", "patch", "/api/v1/models/{own}/content/entities/{ent}",
              body={"description": "the parent's words"}, ok={200}),
           st("commit in the parent", "post", "/api/v1/models/{own}/changes/commit", body={"message": f"{t} parent"},
              ok={200, 201}),
           send(t),
           st("the request holds the conflict", "get", "/api/v1/merge-requests/{mr}", save="chg",
              find={"kind": "update", "conflict": True}, find_key="id"),
           bad("reject it with no reason", "post", "/api/v1/merge-requests/{mr}/decisions",
               {"decisions": {"{chg}": {"accept": False}}}, "Say why"),
           st("reject it, saying why", "post", "/api/v1/merge-requests/{mr}/decisions",
              body={"decisions": {"{chg}": {"accept": False, "reason": f"{t} the parent is right"}}}, ok={200, 201},
              has={"rejected": 1}),
           *merge_done(t, "refresh"),
           st("the parent keeps its words", "get", "/api/v1/models/{own}/entities/{ent}",
              has={"description": "the parent's words"}),
           st("the request keeps the reason", "get", "/api/v1/merge-requests/{mr}", shows=f"{t} the parent is right")],
       c2 + c1)
    t = T("AS-126")
    s1, c1 = own_model(t)
    s2, c2 = child(t)
    sc("AS-126", "Model › Merge requests", "what the child adds and removes reaches the parent", "positive",
       "The child adds an application related to one it has, and removes another it was given; merged, the parent holds "
       "the new application and no longer holds the removed one.",
       s1 + [*app(t, "app", "first words"), *app(t, "old", "to go", save="old")] + s2 + [
           in_child(t, "app"), in_child(t, "old", save="kold"),
           st("the child adds an application", "post", "/api/v1/models/{kid}/content/entities",
              body={"entity_type": "ApplicationComponent", "name": f"{t} new"}, save="knew"),
           st("relates it to the one it has", "post", "/api/v1/models/{kid}/content/relationships",
              body={"relationship_type": "Association", "source": "{knew}", "target": "{kx}"}, ok={200, 201}),
           st("and removes the old one", "delete", "/api/v1/models/{kid}/content/entities/{kold}", ok={200, 204}),
           st("commit in the child", "post", "/api/v1/models/{kid}/changes/commit", body={"message": f"{t} child"},
              ok={200, 201}),
           send(t),
           # what the request will merge, and what the merge made, read before the parent (D1221: a run of 17 Dec found
           # the relationship missing from the parent; these say at which point it was lost)
           st("the request lists the relationship to make", "get", "/api/v1/merge-requests/{mr}", shows='"kind": "relate"'),
           *merge_done(t, "refresh"),
           st("the merge made all it took: nothing failed or left out", "get", "/api/v1/merge-requests/{mr}",
              hides=['"failed": [{', '"left_out": [{']),
           st("the parent holds the new application", "get",
              "/api/v1/models/{own}/entities?type=ApplicationComponent&limit=500", shows=f"{t} new"),
           st("related to the application it had", "get", "/api/v1/models/{own}/entities/{ent}", shows=f"{t} new"),
           st("the old one is gone from the parent", "get", "/api/v1/models/{own}/entities/{old}", ok={404})],
       c2 + c1)
    t = T("AS-127")
    s1, c1 = own_model(t)
    s2, c2 = child(t)
    sc("AS-127", "Model › Merge requests", "nothing to merge, sent twice, reviewed by someone with no role, withdrawn",
       "negative",
       "Sent with nothing changed: refused, saying so; sent once changed, then sent again: refused while the first is "
       "open; a decision by an Architect with no role on the parent: refused; then the request withdrawn.",
       s1 + [*app(t, "app", "first words")] + s2 + [
           bad("send with nothing changed in the child", "post", "/api/v1/models/{kid}/merge-requests?wait=true",
               {"note": f"{t} nothing"}, "nothing to merge", status={409}),
           in_child(t, "app"),
           st("the child changes it", "patch", "/api/v1/models/{kid}/content/entities/{kx}",
              body={"description": "the child's words"}, ok={200}),
           st("commit in the child", "post", "/api/v1/models/{kid}/changes/commit", body={"message": f"{t} child"},
              ok={200, 201}),
           send(t),
           bad("send it again while it is open", "post", "/api/v1/models/{kid}/merge-requests?wait=true",
               {"note": f"{t} again"}, "open already", status={409}),
           no("an Architect with no role on the parent merges it", "post", "/api/v1/merge-requests/{mr}/merge?wait=true",
              AR, {}),
           st("withdraw it", "post", "/api/v1/merge-requests/{mr}/withdraw", body={"note": f"{t} later"}, ok={200, 201},
              has={"status": "withdrawn"}),
           bad("merge a withdrawn request", "post", "/api/v1/merge-requests/{mr}/merge?wait=true", {}, "withdrawn",
               status={409}),
           st("the parent keeps its first words", "get", "/api/v1/models/{own}/entities/{ent}",
              has={"description": "first words"})],
       c2 + c1)

    # ---- the metamodel pushed down the family (D84, D209)
    def pick_list(t: str, key: str = "own") -> dict:
        return st("a pick list added to the parent's metamodel", "post", f"/api/v1/models/{{{key}}}/metamodel/changes",
                  body={"op": "pick_list.create", "name": f"{t} list", "values": ["One", "Two"]}, ok={200, 201})

    def push(t: str, mode: str, key: str = "own", **kw) -> dict:
        return st(f"push it down, {mode}", "post", f"/api/v1/models/{{{key}}}/pushdown?wait=true",
                  body={"mode": mode, "note": f"{t} {mode}", **kw}, ok={200, 201}, shows="Pushed versions")

    def lists(t: str, key: str, has_it: bool, what: str) -> dict:
        path = f"/api/v1/models/{{{key}}}/metamodel/pick-lists"
        return st(what, "get", path, shows=f"{t} list") if has_it else gone(what, path, f"{t} list")

    t = T("AS-128")
    s1, c1 = own_model(t)
    s2, c2 = child(t)
    s3, c3 = child(t, key="gkid", of="kid", suffix="grandchild")
    sc("AS-128", "Model › Push down", "a metamodel change forced down to the child, then passed on to the grandchild",
       "positive",
       "A parent, its child and the child's child: a pick list added to the parent and pushed down forced reaches the child "
       "at once but not the grandchild; the child passes it on, and the grandchild has it too.",
       s1 + s2 + s3 + [pick_list(t), push(t, "forced"),
                       lists(t, "kid", True, "the child has the pick list"),
                       lists(t, "gkid", False, "the grandchild has not, yet"),
                       push(t, "forced", key="kid", pass_on=True),
                       lists(t, "gkid", True, "the grandchild has it now")],
       c3 + c2 + c1)
    t = T("AS-129")
    s1, c1 = own_model(t)
    s2, c2 = child(t)
    sc("AS-129", "Model › Push down", "an offered change accepted by the child's admin", "positive",
       "Pushed down offered: the child does not have it until its admin accepts the package; then it does.",
       s1 + s2 + [pick_list(t), push(t, "offered"),
                  lists(t, "kid", False, "the child has not, while it is offered"),
                  st("the child's packages from above: one offered", "get", "/api/v1/models/{kid}/pushdown", save="pkg",
                     find={"status": "offered"}, find_key="id"),
                  st("its admin accepts it", "post", "/api/v1/models/{kid}/pushdown/{pkg}/decide?wait=true",
                     body={"accept": True, "note": f"{t} yes"}, ok={200, 201}, has={"status": "applied"}),
                  lists(t, "kid", True, "the child has it now")],
       c2 + c1)
    t = T("AS-130")
    s1, c1 = own_model(t)
    s2, c2 = child(t)
    sc("AS-130", "Model › Push down", "an offered change rejected: a reason is needed, and the child differs from its parent",
       "negative",
       "Pushed down offered and rejected: a rejection with no reason is refused; with one the child stays without it and "
       "is listed as differing from its parent.",
       s1 + s2 + [pick_list(t), push(t, "offered"),
                  st("the child's packages from above: one offered", "get", "/api/v1/models/{kid}/pushdown", save="pkg",
                     find={"status": "offered"}, find_key="id"),
                  bad("reject it with no reason", "post", "/api/v1/models/{kid}/pushdown/{pkg}/decide?wait=true",
                      {"accept": False}, "Say why you reject it"),
                  st("reject it, saying why", "post", "/api/v1/models/{kid}/pushdown/{pkg}/decide?wait=true",
                     body={"accept": False, "note": f"{t} not for us"}, ok={200, 201}, has={"status": "rejected"}),
                  lists(t, "kid", False, "the child stays without it"),
                  st("the child is listed as differing from its parent", "get", "/api/v1/models/{kid}/pushdown",
                     shows=f"{t} not for us", finds={"status": "rejected"})],
       c2 + c1)
    t = T("AS-131")
    s1, c1 = own_model(t)
    s2, c2 = child(t)
    sc("AS-131", "Model › Push down", "a frozen child is skipped by a forced push", "positive",
       "The child frozen, then a change pushed down forced: the push says the child was skipped (read only), and the "
       "child stays without it.",
       s1 + s2 + [st("freeze the child", "post", "/api/v1/models/{kid}/freeze", body={"note": f"{t} final"}, ok={200, 201}),
                  pick_list(t),
                  st("push it down, forced: the frozen child skipped", "post", "/api/v1/models/{own}/pushdown?wait=true",
                     body={"mode": "forced", "note": f"{t} forced"}, ok={200, 201}, finds={"status": "skipped"}),
                  lists(t, "kid", False, "the frozen child stays without it")],
       c2 + c1)

    # ---- a gap analysis with real differences
    t = T("AS-132")
    s1, c1 = own_model(t)
    s2, c2 = child(t)
    sc("AS-132", "Gap analysis", "the parent against a child that added, changed and removed: each gap found as TOGAF names it",
       "positive",
       "The child adds an application, changes one and removes another; the gap analysis of the parent (baseline) against "
       "the child (target) finds the new one New, the changed one Changed and the removed one Eliminated.",
       s1 + [*app(t, "app", "first words"), *app(t, "old", "to go", save="old")] + s2 + [
           in_child(t, "app"), in_child(t, "old", save="kold"),
           st("the child adds an application", "post", "/api/v1/models/{kid}/content/entities",
              body={"entity_type": "ApplicationComponent", "name": f"{t} new"}, save="knew"),
           st("changes one", "patch", "/api/v1/models/{kid}/content/entities/{kx}", body={"description": "the child's words"},
              ok={200}),
           st("removes another", "delete", "/api/v1/models/{kid}/content/entities/{kold}", ok={200, 204}),
           st("commit in the child", "post", "/api/v1/models/{kid}/changes/commit", body={"message": f"{t} child"},
              ok={200, 201}),
           st("make the gap analysis, kept in the child", "post", "/api/v1/gaps",
              body={"store_in": "{kid}", "name": f"{t} gap", "baseline": {"kind": "model", "id": "{own}"},
                    "target": {"kind": "model", "id": "{kid}"}, "template": "all"}, ok={200, 201, 202}, save="gtask",
              save_at="task", until={"path": "/api/v1/tasks/{gtask}", "status": ["done"], "seconds": 300}),
           st("the gap analyses list it", "get", "/api/v1/gaps?model={kid}", save="gap", find={"name": f"{t} gap"}),
           st("the new application: New", "get", "/api/v1/gaps/{gap}", finds={"name": f"{t} new", "status": "new"}),
           st("the changed one: Changed", "get", "/api/v1/gaps/{gap}", finds={"name": f"{t} app", "status": "changed"}),
           st("the removed one: Eliminated", "get", "/api/v1/gaps/{gap}", finds={"name": f"{t} old", "status": "eliminated"})],
       [st("delete the gap analysis", "delete", "/api/v1/gaps/{gap}", ok={200, 204}),
        gone("the gap analyses no longer list it", "/api/v1/gaps?model={kid}", f"{t} gap")] + c2 + c1)

    # ---- deliveries meeting what is in EA Explorer already (D462 to D465)
    QO = "Self-test data Quote Optimiser"           # testbench/data: good.xlsx, then values-win.xlsx with changed values

    def delivered(name: str, file: str, save: str) -> list[dict]:
        return [st(f"deliver {name}", "post", "/api/v1/import-sources/{src}/deliveries", ok={200, 201, 202},
                   data=f"deliveries/{file}", save=save, save_at="load",
                   until={"path": f"/api/v1/loads/{{{save}}}", "status": ["previewed"], "seconds": 300})]

    def first_in() -> list[dict]:
        # the first delivery, checked on the way in (D1221): its three applications previewed as new, and every row made
        # when accepted (a run of 16 Dec found two of them missing from the second preview)
        return [*delivered("the first file", "good.xlsx", "load"),
                st("the preview adds the three applications", "get", "/api/v1/loads/{load}",
                   finds={"entity_type": "ApplicationComponent", "new": 3}),
                accepted("load"),
                st("every row of it was made", "get", "/api/v1/loads/{load}", hides="could not be made")]

    def accepted(save: str) -> dict:
        # accepting commits the delivery at once as the accepter's load (deliveries.accept, D465): no commit step after
        # it (D1221)
        return st("accept it (committed as the load)", "post", f"/api/v1/loads/{{{save}}}/accept", body={}, ok={200, 202},
                  until={"path": f"/api/v1/loads/{{{save}}}", "status": ["added"], "seconds": 300})

    for code, wins, changed, after in (("AS-133", False, 1, "Prices quotes for brokers"),
                                       ("AS-134", True, 3, "Prices quotes for brokers (from the source)")):
        t = T(code)
        setup, clean = own_model(t)
        sc(code, "Imports", f"a second delivery with changed values, the source's values {'winning' if wins else 'not winning'}",
           "positive",
           "Model › Imports: a delivery accepted, then the same applications delivered again with changed values; "
           + ("the source's values win, so the preview changes the three applications and they take the new words."
              if wins else "the source's values do not win, so the preview changes only the one with an empty field to fill "
              "(the Broker Portal's vendor) and EA Explorer's words stay."),
           setup + [st("add an import source", "post", "/api/v1/models/{own}/import-sources",
                       body={"name": f"{t} CMDB", "values_win": wins}, save="src"),
                    st("the source reads back as asked", "get", "/api/v1/models/{own}/import-sources",
                       finds={"name": f"{t} CMDB", "values_win": wins}),
                    *first_in(),
                    *delivered("the changed values", "values-win.xlsx", "again"),
                    st(f"the preview changes {changed} applications", "get", "/api/v1/loads/{again}",
                       finds={"entity_type": "ApplicationComponent", "changed": changed}),
                    accepted("again"),
                    st("the application holds the words expected", "get",
                       "/api/v1/models/{own}/entities?type=ApplicationComponent&limit=500", finds={"name": QO, "description": after})],
           clean)
    t = T("AS-135")
    setup, clean = own_model(t)
    sc("AS-135", "Imports", "a delivery committed while someone has an uncommitted change: their commit clashes", "positive",
       "The Committer changes a delivered application but has not committed; a delivery whose values win changes the same "
       "description and is accepted (committed); the Committer's commit then clashes with the delivery's words and is "
       "settled by taking them.",
       setup + [person(co_user, "committer"),
                st("add an import source whose values win", "post", "/api/v1/models/{own}/import-sources",
                   body={"name": f"{t} CMDB", "values_win": True}, save="src"),
                *first_in(),
                st("the delivered application", "get", "/api/v1/models/{own}/entity-list?type=ApplicationComponent&limit=500",
                   save="ent", find={"name": QO}),
                st("the Committer changes it (not committed)", "patch", "/api/v1/models/{own}/content/entities/{ent}", CO,
                   {"description": "the committer's words"}, ok={200}),
                *delivered("the changed values", "values-win.xlsx", "again"), accepted("again"),
                st("the Committer's commit clashes with the delivery's words", "post", "/api/v1/models/{own}/changes/commit",
                   CO, {"message": f"{t} mine"}, ok={409}, shows=["(from the source)", "the committer's words"],
                   save="chg", find={"kind": "fields"}, find_key="change"),
                st("commit again, the delivery's words kept", "post", "/api/v1/models/{own}/changes/commit", CO,
                   {"message": f"{t} theirs", "resolutions": {"{chg}": {"fields": {"description": "theirs"}}}}, ok={200, 201}),
                st("the application holds the delivery's words", "get", "/api/v1/models/{own}/entities/{ent}",
                   has={"description": "Prices quotes for brokers (from the source)"})],
       clean)

    # ======================================================= 19.6: governance as stories with several people (D1214;
    # owner, 16 Dec 2026, 12:23: "do ... 5"): a project of the scenario's own with named sign-off people (the run's
    # Architect and Report Viewer, Stakeholder there), the Committer on it without signing off; records sent for
    # approval, decided by each in turn, the sender told; who may do what. A project has no delete in the API: it and its
    # model are recorded as the run's test data and removed at the run's end.
    rv_user = f"svc-self-test-{sid}-report-viewer"

    def gov_project(t: str, quorum: int) -> list[dict]:
        name = f"{t} project"
        return [st("the wizard lists the root metamodels: the ArchiMate 4 one", "get", "/api/v1/models", save="root",
                   find={"kind": "template", "name": "ArchiMate 4*"}, optional=True),
                st(f"make a project: the Architect and the Stakeholder sign off, {quorum} needed", "post", "/api/v1/projects",
                   body={"name": name, "purpose": "project", "description": "made by an API scenario",
                         "models": [{"how": "created", "start": "empty", "from": "{root}", "name": f"{t} project model",
                                     "role": "current", "home": True}],
                         "members": [{"username": ar_user, "role": "architect"},
                                     {"username": rv_user, "role": "stakeholder"},
                                     {"username": co_user, "role": "architect"}],
                         "signoff": {"": [ar_user, rv_user]}, "signoff_quorum": quorum, "views": [], "items": []},
                   ok={200, 201, 202}, save="ptask", save_at="task", timeout=600,
                   until={"path": "/api/v1/tasks/{ptask}", "status": ["done"], "seconds": 600}),
                st("the projects list holds it", "get", "/api/v1/projects?test_data=1", save="proj", find={"name": name},
                   register="project"),
                st("its people and who signs off", "get", "/api/v1/projects/{proj}", shows=[ar_user, rv_user, co_user],
                   save="pmodel", find={"name": f"{t} project model"}, register="model")]

    G = "/api/v1/projects/{proj}/governance"
    kept_project = "the project and its model (no delete in the API; removed with the run's test data)"

    t = T("AS-136")
    sc("AS-136", "Project › Governance", "a risk approved by both sign-off people in turn, the sender told", "positive",
       "Two sign-off people, both needed: the Architect logs a risk and sends it for approval; the Stakeholder finds it in "
       "their notifications and approves (still waiting, one of two); the Committer, on the project but not signing off, "
       "and the Stakeholder deciding twice are refused; the Architect approves; the record is Approved, the Architect is "
       "told, and the history holds each step.",
       gov_project(t, 2) + [
           st("the Architect logs a risk", "post", G, AR, {"kind": "Risk", "title": f"{t} vendor exit"}, save="rec"),
           st("and sends it for approval", "post", G + "/{rec}/approval", AR, {"action": "send", "note": f"{t} please"},
              shows="2 of 2"),
           st("the Stakeholder is asked, in their notifications", "get", "/api/v1/me/notifications", RV,
              shows=f"{t} vendor exit"),
           st("the Stakeholder approves: one of the two", "post", G + "/{rec}/approval", RV,
              {"action": "approve", "comment": f"{t} fine"}, shows="1 of the 2"),
           bad("the Committer, not a sign-off person, approves", "post", G + "/{rec}/approval",
               {"action": "approve"}, "not one of its sign-off people", who=CO, status={403}),
           bad("the Stakeholder approves again", "post", G + "/{rec}/approval", {"action": "approve"},
               "decided already", who=RV, status={409}),
           st("still waiting for approval", "get", G, AR, finds={"title": f"{t} vendor exit", "approval": "Waiting for approval"}),
           st("the Architect approves", "post", G + "/{rec}/approval", AR, {"action": "approve", "comment": f"{t} agreed"},
              shows="is approved"),
           st("the record is Approved", "get", G, AR, finds={"title": f"{t} vendor exit", "approval": "Approved"}),
           st("the Architect is told", "get", "/api/v1/me/notifications", AR, shows="is approved"),
           st("its history holds each step", "get", G + "/{rec}/history", AR,
              shows=["sent for approval", f"{t} fine", "approval approved"])],
       kept=kept_project)
    t = T("AS-137")
    sc("AS-137", "Project › Governance", "a risk rejected with a reason, changed and sent again, then approved", "positive",
       "One sign-off person needed: the Stakeholder rejects with no reason (refused), then with one: any rejection rejects "
       "it; the Architect changes the record and sends it again; approved this time.",
       gov_project(t, 1) + [
           st("the Architect logs a risk", "post", G, AR, {"kind": "Risk", "title": f"{t} data loss"}, save="rec"),
           st("and sends it for approval", "post", G + "/{rec}/approval", AR, {"action": "send"}, shows="1 of 2"),
           bad("the Stakeholder rejects it with no reason", "post", G + "/{rec}/approval", {"action": "reject"},
               "Say why it is rejected.", who=RV),
           st("rejects it, saying why", "post", G + "/{rec}/approval", RV,
              {"action": "reject", "comment": f"{t} no owner yet"}, shows="is rejected"),
           st("the record is Rejected", "get", G, AR, finds={"title": f"{t} data loss", "approval": "Rejected"}),
           st("the Architect gives it an owner", "put", G + "/{rec}", AR, {"owner": f"{t} owner"}, ok={200}),
           st("and sends it again", "post", G + "/{rec}/approval", AR, {"action": "send"}, shows="1 of 2"),
           st("the Stakeholder approves", "post", G + "/{rec}/approval", RV, {"action": "approve"}, shows="is approved"),
           st("the record is Approved, with its owner", "get", G, AR,
              finds={"title": f"{t} data loss", "approval": "Approved", "owner": f"{t} owner"}),
           st("its history keeps the rejection's reason", "get", G + "/{rec}/history", AR, shows=f"{t} no owner yet")],
       kept=kept_project)
    t = T("AS-138")
    sc("AS-138", "Project › Governance", "a dispensation accepted through the project's sign-off", "positive",
       "A dispensation in the project's log, with its fields and an end date: sent for approval it becomes Proposed; once "
       "both sign-off people approve it is Accepted (an ADR or a dispensation is accepted through the sign-off).",
       gov_project(t, 2) + [
           st("the Architect logs a dispensation", "post", G, AR,
              {"kind": "Dispensation", "title": f"{t} ledger waiver", "owner": f"{t} owner", "sponsor": f"{t} sponsor",
               "fields": disp_fields, "expires_on": soon}, save="rec"),
           st("and sends it for approval", "post", G + "/{rec}/approval", AR, {"action": "send"}, shows="2 of 2"),
           st("it is Proposed while it waits", "get", G, AR, finds={"title": f"{t} ledger waiver", "status": "Proposed"}),
           st("the Stakeholder approves", "post", G + "/{rec}/approval", RV, {"action": "approve"}, shows="1 of the 2"),
           st("the Architect approves", "post", G + "/{rec}/approval", AR, {"action": "approve"}, shows="is approved"),
           st("the dispensation is Accepted", "get", G, AR,
              finds={"title": f"{t} ledger waiver", "status": "Accepted", "approval": "Approved"})],
       kept=kept_project)
    t = T("AS-139")
    sc("AS-139", "Project › Governance", "who may do what: the Stakeholder only reads, someone with no role sees nothing, "
       "nothing is decided before it is asked", "negative",
       "In a project with sign-off people: the Stakeholder reads the log but may not log a record; someone with no role "
       "on the project may not read it; a record not sent for approval cannot be decided; a decision that is not approve "
       "or reject is refused; and a record sent twice is refused while it waits.",
       gov_project(t, 2) + [
           st("the Architect logs a risk", "post", G, AR, {"kind": "Risk", "title": f"{t} supplier"}, save="rec"),
           st("the Stakeholder reads the log", "get", G, RV, shows=f"{t} supplier"),
           no("the Stakeholder logs one", "post", G, RV, {"kind": "Risk", "title": f"{t} never"}),
           no("someone with no role reads the log", "get", G, NR),
           bad("the Stakeholder approves it before it is asked", "post", G + "/{rec}/approval", {"action": "approve"},
               "not waiting for approval", who=RV, status={409}),
           st("the Architect sends it for approval", "post", G + "/{rec}/approval", AR, {"action": "send"}, shows="2 of 2"),
           bad("and sends it again while it waits", "post", G + "/{rec}/approval", {"action": "send"},
               "already waiting for approval", who=AR, status={409}),
           bad("a decision that is not approve or reject", "post", G + "/{rec}/approval", {"action": "maybe"},
               "action is send, approve or reject", who=RV),
           gone("nothing refused was logged", G, f"{t} never", AR)],
       kept=kept_project)

    # ======================================================= the Project Manager (Release 19.7, D1247)
    t = T("AS-140")
    sc("AS-140", "Project › Plan, Tasks, Stakeholders", "the Project Manager runs the project: a task, a stakeholder, a "
       "milestone", "positive",
       "As the project's Project Manager (a role on the project only, no role on its models): the project page says they "
       "manage and plan it; a task added and moved to Done; a stakeholder added; a milestone added on the Project plan "
       "tab and read back. Then each taken out.",
       [st("the project page: may manage and plan, may not contribute content", "get", b, PM,
           has={"may_manage": True, "may_plan": True, "may_contribute": False}),
        st("add a task", "post", f"{b}/tasks", PM, {"title": f"{t} task", "notes_html": "<p>run by the manager</p>"}, save="task"),
        st("move it to Done", "put", f"{b}/tasks/{{task}}", PM, {"status": "Done"}, ok={200}),
        st("the list holds it Done", "get", f"{b}/tasks", PM, finds={"title": f"{t} task", "status": "Done"}),
        st("add a stakeholder", "post", f"{b}/stakeholders", PM, {"name": f"{t} claims office", "power": "High",
                                                                     "interest": "High"}, save="sh"),
        st("the matrix holds it", "get", f"{b}/stakeholders", PM, finds={"name": f"{t} claims office"}),
        st("add a milestone", "post", f"{b}/plan/milestones", PM, {"name": f"{t} go-live", "due_on": "2030-06-30"}, save="ms"),
        st("the Project plan tab holds it", "get", f"{b}/plan", PM, shows=f"{t} go-live")],
       [st("delete the task", "delete", f"{b}/tasks/{{task}}", SU, ok={200, 204}),
        st("take the stakeholder out", "delete", f"{b}/stakeholders/{{sh}}", SU, ok={200, 204}),
        st("take the milestone out", "delete", f"{b}/plan/milestones/{{ms}}", SU, ok={200, 204}),
        gone("the tasks no longer hold it", f"{b}/tasks", f"{t} task", SU)], needs=("project",))
    t = T("AS-141")
    sc("AS-141", "Project › People, Principles, Standards, Models", "the Project Manager may not change content or raise "
       "anyone's rights", "negative",
       "As the project's Project Manager: a principle and a standard (architecture content) are refused; an entity on "
       "the run's model is refused (no model role); making themselves Project Admin on the People step is refused with "
       "why. Nothing refused is saved.",
       [no("add a principle", "post", f"{b}/principles", PM, {"name": f"{t} never", "statement": "<p>x</p>"}),
        no("add a standard", "post", f"{b}/standards", PM, {"name": f"{t} never", "area": "Technology"}),
        no("add an entity to the run's model", "post", f"{M}/content/entities", PM,
           {"entity_type": "ApplicationComponent", "name": f"{t} never"}),
        bad("make themselves Project Admin", "put", f"{b}/people", {"members": [
            {"username": f"svc-self-test-{sid}-{PM}", "role": "project-admin"}]},
            "A Project Manager", who=PM, status={403}),
        gone("no principle was saved", b, f"{t} never", SU),
        gone("no standard was saved", f"{b}/standards", f"{t} never", SU)], needs=("project", "model"))
    # ======================================================= the EA capability kind of project (D1262)
    t = T("AS-142")
    ea_name = f"{t} EA capability"
    sc("AS-142", "Projects › Establish or evolve the EA capability", "its twelve key questions suggested, the home's "
       "warning, one accepted and one taken out", "positive",
       "New project › Establish or evolve the EA capability: the template offers twelve key questions (what the capability "
       "supports, its parts, the type of team, how success is measured...); the project is made with them as the wizard "
       "sends them, each with the suggestion's key; its page warns that twelve are not accepted; the type of team is "
       "answered and its acceptance recorded, and the warning holds it no more; the success measures question is taken "
       "out, and the warning names it removed. A warning only: nothing is blocked. The API has no delete for a project: "
       "it and its model are recorded as the run's test data and removed at the run's end.",
       [st("the template offers its key questions", "get", "/api/v1/projects/templates",
           shows="How will the EA team be organised: function-centric, strategy-centric or IT-centric?",
           finds={"key": "success-measures"}),
        st("the wizard lists the root metamodels: the ArchiMate 4 one", "get", "/api/v1/models", save="root",
           find={"kind": "template", "name": "ArchiMate 4*"}, optional=True),
        st("make the project from the template, with its questions", "post", "/api/v1/projects",
           body={"name": ea_name, "purpose": "strategy", "template": "ea-capability", "description": "made by an API scenario",
                 "models": [{"how": "created", "start": "empty", "from": "{root}", "name": f"{t} EA practice to be",
                             "role": "target", "home": True}], "members": [], "views": [], "items": [],
                 "key_questions": EA_QUESTIONS},
           ok={200, 201, 202}, save="ptask", save_at="task", timeout=600,
           until={"path": "/api/v1/tasks/{ptask}", "status": ["done"], "seconds": 600}),
        st("the projects list holds it", "get", "/api/v1/projects?test_data=1", save="proj", find={"name": ea_name},
           register="project"),
        st("its page warns: twelve not accepted, the type of team among them", "get", "/api/v1/projects/{proj}",
           has={"template_checks.total": 12}, finds={"key": "team-type", "state": "open"}, save="pmodel",
           find={"name": f"{t} EA practice to be"}, register="model"),
        st("its questions: the type of team one, known by its key", "get", "/api/v1/projects/{proj}/key-questions",
           save="kq", find={"template_key": "team-type"}),
        st("answer it", "post", "/api/v1/projects/{proj}/key-questions/{kq}/answer",
           # an answer points to what holds it (key_questions.answer: a document, a link or a view)
           body={"answer": "<p>Strategy-centric, reporting to the strategy office</p>",
                 "links": [{"url": "#/projects", "label": "the steering meeting's minutes"}]}, ok={200}),
        st("the warning says it waits for acceptance", "get", "/api/v1/projects/{proj}",
           finds={"key": "team-type", "state": "answered"}),
        st("record the CIO's acceptance", "post", "/api/v1/projects/{proj}/key-questions/{kq}/record",
           body={"by": f"{t} CIO", "decision": "accepted", "note": "agreed at the steering meeting"}, ok={200}),
        st("the warning holds it no more: eleven left", "get", "/api/v1/projects/{proj}",
           has={"template_checks.total": 12}, nofinds={"key": "team-type"}),
        st("the success measures question, known by its key", "get", "/api/v1/projects/{proj}/key-questions",
           save="kq2", find={"template_key": "success-measures"}),
        st("take it out", "delete", "/api/v1/projects/{proj}/key-questions/{kq2}", ok={200, 204}),
        st("the warning names it removed", "get", "/api/v1/projects/{proj}",
           finds={"key": "success-measures", "state": "removed"})],
       kept="the project and its model (no delete in the API; removed with the run's test data)")
    t = T("AS-143")
    sc("AS-143", "Project › Key questions", "a suggestion's key is only bookkeeping: trimmed, refused to the Stakeholder, "
       "no warning on a project of no such kind", "negative",
       "What can be abused (D1262): a key question sent with a made-up template_key of 80 characters keeps 60; the "
       "project's Stakeholder may not add one; the run's project, made from a template that suggests no questions, shows "
       "no warning.",
       [st("ask one with a made-up 80-character key", "post", f"{b}/key-questions", AR,
           {"question": f"{t} our own question", "template_key": "x" * 80}, save="kq"),
        st("it keeps 60 characters of it", "get", f"{b}/key-questions", AR, finds={"template_key": "x" * 60}),
        no("the Stakeholder adds one marked as suggested", "post", f"{b}/key-questions", RV,
           {"question": f"{t} never", "template_key": "team-type"}),
        gone("none was saved", f"{b}/key-questions", f"{t} never", AR),
        st("the project page warns about nothing", "get", b, AR, shows='"template_checks": null')],
       [st("remove it", "delete", f"{b}/key-questions/{{kq}}", SU, ok={200, 204}),
        gone("the key questions no longer hold it", f"{b}/key-questions", f"{t} our own question", AR)],
       needs=("project",))
    # ======================================================= architecture trade-offs (D1263)
    t = T("AS-144")
    TO = "/api/v1/projects/{proj}/tradeoffs"
    q144 = f"{t} where should claim documents live"
    crit = [{"id": "keep", "name": "Keeps documents 7 years", "weight": 5, "sources": [{"kind": "question", "ref": "{kq}"}]},
            {"id": "cost", "name": "Five-year cost", "weight": 4}]
    opts = [{"id": "a", "name": "Extend the current system", "scores": {"keep": 5, "cost": 3}, "pros": ["Approved by Legal"]},
            {"id": "b", "name": "Cloud document store", "scores": {"keep": 4, "cost": 4}, "cons": ["New skills"]},
            {"id": "c", "name": "The platform's own storage", "scores": {"keep": 3, "cost": 5},
             "links": [{"kind": "question", "ref": "{kq}", "effect": "satisfies"}]}]
    chosen = [{**opts[0], "selected": True, "taken_for": ["keep"], "part": "its retention rules"},
              {**opts[1], "selected": True, "taken_for": ["cost"]}, opts[2]]
    sc("AS-144", "Project › Architecture › Trade-offs", "a trade-off weighed, two options combined, what it meets, signed off "
       "by both sign-off people and locked", "positive",
       "D1263: the Architect makes a trade-off that answers a key question, with two weighted criteria and three options "
       "scored 1 to 5 (73/81/72 on the screens' example; here 37, 36 and 35 of 45); selects A for retention and B for cost "
       "(combined 41 of 45), and the key question, only option C's, shows not met; the comparison downloads as Excel; sent "
       "for sign-off it becomes an Architecture Decision Record in the Governance log; the Committer, not signing off, is "
       "refused; the Stakeholder and the Architect sign off, the record is Approved and the trade-off locked: changing or "
       "removing it is refused.",
       gov_project(t, 2) + [
           st("the Architect asks a key question", "post", "/api/v1/projects/{proj}/key-questions", AR,
              {"question": f"{t} where do claim documents live?"}, save="kq"),
           st("the trade-off may point to it", "get", TO + "/linkable", AR, shows=f"{t} where do claim documents live?"),
           st("make a trade-off that answers it", "post", TO, AR, {"question": q144, "phase": "C",
              "answers": [{"kind": "question", "ref": "{kq}"}]}, save="to", shows="TO-001"),
           st("its criteria and three options, scored", "put", TO + "/{to}", AR, {"criteria": crit, "options": opts},
              ok={200}, shows="saved"),
           st("weighed: each option's weighted score of 45", "get", TO + "/{to}", AR,
              has={"status": "weighed", "evaluation.max": 45}, shows=['"total": 37', '"total": 36', '"total": 35']),
           st("select A for retention and B for cost, and say why", "put", TO + "/{to}", AR,
              {"options": chosen, "why": f"{t} B is cheapest; A's rules are kept"}, ok={200}),
           st("what the selection meets: both criteria, 41 of 45; the key question not met", "get", TO + "/{to}", AR,
              has={"status": "decided", "evaluation.selection.score": 41, "evaluation.selection.criteria_counts.met": 2,
                   "evaluation.selection.item_counts.not met": 1}),
           st("the comparison as Excel", "get", TO + "/{to}/export", AR, shows="PK"),
           st("send it for sign-off", "post", TO + "/{to}/signoff", AR, {"action": "send", "note": f"{t} please"},
              ok={200}, shows=["TO-001", "2 of 2"]),
           st("waiting, its decision record in the Governance log", "get", TO + "/{to}", AR,
              has={"status": "waiting", "signoff.quorum": 2}),
           st("the Governance log holds it as an Architecture Decision Record", "get", "/api/v1/projects/{proj}/governance", AR,
              finds={"kind": "Architecture Decision Record", "approval": "Waiting for approval"}, shows=q144),
           st("the Stakeholder is asked, in their notifications", "get", "/api/v1/me/notifications", RV, shows=q144),
           bad("the Committer, not a sign-off person, signs off", "post", TO + "/{to}/signoff",
               {"action": "approve"}, "not one of its sign-off people", who=CO, status={403}),
           st("the Stakeholder signs off: one of the two", "post", TO + "/{to}/signoff", RV,
              {"action": "approve", "comment": f"{t} fine"}, ok={200}, shows="1 of the 2"),
           st("the Architect signs off", "post", TO + "/{to}/signoff", AR, {"action": "approve", "comment": f"{t} agreed"},
              ok={200}, shows="is approved"),
           st("signed off and locked", "get", TO + "/{to}", AR, has={"status": "signed_off", "locked": True}),
           st("the decision record is Approved", "get", "/api/v1/projects/{proj}/governance", AR,
              finds={"kind": "Architecture Decision Record", "approval": "Approved"}),
           bad("change it after sign-off", "put", TO + "/{to}", {"notes": f"{t} later"}, "it is locked", who=AR, status={409}),
           bad("remove it after sign-off", "delete", TO + "/{to}", None, "it is kept", who=AR, status={409}),
           st("the list shows it signed off", "get", TO, AR, finds={"ref": "TO-001", "status": "signed_off"})],
       kept=kept_project)
    t = T("AS-145")
    TB = f"{b}/tradeoffs"
    sc("AS-145", "Project › Architecture › Trade-offs", "wrong scores, links outside the project, the Stakeholder and a "
       "sign-off out of turn are refused; nothing changes", "negative",
       "What can be abused (D1263): a weight or score outside 1 to 5; a link to a principle or a requirement the project "
       "does not have (so no name outside it is read); an option scored on a criterion the trade-off does not have; a phase "
       "that is not one; sending with nothing selected; an action that is not one; approving when nothing waits; the "
       "Stakeholder making or changing one. Each refused with words a person reads, and the trade-off reads back unchanged.",
       [no("the Stakeholder makes a trade-off", "post", TB, RV, {"question": f"{t} never"}),
        gone("none was made", TB, f"{t} never", AR),
        bad("no question", "post", TB, {"question": " "}, "Write the architecture question", who=AR),
        st("the Architect makes one", "post", TB, AR, {"question": f"{t} single cloud or two?"}, save="to"),
        st("one criterion", "put", f"{TB}/{{to}}", AR, {"criteria": [{"id": "rto", "name": f"{t} back in 4 hours", "weight": 5}]},
           ok={200}),
        st("read it as it is", "get", f"{TB}/{{to}}", AR, save="before", save_whole=True),
        bad("a weight of 7", "put", f"{TB}/{{to}}", {"criteria": [{"name": "x", "weight": 7}]}, "from 1 to 5", who=AR),
        bad("a principle the project does not have", "put", f"{TB}/{{to}}",
            {"criteria": [{"name": "x", "sources": [{"kind": "principle", "ref": "999999999"}]}]}, "No such principle in this project", who=AR),
        bad("a requirement outside the project", "put", f"{TB}/{{to}}",
            {"criteria": [{"name": "x", "sources": [{"kind": "requirement", "ref": ZERO}]}]}, "No such requirement in this project", who=AR),
        bad("an option scored on a criterion it does not have", "put", f"{TB}/{{to}}",
            {"options": [{"name": "One cloud", "scores": {"nope": 3}}]}, "does not have", who=AR),
        bad("a score of 0", "put", f"{TB}/{{to}}", {"options": [{"name": "One cloud", "scores": {"rto": 0}}]}, "from 1 to 5", who=AR),
        bad("a phase that is not one", "put", f"{TB}/{{to}}", {"phase": "Z"}, "The ADM phase is one of", who=AR),
        bad("send it with nothing selected", "post", f"{TB}/{{to}}/signoff", {"action": "send"}, "select what is chosen first", who=AR),
        bad("an action that is not one", "post", f"{TB}/{{to}}/signoff", {"action": "bribe"}, "send, approve, reject or record", who=AR),
        bad("approve when nothing waits", "post", f"{TB}/{{to}}/signoff", {"action": "approve"}, "not waiting for sign-off",
            who=AR, status={409}),
        no("the Stakeholder changes it", "put", f"{TB}/{{to}}", RV, {"notes": f"{t} never"}),
        st("it reads back unchanged", "get", f"{TB}/{{to}}", AR, hides=f"{t} never", same_as="before"),
        st("no such trade-off", "get", f"{TB}/{ZERO}", AR, ok={404})],
       [st("remove it", "delete", f"{TB}/{{to}}", AR, ok={200, 204}, shows="removed"),
        gone("the list no longer holds it", TB, f"{t} single cloud or two?", AR)],
       needs=("project",))
    # ======================================================= XML exchange (Release 19.8, D1255)
    XF = "/api/v1/exchange-formats"
    ACME = {"xsd": "xml/acme-cmdb.xsd", "to_eax": "xml/acme-cmdb-to-eax.xsl", "from_eax": "xml/acme-cmdb-from-eax.xsl"}
    t = T("AS-146")
    sc("AS-146", "Models › Download, Upload › XML", "a model as EA Explorer's XML and as ArchiMate 4, another tool's file "
       "read, a custom format added, used both ways and removed", "positive",
       "Release 19.8 (D1255): the formats list the two built in; the run model downloads as EA Explorer's own XML "
       "(eax-model/1) and as the ArchiMate 4 exchange draft; a model of another tool in the draft is read (its elements "
       "and relationship); the Model Admin adds a custom format (an XSD and two XSLTs under the self-test's namespace), the "
       "model downloads in it, a file in it is read back by its namespace, its files read, and it is removed.",
       [st("the XML formats, the built-in two", "get", XF, AR, shows=['"eax"', '"archimate4-draft"']),
        st("the model as EA Explorer's own XML", "get", f"{M}/package?format=xml&xml_format=eax", AR,
           shows=["urn:eaexplorer:model:1", "<entities"]),
        st("the model as the ArchiMate 4 exchange draft", "get", f"{M}/package?format=xml&xml_format=archimate4-draft", AR,
           shows="urn:archimate4-exchange:draft-1"),
        st("another tool's ArchiMate 4 file is read", "post", "/api/v1/packages/analyse?wait=true", AR, ok={200, 201},
           data="xml/archimate4-model.xml", shows="Self-test data model from another tool"),
        st("a custom format left by a run that stopped is removed first", "delete", f"{XF}/selftest-acme", MA,
           ok={200, 204, 404}),
        st("the Model Admin adds a custom format", "post", XF, MA, ok={200, 201}, parts=ACME,
           form={"code": "selftest-acme", "name": f"{t} Acme CMDB", "description": "the self-test's own"},
           shows="urn:eax-selftest:acme-cmdb:1"),
        st("it is listed, not built in", "get", XF, AR, finds={"code": "selftest-acme", "builtin": False}),
        st("its XSD and XSLTs read back", "get", f"{XF}/selftest-acme", AR, shows=["targetNamespace", "xsl:stylesheet"]),
        st("the model downloads in it", "get", f"{M}/package?format=xml&xml_format=selftest-acme", AR,
           shows="urn:eax-selftest:acme-cmdb:1"),
        # the answer is the package's summary (its manifest, counts, checks and placements), never its entities' names:
        # it was asked for 'Self-test data CRM', an element's name (26 Dec 2026, full test, step 10; D1283). A 200 is
        # the namespace found: no other format reads urn:eax-selftest:acme-cmdb:1
        st("a file in it is read, known by its namespace", "post", "/api/v1/packages/analyse?wait=true", AR, ok={200, 201},
           data="xml/acme-cmdb-model.xml", shows="Self-test data model from another tool",
           has={"counts.entities": 2, "counts.relationships": 1, "errors": 0})],
       [st("remove the custom format", "delete", f"{XF}/selftest-acme", MA, ok={200, 204, 404}),
        gone("the formats no longer list it", XF, "selftest-acme", AR)],
       needs=("model",))
    t = T("AS-147")
    sc("AS-147", "Models › Download, Upload › XML", "a DOCTYPE, a format nobody has, a format added by someone who may not, "
       "a code or namespace taken, a built-in format removed: each refused", "negative",
       "What can be abused (D1255): an uploaded file with a DOCTYPE and entities (a billion laughs and a file entity: "
       "refused before it is read); a Report Viewer adding a format (only a Model Admin of any model or a Super Admin); a "
       "custom format taking a built-in code; a code that is not one; a built-in format removed; a format that does not "
       "exist asked for. The formats read back unchanged.",
       [bad("a file with a DOCTYPE and entities", "post", "/api/v1/packages/analyse?wait=true", None, "DOCTYPE or entities",
            who=AR) | {"data": "xml/doctype-entities.xml"},
        bad("a format nobody has", "get", f"{M}/package?format=xml&xml_format=nope-{t.lower()}", None, "There is no XML format",
            who=AR, status={404}),
        bad("the files of a format nobody has", "get", f"{XF}/nope-{t.lower()}", None, "", who=AR, status={404}),
        bad("a Report Viewer adds a format", "post", XF, None, "Only a Model Admin", who=RV, status={403})
        | {"parts": ACME, "form": {"code": "selftest-never", "name": f"{t} never"}},
        bad("a custom format with a built-in code", "post", XF, None, "already a format", who=MA, status={409})
        | {"parts": ACME, "form": {"code": "eax", "name": f"{t} never"}},
        bad("a code that is not one", "post", XF, None, "small letters, digits or dashes", who=MA)
        | {"parts": ACME, "form": {"code": "Bad Code!", "name": f"{t} never"}},
        bad("an XSD missing", "post", XF, None, "is missing", who=MA)
        | {"parts": {k: v for k, v in ACME.items() if k != "xsd"}, "form": {"code": "selftest-never", "name": f"{t} never"}},
        bad("remove a built-in format", "delete", f"{XF}/archimate4-draft", None, "comes with EA Explorer", who=MA, status={409}),
        st("the formats read back unchanged", "get", XF, AR, hides=["selftest-never", f"{t} never"],
           shows=['"eax"', '"archimate4-draft"'])],
       needs=("model",))
    reports_on_known_data(sc, T, sid)          # 19.6, batch 7 (D1267)
    reference_collections(sc, T)               # TOGAF and ArchiMate books, other material, as a zip or a folder (D1269)
    agile_and_scenario_planning(sc, T, b)      # sprints and scenario planning, positive and negative (D1345)
    return out


# ---------------------------------------------------------------- running them

# ---------------------------------------------------------------- 19.6, batch 7: reports proven on known data (D1267)
# Owner, 23 Dec 2026, 07:41: "Do rest of tests 19.6" (the plan of 15 Dec 2026: "report correctness on known data"). Each
# scenario makes a model of its own (from ArchiMate 4, its metamodel only, so it starts empty), puts in content whose
# answers are known, commits it, and checks what each report screen works out against those answers, exactly: the KPIs
# (eax.kpis), the model tree (eax.trees), a view (eax.views.render, list_views), the heat map (eax.drawn_views.heat_map),
# the value stream map and the roadmap (eax.views), and the report designer's preview over the report views (rpt.t_*,
# what Reports reads). Every expected number is worked out here from the content the scenario sent, from those modules'
# own rules (written beside each check). What can be abused here: nothing new; the negatives check that wrong input is
# refused with words a person reads and that someone with no role on the model is not shown it.
def _ent(what: str, key: str, etype: str, name: str, values: dict | None = None, parent: str | None = None,
         description: str = "") -> dict:
    body: dict = {"entity_type": etype, "name": name}
    if values:
        body["values"] = values
    if parent:
        body["parent"] = "{" + parent + "}"
    if description:
        body["description"] = description
    return st(what, "post", "/api/v1/models/{own}/content/entities", body=body, save=key)


def _rel(what: str, rtype: str, source: str, target: str, key: str = "") -> dict:
    kw = {"save": key} if key else {}
    return st(what, "post", "/api/v1/models/{own}/content/relationships",
              body={"relationship_type": rtype, "source": "{" + source + "}", "target": "{" + target + "}"}, **kw)


def _commit(t: str, why: str) -> dict:
    return st(f"commit it ({why})", "post", "/api/v1/models/{own}/changes/commit", body={"message": f"{t} {why}"},
              ok={200, 201})


# the KPIs' standard order (eax.kpis.STANDARD): with applications in the model every one of the nine is there, so each
# has its place in the answer's kpis; a Model Admin's own KPIs follow, by name
K_ENTITIES, K_BY_TYPE, K_TIME, K_LIFECYCLE, K_COST, K_QUALITY, K_ORPHANS, K_EOL, K_EOL_SOON = range(9)
KPIS = "/api/v1/models/{own}/kpis"
SCALE_LOW, SCALE_2, SCALE_MID, SCALE_4, SCALE_HIGH = "E57373", "F4A261", "90C2F0", "A8DBA8", "66BB6A"  # drawn_views.SCALE


def reference_collections(sc, T) -> None:
    """AS-173 to AS-176 (D1269): the Reference library's collections, each uploaded as a zip or a folder, folders kept;
    the books licensed and kept from AI unless allowed; what is not allowed refused. Each scenario works in a folder of
    its own and removes what it added."""
    RL, C = "/api/v1/reference-library", "/api/v1/reference-library/collections"

    def clean(f: str, *keys: str) -> list[dict]:
        return [*[st(f"remove {k}", "delete", f"{RL}/{{{k}}}", SU, ok={200, 204, 404}) for k in keys],
                st("remove its folders", "post", f"{RL}/folders", SU, {"path": f, "delete": True}, ok={200, 201, 404, 409}),
                gone("the library holds nothing of it", RL, f)]

    t = T("AS-173")
    f = f"{t}_library"
    sc("AS-173", "Reference library › ArchiMate books", "ArchiMate books as a zip: folders kept, licensed, not for AI, "
       "found by their text, the same zip again changes nothing", "positive",
       "A zip of two books in two folders (Specification, Guides) uploaded as ArchiMate books into a folder of the "
       "scenario's own: 2 added; each under its own sub-folder, tagged ArchiMate book and Licensed copy, its description "
       "saying NOT FOR AI USE; a word inside the specification finds it; the same zip again: 2 unchanged, none added.",
       [st("upload the ArchiMate books as a zip", "post", f"{C}/archimate", SU, ok={200, 201}, parts={"file": "reference/books.zip"},
           form={"folder": f}, has={"added": 2, "collection": "archimate"}, shows="The ArchiMate books are in"),
        # a zip keeps every folder it holds, its own top one too (reference_library.zip_files; only a folder upload drops
        # the chosen folder's own name): books.zip holds "Self-test data books/Specification/..."
        st("the specification is in its sub-folder", "get", f"{RL}?folder={quote(f + '/Self-test data books/Specification')}", AR,
           save="spec",
           find={"title": "Self-test data specification"}),
        st("tagged ArchiMate book and Licensed copy, and kept from AI", "get", f"{RL}/{{spec}}", AR,
           shows=["ArchiMate book", "Licensed copy", "NOT FOR AI USE"]),
        st("the guide is in its own", "get", f"{RL}?folder={quote(f + '/Self-test data books/Guides')}", AR, save="guide",
           find={"title": "Self-test data guide"}),
        st("a word inside the specification finds it", "get", f"{RL}?q=kingfisherwren", AR, shows="Self-test data specification"),
        st("the same zip again changes nothing", "post", f"{C}/archimate", SU, ok={200, 201}, parts={"file": "reference/books.zip"},
           form={"folder": f}, has={"added": 0, "unchanged": 2})],
       clean(f, "spec", "guide"))

    t = T("AS-174")
    f = f"{t}_library"
    sc("AS-174", "Reference library › TOGAF books", "TOGAF books as a folder, the licence allowing AI: the folder's own name "
       "dropped, its sub-folders kept", "positive",
       "A folder (Self-test data TOGAF, holding a notes file and a Part 1 sub-folder with a file) uploaded as TOGAF books "
       "with ai=true: 2 added; the notes at the scenario's folder (the chosen folder's own name is the collection's), the "
       "part under Part 1; tagged TOGAF book and Licensed copy, and not marked NOT FOR AI.",
       [st("upload the TOGAF books as a folder", "post", f"{C}/togaf", SU, ok={200, 201},
           folder=[("Self-test data TOGAF/Self-test data notes.md", "reference/folder-notes.md"),
                   ("Self-test data TOGAF/Part 1/Self-test data part one.md", "reference/folder-part.md")],
           form={"folder": f, "ai": "true"}, has={"added": 2, "collection": "togaf"}, shows="The TOGAF books are in"),
        st("the notes are at the folder's top", "get", f"{RL}?folder={quote(f)}", AR, save="notes",
           find={"title": "Self-test data notes"}),
        st("tagged TOGAF book and Licensed copy, not kept from AI", "get", f"{RL}/{{notes}}", AR,
           shows=["TOGAF book", "Licensed copy"], hides="NOT FOR AI"),
        st("the part is under Part 1", "get", f"{RL}?folder={quote(f + '/Part 1')}", AR, save="part",
           find={"title": "Self-test data part one"})],
       clean(f, "notes", "part"))

    t = T("AS-175")
    f = f"{t}_library"
    sc("AS-175", "Reference library › Other reference material", "other material as a folder, with a tag of its own: not "
       "marked licensed", "positive",
       "One file of a folder uploaded as other reference material tagged Regulation: 1 added, tagged Reference material and "
       "Regulation, neither Licensed copy nor NOT FOR AI.",
       [st("upload other material as a folder", "post", f"{C}/other", SU, ok={200, 201},
           # the chosen folder's own name is dropped (reference_library.folder_files): Regulations is a folder inside it
           folder=[("Self-test data other/Regulations/Self-test data notes.md", "reference/folder-notes.md")],
           form={"folder": f, "tags": "Regulation"}, has={"added": 1, "collection": "other"}),
        st("it is in the folder, under Regulations", "get", f"{RL}?folder={quote(f + '/Regulations')}", AR, save="note",
           find={"title": "Self-test data notes"}),
        st("it is tagged, and not licensed", "get", f"{RL}/{{note}}", AR, shows=["Reference material", "Regulation"],
           hides=["Licensed copy", "NOT FOR AI"])],
       clean(f, "note"))

    t = T("AS-176")
    f = f"{t}_library"
    sc("AS-176", "Reference library › collections", "an Architect uploading, a collection nobody has, a zip or a folder "
       "that climbs out, a folder's paths missing: each refused, nothing stored", "negative",
       "What can be abused (D1269): an Architect uploads books (only Super Admins); a collection that does not exist; a zip "
       "whose path climbs out of its folder; a folder whose path does (../); a folder's files sent without their paths. "
       "The library holds nothing of the scenario afterwards.",
       [bad("an Architect uploads ArchiMate books", "post", f"{C}/archimate", None, "", who=AR, status={403})
        | {"parts": {"file": "reference/books.zip"}, "form": {"folder": f}},
        bad("a collection nobody has", "post", f"{C}/secrets", None, "Upload to one of")
        | {"parts": {"file": "reference/books.zip"}, "form": {"folder": f}},
        bad("a zip whose path climbs out", "post", f"{C}/other", None, "leaves its folder")
        | {"parts": {"file": "reference/climbing.zip"}, "form": {"folder": f}},
        bad("a folder whose path climbs out", "post", f"{C}/other", None, "leaves it")
        | {"folder": [("Top/../../Self-test data notes.md", "reference/folder-notes.md")], "form": {"folder": f}},
        bad("a folder's files without their paths", "post", f"{C}/other", None, "needs its path")
        | {"parts": {"files": "reference/folder-notes.md"}, "form": {"folder": f}},
        gone("the library holds no folder of it", RL, f)],
       [st("remove its folder, if one was made", "post", f"{RL}/folders", SU, {"path": f, "delete": True}, ok={200, 201, 404, 409})])


def agile_and_scenario_planning(sc, T, b: str) -> None:
    """AS-177 to AS-180 (D1345; owner, 28 Dec 2026, 23:00: "Please write detailed test cases for these ... please always
    write UI and api test cases for anything new thats developed"): an Agile project's backlog, sprints and reviews
    (Sprints.jsx), and scenario planning (the person's AI over MCP; the Scenario planning tab reads it), each positive and
    negative. The Agile scenarios work in an Agile project of their own (the run's project is not one); the API has no
    delete for a project, so each is kept for the run's end. Scenario planning: AS-179 in a project of its own, through
    the MCP tools as an AI calls them, each change previewed and then confirmed; AS-180 in the run's project, which holds
    the run's finished study (sp_study.py), its draft thrown away in its clean-up. Dates are fixed (2030), so the
    catalogue's document stays in step from one day to the next."""
    from . import sp_study as SP

    def agile_project(t: str) -> list[dict]:
        name = f"{t} agile"
        return [
            st("the wizard lists the root metamodels: the ArchiMate 4 one", "get", "/api/v1/models", save="root",
               find={"kind": "template", "name": "ArchiMate 4*"}, optional=True),
            st("make the project from the Agile template, with its target model", "post", "/api/v1/projects",
               body={"name": name, "purpose": "project", "template": "agile", "description": "made by an API scenario",
                     "models": [{"how": "created", "start": "empty", "from": "{root}", "name": f"{t} agile target",
                                 "role": "target", "home": True}], "members": [], "views": [], "items": []},
               ok={200, 201, 202}, save="ptask", save_at="task", timeout=600,
               until={"path": "/api/v1/tasks/{ptask}", "status": ["done"], "seconds": 600}),
            st("the projects list holds it", "get", "/api/v1/projects?test_data=1", save="proj", find={"name": name},
               register="project"),
            st("its target model", "get", "/api/v1/projects/{proj}", shows=name, save="pmodel",
               find={"name": f"{t} agile target"}, register="model")]

    A = "/api/v1/projects/{proj}/agile"
    KEPT = "the project and its model (no delete in the API; removed with the run's test data)"

    # ------------------------------------------------ Agile: positive
    t = T("AS-177")
    one, two = f"{t} capability map", f"{t} data flows"
    sc("AS-177", "Project › Sprints", "an Agile project's backlog, two sprints planned and reviewed: one item accepted, "
       "one back to the backlog and taken out", "positive",
       "Sprints.jsx on an Agile project of its own (D858, D879): the backlog starts empty at the template's 14 days; two "
       "items added by title, the second given the higher priority and so listed first; the usual length set to 10 days "
       "and the backlog prioritised by risk; Sprint 1 planned with its goal, phases B and C, a named accepter and the first "
       "item, its dates moved, and reviewed with the demo and retrospective: the item accepted; Sprint 2 planned with the "
       "second item and reviewed with it not accepted: it goes back to the backlog, counted as returned once, and is "
       "taken out. Every change read back from the Sprints tab's own read.",
       agile_project(t) + [
           st("the Sprints tab: no sprint, an empty backlog, the template's 14 days", "get", A,
              has={"sprint_days": 14, "accepted": 0, "priority_rule": "value"}, shows=['"backlog": []', '"sprints": []']),
           st("add an item by its title", "post", f"{A}/backlog", body={"title": one, "priority": 5}, save="i1",
              save_from="added.0.id", has={"added.0.kind": "item", "added.0.status": "backlog"}),
           st("add a second", "post", f"{A}/backlog", body={"title": two, "priority": 3}, save="i2", save_from="added.0.id"),
           st("give the second the higher priority", "patch", A + "/backlog/{i2}", body={"priority": 9}, has={"priority": 9}),
           st("the backlog lists it first", "get", A, has={"backlog.0.id": "{i2}", "backlog.1.id": "{i1}"}),
           st("sprints usually 10 days", "put", f"{A}/sprint-length", body={"days": 10}, ok={200}),
           st("prioritised by risk", "put", f"{A}/priority-rule", body={"rule": "risk"}, ok={200}),
           st("both read back", "get", A, has={"sprint_days": 10, "priority_rule": "risk"}),
           st("plan Sprint 1: its goal, phases B and C, who accepts, the first item", "post", f"{A}/sprints",
              body={"goal": f"{t} the capability map agreed", "phases": ["B", "C"], "accepter": f"{t} product owner",
                    "items": ["{i1}"], "starts_on": "2030-01-07", "ends_on": "2030-01-16"},
              save="s1", has={"seq": 1, "status": "open", "phases": ["B", "C"], "accepter": f"{t} product owner"},
              shows="Sprint 1 planned: 1 item(s), phases B, C"),
           st("its own dates moved while it is open", "patch", A + "/sprints/{s1}",
              body={"starts_on": "2030-01-07", "ends_on": "2030-01-18"}, has={"ends_on": "2030-01-18"}),
           st("the tab shows it open with the item, and the backlog without it", "get", A,
              finds={"id": "{s1}", "status": "open"}, has={"backlog.0.id": "{i2}"}, nofinds={"id": "{i1}", "status": "backlog"}),
           st("review it: the demo, the item accepted, the retrospective", "post", A + "/sprints/{s1}/review",
              body={"decisions": {"{i1}": {"accepted": True, "note": "agreed by the board"}}, "demo": f"{t} map shown",
                    "retrospective": f"{t} smaller items next time", "note": f"{t} done"},
              has={"status": "reviewed", "demo_note": f"{t} map shown", "retrospective": f"{t} smaller items next time"},
              shows="1 accepted, 0 back to the backlog"),
           st("one accepted; the sprint reviewed with its decision", "get", A,
              has={"accepted": 1}, finds={"id": "{i1}", "accepted": True, "decision_note": "agreed by the board"}),
           st("plan Sprint 2 with the second item", "post", f"{A}/sprints",
              body={"goal": f"{t} the data flows drawn", "phases": ["C"], "accepter": f"{t} product owner",
                    "items": ["{i2}"], "starts_on": "2030-01-21", "ends_on": "2030-01-30"}, save="s2", has={"seq": 2}),
           st("review it: the item not accepted", "post", A + "/sprints/{s2}/review",
              body={"decisions": {"{i2}": False}, "note": f"{t} not finished"}, shows="0 accepted, 1 back to the backlog"),
           st("it is back in the backlog, returned once", "get", A,
              has={"backlog.0.id": "{i2}", "backlog.0.returned": 1, "backlog.0.status": "backlog", "accepted": 1}),
           st("take it out of the backlog", "delete", A + "/backlog/{i2}", ok={200, 204}),
           st("the backlog is empty; both sprints are kept, reviewed", "get", A,
              shows='"backlog": []', finds={"id": "{s2}", "status": "reviewed"})],
       kept=KEPT)

    # ------------------------------------------------ Agile: negative
    t = T("AS-178")
    item = f"{t} the only item"
    good = {"goal": f"{t} goal", "phases": ["B"], "accepter": f"{t} product owner", "items": ["{i1}"],
            "starts_on": "2030-02-04", "ends_on": "2030-02-13"}
    sc("AS-178", "Project › Sprints", "a backlog and sprints sent wrong, out of turn or by someone not on the project: "
       "each refused in words, nothing changed", "negative",
       "Sprints.jsx's calls sent wrong on an Agile project of its own: nothing to add, a requirement or a deliverable that "
       "is not there, an item that is not there, a sprint length of 0 days or in words, an unknown way to prioritise; a "
       "sprint with no goal, no phases, no accepter, no items, ending before it starts or picking an item not in the "
       "backlog; a second sprint while one is open; an item taken out while a sprint has it; a review that decides "
       "nothing, a second review, and dates moved after it; and someone with no role on the project planning a sprint. "
       "Read back at the end: one sprint, reviewed, one item accepted.",
       agile_project(t) + [
           bad("nothing to add", "post", f"{A}/backlog", {}, "Choose what to add"),
           bad("a requirement that is not in the project's models", "post", f"{A}/backlog", {"entities": [ZERO]},
               "is not a requirement, epic or feature"),
           bad("a deliverable that is not there", "post", f"{A}/backlog", {"item": 999999999}, "No such deliverable",
               status={404}),
           bad("the priority of an item that is not there", "patch", f"{A}/backlog/{ZERO}", {"priority": 1},
               "No such backlog item", status={404}),
           bad("a sprint of 0 days", "put", f"{A}/sprint-length", {"days": 0}, "A sprint is 1 to 90 days long"),
           bad("a sprint length in words", "put", f"{A}/sprint-length", {"days": "two weeks"}, "a whole number of days"),
           bad("an unknown way to prioritise", "put", f"{A}/priority-rule", {"rule": "loudest"}, "Prioritise by one of"),
           st("add the one item", "post", f"{A}/backlog", body={"title": item}, save="i1", save_from="added.0.id"),
           bad("a sprint with no goal", "post", f"{A}/sprints", {**good, "goal": ""}, "Give the sprint its goal"),
           bad("a sprint with no ADM phases", "post", f"{A}/sprints", {**good, "phases": []}, "Agree the ADM phases"),
           bad("a sprint nobody accepts", "post", f"{A}/sprints", {**good, "accepter": ""}, "Name who accepts"),
           bad("a sprint with no items", "post", f"{A}/sprints", {**good, "items": []}, "Pick at least one backlog item"),
           bad("a sprint that ends before it starts", "post", f"{A}/sprints", {**good, "ends_on": "2030-02-01"},
               "ends on or after the day it starts"),
           bad("a sprint picking an item not in the backlog", "post", f"{A}/sprints", {**good, "items": [ZERO]},
               "not waiting in the backlog"),
           no("someone with no role on the project plans a sprint", "post", f"{A}/sprints", NR, good),
           st("nothing was planned: no sprint", "get", A, shows='"sprints": []', has={"backlog.0.id": "{i1}"}),
           st("plan the sprint properly", "post", f"{A}/sprints", body=good, save="s1", has={"seq": 1}),
           bad("a second sprint while it is open", "post", f"{A}/sprints", {**good, "items": []},
               "A sprint is still open", status={409}),
           bad("take its item out of the backlog while the sprint has it", "delete", A + "/backlog/{i1}", None,
               "an item in a sprint stays until the review", status={404}),
           bad("a review that decides nothing", "post", A + "/sprints/{s1}/review", {"decisions": {}},
               "Decide every item of the sprint"),
           st("the review", "post", A + "/sprints/{s1}/review", body={"decisions": {"{i1}": True}}, has={"status": "reviewed"}),
           bad("a second review", "post", A + "/sprints/{s1}/review", {"decisions": {"{i1}": False}}, "was reviewed already",
               status={409}),
           bad("its dates moved after the review", "patch", A + "/sprints/{s1}", {"ends_on": "2030-03-01"},
               "A reviewed sprint keeps its dates", status={409}),
           st("read back: one sprint, reviewed, its item accepted; nothing else changed", "get", A,
              has={"accepted": 1, "sprints.0.id": "{s1}", "sprints.0.status": "reviewed", "sprints.0.ends_on": "2030-02-13",
                   "sprint_days": 14, "priority_rule": "value"}, shows='"backlog": []')],
       kept=KEPT)

    # ------------------------------------------------ scenario planning: positive, through MCP
    t = T("AS-179")
    pname, q = f"{t} planning", f"{t} where should the claims platform run?"
    P = "{proj}"
    sc("AS-179", "Project › Scenario planning", "a study made with the AI through MCP, part by part, previewed and "
       "confirmed: worked out, finished, shown on the tab, a signpost marked", "positive",
       "The scenario planning wizard as the person's AI runs it over MCP (mcp_scenario_planning.py, D857), in a project of "
       "its own: the templates read; version 1 started on the single-uncertainty template; the driving force, the "
       "uncertainty, two futures, a signpost, two players and their price war, two options and their four scores saved, "
       "each previewed and then confirmed; the working read (nothing still needed; Buy the most robust; each player's "
       "dominant option); finished with Buy recommended; the Scenario planning tab's read shows version 1 finished with "
       "every part and its working, and the signpost due; the signpost marked seen, and the tab shows the mark.",
       [st("the wizard lists the root metamodels: the ArchiMate 4 one", "get", "/api/v1/models", save="root",
           find={"kind": "template", "name": "ArchiMate 4*"}, optional=True),
        st("make the project", "post", "/api/v1/projects",
           body={"name": pname, "purpose": "strategy", "description": "made by an API scenario",
                 "models": [{"how": "created", "start": "empty", "from": "{root}", "name": f"{t} planning model",
                             "role": "current", "home": True}], "members": [], "views": [], "items": []},
           ok={200, 201, 202}, save="ptask", save_at="task", timeout=600,
           until={"path": "/api/v1/tasks/{ptask}", "status": ["done"], "seconds": 600}),
        st("the projects list holds it", "get", "/api/v1/projects?test_data=1", save="proj", find={"name": pname},
           register="project"),
        st("its model", "get", "/api/v1/projects/{proj}", save="pmodel", find={"name": f"{t} planning model"},
           register="model"),
        mc("the templates", "sp_templates", {}, shows=["single", "One uncertainty, low to high"]),
        st("the tab before: no study yet", "get", "/api/v1/projects/{proj}/scenario-planning",
           shows=['"latest": null', '"draft": null', '"versions": []']),
        mc("start version 1 (previewed, then confirmed)", "sp_start", {"project": P, "question": q, "template": "single"},
           confirm=True, has={"version": 1, "status": "draft"}),
        *[mc(f"save the {part} (previewed, then confirmed)", "sp_save", {"project": P, "part": part, "items": items},
             confirm=True, has={"saved": part, "count": len(items)}) for part, items in SP.PARTS],
        mc("the working: nothing still needed", "sp_work_out", {"project": P},
           has={"status": "draft", "still_needed": []}, shows=[SP.ROBUST, SP.DOMINANT]),
        mc("finish it, Buy recommended (previewed, then confirmed)", "sp_finish",
           {"project": P, "recommendation": SP.RECOMMENDATION, "recommended": SP.BUY}, confirm=True,
           has={"version": 1, "status": "done"}),
        st("the tab: version 1 finished with every part, its working and the signpost due", "get",
           "/api/v1/projects/{proj}/scenario-planning",
           has={"latest.version": 1, "latest.status": "done", "latest.recommended": SP.BUY, "latest.template": "single",
                "signposts_due": 1, "draft": None},
           shows=[q, SP.CHEAP, SP.DEAR, SP.SIGN, SP.GAME, SP.ROBUST, SP.DOMINANT]),
        st("version 1 read on its own", "get", "/api/v1/projects/{proj}/scenario-planning/1",
           has={"version": 1, "status": "done", "signposts.0.ref": "SP-1"}),
        mc("mark the signpost seen (previewed, then confirmed)", "sp_mark_signposts",
           {"project": P, "marks": [{"signpost": "SP-1", "seen": True, "note": f"{t} prices cut"}]}, confirm=True,
           has={"marked": 1, "seen": ["SP-1"]}),
        st("the tab shows the mark, and nothing is due", "get", "/api/v1/projects/{proj}/scenario-planning",
           has={"signposts_due": 0}, shows=f"{t} prices cut")],
       kept=KEPT)

    # ------------------------------------------------ scenario planning: negative, through MCP, in the run's project
    t = T("AS-180")
    R = b.rsplit("/", 1)[1]                    # the run's project, as the MCP tools take it
    sc("AS-180", "Project › Scenario planning", "a study sent wrong, out of turn or by someone who may not: each refused "
       "in words, nothing saved, the draft thrown away", "negative",
       "The MCP tools sent wrong in the run's project (it holds the run's finished study, sp_study.py): a part saved and a "
       "study finished with no draft open; a signpost that is not one marked; a study with no question or an unknown "
       "template; then a draft started, and a second one refused while it is open; a part that is not one; a future placed "
       "on an uncertainty not saved; a signpost for a future not saved; a score for an option not saved; finishing while "
       "the template still needs its parts; and the Stakeholder starting one. The tab still shows the run's finished "
       "study, untouched; the draft is thrown away in the clean-up.",
       [mbad("save a part with no draft open", "sp_save", {"project": R, "part": "forces", "items": []}, "No draft study is open",
             confirm=True),
        mbad("finish with no draft open", "sp_finish", {"project": R, "recommendation": "x"}, "No draft study is open",
             confirm=True),
        mbad("mark a signpost that is not one", "sp_mark_signposts", {"project": R, "marks": [{"signpost": "SP-99", "seen": True}]},
             "is not one of the signposts", confirm=True),
        mbad("mark one with seen in words", "sp_mark_signposts", {"project": R, "marks": [{"signpost": "SP-1", "seen": "yes"}]},
             "seen is true or false", confirm=True),
        mbad("a study with no question", "sp_start", {"project": R, "question": "", "template": "single"},
             "Say what question the study answers"),
        mbad("an unknown template", "sp_start", {"project": R, "question": f"{t} q", "template": "crystal-ball"},
             "A template is one of"),
        mbad("the Stakeholder starts one (they may only read the project)", "sp_start", {"project": R, "question": f"{t} never", "template": "single"},
             "", who=RV),
        mc("start a draft (previewed, then confirmed)", "sp_start", {"project": R, "question": f"{t} q", "template": "single"},
           confirm=True, has={"status": "draft"}),
        mbad("a second draft while it is open", "sp_start", {"project": R, "question": f"{t} again", "template": "single"},
             "A draft study is open"),
        mbad("a part that is not one", "sp_save", {"project": R, "part": "omens", "items": []}, "A part is one of"),
        mbad("a future on an uncertainty not saved", "sp_save",
             {"project": R, "part": "futures", "items": [{"name": "Somewhere", "positions": {"Weather": "low"}}]},
             "which is not one of the uncertainties saved"),
        mbad("a signpost for a future not saved", "sp_save",
             {"project": R, "part": "signposts", "items": [{"future": "Nowhere", "sign": "x"}]},
             "belongs to one of the futures saved"),
        mbad("a score for an option not saved", "sp_save",
             {"project": R, "part": "scores", "items": [{"option": "Nothing", "future": "Nowhere", "value": 1}]},
             "is for one of the options saved"),
        mbad("a force of an unknown kind", "sp_save",
             {"project": R, "part": "forces", "items": [{"name": "x", "kind": "magic", "impact": 3, "uncertainty": 3}]},
             "A force's kind is one of"),
        mbad("finish while the template still needs its parts", "sp_finish",
             {"project": R, "recommendation": "x"}, "The study still needs", confirm=True),
        st("the tab: the run's study still shown, the draft holding nothing", "get", f"{b}/scenario-planning",
           has={"latest.question": SP.QUESTION, "latest.status": "done", "draft.question": f"{t} q",
                "draft.forces": [], "draft.futures": []}, hides=f"{t} never")],
       [mc("throw the draft away (previewed, then confirmed)", "sp_discard", {"project": R}, confirm=True, ok={200, 400}),
        st("no draft is left", "get", f"{b}/scenario-planning", has={"draft": None})],
       needs=("project",))


def reports_on_known_data(sc, T, sid: str) -> None:
    """Batch 7 (AS-148 to AS-172): the report screens' answers on content whose answers are known."""
    import datetime as _dt
    soon = (_dt.date.today() + _dt.timedelta(days=10)).isoformat()   # within twelve months (doc_markdown shows it as such)

    # ------------------------------------------------ the KPIs
    t = T("AS-148")
    setup, clean = own_model(t)
    sc("AS-148", "Model › KPIs on known data", "the KPIs count what is there: entities, by type, and the orphans",
       "positive",
       "Seven entities committed: three applications, two nodes, a capability with a child capability; one Association "
       "between two applications. The KPIs now: 7 entities; by type Application Component 3, then Capability 2 and Node 2 "
       "(most first, then by name); orphans 3 (the third application and both nodes: no relationship, no parent, no "
       "children; a capability with a child, and the child, are not orphans).",
       setup + [
           _ent("an application", "a1", "ApplicationComponent", f"{t} portal"),
           _ent("a second application", "a2", "ApplicationComponent", f"{t} ledger"),
           _ent("a third application, on its own", "a3", "ApplicationComponent", f"{t} archive"),
           _ent("a node", "n1", "Node", f"{t} server one"),
           _ent("a second node", "n2", "Node", f"{t} server two"),
           _ent("a capability", "c1", "Capability", f"{t} claims"),
           _ent("its child capability", "c2", "Capability", f"{t} claims intake", parent="c1"),
           _rel("relate the first two applications", "Association", "a1", "a2"),
           _commit(t, "the known content"),
           st("the KPIs: 7 entities", "get", KPIS,
              has={f"kpis.{K_ENTITIES}.code": "entities", f"kpis.{K_ENTITIES}.dimensions.0.now": 7}),
           st("by type: Application Component 3 first, then Capability 2 and Node 2", "get", KPIS,
              has={f"kpis.{K_BY_TYPE}.code": "entities_by_type",
                   f"kpis.{K_BY_TYPE}.dimensions.0.dimension": "Application Component",
                   f"kpis.{K_BY_TYPE}.dimensions.0.now": 3,
                   f"kpis.{K_BY_TYPE}.dimensions.1.dimension": "Capability", f"kpis.{K_BY_TYPE}.dimensions.1.now": 2,
                   f"kpis.{K_BY_TYPE}.dimensions.2.dimension": "Node", f"kpis.{K_BY_TYPE}.dimensions.2.now": 2}),
           st("orphans: 3", "get", KPIS,
              has={f"kpis.{K_ORPHANS}.code": "orphans", f"kpis.{K_ORPHANS}.dimensions.0.now": 3})],
       clean)

    t = T("AS-149")
    setup, clean = own_model(t)
    sc("AS-149", "Model › KPIs on known data", "applications grouped by TIME and by lifecycle, an empty value as Not set",
       "positive",
       "Four applications: Invest and Production, Invest and Production, Tolerate and Retired, and one with neither. "
       "Applications by TIME: Invest 2, then Not set 1 and Tolerate 1 (most first, then by name); by lifecycle: "
       "Production 2, then Not set 1 and Retired 1.",
       setup + [
           _ent("an application: Invest, Production", "a1", "ApplicationComponent", f"{t} portal",
                {"TimeClassification": "Invest", "Lifecycle": "Production"}),
           _ent("a second: Invest, Production", "a2", "ApplicationComponent", f"{t} ledger",
                {"TimeClassification": "Invest", "Lifecycle": "Production"}),
           _ent("a third: Tolerate, Retired", "a3", "ApplicationComponent", f"{t} archive",
                {"TimeClassification": "Tolerate", "Lifecycle": "Retired"}),
           _ent("a fourth with neither", "a4", "ApplicationComponent", f"{t} new idea"),
           _commit(t, "the known content"),
           st("by TIME: Invest 2, Not set 1, Tolerate 1", "get", KPIS,
              has={f"kpis.{K_TIME}.code": "applications_by_time",
                   f"kpis.{K_TIME}.dimensions.0.dimension": "Invest", f"kpis.{K_TIME}.dimensions.0.now": 2,
                   f"kpis.{K_TIME}.dimensions.1.dimension": "Not set", f"kpis.{K_TIME}.dimensions.1.now": 1,
                   f"kpis.{K_TIME}.dimensions.2.dimension": "Tolerate", f"kpis.{K_TIME}.dimensions.2.now": 1}),
           st("by lifecycle: Production 2, Not set 1, Retired 1", "get", KPIS,
              has={f"kpis.{K_LIFECYCLE}.code": "applications_by_lifecycle",
                   f"kpis.{K_LIFECYCLE}.dimensions.0.dimension": "Production", f"kpis.{K_LIFECYCLE}.dimensions.0.now": 2,
                   f"kpis.{K_LIFECYCLE}.dimensions.1.dimension": "Not set", f"kpis.{K_LIFECYCLE}.dimensions.1.now": 1,
                   f"kpis.{K_LIFECYCLE}.dimensions.2.dimension": "Retired", f"kpis.{K_LIFECYCLE}.dimensions.2.now": 1})],
       clean)

    t = T("AS-150")
    setup, clean = own_model(t)
    sc("AS-150", "Model › KPIs on known data", "the annual cost added up, and technology past or near its end of life",
       "positive",
       "Annual costs of 1000 and 2500.5 (applications) and 300 (a node): total 3800.5. Three nodes retiring in 2020 (past), "
       "in ten days (within twelve months) and in 2099 (neither); an application retiring in 2020 is not technology and "
       "is not counted: past end of life 1, reaching it within twelve months 1.",
       setup + [
           _ent("an application costing 1000", "a1", "ApplicationComponent", f"{t} portal", {"AnnualCost": 1000}),
           _ent("an application costing 2500.5, retired in 2020", "a2", "ApplicationComponent", f"{t} ledger",
                {"AnnualCost": 2500.5, "RetirementDate": "2020-01-01"}),
           _ent("a node costing 300, retired in 2020", "n1", "Node", f"{t} old server",
                {"AnnualCost": 300, "RetirementDate": "2020-01-01"}),
           _ent("a node retiring in ten days", "n2", "Node", f"{t} ageing server", {"RetirementDate": soon}),
           _ent("a node retiring in 2099", "n3", "Node", f"{t} new server", {"RetirementDate": "2099-01-01"}),
           _commit(t, "the known content"),
           st("total annual cost 3800.5", "get", KPIS,
              has={f"kpis.{K_COST}.code": "total_cost", f"kpis.{K_COST}.dimensions.0.now": 3800.5}),
           st("technology past end of life 1", "get", KPIS,
              has={f"kpis.{K_EOL}.code": "eol_technology", f"kpis.{K_EOL}.dimensions.0.now": 1}),
           st("technology reaching it within twelve months 1", "get", KPIS,
              has={f"kpis.{K_EOL_SOON}.code": "eol_technology_soon", f"kpis.{K_EOL_SOON}.dimensions.0.now": 1}),
           st("the data quality score is empty: never measured", "get", KPIS,
              has={f"kpis.{K_QUALITY}.code": "quality_score", f"kpis.{K_QUALITY}.dimensions.0.now": None})],
       clean)

    t = T("AS-151")
    setup, clean = own_model(t)
    own_kpi = "/api/v1/models/{own}/kpis/definitions"
    sc("AS-151", "Model › KPIs on known data", "a Model Admin's own KPIs: a count with a filter and a sum with a filter",
       "positive",
       "Three applications: Production and Invest costing 1000, Production and Invest costing 2500.5, Retired and "
       "Tolerate costing 300. Own KPIs (by name, after the nine standard ones): a count of applications in Production 2; "
       "the annual cost of those to Invest in 3500.5; a count of those costing more than 900 2.",
       setup + [
           _ent("an application", "a1", "ApplicationComponent", f"{t} portal",
                {"Lifecycle": "Production", "TimeClassification": "Invest", "AnnualCost": 1000}),
           _ent("a second application", "a2", "ApplicationComponent", f"{t} ledger",
                {"Lifecycle": "Production", "TimeClassification": "Invest", "AnnualCost": 2500.5}),
           _ent("a third application", "a3", "ApplicationComponent", f"{t} archive",
                {"Lifecycle": "Retired", "TimeClassification": "Tolerate", "AnnualCost": 300}),
           _commit(t, "the known content"),
           st("a KPI: applications in Production", "post", own_kpi,
              body={"name": f"{t} a in production", "kind": "count", "entity_type_code": "ApplicationComponent",
                    "filter_attribute": "Lifecycle", "filter_op": "equals", "filter_value": "Production"}, save="k1"),
           st("a KPI: the cost of those to Invest in", "post", own_kpi,
              body={"name": f"{t} b invest cost", "kind": "sum", "entity_type_code": "ApplicationComponent",
                    "attribute_code": "AnnualCost", "filter_attribute": "TimeClassification", "filter_op": "equals",
                    "filter_value": "Invest"}, save="k2"),
           st("a KPI: those costing more than 900", "post", own_kpi,
              body={"name": f"{t} c dear", "kind": "count", "entity_type_code": "ApplicationComponent",
                    "filter_attribute": "AnnualCost", "filter_op": "more-than", "filter_value": "900"}, save="k3"),
           st("in Production 2, Invest cost 3500.5, dear 2", "get", KPIS,
              has={"kpis.9.name": f"{t} a in production", "kpis.9.dimensions.0.now": 2,
                   "kpis.10.name": f"{t} b invest cost", "kpis.10.dimensions.0.now": 3500.5,
                   "kpis.11.name": f"{t} c dear", "kpis.11.dimensions.0.now": 2})],
       [st("stop keeping the first", "post", own_kpi + "/{k1}/delete", ok={200}),
        st("stop keeping the second", "post", own_kpi + "/{k2}/delete", ok={200}),
        st("stop keeping the third", "post", own_kpi + "/{k3}/delete", ok={200})] + clean)

    t = T("AS-152")
    setup, clean = own_model(t)
    sc("AS-152", "Model › KPIs on known data", "an own KPI that cannot be worked out is refused: nothing kept", "negative",
       "Model › KPIs › Add: a sum over a text attribute, a filter on an attribute the type has not got, a filter with no "
       "value, a comparison that is not one, and someone with no role on the model.",
       setup + [
           _ent("an application", "a1", "ApplicationComponent", f"{t} portal"),
           _commit(t, "one application"),
           bad("a sum over a text attribute", "post", own_kpi,
               {"name": f"{t} never", "kind": "sum", "entity_type_code": "ApplicationComponent", "attribute_code": "Owner"},
               "A sum adds up a number attribute of Application Component"),
           bad("a filter on an attribute applications have not got", "post", own_kpi,
               {"name": f"{t} never", "kind": "count", "entity_type_code": "ApplicationComponent",
                "filter_attribute": "CapabilityLevel", "filter_op": "equals", "filter_value": "1"},
               "Choose the attribute of Application Component to filter on."),
           bad("a filter with no value", "post", own_kpi,
               {"name": f"{t} never", "kind": "count", "entity_type_code": "ApplicationComponent",
                "filter_attribute": "Lifecycle", "filter_op": "equals"}, "Give the value the filter compares with."),
           bad("a comparison that is not one", "post", own_kpi,
               {"name": f"{t} never", "kind": "count", "entity_type_code": "ApplicationComponent",
                "filter_attribute": "Lifecycle", "filter_op": "about", "filter_value": "Production"},
               "Choose how the filter compares."),
           no("someone with no role adds one", "post", own_kpi, NR,
              {"name": f"{t} never", "kind": "count", "entity_type_code": "ApplicationComponent"}),
           gone("the KPIs hold none of them", KPIS, f"{t} never")],
       clean)

    t = T("AS-153")
    setup, clean = own_model(t)
    sc("AS-153", "Model › KPIs on known data", "only committed content is counted, by the KPIs and by the reports",
       "positive",
       "One application committed: 1 entity, and the report designer's preview over Reports' own views counts 1. A second "
       "application saved but not committed: still 1 and 1 (the reports and the KPIs read committed content only). Once it "
       "is committed: 2 and 2.",
       setup + [
           _ent("an application", "a1", "ApplicationComponent", f"{t} portal"),
           _commit(t, "the first"),
           st("the designer offers applications", "get", "/api/v1/models/{own}/report-designer", save="rdtype",
              find={"code": "ApplicationComponent", "has_view": True}, find_key="code"),
           st("the KPIs: 1 entity", "get", KPIS, has={f"kpis.{K_ENTITIES}.dimensions.0.now": 1}),
           st("the preview counts 1", "post", "/api/v1/models/{own}/report-designs/preview",
              body={"spec": {"entity_type": "{rdtype}", "columns": ["name"]}}, ok={200}, has={"count": 1}),
           _ent("a second application, not committed", "a2", "ApplicationComponent", f"{t} ledger"),
           st("the KPIs: still 1", "get", KPIS, has={f"kpis.{K_ENTITIES}.dimensions.0.now": 1}),
           st("the preview: still 1, without it", "post", "/api/v1/models/{own}/report-designs/preview",
              body={"spec": {"entity_type": "{rdtype}", "columns": ["name"]}}, ok={200}, has={"count": 1},
              hides=f"{t} ledger"),
           _commit(t, "the second"),
           st("the KPIs: 2", "get", KPIS, has={f"kpis.{K_ENTITIES}.dimensions.0.now": 2}),
           st("the preview: 2, with it", "post", "/api/v1/models/{own}/report-designs/preview",
              body={"spec": {"entity_type": "{rdtype}", "columns": ["name"]}}, ok={200}, has={"count": 2},
              shows=f"{t} ledger")],
       clean)

    # ------------------------------------------------ the model tree
    t = T("AS-154")
    setup, clean = own_model(t)
    sc("AS-154", "Model › Tree on known data", "the tree counts each type's entities and lists them by name", "positive",
       "Three applications saved as c hub, a ledger, b portal, and one node. The tree's types: Application Component 3, "
       "Node 1, Capability 0. The applications' page: 3, by name (a ledger, b portal, c hub); filtered by 'hub': 1.",
       setup + [
           _ent("an application", "a1", "ApplicationComponent", f"{t} c hub"),
           _ent("a second application", "a2", "ApplicationComponent", f"{t} a ledger"),
           _ent("a third application", "a3", "ApplicationComponent", f"{t} b portal"),
           _ent("a node", "n1", "Node", f"{t} server"),
           _commit(t, "the known content"),
           st("the types: Application Component 3", "get", "/api/v1/models/{own}/tree/types",
              finds={"code": "ApplicationComponent", "entities": 3}),
           st("the types: Node 1", "get", "/api/v1/models/{own}/tree/types", finds={"code": "Node", "entities": 1}),
           st("the types: Capability 0", "get", "/api/v1/models/{own}/tree/types",
              finds={"code": "Capability", "entities": 0}),
           st("the applications' page: 3, by name", "get", "/api/v1/models/{own}/tree/types/ApplicationComponent",
              has={"total": 3, "entities.0.name": f"{t} a ledger", "entities.1.name": f"{t} b portal",
                   "entities.2.name": f"{t} c hub"}),
           st("filtered by 'hub': 1", "get", "/api/v1/models/{own}/tree/types/ApplicationComponent?q=hub",
              has={"total": 1, "entities.0.name": f"{t} c hub"})],
       clean)

    t = T("AS-155")
    setup, clean = own_model(t)
    sc("AS-155", "Model › Tree on known data", "an entity in the tree: its description, what it is part of, its "
       "relationships both ways", "positive",
       "A capability with a child, and two applications, the first serving the second. The child shows its description "
       "and Part of its parent; the first application shows the second as a relationship out (serves), the second shows "
       "the first as one in.",
       setup + [
           _ent("a capability", "c1", "Capability", f"{t} claims"),
           _ent("its child, described", "c2", "Capability", f"{t} claims intake", parent="c1",
                description=f"{t} takes claims in"),
           _ent("an application", "a1", "ApplicationComponent", f"{t} portal"),
           _ent("a second application", "a2", "ApplicationComponent", f"{t} ledger"),
           _rel("the first serves the second", "Serving", "a1", "a2"),
           _commit(t, "the known content"),
           st("the child: its description and what it is part of", "get", "/api/v1/models/{own}/tree/entities/{c2}",
              has={"name": f"{t} claims intake", "parent": f"{t} claims"},
              finds={"key": "Part of", "value": f"{t} claims"}, shows=f"{t} takes claims in"),
           st("the first application: the second, out", "get", "/api/v1/models/{own}/tree/entities/{a1}",
              has={"relations.out.0.other": f"{t} ledger"}),
           st("the second application: the first, in", "get", "/api/v1/models/{own}/tree/entities/{a2}",
              has={"relations.in.0.other": f"{t} portal"})],
       clean)

    # ------------------------------------------------ views
    def known_view(t: str) -> list[dict]:
        return [
            _ent("an application in Production", "a1", "ApplicationComponent", f"{t} portal", {"Lifecycle": "Production"}),
            _ent("a second application", "a2", "ApplicationComponent", f"{t} ledger"),
            _ent("a node", "n1", "Node", f"{t} server"),
            _ent("a capability (not in the view)", "c1", "Capability", f"{t} claims"),
            _rel("the node serves the first application", "Serving", "n1", "a1"),
            _rel("the two applications are associated", "Association", "a1", "a2"),
            _rel("the capability is associated with the first application", "Association", "c1", "a1"),
            _commit(t, "the known content")]

    render = "/api/v1/models/{own}/views/render"
    t = T("AS-156")
    setup, clean = own_model(t)
    sc("AS-156", "Model › Views on known data", "a view of applications and nodes, serving only: what it shows",
       "positive",
       "Two applications, a node and a capability; the node serves the first application; the applications are "
       "associated; the capability is associated with the first. A view of Application Component and Node with Serving "
       "only: 2 applications and 1 node, the capability left out, the one Serving relationship and no Association; "
       "coloured by Lifecycle.",
       setup + known_view(t) + [
           st("draw the view", "post", render, ok={200},
              body={"name": f"{t} view", "element_types": ["ApplicationComponent", "Node"],
                    "relationship_types": ["Serving"], "heat_attribute": "Lifecycle"},
              finds={"code": "ApplicationComponent", "count": 2}, hides=f"{t} claims"),
           st("1 node", "post", render, ok={200},
              body={"name": f"{t} view", "element_types": ["ApplicationComponent", "Node"],
                    "relationship_types": ["Serving"], "heat_attribute": "Lifecycle"},
              finds={"code": "Node", "count": 1}, has={"heat_attribute": "Lifecycle"}),
           st("the Serving relationship only", "post", render, ok={200},
              body={"name": f"{t} view", "element_types": ["ApplicationComponent", "Node"],
                    "relationship_types": ["Serving"], "heat_attribute": "Lifecycle"},
              shows='"relationship_type_code": "Serving"', hides='"relationship_type_code": "Association"')],
       clean)

    code = f"KD-{sid.upper()[:12]}"
    t = T("AS-157")
    setup, clean = own_model(t)
    sc("AS-157", "Model › Views on known data", "an organisation's own view counts the model's entities, and follows a "
       "change", "positive",
       "The same known content. A view of the organisation's own over Application Component and Node: the model's list "
       "of views counts 3 for it (applications and node present); opened on the model, 3 elements. Narrowed to Node: 1. "
       "Then deleted.",
       setup + known_view(t) + [
           st("add the view", "post", "/api/v1/views", ok={200, 201},
              body={"code": code, "name": f"{t} landscape", "element_types": ["ApplicationComponent", "Node"],
                    "purpose": "batch 7"}),
           st("the model's views count 3 for it", "get", "/api/v1/models/{own}/views",
              finds={"code": code, "entities": 3, "types_present": ["ApplicationComponent", "Node"]}),
           st("opened on the model: the two types and the node's relationship", "get", f"/api/v1/models/{{own}}/views/{code}",
              finds={"code": "ApplicationComponent", "count": 2}, shows=[f"{t} portal", f"{t} server"]),
           st("narrow it to Node", "put", f"/api/v1/views/{code}", ok={200},
              body={"code": code, "name": f"{t} landscape", "element_types": ["Node"], "purpose": "batch 7"}),
           st("the model's views count 1 for it", "get", "/api/v1/models/{own}/views",
              finds={"code": code, "entities": 1, "types_present": ["Node"]}),
           st("opened again: the node only", "get", f"/api/v1/models/{{own}}/views/{code}",
              shows=f"{t} server", hides=f"{t} portal")],
       [st("delete the view", "delete", f"/api/v1/views/{code}", ok={200, 204, 404})] + clean)

    t = T("AS-158")
    setup, clean = own_model(t)
    sc("AS-158", "Model › Views on known data", "a built-in view changed or deleted, a view not there, a view of "
       "nothing: each refused", "negative",
       "A built-in view (VP-01) changed and deleted: refused, it is ArchiMate's; a model opened through a view that does "
       "not exist; a view drawn with no element types; a view code in the wrong form.",
       setup + [
           bad("change a built-in view", "put", "/api/v1/views/VP-01",
               {"code": f"KX-{sid.upper()[:12]}", "name": f"{t} never", "element_types": ["Node"]},
               "is a built-in view and cannot be changed", status={403}),
           bad("delete a built-in view", "delete", "/api/v1/views/VP-01", None,
               "is a built-in view and cannot be deleted", status={403}),
           bad("open the model through a view that is not there", "get", "/api/v1/models/{own}/views/ZZ-NOWHERE", None,
               "No view", status={404}),
           bad("draw a view of nothing", "post", render, {"name": f"{t} never", "element_types": []},
               "The view shows no element types"),
           bad("a code in the wrong form", "post", "/api/v1/views",
               {"code": "lower-case", "name": f"{t} never", "element_types": ["Node"]},
               "Give the view a code of 2 to 4 capital letters"),
           st("VP-01 is still built in and as it was", "get", "/api/v1/views/VP-01", has={"is_builtin": True},
              hides=f"{t} never")],
       clean)

    # ------------------------------------------------ the heat map
    heat = "/api/v1/models/{own}/heat-map"
    t = T("AS-159")
    setup, clean = own_model(t)
    sc("AS-159", "Model › Heat map on known data", "coloured by a pick list: the legend in the list's order, each "
       "entity its colour, a cleared value no longer coloured", "positive",
       "Lifecycle's six values (Plan to Retired) spread over the five colours low to high: Production the middle "
       "(90C2F0), Retired the highest (66BB6A). Three applications: Production, Retired, Production; the third's value "
       "cleared and committed: it is no longer coloured (a cleared value is not shown, as the views do).",
       setup + [
           _ent("an application in Production", "a1", "ApplicationComponent", f"{t} portal", {"Lifecycle": "Production"}),
           _ent("an application Retired", "a2", "ApplicationComponent", f"{t} archive", {"Lifecycle": "Retired"}),
           _ent("a third in Production", "a3", "ApplicationComponent", f"{t} ledger", {"Lifecycle": "Production"}),
           _commit(t, "the known content"),
           st("the legend in the list's order", "get", heat + "?attribute=Lifecycle",
              has={"legend.0.label": "Plan", "legend.0.colour": SCALE_LOW, "legend.2.label": "Production",
                   "legend.2.colour": SCALE_MID, "legend.5.label": "Retired", "legend.5.colour": SCALE_HIGH}),
           st("each application its value and colour", "get", heat + "?attribute=Lifecycle",
              has={"values.{a1}": "Production", "colours.{a1}": SCALE_MID, "values.{a2}": "Retired",
                   "colours.{a2}": SCALE_HIGH, "values.{a3}": "Production"}),
           st("clear the third's lifecycle", "patch", "/api/v1/models/{own}/content/entities/{a3}",
              body={"values": {"Lifecycle": ""}}, ok={200}),
           _commit(t, "the third cleared"),
           st("the third is no longer coloured; the others are", "get", heat + "?attribute=Lifecycle",
              has={"values.{a1}": "Production", "values.{a2}": "Retired"}, hides="{a3}")],
       clean)

    t = T("AS-160")
    setup, clean = own_model(t)
    sc("AS-160", "Model › Heat map on known data", "coloured by a number: given ranges, and five equal bands", "positive",
       "Annual costs 500, 1000 and 4000. Ranges 0 to 1000 and 1000 to 5000: 500 in the first (E57373), 1000 in the second "
       "(a range takes its start, not its end; F4A261), 4000 in the second (the last range takes its end too). With no "
       "ranges, five equal bands from 500 to 4000 (700 each): 500 and 1000 in the first, 4000 in the last (66BB6A).",
       setup + [
           _ent("an application costing 500", "a1", "ApplicationComponent", f"{t} portal", {"AnnualCost": 500}),
           _ent("one costing 1000", "a2", "ApplicationComponent", f"{t} ledger", {"AnnualCost": 1000}),
           _ent("one costing 4000", "a3", "ApplicationComponent", f"{t} hub", {"AnnualCost": 4000}),
           _commit(t, "the known content"),
           st("two ranges", "get", heat + "?attribute=AnnualCost&ranges=0:1000,1000:5000",
              has={"legend.0.label": "0 to 1,000", "legend.1.label": "1,000 to 5,000", "colours.{a1}": SCALE_LOW,
                   "colours.{a2}": SCALE_2, "colours.{a3}": SCALE_2, "values.{a2}": 1000}),
           st("five equal bands", "get", heat + "?attribute=AnnualCost",
              has={"legend.0.from": 500, "legend.4.to": 4000, "colours.{a1}": SCALE_LOW, "colours.{a2}": SCALE_LOW,
                   "colours.{a3}": SCALE_HIGH})],
       clean)

    t = T("AS-161")
    setup, clean = own_model(t)
    sc("AS-161", "Model › Heat map on known data", "a heat map by an attribute not there, by a date, or with ranges "
       "that are not ranges: refused", "negative",
       "The heat map asked for an attribute the model has not got, for Retirement Date (a date: a heat map colours by a "
       "pick list, text or a number), and with ranges written wrongly.",
       setup + [
           bad("an attribute the model has not got", "get", heat + "?attribute=NoSuchAttribute", None, "No attribute",
               status={404}),
           bad("a date", "get", heat + "?attribute=RetirementDate", None, "A heat map colours by a pick list, text or a number"),
           bad("ranges written wrongly", "get", heat + "?attribute=AnnualCost&ranges=low-high", None,
               "ranges: from:to pairs")],
       clean)

    # ------------------------------------------------ the business maps
    t = T("AS-162")
    setup, clean = own_model(t)
    sc("AS-162", "Model › Value stream map on known data", "a value stream's stages in the order they flow, each with "
       "the capabilities that serve it", "positive",
       "A value stream with three stages, named so that their names sort against the flow (c apply, a check, b welcome) "
       "and joined by Flow apply to check to welcome; a capability serving the check. The map: the stages c apply, "
       "a check, b welcome, in that order; the capability under the second.",
       setup + [
           _ent("a value stream", "vs", "ValueStream", f"{t} onboard"),
           _ent("its first stage", "s1", "ValueStream", f"{t} onboard: c apply", parent="vs"),
           _ent("its second stage", "s2", "ValueStream", f"{t} onboard: a check", parent="vs"),
           _ent("its third stage", "s3", "ValueStream", f"{t} onboard: b welcome", parent="vs"),
           _rel("the first flows to the second", "Flow", "s1", "s2"),
           _rel("the second flows to the third", "Flow", "s2", "s3"),
           _ent("a capability", "c1", "Capability", f"{t} identity checks"),
           _rel("the capability serves the second stage", "Serving", "c1", "s2"),
           _commit(t, "the known content"),
           st("the stages in flow order, the capability under the second", "get",
              "/api/v1/models/{own}/maps/value-streams",
              has={"value_streams.0.name": f"{t} onboard", "value_streams.0.stages.0.name": "c apply",
                   "value_streams.0.stages.1.name": "a check", "value_streams.0.stages.2.name": "b welcome",
                   "value_streams.0.stages.1.capabilities.0.name": f"{t} identity checks"}),
           st("only the stream itself at the top", "get", "/api/v1/models/{own}/maps/value-streams",
              hides='"name": "' + f"{t} onboard: c apply" + '"')],
       clean)

    t = T("AS-163")
    setup, clean = own_model(t)
    sc("AS-163", "Model › Roadmap on known data", "the roadmap: the plateau first, work packages by start date (no "
       "date last), then deliverables, each with what it delivers", "positive",
       "A plateau; three work packages starting 1 March 2027 (b build), 1 January 2027 (a design) and with no date "
       "(c later); a deliverable the build realizes, which realizes the plateau. The roadmap: the plateau, then a design, "
       "b build, c later, then the deliverable; the build delivers the deliverable, the deliverable the plateau.",
       setup + [
           _ent("a plateau", "p1", "Plateau", f"{t} target state"),
           _ent("a work package from March", "w1", "WorkPackage", f"{t} b build",
                {"StartDate": "2027-03-01", "EndDate": "2027-06-30"}),
           _ent("a work package from January", "w2", "WorkPackage", f"{t} a design", {"StartDate": "2027-01-01"}),
           _ent("a work package with no dates", "w3", "WorkPackage", f"{t} c later"),
           _ent("a deliverable", "d1", "Deliverable", f"{t} portal live"),
           _rel("the build realizes the deliverable", "Realization", "w1", "d1"),
           _rel("the deliverable realizes the plateau", "Realization", "d1", "p1"),
           _commit(t, "the known content"),
           st("in order, with their dates", "get", "/api/v1/models/{own}/maps/roadmap",
              has={"items.0.name": f"{t} target state", "items.1.name": f"{t} a design",
                   "items.1.start_date": "2027-01-01", "items.2.name": f"{t} b build", "items.2.end_date": "2027-06-30",
                   "items.3.name": f"{t} c later", "items.3.start_date": None, "items.4.name": f"{t} portal live"}),
           st("what each delivers", "get", "/api/v1/models/{own}/maps/roadmap",
              has={"items.2.delivers.0.name": f"{t} portal live", "items.4.delivers.0.name": f"{t} target state"})],
       clean)

    # ------------------------------------------------ the report designer (what Reports reads)
    preview = "/api/v1/models/{own}/report-designs/preview"
    t = T("AS-164")
    setup, clean = own_model(t)
    sc("AS-164", "Reports › Designer on known data", "the preview over Reports' views counts the model's applications, "
       "and a filter on lifecycle", "positive",
       "Three applications: two in Production, one Retired. The preview of applications counts 3 and names all three; "
       "filtered on Lifecycle is Production: 2, the Retired one left out; is not Production: 1.",
       setup + [
           _ent("an application in Production", "a1", "ApplicationComponent", f"{t} portal", {"Lifecycle": "Production"}),
           _ent("a second in Production", "a2", "ApplicationComponent", f"{t} ledger", {"Lifecycle": "Production"}),
           _ent("one Retired", "a3", "ApplicationComponent", f"{t} archive", {"Lifecycle": "Retired"}),
           _commit(t, "the known content"),
           st("the designer offers applications", "get", "/api/v1/models/{own}/report-designer", save="rdtype",
              find={"code": "ApplicationComponent", "has_view": True}, find_key="code"),
           st("and the column of their lifecycle", "get", "/api/v1/models/{own}/report-designer", save="lccol",
              find={"attribute": "Lifecycle"}, find_key="column"),
           st("the preview: 3, all named", "post", preview, ok={200},
              body={"spec": {"entity_type": "{rdtype}", "columns": ["name"]}}, has={"count": 3},
              shows=[f"{t} portal", f"{t} ledger", f"{t} archive"]),
           st("Lifecycle is Production: 2", "post", preview, ok={200},
              body={"spec": {"entity_type": "{rdtype}", "columns": ["name"],
                             "filters": [{"field": "{lccol}", "op": "equals", "value": "Production"}]}},
              has={"count": 2}, hides=f"{t} archive"),
           st("Lifecycle is not Production: 1", "post", preview, ok={200},
              body={"spec": {"entity_type": "{rdtype}", "columns": ["name"],
                             "filters": [{"field": "{lccol}", "op": "not-equals", "value": "Production"}]}},
              has={"count": 1}, shows=f"{t} archive")],
       clean)

    t = T("AS-165")
    setup, clean = own_model(t)
    sc("AS-165", "Reports › Designer on known data", "a preview of no type, a column the type has not got, a filter with "
       "no value, a relationship the model does not allow: refused", "negative",
       "The designer's preview sent with no entity type, a filter on a column applications have not got, a filter with "
       "no value, and a related type joined by a relationship the metamodel does not allow.",
       setup + [
           _ent("an application", "a1", "ApplicationComponent", f"{t} portal"),
           _commit(t, "one application"),
           bad("no entity type", "post", preview, {"spec": {"columns": ["name"]}}, "Choose the entity type the report is about."),
           bad("a column applications have not got", "post", preview,
               {"spec": {"entity_type": "ApplicationComponent",
                         "filters": [{"field": "no_such_column", "op": "equals", "value": "x"}]}},
               "'no_such_column' is not a column of Application Component."),
           bad("a filter with no value", "post", preview,
               {"spec": {"entity_type": "ApplicationComponent", "filters": [{"field": "name", "op": "equals", "value": ""}]}},
               "Give the value each filter compares with."),
           bad("a relationship the metamodel does not allow", "post", preview,
               {"spec": {"entity_type": "ApplicationComponent",
                         "related": [{"relationship_type": "Influence", "direction": "outgoing", "other_type": "Node"}]}},
               "is not related to Application Component by Influence")],
       clean)

    # ------------------------------------------------ the KPIs over time
    t = T("AS-166")
    setup, clean = own_model(t)
    sc("AS-166", "Model › KPIs on known data", "a deletion counted: the entities go down and a type emptied is no "
       "longer counted", "positive",
       "Two applications and a node committed: 3 entities, Node 1. The node deleted and committed: 2 entities, and Node "
       "is no longer a dimension of Entities by type (it was never kept in a snapshot).",
       setup + [
           _ent("an application", "a1", "ApplicationComponent", f"{t} portal"),
           _ent("a second application", "a2", "ApplicationComponent", f"{t} ledger"),
           _ent("a node", "n1", "Node", f"{t} server"),
           _commit(t, "the known content"),
           st("3 entities, Node 1", "get", KPIS,
              has={f"kpis.{K_ENTITIES}.dimensions.0.now": 3, f"kpis.{K_BY_TYPE}.dimensions.1.dimension": "Node",
                   f"kpis.{K_BY_TYPE}.dimensions.1.now": 1}),
           st("delete the node", "delete", "/api/v1/models/{own}/content/entities/{n1}", ok={200, 204}),
           _commit(t, "the node deleted"),
           st("2 entities, no Node", "get", KPIS,
              has={f"kpis.{K_ENTITIES}.dimensions.0.now": 2}, hides='"dimension": "Node"')],
       clean)

    t = T("AS-167")
    setup, clean = own_model(t)
    sc("AS-167", "Model › KPIs on known data", "a tag keeps the KPIs as they were; the value now moves on", "positive",
       "One application committed, then the model tagged: the tag keeps a snapshot named after it with 1 entity. A second "
       "application committed: the snapshot still says 1, the value now 2.",
       setup + [
           _ent("an application", "a1", "ApplicationComponent", f"{t} portal"),
           _commit(t, "the first"),
           st("tag the model", "post", "/api/v1/models/{own}/tags?wait=true", body={"name": f"{t} baseline"},
              ok={200, 201, 202}, save="tag"),
           _ent("a second application", "a2", "ApplicationComponent", f"{t} ledger"),
           _commit(t, "the second"),
           st("the snapshot named after the tag says 1; now 2", "get", KPIS,
              has={"snapshots.0.tag": f"{t} baseline", "snapshots.0.reason": "tag",
                   f"kpis.{K_ENTITIES}.dimensions.0.series.0": 1, f"kpis.{K_ENTITIES}.dimensions.0.now": 2})],
       [st("remove the tag", "delete", "/api/v1/models/{own}/tags/{tag}", ok={200, 204, 404})] + clean)

    t = T("AS-168")
    setup, clean = own_model(t)
    sc("AS-168", "Model › Reports on known data", "someone with no role on the model is shown none of its reports",
       "negative",
       "A model of the scenario's own with an application: its KPIs, tree, a view, heat map, value stream map and "
       "roadmap asked for by someone with no role on it: none is shown.",
       setup + [
           _ent("an application", "a1", "ApplicationComponent", f"{t} portal", {"Lifecycle": "Production"}),
           _commit(t, "one application"),
           no("the KPIs", "get", KPIS, NR),
           no("the tree's types", "get", "/api/v1/models/{own}/tree/types", NR),
           no("a view drawn", "post", render, NR, {"name": f"{t} view", "element_types": ["ApplicationComponent"]}),
           no("the heat map", "get", heat + "?attribute=Lifecycle", NR),
           no("the value stream map", "get", "/api/v1/models/{own}/maps/value-streams", NR),
           no("the roadmap", "get", "/api/v1/models/{own}/maps/roadmap", NR)],
       clean)

    t = T("AS-169")
    setup, clean = own_model(t)
    sc("AS-169", "Model › Value stream map on known data", "a value stream with no stages is its own one stage, with the "
       "capability that serves it", "positive",
       "A value stream with no stages, a capability serving it, and a second capability serving nothing. The map: one "
       "stream whose only stage is itself, with the first capability; the second capability is not on the map.",
       setup + [
           _ent("a value stream", "vs", "ValueStream", f"{t} renew a policy"),
           _ent("a capability", "c1", "Capability", f"{t} pricing"),
           _ent("a capability serving nothing", "c2", "Capability", f"{t} payroll"),
           _rel("the first serves the stream", "Serving", "c1", "vs"),
           _commit(t, "the known content"),
           st("one stage, the stream itself, with its capability", "get", "/api/v1/models/{own}/maps/value-streams",
              has={"value_streams.0.name": f"{t} renew a policy", "value_streams.0.stages.0.name": f"{t} renew a policy",
                   "value_streams.0.stages.0.capabilities.0.name": f"{t} pricing"},
              hides=f"{t} payroll")],
       clean)

    t = T("AS-170")
    sc("AS-170", "Model › Reports on known data", "the reports of a model that is not there: not found", "negative",
       "The KPIs, tree, a view, heat map, value stream map and roadmap asked for a model id nothing has: 404 each.",
       [bad("the KPIs", "get", f"/api/v1/models/{ZERO}/kpis", None, "", status={404}),
        bad("the tree's types", "get", f"/api/v1/models/{ZERO}/tree/types", None, "", status={404}),
        bad("a view drawn", "post", f"/api/v1/models/{ZERO}/views/render",
            {"name": f"{t} view", "element_types": ["ApplicationComponent"]}, "", status={404}),
        bad("the heat map", "get", f"/api/v1/models/{ZERO}/heat-map?attribute=Lifecycle", None, "", status={404}),
        bad("the value stream map", "get", f"/api/v1/models/{ZERO}/maps/value-streams", None, "", status={404}),
        bad("the roadmap", "get", f"/api/v1/models/{ZERO}/maps/roadmap", None, "", status={404})])

    t = T("AS-171")
    setup, clean = own_model(t)
    sc("AS-171", "Model › KPIs on known data", "an own KPI changed: its value follows the new filter; is empty and is "
       "not empty", "positive",
       "Three applications costing 500, 1000 and none. A count of those costing more than 900: 1; changed to less than "
       "900: 1 (500; one with no cost is not compared); to cost is empty: 1; to cost is not empty: 2.",
       setup + [
           _ent("an application costing 500", "a1", "ApplicationComponent", f"{t} portal", {"AnnualCost": 500}),
           _ent("one costing 1000", "a2", "ApplicationComponent", f"{t} ledger", {"AnnualCost": 1000}),
           _ent("one with no cost", "a3", "ApplicationComponent", f"{t} idea"),
           _commit(t, "the known content"),
           st("a KPI: costing more than 900", "post", own_kpi, save="k1",
              body={"name": f"{t} cost check", "kind": "count", "entity_type_code": "ApplicationComponent",
                    "filter_attribute": "AnnualCost", "filter_op": "more-than", "filter_value": "900"}),
           st("more than 900: 1", "get", KPIS, has={"kpis.9.name": f"{t} cost check", "kpis.9.dimensions.0.now": 1}),
           st("change it to less than 900", "put", own_kpi + "/{k1}", ok={200},
              body={"name": f"{t} cost check", "kind": "count", "entity_type_code": "ApplicationComponent",
                    "filter_attribute": "AnnualCost", "filter_op": "less-than", "filter_value": "900"}),
           st("less than 900: 1", "get", KPIS, has={"kpis.9.dimensions.0.now": 1}),
           st("change it to cost is empty", "put", own_kpi + "/{k1}", ok={200},
              body={"name": f"{t} cost check", "kind": "count", "entity_type_code": "ApplicationComponent",
                    "filter_attribute": "AnnualCost", "filter_op": "empty"}),
           st("cost is empty: 1", "get", KPIS, has={"kpis.9.dimensions.0.now": 1}),
           st("change it to cost is not empty", "put", own_kpi + "/{k1}", ok={200},
              body={"name": f"{t} cost check", "kind": "count", "entity_type_code": "ApplicationComponent",
                    "filter_attribute": "AnnualCost", "filter_op": "not-empty"}),
           st("cost is not empty: 2", "get", KPIS, has={"kpis.9.dimensions.0.now": 2})],
       [st("stop keeping it", "post", own_kpi + "/{k1}/delete", ok={200})] + clean)

    t = T("AS-172")
    setup, clean = own_model(t)
    sc("AS-172", "Model › Views on known data", "a view with no relationship types shows every relationship between "
       "its elements, and none to what it leaves out", "positive",
       "The same known content, drawn over Application Component and Node with no relationship type chosen: the Serving "
       "and the Association between the applications are shown, the capability's Association is not (the capability is "
       "not in the view).",
       setup + known_view(t) + [
           st("both relationships between its elements", "post", render, ok={200},
              body={"name": f"{t} view", "element_types": ["ApplicationComponent", "Node"]},
              shows=['"relationship_type_code": "Serving"', '"relationship_type_code": "Association"'],
              hides=f"{t} claims"),
           st("3 elements: 2 applications and 1 node", "post", render, ok={200},
              body={"name": f"{t} view", "element_types": ["ApplicationComponent", "Node"]},
              finds={"code": "Node", "count": 1})],
       clean)

def _fill(x, saved: dict[str, str]):
    if isinstance(x, str):
        for k, v in saved.items():
            x = x.replace("{" + k + "}", v)
        return x
    if isinstance(x, dict):   # keys too: a resolution or a decision is keyed by the change it settles (D1213)
        return {_fill(k, saved): _fill(v, saved) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_fill(v, saved) for v in x]
    return x


def _left(x) -> list[str]:
    """{names} still to fill (not JSON's own braces)."""
    return re.findall(r"\{([a-z0-9_]+)\}", json.dumps(x))


def _get(answer, path: str):
    cur = answer
    for part in path.split("."):
        if isinstance(cur, list) and part.isdigit() and int(part) < len(cur):
            cur = cur[int(part)]
        elif isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return None
    return cur


def _same(got, want) -> bool:
    if isinstance(want, str) and want.endswith("*") and isinstance(got, str):
        return got.startswith(want[:-1])
    if isinstance(want, bool) or isinstance(got, bool):
        return got is want
    return got == want or (got is not None and str(got) == str(want))


def match(answer, where: dict):
    """The first item (anywhere in the answer, depth first) whose fields are all as asked ("x*": starts with x)."""
    if isinstance(answer, dict):
        if where and all(k in answer and _same(answer[k], v) for k, v in where.items()):
            return answer
        items = list(answer.values())
    elif isinstance(answer, list):
        items = answer
    else:
        return None
    for x in items:
        got = match(x, where)
        if got is not None:
            return got
    return None


def message(answer) -> str:
    """What the answer says to a person (message, error, or the first field's error)."""
    if isinstance(answer, dict):
        for k in ("message", "error", "detail"):
            if isinstance(answer.get(k), str) and answer[k].strip():
                return answer[k]
        errs = answer.get("errors")
        if errs:
            return json.dumps(errs, ensure_ascii=False)
        return ""
    return str(answer or "")


def check(step: dict, status: int, answer, saved: dict[str, str]) -> tuple[str, str]:
    """passed, warning or failed for one step's answer: its status, then the data it must (or must not) hold."""
    outcome, detail = judge(status, step.get("ok", {200}), step.get("refused", False), step.get("refused_also", set()))
    if outcome != "passed":
        # what the server said, so a failure says why (D1136: "500: server error" alone hid "its model could not be
        # put in the library")
        said = " ".join(message(answer).split())
        return outcome, (f"{detail}: {said[:300]}" if said and outcome == "failed" else detail)
    text = answer if isinstance(answer, str) else json.dumps(answer, ensure_ascii=False)
    if step.get("refusal"):
        said = message(answer)
        if not said.strip():
            return "failed", f"{status}, but no message says what is wrong"
        if re.search(r"Traceback|Internal Server Error|psycopg|sqlalchemy", said):
            return "failed", f"{status}, but the message is the server's own: {said[:200]}"
        want = _fill(step.get("says") or "", saved)
        if want and want.lower() not in said.lower():
            return "failed", f"{status}, but it said {said[:200]!r}, not {want!r}"
        detail = f"{status}: {said[:160]}"
    for want in _as_list(_fill(step.get("shows"), saved)):
        if want not in text:
            return "failed", f"{status}, but the answer does not hold {want!r}"
    for unwanted in _as_list(_fill(step.get("hides"), saved)):
        if unwanted in text:
            return "failed", f"{status}, but the answer still holds {unwanted!r}"
    for path, want in (_fill(step.get("has"), saved) or {}).items():
        got = _get(answer, path)
        if got is None and isinstance(answer, dict):         # the screens' answers often wrap the item one level down
            got = next((_get(v, path) for v in answer.values() if isinstance(v, dict) and _get(v, path) is not None), None)
        if not _same(got, want):
            return "failed", f"{status}, but {path} is {got!r}, not {want!r}"
    for path, least in (step.get("at_least") or {}).items():
        got = _get(answer, path)
        if not isinstance(got, (int, float)) or got < least:
            return "failed", f"{status}, but {path} is {got!r}, not {least} or more"
    for path, allowed in (step.get("one_of") or {}).items():
        if _get(answer, path) not in allowed:
            return "failed", f"{status}, but {path} is {_get(answer, path)!r}, not one of {', '.join(map(str, allowed))}"
    if step.get("finds") and match(answer, _fill(step["finds"], saved)) is None:
        return "failed", f"{status}, but no item has {json.dumps(_fill(step['finds'], saved), ensure_ascii=False)}"
    if step.get("same_as"):                                  # read again: as it was before (nothing changed)
        before = saved.get(step["same_as"])
        try:
            was = json.loads(before) if before is not None else None
        except ValueError:
            was = before
        if was != answer:
            return "failed", f"{status}, but it is not as it was before: {_diff(was, answer)}"
    if step.get("nofinds") and match(answer, _fill(step["nofinds"], saved)) is not None:
        return "failed", f"{status}, but an item still has {json.dumps(_fill(step['nofinds'], saved), ensure_ascii=False)}"
    return "passed", detail


def _diff(was, now) -> str:
    """The first keys that differ, for the message."""
    if isinstance(was, dict) and isinstance(now, dict):
        keys = sorted(k for k in set(was) | set(now) if was.get(k) != now.get(k))
        return ", ".join(f"{k}: {was.get(k)!r} -> {now.get(k)!r}" for k in keys[:5])[:400] or "the same keys"
    return f"{str(was)[:150]!r} -> {str(now)[:150]!r}"


def _as_list(x) -> list:
    return [] if x in (None, "") else list(x) if isinstance(x, (list, tuple)) else [x]


def _keep(step: dict, answer, saved: dict[str, str]) -> str | None:
    """The value a step keeps for later steps ({name})."""
    if step.get("save_whole"):                               # the whole answer, as text (a settings file, settings read)
        return answer if isinstance(answer, str) else json.dumps(answer, ensure_ascii=False, sort_keys=True)
    if step.get("find"):
        got = match(answer, step["find"])
        v = got.get(step.get("find_key", "id")) if isinstance(got, dict) else None
        return None if v in (None, "") else str(v)
    if step.get("save_from"):
        v = _get(answer, step["save_from"])
        if isinstance(v, bool):                              # a setting's on or off, sent back as text the API reads
            return "true" if v else "false"
        return None if v in (None, "") or isinstance(v, (dict, list)) else str(v)
    if step.get("save_at") and isinstance(answer, dict):
        v = answer.get(step["save_at"])
        if v is None and step["save_at"] == "task" and {"id", "kind", "status"} <= set(answer):
            return ident(answer)                             # the task itself (202, a model's backup), not {task: ...} (D1030)
        if isinstance(v, dict):
            return ident(v)
        return None if v in (None, "") else str(v)
    return ident(answer)


def _do(base: str, step: dict, token: str, saved: dict[str, str]) -> tuple[int, object, str]:
    path, body = _fill(step["path"], saved), _fill(step.get("body"), saved)
    if step.get("mcp"):                            # an MCP tool, as an AI client calls it (D1345)
        from .discovery_projects_check import mcp_call, mcp_url
        args = body or {}
        status, answer, raw = mcp_call(mcp_url(base), token or "", step["mcp"], args, timeout=step.get("timeout", 120))
        if step.get("confirm") and status == 200 and isinstance(answer, dict) and answer.get("confirm") \
                and not answer.get("error"):       # the preview's token: called again, as after the person's yes
            status, answer, raw = mcp_call(mcp_url(base), token or "", step["mcp"], {**args, "confirm": answer["confirm"]},
                                           timeout=step.get("timeout", 120))
        if status == 200 and isinstance(answer, dict) and answer.get("error"):
            status = 400                           # the tool refused, in words
        req = f"MCP {step['mcp']}  arguments {json.dumps(args, ensure_ascii=False)[:600]}" + (" (then confirmed)" if step.get("confirm") else "")
        return status, (answer if answer is not None else raw), req
    if step.get("parts"):                          # several files and fields in one form (D1255)
        from . import ui_flows
        try:
            parts = {k: (v.rsplit("/", 1)[-1], ui_flows.data_bytes(v)) for k, v in step["parts"].items()}
            status, answer = upload_parts(base, path, token, parts, _fill(step.get("form") or {}, saved))
        except (OSError, ValueError) as exc:
            status, answer = 0, f"no test data file in {step['parts']}: {exc}"
        req = f"POST {path} (files {', '.join(step['parts'].values())})"
    elif step.get("folder"):                       # a folder as the browser's folder picker sends it (D1269)
        from . import ui_flows
        try:
            parts = [("files", (where.rsplit("/", 1)[-1], ui_flows.data_bytes(f))) for where, f in step["folder"]]
            fields = list(_fill(step.get("form") or {}, saved).items()) + [("paths", [w for w, _f in step["folder"]])]
            status, answer = upload_parts(base, path, token, parts, fields)
        except (OSError, ValueError) as exc:
            status, answer = 0, f"no test data file in {step['folder']}: {exc}"
        req = f"POST {path} (a folder of {len(step['folder'])} files)"
    elif step.get("data"):
        from . import ui_flows
        try:
            status, answer = upload(base, path, token, step["data"].rsplit("/", 1)[-1], ui_flows.data_bytes(step["data"]))
        except (OSError, ValueError) as exc:
            status, answer = 0, f"no test data file {step['data']}: {exc}"
        req = f"POST {path} (file {step['data']})"
    else:
        status, answer = call(base, step["method"], path, token, body, timeout=step.get("timeout", 60))
        req = f"{step['method'].upper()} {path}" + (f"  body {json.dumps(body, ensure_ascii=False)}" if body is not None else "")
    return status, answer, req


def run_one(base: str, sc: dict, tokens: dict[str, str], register: Register | None = None,
            log=lambda _m: None) -> tuple[str, str, str, str]:
    """One scenario: its steps to the first that fails, then its clean-up (always); (outcome, detail, request, answer)."""
    saved: dict[str, str] = {}
    done, outcome, detail, req, ans, warn = 0, "passed", "", "", "", []

    def step_through(steps: list[dict], cleaning: bool) -> tuple[str, str, str, str]:
        nonlocal done
        for i, s in enumerate(steps, 1):
            missing = [k for k in _left([s["path"], s.get("body")]) if k not in saved]
            if missing:
                if cleaning:
                    continue                                  # nothing was made that this would remove
                return "failed", f"step {i} ({s['what']}): an earlier step did not keep {', '.join(missing)}", "", ""
            token = tokens.get(s["who"])
            status, answer, rq = _do(base, s, token, saved)
            if s.get("skip_if") and isinstance(answer, dict) and all(_same(_get(answer, k), v) for k, v in s["skip_if"].items()):
                return "skipped", f"step {i} ({s['what']}): {s.get('skip_why') or 'nothing to do here'}", "", ""
            got, why = check(s, status, answer, saved)
            if got != "passed" and s.get("poll"):            # read again until it holds what it must, or time is up
                end = time.time() + s["poll"].get("seconds", 120)
                while got != "passed" and time.time() < end:
                    time.sleep(s["poll"].get("every", 5))
                    status, answer, rq = _do(base, s, token, saved)
                    got, why = check(s, status, answer, saved)
                if got != "passed":
                    why = f"after {s['poll'].get('seconds', 120)} s: {why}"
            if got == "passed" and s.get("watch"):           # read again and again for a while: each read must hold
                w, seen = s["watch"], {_get(answer, s["watch"].get("advances", "")) if s["watch"].get("advances") else None}
                end, reads = time.time() + w.get("seconds", 150), 1
                while got == "passed" and time.time() < end:
                    time.sleep(w.get("every", 30))
                    status, answer, rq = _do(base, s, token, saved)
                    got, why = check(s, status, answer, saved)
                    reads += 1
                    if w.get("advances"):
                        seen.add(_get(answer, w["advances"]))
                if got != "passed":
                    why = f"read {reads} of the watch: {why}"
                elif w.get("advances") and len(seen) < 2:
                    got, why = "failed", f"{status}, but {w['advances']} did not move in {w.get('seconds', 150)} s: nothing is working on it"
                else:
                    why = f"{status}: held for {w.get('seconds', 150)} s ({reads} reads)" + (
                        f", {w['advances']} moved {len(seen) - 1} time(s)" if w.get("advances") else "")
            if got == "passed" and any(k in s for k in ("save", "find")) and not s.get("refused"):
                v = _keep(s, answer, saved)
                if v:
                    saved[s["save"]] = v
                    if s.get("register") and register:
                        try:
                            label = (s.get("body") or {}).get("name") or (s.get("find") or {}).get("name") or v
                            register(s["register"], v, _fill(str(label), saved))
                        except Exception as exc:  # noqa: BLE001 - still removed by the scenario itself
                            log(f"{sc['id']}: not recorded as test data: {exc}")
                elif s.get("optional"):
                    return "skipped", f"step {i} ({s['what']}): there is none here", "", ""
                else:
                    got, why = "failed", f"{status}, but the answer has nothing to keep as {s['save']}"
            if got == "passed" and s.get("until"):
                got, why = wait_for(base, token, s["until"], saved)
            if got == "warning":
                warn.append(f"step {i} ({s['what']}): {why}")
                got = "passed"
            if got != "passed":
                return "failed", f"{'clean-up ' if cleaning else ''}step {i} ({s['what']}, as {s['who']}): {why}", rq, \
                    f"{status}\n{answer if isinstance(answer, str) else json.dumps(answer, ensure_ascii=False)[:1500]}"
            done += 1
        return "passed", "", "", ""

    outcome, detail, req, ans = step_through(sc["steps"], False)
    c_out, c_detail, c_req, c_ans = step_through(sc["cleanup"], True)
    if c_out != "passed":
        if outcome == "passed":
            outcome, req, ans = "failed", c_req, c_ans
            detail = f"left data behind: {c_detail}"
        else:
            detail += f"; and it left data behind: {c_detail}"
    if outcome == "passed":
        detail = f"{done} steps, the data checked at each" + (f"; {'; '.join(warn)}" if warn else "")
        if warn:
            outcome = "warning"
    return outcome, detail, req, ans


def name_of(sc: dict) -> str:
    """The name a scenario's result is recorded under: its id, screen, title and kind ("AS-01 Models: ... (positive)")."""
    return f"{sc['id']} {sc['screen']}: {sc['title']} ({sc['kind']})"


def roles_of(sc: dict) -> set[str]:
    """The test roles a scenario signs in as, in its steps and its clean-up (no one signed in left out)."""
    return {s["who"] for s in sc["steps"] + sc["cleanup"]} - {NOBODY}


def overview(results: dict[str, dict] | None = None) -> list[dict]:
    """Every scenario for the Self-test › API scenarios tab (D1029): id, screen, title, kind, about, the roles that take
    part, its steps in words, risky, and how it went in a run (results: a scenario's id to its outcome, detail and ms;
    "not run" when the run has none for it)."""
    results = results or {}
    out = []
    for sc in catalogue(DOC_IDS):
        got = results.get(sc["id"]) or {}
        out.append({"id": sc["id"], "screen": sc["screen"], "title": sc["title"], "kind": sc["kind"], "about": sc["about"],
                    "roles": sorted(roles_of(sc)), "risky": bool(sc.get("risky")),
                    "steps": [f"{x['what']}: {x['method'].upper()} {x['path']} as {x['who']}" for x in sc["steps"]],
                    "cleanup": [f"{x['what']}: {x['method'].upper()} {x['path']}" for x in sc["cleanup"]],
                    "outcome": got.get("outcome") or "not run", "detail": got.get("detail") or "",
                    "ms": int(got.get("ms") or 0)})
    return out


def result_id(name: str) -> str:
    """The scenario id a recorded result's name starts with ("AS-01 Models: … (positive)" → "AS-01")."""
    return (name or "").split(" ", 1)[0]


def run(base: str, tokens: dict[str, str], ids: dict[str, str], record: Record, register: Register | None = None,
        log=lambda _m: None, only: set[str] | None = None) -> dict[str, int]:
    """Every scenario (or those named in only, a repeat): each recorded once in the suite api-scenario."""
    counts = {"scenarios": 0, "passed": 0, "failed": 0, "skipped": 0, "warning": 0, "positive": 0, "negative": 0}
    for sc in catalogue(ids):
        name = name_of(sc)
        if only is not None and name not in only:
            continue
        counts["scenarios"] += 1
        counts[sc["kind"]] += 1
        t0 = time.time()
        if sc.get("risky") and not ids.get("risky"):
            record(name, "skipped", "it touches the installation's own settings: only with the risky suite (--risky, "
                                    "a laptop or a test installation, D927)", 0)
            counts["skipped"] += 1
            continue
        lacking = [n for n in sc["needs"] if not ids.get(n)]
        no_token = sorted(r for r in roles_of(sc) if not tokens.get(r))
        if lacking or no_token:
            why = (f"the run has no {', '.join(lacking)}" if lacking else f"no {', '.join(no_token)} account in this run (--role)")
            record(name, "skipped", why, 0)
            counts["skipped"] += 1
            continue
        log(f"API scenario {sc['id']}: {sc['screen']}: {sc['title']}")
        outcome, detail, req, ans = run_one(base, sc, tokens, register, log)
        if sc.get("kept"):
            detail += f"; kept for the run's end: {sc['kept']}"
        counts[outcome] = counts.get(outcome, 0) + 1
        record(name, outcome, detail, int((time.time() - t0) * 1000), request=req, response=ans)
    return counts


# ---------------------------------------------------------------- the documentation
DOC_IDS = {"sid": "<run>", "model": "{model}", "other_model": "{other_model}", "project": "{project}"}


def _codes(s: dict) -> str:
    if s.get("refused"):
        return "refused (" + ", ".join(map(str, sorted({401, 403} | set(s.get("refused_also") or ())))) + ")"
    return ", ".join(map(str, sorted(s.get("ok") or {200})))


def _checks(s: dict) -> str:
    bits = []
    if s.get("says"):
        bits.append(f"says \"{s['says']}\"")
    for w in _as_list(s.get("shows")):
        bits.append(f"holds \"{w}\"")
    for w in _as_list(s.get("hides")):
        bits.append(f"does not hold \"{w}\"")
    for k, v in (s.get("has") or {}).items():
        bits.append(f"{k} = {json.dumps(v, ensure_ascii=False)}")
    if s.get("finds"):
        bits.append("an item with " + ", ".join(f"{k} = {json.dumps(v, ensure_ascii=False)}" for k, v in s["finds"].items()))
    if s.get("nofinds"):
        bits.append("no item with " + ", ".join(f"{k} = {json.dumps(v, ensure_ascii=False)}" for k, v in s["nofinds"].items()))
    if s.get("until"):
        bits.append("waits for " + " or ".join(s["until"]["status"]))
    for k, v in (s.get("at_least") or {}).items():
        bits.append(f"{k} at least {v}")
    for k, v in (s.get("one_of") or {}).items():
        bits.append(f"{k} one of {', '.join(map(str, v))}")
    if s.get("poll"):
        bits.append(f"read again until it holds (up to {s['poll'].get('seconds', 120)} s)")
    if s.get("watch"):
        bits.append(f"read every {s['watch'].get('every', 30)} s for {s['watch'].get('seconds', 150)} s, each holding it"
                    + (f"; {s['watch']['advances']} must move" if s["watch"].get("advances") else ""))
    if s.get("skip_if"):
        bits.append("skipped when " + ", ".join(f"{k} = {json.dumps(v)}" for k, v in s["skip_if"].items()))
    if s.get("same_as"):
        bits.append(f"the same as {{{s['same_as']}}}")
    if s.get("save"):
        bits.append(f"keeps {{{s['save']}}}" + (" (recorded as the run's test data)" if s.get("register") else ""))
    return "; ".join(bits).replace("|", "\\|")


def doc_markdown() -> str:
    """docs/api-scenarios.md: every scenario, its steps (method, path, as whom, the body) and what each checks."""
    cat = catalogue(DOC_IDS)
    pos = sum(1 for s in cat if s["kind"] == "positive")
    lines = [
        "# API scenarios",
        "",
        "What each screen or workflow does, as the API calls it makes in order, run by the self-test's api-scenario suite",
        "without a browser (`eax test api-scenario`, and part of the full test; D1019). Made from",
        "`services/api/eax/testing/api_scenarios.py` by `python -m eax.testing.api_scenarios`; a test keeps the two in step.",
        "",
        f"{len(cat)} scenarios: {pos} positive, {len(cat) - pos} negative. Each makes its own data, named",
        "`self_test_<run>_<scenario>`, and removes it in its clean-up, which runs even when a step fails. Positive scenarios",
        "read back what they saved and check it field by field, and after a removal check it is gone. Negative scenarios",
        "check the status, the words of the message, and that nothing was saved.",
        "",
        "Placeholders: `{model}`, `{other_model}` and `{project}` are the run's own test model, second model and project;",
        "`{name}` is a value an earlier step kept. Roles are the run's test accounts (svc-self-test-<run>-<role>).",
        "",
        "| Id | Screen | Scenario | Kind |",
        "|---|---|---|---|",
    ]
    lines += [f"| {s['id']} | {s['screen']} | {s['title']} | {s['kind']} |" for s in cat]
    for s in cat:
        lines += ["", f"## {s['id']} {s['screen']}: {s['title']} ({s['kind']})", "", s["about"], ""]
        if s.get("kept"):
            lines += [f"Kept for the run's end: {s['kept']}.", ""]
        if s.get("risky"):
            lines += ["Only with the risky suite (`--risky`: a laptop or a test installation, D927).", ""]
        lines += ["| # | Step | Call | As | Passes on | Checks |", "|---|---|---|---|---|---|"]
        n = 0
        for part, steps in (("", s["steps"]), ("clean-up: ", s["cleanup"])):
            for x in steps:
                n += 1
                call_ = f"`{x['method'].upper()} {x['path']}`" + (" (previewed, then confirmed)" if x.get("confirm") else "")
                if x.get("body") is not None:
                    call_ += f" `{json.dumps(x['body'], ensure_ascii=False)}`"
                if x.get("data"):
                    call_ += f" (uploads {x['data']})"
                if x.get("folder"):
                    call_ += f" (uploads a folder: {', '.join(w for w, _f in x['folder'])})"
                cell = call_.replace("|", "\\|")
                lines.append(f"| {n} | {part}{x['what']} | {cell} | {x['who']} | {_codes(x)} | {_checks(x)} |")
    # a date worked out from today (a dispensation that expires soon) reads as what it is, so the document stays in step
    # with the code from one day to the next (the full test of 3 Dec 2026; D1096)
    soon = (__import__("datetime").date.today() + __import__("datetime").timedelta(days=10)).isoformat()
    return "\n".join(lines).replace(f'"{soon}"', '"<today + 10 days>"') + "\n"


def main() -> int:
    """Writes docs/api-scenarios.md (CRLF, as the repository's Markdown is), from a checkout (services/api)."""
    here = Path(__file__).resolve().parents
    if len(here) < 5:
        print("Run this from a checkout of the repository: cd services/api && python -m eax.testing.api_scenarios")
        return 2
    doc = here[4] / "docs" / "api-scenarios.md"
    doc.write_bytes(doc_markdown().replace("\n", "\r\n").encode("utf-8"))
    print(f"Wrote {doc}: {len(catalogue(DOC_IDS))} scenarios.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
