"""D1263 (owner, 22 Dec 2026, 08:34): "add for each project a trade off screen for helping come to architecture tradeoff.
A project can have one or more trade offs for various architecture alternates": the question, the criteria, the options
with pros and cons, what criteria each supports, what vision, principles and requirements each satisfies (the sponsor's
asks and key questions too), what is selected (one or more), notes, why, who signed off; and (08:49) "when selected then
also select what aspects of criteria are satisfied in each option and what all criteria will be met in the final
selection with one or more options and what will not be met". What can be abused here, each tested below: a link to an
item that is not the project's (refused, so no name of another model is read); a score or weight outside 1 to 5; a
criterion an option is scored on or taken for that the trade-off does not have; very long text (cut); a change after
sign-off (refused); sending without a selection or a reason (refused)."""
import io
import json
from pathlib import Path

import pytest

from eax import tradeoffs as to
from eax.metamodel_edit import EditError

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
WEB = REPO / "services" / "web" / "src"

KNOWN = {"vision": {"g1": "G1 New claims platform live by Q2 2027", "g2": "G2 Settle simple claims in 48 h"},
         "principle": {"7": "Cloud first, managed services", "8": "Open standards", "9": "Compliance by design"},
         "requirement": {"r12": "R-12 Keep claim documents 7 years", "r19": "R-19 Open a document in under 2 s"},
         "ask": {"Cut claims handling cost by 20%": "Cut claims handling cost by 20%"},
         "question": {"kq3": "Q3 Where do claim documents live after migration?"}}


def _crit():
    return to.clean_criteria([
        {"name": "Keeps documents legally for 7 years", "weight": 5, "sources": [{"kind": "requirement", "ref": "r12"}]},
        {"name": "Total cost over 5 years", "weight": 4, "sources": [{"kind": "ask", "ref": "Cut claims handling cost by 20%"}]},
        {"name": "Time to deliver", "weight": 4},
        {"name": "Fits the claims platform", "weight": 3},
        {"name": "Avoids lock-in", "weight": 3, "sources": [{"kind": "principle", "ref": "8"}]},
        {"name": "Operational risk", "weight": 2}], KNOWN)


def _sample():
    crit = _crit()
    ids = [c["id"] for c in crit]
    sc = lambda xs: dict(zip(ids, xs, strict=True))  # noqa: E731
    opts = to.clean_options([
        {"name": "Extend the current document system", "scores": sc([5, 3, 4, 2, 2, 4]), "selected": True, "taken_for": [ids[0]],
         "part": "its approved retention rules", "pros": ["Approved by Legal", " "], "cons": "Old hardware\nSlow",
         "links": [{"kind": "requirement", "ref": "r12"}, {"kind": "principle", "ref": "9"}, {"kind": "principle", "ref": "7", "effect": "against"}]},
        {"name": "Cloud document store", "scores": sc([4, 4, 3, 5, 4, 3]), "selected": True, "taken_for": ids[1:],
         "links": [{"kind": "vision", "ref": "g2"}, {"kind": "principle", "ref": "7"}, {"kind": "principle", "ref": "8"},
                   {"kind": "requirement", "ref": "r19"}, {"kind": "ask", "ref": "Cut claims handling cost by 20%"},
                   {"kind": "question", "ref": "kq3"}]},
        {"name": "The platform's own storage", "scores": sc([3, 4, 5, 4, 1, 3]),
         "links": [{"kind": "vision", "ref": "g1"}, {"kind": "requirement", "ref": "r19"}, {"kind": "principle", "ref": "8", "effect": "against"}]},
    ], crit, KNOWN)
    return {"question": "Where should claim documents live after the move?", "criteria": crit, "options": opts}


