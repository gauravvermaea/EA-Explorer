"""D1243: the full test of 18 to 19 Dec 2026 (run 20261218T211044Z): 5092 passed, 12 failed; each put right here
(owner, 19 Dec 2026, 06:45: "yes fix everything including clam av").

What can be abused here, for each: written beside each test below."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

API = Path(__file__).resolve().parents[1]
REPO = API.parents[1]
sys.path.insert(0, str(API))


# ---------------------------------------------------------------- 1. a metamodel draft applied by someone with no role
# Abused: anyone signed in could start the background apply of another person's draft (it failed inside the task, but
# was answered "started"). Now refused before the task starts, with the same checks the apply makes.
def test_applying_a_draft_is_checked_before_the_background_task(monkeypatch):
    from eax import model_ops as mo
    from eax.metamodel_edit import EditError
    seen = []
    monkeypatch.setattr(mo, "_draft", lambda conn, d: {"status": "draft", "kind": "changes", "target_guid": "t"})

    def refuse(conn, user, d):
        seen.append("review")
        raise EditError("You may not review this draft.", 403)
    monkeypatch.setattr(mo, "_may_review", refuse)
    with pytest.raises(EditError) as e:
        mo.draft_may_apply(None, object(), "x")
    assert e.value.status == 403 and seen == ["review"]
    api = (API / "eax/api/models.py").read_text(encoding="utf-8")
    block = api[api.index("class DraftApply"):api.index("class DraftReject")]
    assert block.index("mo.draft_may_apply(conn, g.user, draft_id)") < block.index('return start("draft.applied"')
    src = (API / "eax/model_ops.py").read_text(encoding="utf-8")
    apply = src[src.index("def draft_apply("):]
    assert "d = draft_may_apply(conn, user, draft)" in apply[:apply.index("spec = d[")]


def test_the_checks_cover_the_target_model(monkeypatch):
    from eax import model_ops as mo
    calls = []
    monkeypatch.setattr(mo, "_draft", lambda conn, d: {"status": "draft", "kind": "changes", "target_guid": "t"})
    monkeypatch.setattr(mo, "_may_review", lambda *a: calls.append("review"))
    monkeypatch.setattr(mo.repo, "get_model", lambda conn, g: {"_id": 1, "guid": g})
    monkeypatch.setattr(mo, "_may_draft", lambda user, kind, conn, target: calls.append((kind, target["guid"])))
    mo.draft_may_apply(None, object(), "x")
    assert calls == ["review", ("changes", "t")]


# ---------------------------------------------------------------- 2. a separate copy moved to the archive
# Abused: nothing new; the purge follows references two steps further and, when something still holds a model, says
# what and why (the database's own words) rather than only refusing on core.models.
class _Sp:
    def commit(self):
        pass

    def rollback(self):
        pass


class _PurgeConn:
    def __init__(self, refuse):
        self.refuse, self.ran = refuse, []

    def begin_nested(self):
        return _Sp()

    def execute(self, q, *_a):
        s = str(q)
        self.ran.append(s)
        for word, msg in self.refuse.items():
            if s.startswith(f"DELETE FROM {word} "):
                raise Exception(msg)
        return type("R", (), {"rowcount": 0, "scalar": lambda self: "O"})()


def test_the_purge_says_what_still_holds_a_model(monkeypatch):
    from eax.metamodel_edit import EditError
    from eax.testing import fixtures as fx
    monkeypatch.setattr(fx, "_plan", lambda conn: [("core.domains", "model_id = ANY(:ids)")])
    import eax.personal as personal
    monkeypatch.setattr(personal, "forget_models", lambda conn, ids: None)
    conn = _PurgeConn({"core.domains": 'update or delete on table "domains" violates foreign key constraint '
                                       '"entity_types_domain_id_fkey"', "core.models": "domains_model_id_fkey"})
    with pytest.raises(EditError) as e:
        fx._purge_models(conn, [7], "someone")
    assert e.value.status == 409 and "core.domains: " in str(e.value) and "entity_types_domain_id_fkey" in str(e.value)
    assert fx.PLAN_STEPS == 6


def test_a_purge_that_works_is_unchanged(monkeypatch):
    from eax.testing import fixtures as fx
    monkeypatch.setattr(fx, "_plan", lambda conn: [("core.domains", "model_id = ANY(:ids)")])
    import eax.personal as personal
    monkeypatch.setattr(personal, "forget_models", lambda conn, ids: None)
    conn = _PurgeConn({})
    assert fx._purge_models(conn, [7], "someone") == 0
    assert any(s.startswith("DELETE FROM core.models") for s in conn.ran)


# ---------------------------------------------------------------- 3. a mount looked into, answered in time
# Abused: nothing new; the look is read only and in the audit trail as before; it is now quicker and always stops.
def _hw():
    sys.path.insert(0, str(REPO / "services" / "ops"))
    import hostwatch as hw
    hw._kept.clear()                                # what an earlier test kept (the mounts and looks, D1254)
    return hw


def test_finding_the_mount_does_not_ask_docker_for_every_size(monkeypatch):
    import json
    hw = _hw()
    asked = []
    monkeypatch.setitem(hw.hooks, "containers", lambda: [{"id": "c1" * 6, "service": "db"}])
    monkeypatch.setitem(hw.hooks, "docker", lambda *a, **k: json.dumps([{"Id": "c1" * 6, "Mounts": [
        {"Type": "volume", "Name": "eax_db", "Destination": "/var/lib/postgresql/data", "RW": True}]}]))
    monkeypatch.setitem(hw.hooks, "volume_sizes", lambda: asked.append(1) or {})
    m = hw._mount(hw._mid("eax_db"))
    assert m["source"] == "eax_db" and asked == []
    hw.mounts()
    assert asked == [1]                             # the mounts page still shows the sizes
    assert hw.BUDGET == 25


def test_a_folder_of_folders_is_stopped_in_time_too(tmp_path):
    import json
    import re
    import subprocess
    for i in range(300):
        (tmp_path / f"d{i}").mkdir()
    src = (REPO / "services" / "ops" / "hostwatch.py").read_text(encoding="utf-8")
    script = re.search(r"PROBE = r'''(.*?)'''", src, re.S).group(1).replace('"/m"', json.dumps(str(tmp_path)))
    for mode in ("summary", "search"):
        out = subprocess.run([sys.executable, "-c", script, mode, json.dumps({"budget": 1e-9})], capture_output=True,
                             text=True, check=True)
        assert json.loads(out.stdout.strip().splitlines()[-1])["partial"] is True, mode


# ---------------------------------------------------------------- 4. ClamAV: what was running all night
# The night's run started (21:16) before the launchers knew virus scanning (D1241, written 21:16:29), so its clean restart
# started ClamAV. One more place started every service whatever its switch: an update (eax update, and the upgrade
# test). It now leaves the services switched off as they were. Abused: nothing new; the switches are the owner's.
def test_an_update_leaves_switched_off_services_off(tmp_path, monkeypatch):
    sys.path.insert(0, str(REPO))
    from eaxcli import updater as U
    (tmp_path / "work").mkdir()
    (tmp_path / "work" / "eaexplorer.env").write_text("EAX_DEPLOYMENT=laptop\nEAX_SERVICE_REPORTS=off\n", encoding="utf-8")
    off = U.Env(tmp_path).switched_off()
    assert "clamav" in off and "reports" in off and "api" not in off and "dms" not in off
    (tmp_path / "work" / "eaexplorer.env").write_text("EAX_DEPLOYMENT=server\n", encoding="utf-8")
    assert "clamav" not in U.Env(tmp_path).switched_off()
    (tmp_path / "work" / "eaexplorer.env").write_text("EAX_DEPLOYMENT=lite\nEAX_SERVICE_ANTIVIRUS=on\n", encoding="utf-8")
    assert "clamav" in U.Env(tmp_path).switched_off()
    src = (REPO / "eaxcli" / "updater.py").read_text(encoding="utf-8")
    assert '"up", "-d", "--remove-orphans", *[a for c in off for a in ("--scale", f"{c}=0")]' in src


# ---------------------------------------------------------------- 5. downloads of a file just uploaded
# Abused: nothing new; the checks wait for Documents as a person is asked to ("try again in a moment").
def test_a_download_waits_while_documents_stores_the_file(monkeypatch):
    from eax.testing import upload_attacks as UA
    answers = [(409, {}, b'{"message": "Documents is still storing this file (it does so in the background)"}')] * 2 + \
              [(200, {"content-disposition": "attachment"}, b"x")]
    monkeypatch.setattr(UA, "ask", lambda *a, **k: answers.pop(0))
    assert UA.when_stored("b", "/p", "t", sleep=lambda s: None)[0] == 200 and not answers


def test_other_refusals_are_answered_at_once(monkeypatch):
    from eax.testing import upload_attacks as UA
    calls = []
    monkeypatch.setattr(UA, "ask", lambda *a, **k: calls.append(1) or (409, {}, b'{"message": "read only"}'))
    assert UA.when_stored("b", "/p", "t", sleep=lambda s: None)[0] == 409 and len(calls) == 1
    src = (API / "eax/testing/antivirus_check.py").read_text(encoding="utf-8")
    assert 'when_stored(base, f"{base_up}/{made}/download", member)' in src


# ---------------------------------------------------------------- 6. the security gate: one name for a Trivy check
# Abused: nothing new; the two accepted are the same as before, now matched whichever way Trivy writes the name.
def test_trivys_check_names_in_one_form():
    from eax.testing import security_gate as G
    assert G.check_id("DS002") == G.check_id("DS-0002") == G.check_id("ds-2") == "DS-0002"
    assert G.check_id("") == "?" and G.check_id("AVD-DS-0002") == "AVD-DS-0002"
    found = G.from_dockerfiles({"Results": [{"Target": "services/backup/Dockerfile", "Misconfigurations": [
        {"ID": "DS-0002", "Severity": "HIGH", "Title": "root", "Status": "FAIL"}]}]})
    g = G.gate(found, G.accepted())
    assert not g["failing"], g["failing"]


# ---------------------------------------------------------------- 7. testssl.sh from where it is published
# Abused: an image from elsewhere could run in the scans; only testssl.sh's own two publishers are tried, never one
# named by a page or a scan, and an image the owner pinned is never swapped.
def _ops():
    sys.path.insert(0, str(REPO / "services" / "ops"))
    import attackscans as ops
    return ops


def test_testssl_is_pulled_from_its_other_publisher_when_the_first_fails(monkeypatch, tmp_path):
    ops = _ops()
    monkeypatch.delenv("EAX_IMAGE_TESTSSL", raising=False)
    monkeypatch.setattr(ops, "IMAGES", {"testssl": "ghcr.io/testssl/testssl.sh:latest"})
    said = []

    def run(cmd, _t):
        img = cmd[-1]
        if cmd[1] == "pull":
            return (0, "") if img.startswith("drwetter/") else (1, "Error response from daemon: denied")
        return (0, f"{img}@sha256:x|2026-12-19") if img.startswith("drwetter/") else (1, "Error: No such image")
    got = ops.versions(str(tmp_path), said.append, run)
    assert got["testssl"]["pulled"] and ops.IMAGES["testssl"] == "drwetter/testssl.sh:latest"
    assert any("trying drwetter/testssl.sh:latest" in s for s in said)


def test_a_pinned_image_is_never_swapped(monkeypatch, tmp_path):
    ops = _ops()
    monkeypatch.setenv("EAX_IMAGE_TESTSSL", "mine/testssl:1")
    monkeypatch.setattr(ops, "IMAGES", {"testssl": "mine/testssl:1"})
    got = ops.versions(str(tmp_path), lambda s: None, lambda cmd, _t: (1, "denied"))
    assert ops.IMAGES["testssl"] == "mine/testssl:1" and "denied" in got["testssl"]["note"]
