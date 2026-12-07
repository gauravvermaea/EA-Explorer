"""The sample operating model (D1115; owner, 7 Dec 2026, 15:16: "will the video of design an op model have data in it. I
want to see it with data", then "Yes build it"): Protea's motor claims today and in 2028 in the sample project, loaded
once at start-up (laptop), so the How do I video and the website's picture show a filled-in model and its gaps."""
from __future__ import annotations

import copy
import json
import uuid
from pathlib import Path

from eax import operating_models as om
from eax.seed import sample_operating_models as S

API = Path(__file__).resolve().parents[1]
REPO = API.parents[1]


def test_the_sample_is_one_the_operating_models_take():
    assert S.check() == []
    assert S.PROJECT == "Protea Claims Transformation 2028 (sample)"          # the project the videos open (videos/make_all.py)
    areas = {a for a, _f in S.TODAY} | {"lanes"}
    assert areas == set(om.AREA_KEYS)                                         # every area filled in today


class _Store:
    """The operating model functions the seed calls, in memory: the same ids kept in a copy, the real diff."""

    def __init__(self):
        self.models, self.states, self.calls = {}, {}, []

    def create(self, conn, p, user, data):
        mid, sid = uuid.uuid4().hex, uuid.uuid4().hex
        self.models[mid] = {"name": data["name"], "status": "draft", "states": [sid]}
        self.states[sid] = {"id": sid, "kind": "current", "name": data["state_name"], "content": om._empty()}
        return {"id": mid, "state": sid}

    def add_state(self, conn, p, user, mid, data):
        sid = uuid.uuid4().hex
        self.states[sid] = {"id": sid, "kind": data["kind"], "name": data["name"],
                            "content": copy.deepcopy(self.states[data["from"]]["content"])}
        self.models[mid]["states"].append(sid)
        return {"id": sid}

    def change(self, conn, p, user, mid, data):
        self.models[mid].update(data)

    def get(self, conn, p, user, mid):
        return {"states": [copy.deepcopy(self.states[s]) for s in self.models[mid]["states"]]}

    def add_item(self, conn, p, user, sid, data):
        area = data["area"]
        row = {"id": om._id(), **{k: v for k, v in data.items() if k not in ("area", "lane", "after", "entity", "journey_id")}}
        if data.get("entity"):
            row["link"] = {"entity": data["entity"]}
        if area == "lanes":
            row["steps"] = []
        lst = om._list_of(self.states[sid]["content"], area, data.get("lane"))
        at = next((n + 1 for n, x in enumerate(lst) if x["id"] == data.get("after")), len(lst))
        lst.insert(at, row)
        self.calls.append(("add", area, user.username))
        return {"id": row["id"]}

    def change_item(self, conn, p, user, sid, area, iid, data):
        lst, n = om._find(self.states[sid]["content"], area, iid)
        lst[n].update({k: v for k, v in data.items() if k not in ("entity", "journey_id")})
        if data.get("entity") == "":
            lst[n].pop("link", None)
        self.calls.append(("change", area, user.username))

    def remove_item(self, conn, p, user, sid, area, iid):
        lst, n = om._find(self.states[sid]["content"], area, iid)
        lst.pop(n)

    def gaps(self, conn, p, user, mid, a, b):
        return om.diff(om._norm_content(self.states[a]["content"]), om._norm_content(self.states[b]["content"]))

    def elements(self, conn, p, user, area, q=""):
        return {"elements": [{"entity": f"e-{q}", "name": q}]}


class _Conn:
    def __init__(self, has_one: bool):
        self.has_one = has_one

    def execute(self, sql, params=None):
        q = str(sql)

        class R:
            def __init__(self, rows):
                self.rows = rows

            def scalar(self):
                return self.rows[0][0] if self.rows else None

            def __iter__(self):
                return iter(self.rows)

        if "FROM proj.projects p WHERE name" in q:
            return R([] if self.has_one else [("p-1",)])
        if "FROM proj.journeys" in q:
            return R([("Make a motor claim (today)", "j-today"), ("Make a motor claim (2028)", "j-2028")])
        raise AssertionError(q)


def _run(monkeypatch, has_one=False):
    from contextlib import contextmanager

    from eax import projects as pj
    store = _Store()
    for name in ("create", "add_state", "change", "get", "add_item", "change_item", "remove_item", "gaps", "elements"):
        monkeypatch.setattr(om, name, getattr(store, name))

    @contextmanager
    def connections(_core=False):
        yield _Conn(has_one)
    monkeypatch.setattr(pj, "connections", connections)
    return store, S.run()


def test_the_seed_makes_today_and_2028_with_gaps_between_them(monkeypatch):
    store, said = _run(monkeypatch)
    (mid, m), = store.models.items()
    assert m["name"] == "Motor claims operation" and m["status"] == "agreed"
    today, target = (store.states[s] for s in m["states"])
    assert (today["kind"], today["name"], target["kind"], target["name"]) == ("current", "Today", "target", "2028")
    t = om._norm_content(today["content"])
    assert [ln["name"] for ln in t["lanes"]] == ["Report", "Assess", "Repair and settle"]
    assert all(ln["steps"] for ln in t["lanes"]) and all(t[k] for k in om.AREA_KEYS)       # every area has something
    assert {i["name"] for i in t["systems"] if i.get("link")} == {"Legacy claims system", "Finance payments"}
    g = om.diff(t, om._norm_content(target["content"]))
    kinds = {x["change"] for x in g["gaps"]}
    assert kinds == {"added", "changed", "removed"} and len(g["gaps"]) >= 25           # plenty of orange
    words = json.dumps(g["gaps"])
    for w in ("Protea app", "Send a paper claim form", "Cloud claims platform", "Check the fraud score", "Digital claims team"):
        assert w in words, w
    new = om._norm_content(target["content"])
    assert next(i for i in new["systems"] if i["name"] == "Cloud claims platform").get("link") is None
    assert [s["text"] for s in next(ln for ln in new["lanes"] if ln["name"] == "Assess")["steps"]][:2] == \
        ["Check the cover", "Check the fraud score"]
    assert {u for _a, _b, u in store.calls} == {"user_lead_architect", "user_architect"}   # people on the project, as the journeys
    assert said and "gaps" in said[0] and "Motor claims operation" in said[0]


def test_a_project_with_an_operating_model_is_left_alone(monkeypatch):
    store, said = _run(monkeypatch, has_one=True)
    assert store.models == {} and "already" in said[0]


def test_it_loads_at_start_up_after_the_journeys_and_the_video_compares():
    later = (API / "eax/seed/later.py").read_text(encoding="utf-8")
    j, o = later.index('steps.append(("Sample customer journeys'), later.index('steps.append(("Sample operating model')
    assert j < o and "def sample_operating_models() -> None:" in later and "from . import sample_operating_models as so" in later
    page = (REPO / "docs/site/how-do-i/design-an-operating-model.md").read_text(encoding="utf-8")
    assert 'do: compare "Today"' in page                               # the picture and the video show the gaps in orange