# ---------------------------------------------------------------- cleaning
def test_criteria_are_named_weighed_and_traced_to_the_projects_own_items():
    crit = _crit()
    assert [c["weight"] for c in crit] == [5, 4, 4, 3, 3, 2]
    assert crit[0]["sources"] == [{"kind": "requirement", "ref": "r12", "label": "R-12 Keep claim documents 7 years"}]
    assert len({c["id"] for c in crit}) == 6
    # an id sent is kept when it is a plain key used once (options sent in the same call name their criteria by it)
    assert [c["id"] for c in to.clean_criteria([{"id": "cost", "name": "a"}, {"id": "cost", "name": "b"}, {"id": "<x>", "name": "c"}], KNOWN)][0] == "cost"
    ids = [c["id"] for c in to.clean_criteria([{"id": "cost", "name": "a"}, {"id": "cost", "name": "b"}, {"id": "<x>", "name": "c"}], KNOWN)]
    assert ids[1] != "cost" and ids[2] != "<x>"
    kept = to.clean_criteria([{**crit[0], "name": "Renamed"}, {"name": "New", "weight": "2"}], KNOWN, crit)
    assert kept[0]["id"] == crit[0]["id"] and kept[1]["id"] not in {c["id"] for c in crit}       # an id is kept, a new one made
    with pytest.raises(EditError, match="needs a name"):
        to.clean_criteria([{"name": " "}], KNOWN)
    with pytest.raises(EditError, match="Two criteria are called"):
        to.clean_criteria([{"name": "Cost"}, {"name": "cost"}], KNOWN)
    for w in (0, 6, "x", 2.5):
        with pytest.raises(EditError, match="1 to 5|from 1 to 5"):
            to.clean_criteria([{"name": "Cost", "weight": w}], KNOWN)
    with pytest.raises(EditError, match="At most 30"):
        to.clean_criteria([{"name": f"c{i}"} for i in range(31)], KNOWN)
    assert len(to.clean_criteria([{"name": "x" * 500, "description": "y" * 5000}], KNOWN)[0]["name"]) == 200


def test_a_link_to_an_item_the_project_does_not_have_is_refused():
    """What can be abused: pointing to another project's principle or a model outside the project: only the project's
    own items are taken, so nothing outside it is ever named."""
    with pytest.raises(EditError, match="No such principle in this project"):
        to.clean_criteria([{"name": "Cost", "sources": [{"kind": "principle", "ref": "999"}]}], KNOWN)
    with pytest.raises(EditError, match="A link is to one of"):
        to.clean_criteria([{"name": "Cost", "sources": [{"kind": "entity", "ref": "x"}]}], KNOWN)
    with pytest.raises(EditError, match="satisfies, partly or against"):
        to.clean_ref({"kind": "vision", "ref": "g1", "effect": "loves"}, KNOWN, effect=True)
    # one the trade-off already held, since gone from the project, is kept as it was (nothing lost silently)
    had = {("principle", "old"): {"kind": "principle", "ref": "old", "label": "A retired principle"}}
    assert to.clean_ref({"kind": "principle", "ref": "old"}, KNOWN, before=had)["label"] == "A retired principle"
    # a trade-off answers a key question or an ask, nothing else
    with pytest.raises(EditError, match="key question, ask"):
        to._refs([{"kind": "vision", "ref": "g1"}], KNOWN, to.ANSWERS)


def test_options_are_lettered_scored_1_to_5_and_only_on_their_own_criteria():
    t = _sample()
    a, b, c = t["options"]
    assert [o["letter"] for o in t["options"]] == ["A", "B", "C"]
    assert a["pros"] == ["Approved by Legal"] and a["cons"] == ["Old hardware", "Slow"]
    assert a["links"][2]["effect"] == "against" and b["links"][0]["effect"] == "satisfies"
    assert c["selected"] is False and c["taken_for"] == [] and c["part"] == ""      # not selected: nothing taken from it
    crit = t["criteria"]
    with pytest.raises(EditError, match="from 1 to 5"):
        to.clean_options([{"name": "X", "scores": {crit[0]["id"]: 7}}], crit, KNOWN)
    with pytest.raises(EditError, match="scored on a criterion this trade-off does not have"):
        to.clean_options([{"name": "X", "scores": {"cnot": 3}}], crit, KNOWN)
    with pytest.raises(EditError, match="taken for a criterion this trade-off does not have"):
        to.clean_options([{"name": "X", "selected": True, "taken_for": ["cnot"]}], crit, KNOWN)
    with pytest.raises(EditError, match="Option B needs a name"):
        to.clean_options([{"name": "X"}, {"name": ""}], crit, KNOWN)
    with pytest.raises(EditError, match="Two options are called"):
        to.clean_options([{"name": "X"}, {"name": "x"}], crit, KNOWN)
    with pytest.raises(EditError, match="At most 12"):
        to.clean_options([{"name": f"o{i}"} for i in range(13)], crit, KNOWN)
    with pytest.raises(EditError, match="code of one of the project's views"):
        to.clean_options([{"name": "X", "view": "<script>"}], crit, KNOWN)
    assert to.clean_options([{"name": "X", "scores": {crit[0]["id"]: ""}}], crit, KNOWN)[0]["scores"] == {}
    # a criterion taken away takes its scores and ticks with it
    pruned = to._prune(t["options"], crit[1:])
    assert crit[0]["id"] not in pruned[0]["scores"] and pruned[0]["taken_for"] == []


