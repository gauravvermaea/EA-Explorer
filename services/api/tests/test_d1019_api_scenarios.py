"""D1019: the API scenarios (owner, 30 Nov 2026, 16:25-16:31): each screen's or workflow's calls in order, positive and
negative, each making and removing its own data, checking the data read back and the words of each refusal; documented
in docs/api-scenarios.md, made from the catalogue."""
import re
from pathlib import Path

import pytest

from eax.testing import api_scenarios as a

IDS = {"sid": "abc123def456", "model": "11111111-1111-1111-1111-111111111111",
       "other_model": "22222222-2222-2222-2222-222222222222", "project": "33333333-3333-3333-3333-333333333333"}
CAT = a.catalogue(IDS)
ROOT = Path(__file__).resolve().parents[3]


def test_many_scenarios_both_kinds_unique_ids():
    ids = [s["id"] for s in CAT]
    assert len(ids) == len(set(ids)) >= 85
    kinds = {s["kind"] for s in CAT}
    assert kinds == {"positive", "negative"}
    assert sum(s["kind"] == "negative" for s in CAT) >= 30 and sum(s["kind"] == "positive" for s in CAT) >= 30


@pytest.mark.parametrize("sc", CAT, ids=[s["id"] for s in CAT])
def test_every_placeholder_is_kept_by_an_earlier_step(sc):
    kept = set()
    for part in ("steps", "cleanup"):
        for s in sc[part]:
            left = set(a._left([s["path"], s.get("body"), s.get("shows"), s.get("hides"), s.get("has"), s.get("finds"),
                                (s.get("until") or {}).get("path")]))
            if s.get("until"):
                left -= {s["save"]} if s.get("save") else set()
            assert left <= kept, (sc["id"], s["what"], left - kept)
            if s.get("save"):
                kept.add(s["save"])


@pytest.mark.parametrize("sc", CAT, ids=[s["id"] for s in CAT])
def test_every_name_it_makes_is_the_runs_own(sc):
    for s in sc["steps"] + sc["cleanup"]:
        body = s.get("body") if isinstance(s.get("body"), dict) else {}
        for k in ("name", "title", "topic", "question", "keycloak_role", "key"):
            v = body.get(k)
            if isinstance(v, str) and v.strip():
                assert v.removeprefix("custom:").startswith(f"self_test_{IDS['sid']}"), (sc["id"], s["what"], k, v)
        v = body.get("path")
        if isinstance(v, str) and not v.startswith(("/", "{")):
            assert v.startswith(f"self_test_{IDS['sid']}"), (sc["id"], s["what"], "path", v)


@pytest.mark.parametrize("sc", CAT, ids=[s["id"] for s in CAT])
def test_paths_stay_in_the_runs_fixtures_or_its_own_model(sc):
    for s in sc["steps"] + sc["cleanup"]:
        for _kind, ident in re.findall(r"/api/v1/(models|projects|calendars|tracking-sheets)/([^/?]+)", s["path"]):
            made = ident.startswith("{") and ident.endswith("}")           # made by the scenario itself
            # "templates": the kinds of project (/api/v1/projects/templates), a list read, never a project (D1262)
            assert made or ident in (IDS["model"], IDS["other_model"], IDS["project"], a.ZERO, "org") or \
                (ident == "templates" and s["method"] == "get"), (sc["id"], s["path"])


@pytest.mark.parametrize("sc", CAT, ids=[s["id"] for s in CAT])
def test_what_is_made_is_removed_and_shown_gone(sc):
    makes = [s for s in sc["steps"] if s["method"] == "post" and s.get("save") and not s.get("refused")
             and not s.get("until") and not s.get("save_whole") and s.get("save") not in ("root",)]
    if sc.get("kept"):          # what the API cannot delete: recorded for the run's end, or a record that ends closed
        assert any(s.get("register") for s in sc["steps"]) or "removed with the run's test data" in sc["kept"] \
            or "never deleted" in sc["kept"], sc["id"]
        return
    if makes and sc["id"] not in ("AS-59", "AS-60"):          # service desk requests are cancelled, never deleted
        removal = [s for s in sc["cleanup"] if s["method"] in ("delete", "post")]
        assert removal, (sc["id"], "makes data but has no clean-up")
        assert any(s.get("hides") or s.get("ok") == {404} or s.get("nofinds") for s in sc["cleanup"]) or sc["kind"] == "negative", \
            (sc["id"], "no read shows it gone")


