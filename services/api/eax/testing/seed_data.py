"""The test data the API matrix calls its endpoints with (D1386; owner, 1 Jan 2027, 11:32: "Yes please make data for
everything to increase coverage", 11:37: "Close them all in one go all the gaps").

The self-test of 1 Jan 2027 skipped 97 API checks as having nothing to call them with: an endpoint such as
/projects/{project}/tradeoffs/{tid} needs a trade-off, and the run had none. Before the matrix, this makes one of each
kind in the run's own model and project, through the same calls the screens make (the API scenarios' and the writes' own
bodies), so the
matrix finds their ids in their lists (api_matrix.discover). What lives in the run's model or project goes with them at
the end of the run; what lives outside them (a ticket, a request, a metamodel draft, a merge request) is taken back right
after the matrix (remove()). A step that cannot be made is said in the log and its endpoints stay skipped, saying what was
read (D1384); nothing here fails the run.
"""

from __future__ import annotations

from datetime import date

from . import api_scenarios as S

SU, AR, RV = S.SU, S.AR, S.RV


def plan(ids: dict[str, str]) -> tuple[list[dict], list[dict]]:
    """The steps that make the data, and those that take back what lives outside the run's model and project (pure)."""
    sid = ids.get("sid", "run")
    m, other, p = ids.get("model") or "", ids.get("other_model") or "", ids.get("project") or ""
    t = f"self_test_{sid} seed"
    rv_user = f"svc-self-test-{sid}-report-viewer"
    today = date.today().isoformat()
    steps: list[dict] = []
    back: list[dict] = []
    if m:
        M = f"/api/v1/models/{m}"
        steps += [
            S.st("a tag of the run's model", "post", f"{M}/tags?wait=true", SU, {"name": f"{t} tag"}, ok={200, 201, 202}),
            S.st("a backup of the run's model", "post", f"{M}/backups", SU, {"note": t}, ok={200, 202}, save="btask",
                 save_at="task", until={"path": "/api/v1/tasks/{btask}", "status": ["done"], "seconds": 300}),
            S.st("a metamodel draft on the run's model", "post", "/api/v1/metamodel-drafts", SU,
                 {"kind": "changes", "target": m, "name": f"{t} draft"}, save="draft"),
        ]
        back.append(S.st("the metamodel draft rejected", "post", "/api/v1/metamodel-drafts/{draft}/reject", SU,
                         {"reason": f"{t}: done with"}, ok={200}))
        steps += [
            S.st("a discovery source of the run's model (pushed to, reads nothing)", "post", f"{M}/discovery-sources", SU,
                 {"name": f"{t} source", "kind": "push"}, ok={200, 201}, save="dsrc", save_from="id"),
            S.st("an Excel load into the run's model, previewed and never added", "post", f"{M}/loads", AR, ok={200, 201, 202},
                 data="deliveries/good.xlsx", save="load", save_from="load.id",
                 until={"path": "/api/v1/loads/{load}", "status": ["previewed"], "seconds": 300}),
        ]
        back += [S.st("the discovery source deleted", "delete", "/api/v1/discovery-sources/{dsrc}", SU, ok={200, 204}),
                 S.st("the load deleted before it is added", "delete", "/api/v1/loads/{load}", AR, ok={200, 204})]
        if other:
            steps += [
                S.st("a gap analysis of the run's two models", "post", "/api/v1/gaps", SU,
                     {"store_in": m, "name": f"{t} gap", "baseline": {"kind": "model", "id": other},
                      "target": {"kind": "model", "id": m}, "template": "all"}, ok={200, 201, 202}, save="gtask",
                     save_at="task", until={"path": "/api/v1/tasks/{gtask}", "status": ["done"], "seconds": 300}),
                S.st("a merge request from the run's child model", "post", f"/api/v1/models/{other}/merge-requests?wait=true",
                     SU, {"note": f"{t} please merge"}, ok={200, 201}, save="mr", save_from="id"),
            ]
            back.append(S.st("the merge request withdrawn", "post", "/api/v1/merge-requests/{mr}/withdraw", SU,
                             {"note": f"{t}: done with"}, ok={200, 201, 204}))
    # the database measured for optimisation, as the writes do later (a report, kept as every run's is)
    steps.append(S.st("an optimisation report", "post", "/api/v1/admin/optimisation", SU, {}, ok={200, 201, 202}))
    steps.append(S.st("a service desk ticket", "post", "/api/v1/service-desk/tickets", AR,
                      {"type": "other", "title": f"{t} request", "priority": "low", "fields": {"what": f"{t}: a test"}},
                      ok={200, 201}, save="ticket", save_from="id"))
    back.append(S.st("the ticket cancelled", "post", "/api/v1/service-desk/tickets/{ticket}/cancel", AR,
                     {"note": f"{t}: done with"}, ok={200}))
    steps.append(S.st("a request to another person", "post", "/api/v1/me/requests", AR,
                      {"to": rv_user, "subject": f"{t} review", "body": "a test"}, ok={200, 201}, save="req"))
    back.append(S.st("the request closed", "post", "/api/v1/me/requests/{req}/status", RV,
                     {"status": "done", "note": f"{t}: done with"}, ok={200}))
    if p:
        b = f"/api/v1/projects/{p}"
        steps += [
            S.st("a calendar event in the run's project", "post", f"/api/v1/calendars/{p}", AR,
                 {"topic": f"{t} review", "starts_on": today}),
            S.st("a tracking sheet in the run's project", "post", f"/api/v1/tracking-sheets/{p}", AR,
                 {"name": f"{t} actions", "columns": ["Name", "Owner"]}),
            S.st("a trade-off", "post", f"{b}/tradeoffs", AR, {"question": f"{t} one cloud or two?"}),
            S.st("a canvas", "post", f"{b}/canvases", AR, {"name": f"{t} canvas", "kind": "current"}),
            S.st("a second canvas, to compare", "post", f"{b}/canvases", AR, {"name": f"{t} canvas 2", "kind": "target"}),
            S.st("a journey", "post", f"{b}/journeys", AR, {"name": f"{t} journey"}),
            S.st("a second journey, to compare", "post", f"{b}/journeys", AR, {"name": f"{t} journey 2"}),
            S.st("an operating model", "post", f"{b}/operating-models", AR, {"name": f"{t} operating model"}),
            S.st("a Monte Carlo study", "post", f"{b}/monte-carlo", AR, {"name": f"{t} study", "kind": "risk"},
                 ok={200, 201}, save="study"),
            S.st("the study's inputs: one risk, its chance and its loss", "put", f"{b}/monte-carlo/{{study}}", AR,
                 {"runs": 2000, "inputs": [{"name": f"{t} supplier fails", "chance": 0.3, "low": 1000, "likely": 5000,
                                            "high": 20000, "source": "the self-test"}]}, ok={200}),
            S.st("a Monte Carlo run of the study", "post", f"{b}/monte-carlo/{{study}}/run", AR, {}, ok={200, 201, 202}),
            S.mc("a document class in phase A (an AI's call)", "add_document_class",
                 {"project": p, "phase": "A", "name": f"{t} documents"}, who=AR, save="item", save_from="id"),
            dict(S.st("a planned document in it (a title, its file to come: nothing for Documents to store)", "post",
                      f"{b}/items/{{item}}/documents", AR, ok={200, 201}), form_only={"title": f"{t} planned document"}),
            S.mc("a scenario assessment (an AI's call, confirmed)", "record_scenario_assessment",
                 {"project": p, "title": f"{t} assessment", "scenarios": [{"model": m, "score": 6, "notes": "the self-test"}],
                  "recommendation": "the self-test", "governance": "none"}, who=AR, confirm=True),
            S.st("a repository tag", "post", f"{b}/repo-tags", AR, {"name": f"{t} tag"}),
            S.st("a file of the project's own", "post", f"{b}/other-uploads", AR, ok={200, 201}, data="deliveries/good.xlsx"),
        ]
    return steps, back