# ---------------------------------------------------------------- the figures
def test_the_weighted_scores_match_the_screens_example():
    ev = to.evaluate(_sample())
    assert ev["max"] == 105
    assert [o["total"] for o in ev["options"]] == [73, 81, 72]
    assert ev["highest"] == ev["options"][1]["id"]
    assert to.score_label(5) == to.score_label(4) == "supports" and to.score_label(3) == "partly" and to.score_label(1) == "does not"
    assert to.score_label(None) == "not scored"


def test_what_the_selection_meets_criterion_by_criterion_and_item_by_item():
    """08:49: each selected option is taken for some criteria; the final selection says what is met, partly met and not met."""
    t = _sample()
    sel = to.evaluate(t)["selection"]
    assert sel["options"] == ["A", "B"]
    rows = {r["name"]: r for r in sel["criteria"]}
    assert rows["Keeps documents legally for 7 years"]["by"] == "A" and rows["Keeps documents legally for 7 years"]["score"] == 5
    assert rows["Time to deliver"]["result"] == "partly" and rows["Time to deliver"]["by"] == "B"
    assert sel["criteria_counts"] == {"met": 4, "partly": 2, "not met": 0}
    assert sel["score"] == 86 and sel["alone"] == {"A": 73, "B": 81}
    items = {i["label"]: i for i in sel["items"]}
    assert items["G1 New claims platform live by Q2 2027"]["result"] == "not met"       # only C links it, C not selected
    assert items["Cloud first, managed services"]["result"] == "met" and items["Cloud first, managed services"]["against"] == ["A"]
    assert items["Open standards"]["by"] == ["B"]
    assert sel["item_counts"]["not met"] == 1
    w = to.evaluate(t)["warnings"]
    assert any("Time to deliver is partly" in x for x in w) and any("G1 New claims platform" in x and "not met" in x for x in w)
    assert any(x.startswith("A goes against") for x in w)


def test_a_selected_option_with_nothing_ticked_is_taken_for_every_criterion():
    t = _sample()
    for o in t["options"]:
        o["selected"], o["taken_for"] = o["letter"] == "C", []
    sel = to.evaluate(t)["selection"]
    assert {r["by"] for r in sel["criteria"]} == {"C"}
    assert {r["name"]: r["result"] for r in sel["criteria"]}["Avoids lock-in"] == "not met"
    # a criterion no selected option is taken for is not met
    t = _sample()
    t["options"][1]["taken_for"] = [t["criteria"][1]["id"]]
    rows = {r["name"]: r for r in to.evaluate(t)["selection"]["criteria"]}
    assert rows["Operational risk"]["result"] == "not met" and rows["Operational risk"]["by"] is None
    assert any("Operational risk is not met: no selected option" in x for x in to.evaluate(t)["warnings"])


def test_nothing_selected_has_no_selection_and_the_status_follows_the_work():
    t = _sample()
    for o in t["options"]:
        o["selected"] = False
    assert to.evaluate(t)["selection"] is None and to.evaluate(t)["warnings"] == []
    assert to.status_of(t, None) == "weighed"
    assert to.status_of({"options": []}, None) == "open"
    assert to.status_of({"options": [{"scores": {"c": 3}}]}, None) == "open"           # one option is no trade-off yet
    assert to.status_of(_sample(), None) == "decided"
    assert to.status_of(_sample(), "Draft") == "decided"
    assert to.status_of(_sample(), "Waiting for approval") == "waiting"
    assert to.status_of(_sample(), "Rejected") == "rejected"
    assert to.status_of(_sample(), "Approved") == "signed_off"
    assert set(to.STATUSES) == {"open", "weighed", "decided", "waiting", "rejected", "signed_off"}