@pytest.mark.parametrize("sc", [s for s in CAT if s["kind"] == "positive"], ids=lambda s: s["id"])
def test_positive_scenarios_check_the_data_not_only_the_status(sc):
    checks = [s for s in sc["steps"] if s.get("shows") or s.get("has") or s.get("finds") or s.get("until") or s.get("same_as")]
    assert checks, sc["id"]


@pytest.mark.parametrize("sc", [s for s in CAT if s["kind"] == "negative"], ids=lambda s: s["id"])
def test_negative_scenarios_are_refusals_and_say_why(sc):
    refusals = [s for s in sc["steps"] if s.get("refused") or s.get("refusal") or (s.get("ok") or set()) <= {400, 404, 409}]
    assert refusals, sc["id"]


def test_missing_data_is_checked_by_its_words():
    said = [s["says"] for sc in CAT for s in sc["steps"] if s.get("refusal") and s.get("says")]
    assert len(said) >= 35
    for words in ("Give the task a title.", "Name the canvas.", "Give the entity a name.", "Type the model's name exactly",
                  "Give the webhook a name.", "The emotion is from -2"):
        assert words in said


# ---------------------------------------------------------------- the checks
def test_check_status_then_words():
    s = a.bad("no title", "post", "/x", {}, "Give the task a title.")
    assert a.check(s, 400, {"message": "Give the task a title."}, {})[0] == "passed"
    assert a.check(s, 400, {"message": "Something else."}, {})[0] == "failed"
    assert a.check(s, 400, {}, {})[0] == "failed"                               # a refusal must say why
    assert a.check(s, 400, {"message": "Traceback (most recent call last)"}, {})[0] == "failed"
    assert a.check(s, 201, {"id": "x"}, {})[0] == "failed"                      # saved: the refusal did not happen
    assert a.check(a.bad("x", "post", "/x", {}), 400, {"errors": {"json": {"name": ["Missing data"]}}}, {})[0] == "passed"


def test_check_the_data_read_back():
    s = a.st("read", "get", "/x", shows="{t} a", has={"status": "Done"}, finds={"title": "{t} a", "status": "Done"})
    good = {"tasks": [{"title": "T a", "status": "Done"}], "status": "Done"}
    assert a.check(s, 200, good, {"t": "T"})[0] == "passed"
    assert a.check(s, 200, {"tasks": [{"title": "T a", "status": "To do"}], "status": "Done"}, {"t": "T"})[0] == "failed"
    assert a.check(s, 200, {**good, "status": "To do"}, {"t": "T"})[0] == "failed"
    assert a.check(a.gone("gone", "/x", "T a"), 200, good, {})[0] == "failed"
    assert a.check(a.gone("gone", "/x", "T a"), 200, {"tasks": []}, {})[0] == "passed"
    assert a.check(a.st("r", "get", "/x", has={"description": "w"}), 200, {"entity": {"description": "w"}}, {})[0] == "passed"


def test_refused_roles():
    s = a.no("rv", "post", "/x", a.RV)
    assert a.check(s, 403, {}, {})[0] == "passed" and a.check(s, 404, {}, {})[0] == "passed"
    assert a.check(s, 201, {}, {})[0] == "failed"


def test_match_starts_with_and_bools():
    data = {"models": [{"kind": "template", "name": "TOGAF"}, {"kind": "template", "name": "ArchiMate 4 root", "id": "r"}]}
    assert a.match(data, {"kind": "template", "name": "ArchiMate 4*"})["id"] == "r"
    assert a.match({"x": [{"pinned": False}]}, {"pinned": True}) is None
    assert a.match({"x": [{"pinned": True}]}, {"pinned": True}) is not None


# ---------------------------------------------------------------- one scenario, run against a stand-in API
class FakeApi:
    """Answers as the API would; fails the step named, and records every call."""

    def __init__(self, fail_at: str = ""):
        self.calls, self.items, self.fail_at = [], {}, fail_at

    def __call__(self, base, method, path, token, body=None, timeout=60):
        self.calls.append((method.upper(), path))
        if self.fail_at and self.fail_at in path and method.upper() == "PUT":
            return 500, {"message": "boom"}
        if method.upper() == "POST" and path.endswith("/tasks"):
            if not (body or {}).get("title"):
                return 400, {"message": "Give the task a title."}
            self.items["1"] = {"id": "1", "title": body["title"], "status": "To do"}
            return 201, self.items["1"]
        if method.upper() == "PUT":
            self.items["1"].update(body)
            return 200, self.items["1"]
        if method.upper() == "DELETE":
            self.items.pop("1", None)
            return 200, {}
        return 200, {"tasks": list(self.items.values())}


def _task_scenario():
    return next(s for s in a.catalogue(IDS) if s["id"] == "AS-21")


