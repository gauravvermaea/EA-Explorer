"""19.6, governance as stories with several people (D1214; owner, 16 Dec 2026, 12:23): API scenarios AS-136 to AS-139,
each in a project of its own whose sign-off people are the run's Architect and Report Viewer (Stakeholder there)."""

from __future__ import annotations

from eax.testing import api_scenarios as a

IDS = {"sid": "abc123", "model": "m-1", "other_model": "m-2", "project": "p-1"}
CAT = {s["id"]: s for s in a.catalogue(IDS)}
NEW = ["AS-136", "AS-137", "AS-138", "AS-139"]


def test_four_stories_in_projects_of_their_own():
    assert [CAT[i]["kind"] for i in NEW] == ["positive", "positive", "positive", "negative"]
    for i in NEW:
        make = next(s for s in CAT[i]["steps"] if s["path"] == "/api/v1/projects" and s["method"] == "post")
        assert make["body"]["name"].startswith("self_test_abc123_")
        assert make["body"]["signoff"] == {"": ["svc-self-test-abc123-architect", "svc-self-test-abc123-report-viewer"]}
        roles = {m["username"].rsplit("-", 1)[-1]: m["role"] for m in make["body"]["members"]}
        assert roles == {"architect": "architect", "viewer": "stakeholder", "committer": "architect"}
        assert "p-1" not in str(CAT[i]["steps"]) and CAT[i]["kept"], i


def test_each_person_does_their_part():
    who = [s["who"] for s in CAT["AS-136"]["steps"] if s["path"].endswith("/approval")]
    assert who == [a.AR, a.RV, "committer", a.RV, a.AR]
    quorum = {i: next(s["body"]["signoff_quorum"] for s in CAT[i]["steps"] if s["path"] == "/api/v1/projects") for i in NEW}
    assert quorum == {"AS-136": 2, "AS-137": 1, "AS-138": 2, "AS-139": 2}


def test_refusals_say_why():
    says = [s["says"] for i in NEW for s in CAT[i]["steps"] if s.get("refusal")]
    for w in ("not one of its sign-off people", "decided already", "Say why it is rejected.", "not waiting for approval",
              "already waiting for approval", "action is send, approve or reject"):
        assert w in says, w
