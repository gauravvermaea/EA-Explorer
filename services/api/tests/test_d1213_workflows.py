"""19.6, the complex workflows (D1213; owner, 16 Dec 2026, 12:23: "do complex workflows"): API scenarios AS-113 to
AS-132, two people changing the same thing, a child merged back into its parent, the metamodel pushed down the family, a
gap analysis with real differences. Each works in models of its own (a child and a grandchild made from them)."""

from __future__ import annotations

import json

from eax.testing import api_scenarios as a

IDS = {"sid": "abc123", "model": "m-1", "other_model": "m-2", "project": "p-1"}
CAT = {s["id"]: s for s in a.catalogue(IDS)}
NEW = [f"AS-{n}" for n in range(113, 136)]


def test_twenty_three_workflows_both_kinds():
    assert all(i in CAT for i in NEW)
    kinds = [CAT[i]["kind"] for i in NEW]
    assert kinds.count("positive") == 20 and kinds.count("negative") == 3
    assert {CAT[i]["screen"] for i in NEW} == {"Model › Commits", "Model › Merge requests", "Model › Push down", "Gap analysis", "Imports"}


def test_they_work_only_in_models_of_their_own():
    for i in NEW:
        for s in CAT[i]["steps"] + CAT[i]["cleanup"]:
            assert "m-1" not in s["path"] and "m-2" not in s["path"] and "p-1" not in s["path"], (i, s["path"])
        assert CAT[i]["needs"] == [], i


def test_two_people_are_the_runs_own_accounts_given_a_role():
    for i in ("AS-113", "AS-117", "AS-120", "AS-122"):
        gave = [s for s in CAT[i]["steps"] if s["path"].endswith("/people")]
        assert gave and all(s["body"]["username"].startswith("svc-self-test-abc123-") for s in gave), i
        assert any(s["who"] == "committer" for s in CAT[i]["steps"]), i
    assert any(s["who"] == a.AR for s in CAT["AS-121"]["steps"])


def test_a_clash_is_settled_each_way():
    settled = {}
    for i in ("AS-113", "AS-114", "AS-115", "AS-116", "AS-117", "AS-118", "AS-119"):
        steps = CAT[i]["steps"]
        clash = next(s for s in steps if s.get("ok") == {409})
        assert clash.get("find") and clash["find_key"] == "change", i
        res = next(s for s in steps if (s.get("body") or {}).get("resolutions"))
        settled[i] = res["body"]["resolutions"]["{chg}"]
    assert settled["AS-113"] == {"fields": {"description": "theirs"}} and settled["AS-114"] == "mine"
    assert settled["AS-115"] == {"fields": {"description": {"value": "the agreed words"}}}
    assert settled["AS-116"] == settled["AS-117"] == settled["AS-119"] == "skip" and settled["AS-118"] == "mine"


def test_a_resolution_is_keyed_by_the_change_it_settles():
    body = {"message": "m", "resolutions": {"{chg}": "skip"}, "decisions": {"{chg}": {"accept": True}}}
    assert a._fill(body, {"chg": "c-9"}) == {"message": "m", "resolutions": {"c-9": "skip"}, "decisions": {"c-9": {"accept": True}}}
    assert "chg" in a._left(body)


def test_merge_requests_decide_conflicts_before_they_merge():
    s = CAT["AS-124"]["steps"]
    order = [x["what"] for x in s]
    assert order.index("merge before it is decided") < order.index("accept the child's value") \
        < order.index("merge what is accepted into the parent (one commit, tagged first)")
    rej = [x for x in CAT["AS-125"]["steps"] if x["path"].endswith("/decisions")]
    assert rej[0].get("refusal") and rej[0]["says"] == "Say why" and rej[1]["body"]["decisions"]["{chg}"]["reason"]


def test_a_child_is_removed_before_its_parent():
    for i in ("AS-123", "AS-128", "AS-132"):
        deletes = [x["path"] for x in CAT[i]["cleanup"] if x["method"] == "delete" and "/models/" in x["path"]]
        assert deletes[-1].startswith("/api/v1/models/{own}?confirm="), i
        assert all("{own}" not in d for d in deletes[:-1]), i
    unfreeze = [x for x in CAT["AS-131"]["cleanup"] if x["path"].endswith("/unfreeze")]
    assert unfreeze and unfreeze[0]["ok"] == {200, 409}


def test_the_push_down_goes_to_the_grandchild_only_when_passed_on():
    s = CAT["AS-128"]["steps"]
    pushes = [x for x in s if "/pushdown" in x["path"]]
    assert [x["path"].split("/")[4] for x in pushes] == ["{own}", "{kid}"] and pushes[1]["body"]["pass_on"] is True
    gk = [x for x in s if x["path"] == "/api/v1/models/{gkid}/metamodel/pick-lists"]
    assert gk[0].get("hides") and gk[1].get("shows")


def test_every_gap_kind_is_checked():
    finds = [x["finds"]["status"] for x in CAT["AS-132"]["steps"] if x.get("finds")]
    assert finds == ["new", "changed", "eliminated"]
    make = next(x for x in CAT["AS-132"]["steps"] if x["path"] == "/api/v1/gaps")
    assert make["body"]["store_in"] == "{kid}" and json.dumps(make["body"]["baseline"]) == '{"kind": "model", "id": "{own}"}'


def test_deliveries_meet_what_is_there():
    wins = {i: next(x["body"]["values_win"] for x in CAT[i]["steps"] if x["path"].endswith("/import-sources")
                    and x["method"] == "post") for i in ("AS-133", "AS-134", "AS-135")}
    assert wins == {"AS-133": False, "AS-134": True, "AS-135": True}
    changed = [x["finds"]["changed"] for i in ("AS-133", "AS-134") for x in CAT[i]["steps"] if "changed" in (x.get("finds") or {})]
    assert changed == [1, 3]   # the Broker Portal's empty vendor is filled even when values do not win (D1216)
    files = [x["data"] for x in CAT["AS-135"]["steps"] if x.get("data")]
    assert files == ["deliveries/good.xlsx", "deliveries/values-win.xlsx"]