def test_the_decision_record_is_filled_from_the_trade_off():
    t = {**_sample(), "traded_off": "speed against retention", "why": "B is fastest to open", "consequences": ""}
    f = to.adr_fields(t, to.evaluate(t))
    assert set(f) == {"context", "options", "decision", "rationale", "consequences"}
    assert "Where should claim documents live" in f["context"] and "speed against retention" in f["context"]
    assert "B Cloud document store: weighted score 81 of 105" in f["options"]
    assert f["decision"].startswith("Selected: A Extend the current document system (its approved retention rules); B Cloud")
    assert "Combined weighted score 86 of 105" in f["decision"] and "4 met, 2 partly, 0 not met" in f["decision"]
    assert f["rationale"] == "B is fastest to open" and f["consequences"].startswith("Not fully met:")
    # every field the ADR template requires is filled, so the Governance log takes it when sent
    from eax import decisions as dec
    dec.check_required(to.ADR, {"fields": f, "title": "TO-001 x", "record_type": "Architecture", "owner": "me"})


# ---------------------------------------------------------------- the flows, with the database stood in for
class User:
    def __init__(self, name="arch", roles=("architect",)):
        self.username, self.roles = name, roles


@pytest.fixture()
def store(monkeypatch):
    """A stand-in for the rows: one project, its trade-offs in a dict, the Governance log's calls recorded."""
    s = {"rows": {}, "events": [], "gov": [], "record": None, "next": 1}
    p = {"id": 1, "guid": "11111111-1111-4111-8111-111111111111", "name": "Protea", "status": "active"}
    monkeypatch.setattr(to, "_project", lambda conn, project, user, what="read": p)
    monkeypatch.setattr(to, "choices", lambda conn, p: {k: [{"ref": r, "label": lbl, "detail": ""} for r, lbl in v.items()] for k, v in KNOWN.items()})
    monkeypatch.setattr(to, "_next_ref", lambda conn, p: f"TO-{s['next']:03d}")

    def one(conn, sql, **kw):
        if "INSERT INTO proj.tradeoffs" in sql:
            g = f"00000000-0000-4000-8000-{s['next']:012d}"
            s["rows"][g] = {"id": s["next"], "guid": g, "ref": kw["r"], "question": kw["q"], "traded_off": kw["to"], "phase": kw["ph"],
                            "answers": json.loads(kw["a"]), "criteria": json.loads(kw["c"]), "options": json.loads(kw["o"]),
                            "why": "", "consequences": "", "notes": "", "record_guid": None, "created_by": kw["u"], "changed_by": ""}
            s["next"] += 1
            return {"id": s["rows"][g]["id"], "guid": g}
        raise AssertionError(sql)
    monkeypatch.setattr(to, "_one", one)
    monkeypatch.setattr(to, "_get", lambda conn, p, tid: json.loads(json.dumps(s["rows"][tid])) if tid in s["rows"] else (_ for _ in ()).throw(EditError("No such trade-off in this project.", 404)))
    monkeypatch.setattr(to, "_save", lambda conn, t, user: s["rows"].__setitem__(t["guid"], json.loads(json.dumps(t, default=str))))
    monkeypatch.setattr(to, "_event", lambda conn, tid, user, action, note="": s["events"].append((action, note)))
    monkeypatch.setattr(to, "_record", lambda conn, p, t: s["record"] if t.get("record_guid") else None)
    from eax import governance as gv

    def add(conn, project, user, d):
        s["gov"].append(("add", d))
        s["record"] = {"id": "22222222-2222-4222-8222-222222222222", "ref": "ADR-2026-001", "approval": "Draft"}
        return {"id": s["record"]["id"]}
    monkeypatch.setattr(gv, "add", add)
    monkeypatch.setattr(gv, "update", lambda conn, project, user, rid, d: s["gov"].append(("update", rid)) or {"message": "saved"})
    monkeypatch.setattr(gv, "send_for_approval", lambda conn, project, user, rid, note="": s["gov"].append(("send", note))
                        or s["record"].update(approval="Waiting for approval") or {"message": "Asked a, b to approve ADR-2026-001."})
    monkeypatch.setattr(gv, "decide", lambda conn, project, user, rid, d, c="": s["gov"].append(("decide", d, c)) or {"message": "ADR-2026-001 is approved."})
    monkeypatch.setattr(gv, "approve_with_evidence", lambda conn, project, user, rid, reason="", n="", b=b"": s["gov"].append(("record", reason, n))
                        or s["record"].update(approval="Approved") or {"message": "ADR-2026-001 approved."})

    class Conn:
        def execute(self, sql, params=None):
            s["gov"].append(("sql", str(sql)))
            if "SET record_guid" in str(sql):          # the trade-off now points to its decision record
                for r in s["rows"].values():
                    if r["id"] == params["i"]:
                        r["record_guid"] = params["g"]
    s["conn"] = Conn()
    return s