def _run(base: str, steps: list[dict], tokens: dict[str, str], saved: dict[str, str], log, word: str) -> tuple[int, int]:
    """Each step once, in order; one that fails is said and the rest go on. (made, not made)."""
    made = missed = 0
    for s in steps:
        missing = [k for k in S._left([s["path"], s.get("body")]) if k not in saved]
        if missing:
            missed += 1
            log(f"seed data: {s['what']}: {word} (an earlier step did not keep {', '.join(missing)})")
            continue
        try:
            if s.get("form_only"):                 # a form with no file (a planned document), as the screen sends it
                status, answer = S.upload_parts(base, S._fill(s["path"], saved), tokens.get(s["who"]) or "", {},
                                                S._fill(s["form_only"], saved))
            else:
                status, answer, _rq = S._do(base, s, tokens.get(s["who"]) or "", saved)
            got, why = S.check(s, status, answer, saved)
            if got == "passed" and s.get("save"):
                v = S._keep(s, answer, saved)
                if v:
                    saved[s["save"]] = v
            if got == "passed" and s.get("until"):
                got, why = S.wait_for(base, tokens.get(s["who"]) or "", s["until"], saved)
        except Exception as exc:  # noqa: BLE001 - seed data never stops the run
            got, why = "failed", str(exc).splitlines()[0][:200]
        if got in ("passed", "warning"):
            made += 1
        else:
            missed += 1
            log(f"seed data: {s['what']}: {word}: {str(why)[:300]}")
    return made, missed


def make(base: str, tokens: dict[str, str], ids: dict[str, str], log=print) -> dict:
    """Makes the data (before the API matrix); what remove() needs back."""
    steps, back = plan(ids)
    saved: dict[str, str] = {}
    made, missed = _run(base, steps, tokens, saved, log, "not made")
    log(f"seed data: {made} of {len(steps)} kinds of test data made for the API matrix" + (f", {missed} not" if missed else ""))
    return {"saved": saved, "back": back}


def remove(base: str, tokens: dict[str, str], made: dict | None, log=print) -> None:
    """Takes back what lives outside the run's model and project (after the matrix and the writes)."""
    if not made:
        return
    _run(base, made.get("back") or [], tokens, dict(made.get("saved") or {}), log, "not taken back")