def test_a_scenario_runs_its_steps_and_its_clean_up(monkeypatch):
    api = FakeApi()
    monkeypatch.setattr(a, "call", api)
    out, detail, _, _ = a.run_one("http://x", _task_scenario(), {a.AR: "t", a.SU: "t"})
    assert out == "passed", detail
    assert ("DELETE", f"/api/v1/projects/{IDS['project']}/tasks/1") in api.calls and not api.items


def test_a_failed_step_still_cleans_up(monkeypatch):
    api = FakeApi(fail_at="/tasks/1")
    monkeypatch.setattr(a, "call", api)
    out, detail, req, ans = a.run_one("http://x", _task_scenario(), {a.AR: "t", a.SU: "t"})
    assert out == "failed" and "move it to Done" in detail and req.startswith("PUT") and "500" in ans
    assert ("DELETE", f"/api/v1/projects/{IDS['project']}/tasks/1") in api.calls and not api.items


def test_a_missing_role_skips_the_scenario():
    got = []
    counts = a.run("http://x", {a.SU: "t"}, {**IDS}, lambda *x, **k: got.append(x), only={a.name_of(_task_scenario())})
    assert counts["skipped"] == 1 and got[0][1] == "skipped" and "architect" in got[0][2]


# ---------------------------------------------------------------- the documentation and the wiring
def test_the_documentation_is_in_step():
    doc = (ROOT / "docs" / "api-scenarios.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    assert doc == a.doc_markdown(), "run: cd services/api && python -m eax.testing.api_scenarios"


def test_the_suite_is_known_everywhere():
    from eax.testing import FULL_SUITES, SUITES, store
    assert "api-scenario" in SUITES and "api-scenario" in FULL_SUITES
    assert store.clean_suites(["api-scenario"]) == ["api-scenario"]
    ops = (ROOT / "services" / "ops" / "testruns.py").read_text(encoding="utf-8")
    assert '"api", "api-scenario", "ui"' in ops
    js = (ROOT / "services" / "web" / "src" / "selfTestDriver.js").read_text(encoding="utf-8")
    assert '"api-scenario"' in js
    run = (ROOT / "services" / "api" / "eax" / "testing" / "run.py").read_text(encoding="utf-8")
    assert 'if "api-scenario" in suites' in run and "api_scenarios.run(" in run


# ---------------------------------------------------------------- the older API writes, now with their data checked
def test_the_older_writes_are_read_back():
    from eax.testing import api_writes as aw
    w = aw.plan(IDS, IDS["sid"])
    checked = [x for x in w if x["what"].endswith("(checked)")]
    assert len(checked) >= 60
    i = next(i for i, x in enumerate(w) if x["area"] == "project tasks" and x["what"] == "add a task")
    assert w[i + 1]["shows"] == f'"self_test_{IDS["sid"]} task"' and w[i + 1]["method"] == "get"
    j = next(i for i, x in enumerate(w) if x["area"] == "project tasks" and x["what"] == "change its status")
    assert w[j + 1]["finds"] == {"title": f"self_test_{IDS['sid']} task", "status": "Done"}
    k = next(i for i, x in enumerate(w) if x["area"] == "project tasks" and x["what"] == "delete it")
    assert w[k + 1]["hides"] == f'"self_test_{IDS["sid"]} task"'
    r = next(i for i, x in enumerate(w) if x["area"] == "webhooks" and x.get("refused"))
    assert w[r + 1]["hides"] == f'"self_test_{IDS["sid"]} refused"'
    ren = next(x for x in checked if x["area"] == "webhooks" and "new name" in x["what"])
    assert ren["shows"] == f'"self_test_{IDS["sid"]} hook changed"'
    assert not any(x["area"] == "model KPIs" and "no longer" in x["what"] for x in checked)   # kept in the trend so far
    assert not any("note a discussion" in x["what"] for x in checked)                          # notes are not listed


def test_the_older_writes_fail_on_wrong_data(monkeypatch):
    from eax.testing import api_writes as aw
    steps = [dict(area="sites", what="the list holds it (checked)", method="get", path="/s", who="super-admin", ok={200},
                  shows='"x site"'),
             dict(area="sites", what="the list no longer holds it (checked)", method="get", path="/s", who="super-admin",
                  ok={200}, hides='"x site"'),
             dict(area="sites", what="the list holds the change (checked)", method="get", path="/s", who="super-admin",
                  ok={200}, finds={"name": "x site", "note": "new"})]
    monkeypatch.setattr(aw, "plan", lambda ids, sid: steps)
    monkeypatch.setattr(aw, "call", lambda *a, **k: (200, {"sites": [{"name": "x site", "note": "old"}]}))
    got = []
    aw.run("http://x", {"super-admin": "t"}, IDS, lambda name, outcome, *a, **k: got.append((name, outcome)))
    assert [o for _, o in got] == ["passed", "failed", "failed"]


# ---------------------------------------------------------------- batch 2: kept for the run's end, and the risky ones
def test_batch_two_covers_what_the_api_cannot_delete_and_what_touches_shared_data():
    by = {s["id"]: s for s in CAT}
    assert by["AS-68"]["kept"] and [s["register"] for s in by["AS-68"]["steps"] if s.get("register")] == ["project", "model"]
    assert by["AS-84"]["risky"] and by["AS-85"]["risky"] and not by["AS-82"]["risky"]
    titles = " ".join(s["screen"] for s in CAT)
    for screen in ("Imports", "Metamodel drafts", "Gap analysis", "Common analysis", "Model › Merge", "Model › Publishing",
                   "Model › Restore", "Admin › Settings transfer"):
        assert screen in titles


def test_risky_scenarios_are_skipped_without_the_risky_suite():
    got = []
    risky = {a.name_of(s) for s in CAT if s["risky"]}
    a.run("http://x", {r: "t" for r in (a.SU, a.AR)}, dict(IDS), lambda *x, **k: got.append(x), only=risky)
    assert len(got) == 2 and all(x[1] == "skipped" and "--risky" in x[2] for x in got)


def test_same_as_compares_with_what_was_read_before():
    s = a.st("again", "get", "/s", same_as="before")
    assert a.check(s, 200, {"a": 1}, {"before": '{"a": 1}'})[0] == "passed"
    out, why = a.check(s, 200, {"a": 2}, {"before": '{"a": 1}'})
    assert out == "failed" and "a: 1 -> 2" in why
    assert a._keep(a.st("w", "get", "/s", save="x", save_whole=True), {"b": 1, "a": 2}, {}) == '{"a": 2, "b": 1}'


def test_batch_three_covers_the_rest():
    screens = " ".join(s["screen"] for s in CAT)
    for screen in ("Governance Log", "Enterprise discovery", "Data quality", "Project › Monte Carlo", "Project › Agile",
                   "Viewpoints", "Archive", "Requests", "Admin › People"):
        assert screen in screens
    assert len(CAT) >= 102


def test_the_purge_takes_the_scenarios_governance_records_too():
    text = (ROOT / "services/api/eax/testing/fixtures.py").read_text(encoding="utf-8")
    assert '"u": f"self\\\\_test\\\\_{sid}\\\\_%"' in text and "title LIKE :n OR title LIKE :u" in text


# ---------------------------------------------------------------- the calendar link (owner, 30 Nov 2026, 17:27)
def test_the_calendar_link_is_read_after_each_change_with_no_sign_in():
    sc = next(s for s in CAT if s["id"] == "AS-103")
    reads = [s for s in sc["steps"] if s["path"] in ("{feed}", "{feed2}") and s["method"] == "get"]
    assert len(reads) >= 4 and all(s["who"] == a.NOBODY for s in reads)
    order = [s["what"] for s in sc["steps"]]
    added_first, read_first = order.index("add an all-day event"), order.index("the link, read with no sign-in, holds it")
    added_more = order.index("add a weekly event, Mondays and Wednesdays, four times")
    read_again = order.index("the link holds all three, the time and the repeat")
    assert added_first < read_first < added_more < read_again
    follows = next(s for s in reads if s["what"].startswith("the link follows"))
    assert follows["hides"] and "EXDATE;VALUE=DATE:20261209" in follows["shows"]
    assert a.NOBODY not in a.roles_of(sc)


def test_a_call_with_no_sign_in_sends_no_token(monkeypatch):
    seen = []
    monkeypatch.setattr(a, "call", lambda base, method, path, token, body=None, timeout=60: seen.append(token) or
                        (200, "BEGIN:VCALENDAR\r\nSUMMARY:x\r\n"))
    sc = {"id": "T", "steps": [a.st("read", "get", "/f.ics", a.NOBODY, shows="SUMMARY:x")], "cleanup": []}
    out, *_ = a.run_one("http://x", sc, {a.SU: "t"})
    assert out == "passed" and seen == [None]


def test_the_organisation_calendar_is_tested_too():
    sc = next(s for s in CAT if s["id"] == "AS-105")
    assert all("/api/v1/calendars/org" in s["path"] or s["path"].startswith("{") for s in sc["steps"] + sc["cleanup"])
    reads = [s for s in sc["steps"] if s["path"] == "{feed}"]
    assert len(reads) == 3 and all(s["who"] == a.NOBODY for s in reads)
    adds = [s for s in sc["steps"] if s["method"] == "post" and s["path"] == "/api/v1/calendars/org"]
    assert len(adds) == 3 and all(s["who"] == a.SU for s in adds)
    neg = next(s for s in CAT if s["id"] == "AS-106")
    assert sum(1 for s in neg["steps"] if s.get("says") == "kept by Super Admins") == 3
    text = (ROOT / "services/api/eax/testing/fixtures.py").read_text(encoding="utf-8")
    assert "DELETE FROM proj.cal_events WHERE project_id IS NULL" in text and "DELETE FROM proj.cal_feeds" in text


# ---------------------------------------------------------------- Documents' OCR (owner, 30 Nov 2026, 17:42)
def test_the_ocr_scenario_turns_it_on_watches_it_and_turns_it_off():
    sc = next(s for s in CAT if s["id"] == "AS-107")
    whats = [s["what"] for s in sc["steps"]]
    on, watch, off = whats.index("switch OCR on"), whats.index("it keeps working: read every 30 seconds for 150 seconds"), \
        whats.index("switch OCR off")
    assert on < watch < off
    w = sc["steps"][watch]["watch"]
    assert 120 <= w["seconds"] <= 180 and w["advances"] == "checked_at"
    assert sc["cleanup"][0]["body"] == {"documents_ocr": False}            # off whatever happened
    assert sc["steps"][0]["skip_if"] == {"on": True}                        # never switched off when someone had it on


class Clock:
    def __init__(self):
        self.now = 0.0

    def time(self):
        return self.now

    def sleep(self, s):
        self.now += s


def _ocr(answers):
    seq = iter(answers)
    return lambda base, method, path, token, body=None, timeout=60: (200, next(seq))


def test_watch_needs_every_read_to_hold_and_the_check_to_move(monkeypatch):
    c = Clock()
    monkeypatch.setattr(a.time, "time", c.time)
    monkeypatch.setattr(a.time, "sleep", c.sleep)
    step = a.st("watch", "get", "/ocr", has={"on": True}, one_of={"state": ["running", "done"]},
                watch={"seconds": 60, "every": 30, "advances": "checked_at"})
    sc = {"id": "T", "steps": [step], "cleanup": []}
    good = [{"on": True, "state": "running", "checked_at": str(i)} for i in range(5)]
    monkeypatch.setattr(a, "call", _ocr(good))
    assert a.run_one("http://x", sc, {a.SU: "t"})[0] == "passed"
    still = [{"on": True, "state": "running", "checked_at": "same"}] * 5
    monkeypatch.setattr(a, "call", _ocr(still))
    out, why, *_ = a.run_one("http://x", sc, {a.SU: "t"})
    assert out == "failed" and "did not move" in why
    broke = [{"on": True, "state": "running", "checked_at": "1"}, {"on": False, "state": "off", "checked_at": "2"}] * 3
    monkeypatch.setattr(a, "call", _ocr(broke))
    out, why, *_ = a.run_one("http://x", sc, {a.SU: "t"})
    assert out == "failed" and "read 2 of the watch" in why


def test_poll_waits_until_it_holds_and_skip_if_leaves_it_alone(monkeypatch):
    c = Clock()
    monkeypatch.setattr(a.time, "time", c.time)
    monkeypatch.setattr(a.time, "sleep", c.sleep)
    step = a.st("until on", "get", "/ocr", has={"on": True}, poll={"seconds": 60, "every": 10})
    monkeypatch.setattr(a, "call", _ocr([{"on": False}, {"on": False}, {"on": True}]))
    assert a.run_one("http://x", {"id": "T", "steps": [step], "cleanup": []}, {a.SU: "t"})[0] == "passed"
    monkeypatch.setattr(a, "call", _ocr([{"on": False}] * 20))
    out, why, *_ = a.run_one("http://x", {"id": "T", "steps": [step], "cleanup": []}, {a.SU: "t"})
    assert out == "failed" and "after 60 s" in why
    first = a.st("status", "get", "/ocr", skip_if={"on": True}, skip_why="already on")
    monkeypatch.setattr(a, "call", _ocr([{"on": True}]))
    out, why, *_ = a.run_one("http://x", {"id": "T", "steps": [first], "cleanup": []}, {a.SU: "t"})
    assert out == "skipped" and "already on" in why
    assert a._keep(a.st("w", "get", "/s", save="was", save_from="on"), {"on": False}, {}) == "false"