def test_make_change_and_sign_off_a_trade_off(store):
    c, u = store["conn"], User()
    made = to.create(c, "p", u, {"question": "  Where should claim documents live?  ", "answers": [{"kind": "question", "ref": "kq3"}]})
    assert made["ref"] == "TO-001" and "now its criteria" in made["message"]
    row = store["rows"][made["id"]]
    assert row["question"] == "Where should claim documents live?" and row["answers"][0]["label"].startswith("Q3")
    s = _sample()
    assert to.change(c, "p", u, made["id"], {"criteria": s["criteria"], "options": s["options"]})["message"] == "TO-001 saved."
    assert to.change(c, "p", u, made["id"], {"criteria": s["criteria"]})["message"] == "Nothing changed."
    # not ready: no reason yet
    with pytest.raises(EditError, match="say why it was selected first"):
        to.signoff(c, "p", u, made["id"], {"action": "send"})
    to.change(c, "p", u, made["id"], {"why": "B is fastest; A's retention rules are kept"})
    out = to.signoff(c, "p", u, made["id"], {"action": "send", "note": "please"})
    assert out["message"].startswith("TO-001: Asked")
    add = next(x for x in store["gov"] if x[0] == "add")[1]
    assert add["kind"] == to.ADR and add["record_type"] == "Architecture" and add["fields"]["rationale"].startswith("B is fastest")
    assert add["related"].endswith(f"/tradeoffs/{made['id']}")
    with pytest.raises(EditError, match="already waiting"):
        to.signoff(c, "p", u, made["id"], {"action": "send"})
    # changed while waiting: the record brought up to date (the Governance log withdraws the request)
    msg = to.change(c, "p", u, made["id"], {"notes": "seen by Legal"})["message"]
    assert "request is withdrawn; send it again" in msg and ("update", store["record"]["id"]) in store["gov"]
    # a sign-off person decides through the Governance log
    store["record"]["approval"] = "Waiting for approval"
    assert "TO-001 (ADR-2026-001) is approved" in to.signoff(c, "p", u, made["id"], {"action": "approve", "comment": "ok"})["message"]
    assert ("decide", "approved", "ok") in store["gov"]
    with pytest.raises(EditError, match="action is send, approve, reject or record"):
        to.signoff(c, "p", u, made["id"], {"action": "bribe"})


def test_a_signed_off_trade_off_is_locked_and_kept(store):
    c, u = store["conn"], User()
    made = to.create(c, "p", u, {"question": "Q?"})
    s = _sample()
    to.change(c, "p", u, made["id"], {"criteria": s["criteria"], "options": s["options"], "why": "because"})
    out = to.signoff(c, "p", u, made["id"], {"action": "record", "reason": "agreed at the board on 19 Dec"})
    assert "signed off" in out["message"] and ("record", "agreed at the board on 19 Dec", "") in store["gov"]
    with pytest.raises(EditError, match="signed off: it is locked"):
        to.change(c, "p", u, made["id"], {"notes": "later"})
    with pytest.raises(EditError, match="signed off: it is kept"):
        to.delete(c, "p", u, made["id"])
    with pytest.raises(EditError, match="signed off already"):
        to.signoff(c, "p", u, made["id"], {"action": "record", "reason": "again"})
    with pytest.raises(EditError, match="not waiting for sign-off"):
        to.signoff(c, "p", u, made["id"], {"action": "approve"})


def test_wrong_input_is_refused_with_words_a_person_reads(store):
    c, u = store["conn"], User()
    with pytest.raises(EditError, match="Write the architecture question"):
        to.create(c, "p", u, {"question": "  "})
    made = to.create(c, "p", u, {"question": "Q?"})
    with pytest.raises(EditError, match="Write the architecture question"):
        to.change(c, "p", u, made["id"], {"question": ""})
    with pytest.raises(EditError, match="The ADM phase is one of"):
        to.change(c, "p", u, made["id"], {"phase": "Z"})
    with pytest.raises(EditError, match="select what is chosen first"):
        to.signoff(c, "p", u, made["id"], {"action": "send"})
    with pytest.raises(EditError, match="No such requirement in this project"):
        to.change(c, "p", u, made["id"], {"criteria": [{"name": "x", "sources": [{"kind": "requirement", "ref": "someone-elses"}]}]})
    assert to.change(c, "p", u, made["id"], {"phase": "C", "notes": "n" * 9000})["message"] == "TO-001 saved."
    assert len(store["rows"][made["id"]]["notes"]) == 8000 and store["rows"][made["id"]]["phase"] == "C"


def test_the_comparison_downloads_as_excel_with_formulas(monkeypatch):
    t = {**_sample(), "ref": "TO-001", "selected": ["A · x", "B · y"]}
    ev = to.evaluate(t)
    monkeypatch.setattr(to, "read", lambda conn, project, user, tid: {**t, "evaluation": ev})
    name, data = to.workbook(None, "p", User(), "t")
    assert name.startswith("TO-001 Where should claim documents live after the move") and name.endswith(".xlsx")
    from openpyxl import load_workbook
    wb = load_workbook(io.BytesIO(data))
    assert wb.sheetnames == ["Criteria side by side", "What each option satisfies", "What the selection meets"]
    ws = wb["Criteria side by side"]
    assert ws["A8"].value == "Weighted score" and ws["C8"].value == "=SUMPRODUCT($B$2:$B$7,C2:C7)" and ws["B8"].value == "=5*SUM(B2:B7)"
    assert wb["What the selection meets"]["D8"].value == "=SUMPRODUCT(B2:B7,D2:D7)"


# ---------------------------------------------------------------- the screens, the routes, the tables
def test_the_tab_is_in_the_architecture_group_and_the_screen_sends_what_the_api_takes():
    jsx = (WEB / "Projects.jsx").read_text(encoding="utf-8")
    assert '["tradeoffs", "Trade-offs"]' in jsx and '"analysis", "tradeoffs", "scenarios", "montecarlo"' in jsx
    assert '{tab === "tradeoffs" && <TradeoffsTab p={p} sub={sub} />}' in jsx
    src = (WEB / "Tradeoffs.jsx").read_text(encoding="utf-8")
    for words in ("+ New trade-off", "Make the trade-off", "Suggest from vision, principles and requirements", "+ Add a criterion",
                  "+ Add an option", "+ Link…", "Criteria it supports (score 1 to 5)", "What it satisfies", "Goes against",
                  "Criteria, side by side", "Weighted score", "What is selected", "Taken for these criteria", "What the selection meets",
                  "Why it was selected", "Consequences and risks", "Send for sign-off…", "Record a decision taken outside…", "Save the decision",
                  "/tradeoffs/linkable", "/export", "/signoff"):
        assert words in src, words
    assert "trade-offs.css" in src and (WEB / "trade-offs.css").exists()


def test_the_routes_and_the_migration():
    api = (ROOT / "eax" / "api" / "tradeoffs.py").read_text(encoding="utf-8")
    for r in ('"/projects/<string:project>/tradeoffs"', '"/projects/<string:project>/tradeoffs/linkable"',
              '"/projects/<string:project>/tradeoffs/<string:tid>"', '"/projects/<string:project>/tradeoffs/<string:tid>/signoff"',
              '"/projects/<string:project>/tradeoffs/<string:tid>/export"'):
        assert r in api
    assert api.count("@require_auth()") == 8
    assert "tradeoffs_blp" in (ROOT / "eax" / "app.py").read_text(encoding="utf-8")
    sql = (ROOT / "migrations" / "sql" / "0153_tradeoffs.sql").read_text(encoding="utf-8")
    assert "CREATE TABLE IF NOT EXISTS proj.tradeoffs" in sql and "CREATE TABLE IF NOT EXISTS proj.tradeoff_events" in sql
    assert "UNIQUE (project_id, ref)" in sql and "GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA proj TO eax_migrator" in sql
    assert "CREATE FUNCTION" not in sql and "TRIGGER" not in sql                   # no rule in the database (D248)
    v = (ROOT / "migrations" / "versions" / "0153_tradeoffs.py").read_text(encoding="utf-8")
    assert 'revision = "0153_tradeoffs"' in v and 'down_revision = "0152_ea_capability_questions"' in v
