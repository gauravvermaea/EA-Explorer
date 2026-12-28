"""The upgrade test checks what the release brings (owner, 6 Dec 2026, 10:17: "in the upgrade testing we can use previous
and current release because this is a good case for it with code, tests and DB updating"; 10:18: "Even when any other
release is running this upgrade can be tested"; D1109): after the upgrade from 16.5.0 the database is at the newest
migration and Release 17's operating models are made, used and removed in the test's project."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from eaxcli import upgrade_test as UT  # noqa: E402
from eaxcli.release_test import Test as Run  # noqa: E402

from eax.testing import backup_restore as BR  # noqa: E402


def test_the_newest_migration_is_the_operating_models():
    assert UT.newest_migration(ROOT) >= "0136_r17_operating_models"


def test_the_features_command_gets_the_state_on_its_input_never_on_its_command_line(tmp_path):
    state = tmp_path / "upgrade-test-state.json"
    state.write_text(json.dumps({"token": "secret-token", "ids": {"project": "p1"}, "sid": "abc"}), encoding="utf-8")
    seen = {}

    def run(cmd, **kw):
        seen.update(cmd=cmd, input=kw["input"], cwd=kw["cwd"])
        return subprocess.CompletedProcess(cmd, 0, stdout='progress\n{"migration": "0136_r17_operating_models", "checked": ["17.0.0: x"]}\n')
    got = UT.features_there(tmp_path, state, "16.5.0", {}, run=run)
    assert got["migration"] == "0136_r17_operating_models"
    assert seen["cmd"][:4] == ["docker", "compose", "-p", UT.PROJECT] and seen["cmd"][-1] == "features"
    assert "secret-token" not in " ".join(seen["cmd"]) and json.loads(seen["input"])["from"] == "16.5.0"
    assert seen["cwd"] == tmp_path
    assert "no content state" in UT.features_there(tmp_path, tmp_path / "none.json", "16.5.0", {}, run=run)["error"]
    bad = lambda cmd, **kw: subprocess.CompletedProcess(cmd, 1, stdout="Traceback\n")   # noqa: E731
    assert "older than the features command" in UT.features_there(tmp_path, state, "16.5.0", {}, run=bad)["error"]


def _t(tmp_path) -> Run:
    return Run(tmp_path / "f", tmp_path / "r", True)


def test_the_checks_are_recorded(tmp_path, monkeypatch):
    monkeypatch.setattr(UT, "version", lambda: "17.0.0")
    t = _t(tmp_path)
    UT.check_features(t, {"migration": "0136_r17_operating_models", "checked": ["17.0.0: operating models in a project"],
                          "made": [{"ok": True}, {"ok": True}]}, "16.5.0", "17.0.0-rc.1", "0136_r17_operating_models")
    assert [r["ok"] for r in t.results] == [True, True]
    assert "operating models in a project" in t.results[1]["name"]
    t = _t(tmp_path)
    UT.check_features(t, {"migration": "0135_release_16_5_0", "checked": ["17.0.0: x"], "error": "an operating model made: 500"},
                      "16.5.0", "17.0.0-rc.1", "0136_r17_operating_models", this_code=True)
    assert [r["ok"] for r in t.results] == [False, False]                  # the candidate is this code: it must be there
    t = _t(tmp_path)                                                       # a published candidate of this version (D1321)
    UT.check_features(t, {"migration": "0151_release_19_5_0", "checked": []}, "19.5.0", "17.0.0", "0160_x")
    assert t.results[0]["ok"] == "warn" and "published release" in t.results[0]["detail"]
    t = _t(tmp_path)
    UT.check_features(t, {"migration": "0140_x", "checked": []}, "17.0.0", "17.5.0", "0141_y")
    assert [r["ok"] for r in t.results] == ["warn", None]                  # another candidate; nothing new to check


def test_the_step_runs_after_the_content_is_read_back():
    src = (ROOT / "eaxcli" / "upgrade_test.py").read_text(encoding="utf-8")
    i = src.index('t.rec("5 the content reads back the same after the upgrade"')
    assert i < src.index("check_features(t, features_there(f, state, frm, env), frm, to, newest_migration())") < src.index("# 7. what it made removed")
    assert "Even when any other release is running" in src


def test_each_release_after_the_one_upgraded_from_is_checked(monkeypatch):
    ran = []
    monkeypatch.setattr(BR, "FEATURES", [("17.0.0", "operating models", lambda a, made, proj, sid: ran.append(proj)),
                                         ("18.0.0", "industry packs", lambda a, made, proj, sid: ran.append("18"))])

    class _Conn:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def execute(self, sql, *a):
            q = str(sql)

            class R:
                def scalar(self):
                    return "0136_r17_operating_models"

                def __iter__(self):
                    return iter([("16.5.0",), ("17.0.0",)])
            return R() if "alembic" in q or "schema_versions" in q else None

    class _Engine:
        def connect(self):
            return _Conn()
    import eax.db
    monkeypatch.setattr(eax.db, "get_engine", lambda: _Engine())
    out = BR.features({"token": "t", "ids": {"project": "p1"}, "sid": "abc", "from": "16.5.0"})
    assert out["migration"] == "0136_r17_operating_models" and ran == ["p1", "18"] and "error" not in out
    ran.clear()
    out = BR.features({"token": "t", "ids": {"project": "p1"}, "from": "17.0.0"})
    assert ran == ["18"] and out["checked"] == ["18.0.0: industry packs"]
    assert "no Super Admin token" in BR.features({"ids": {}})["error"]
    assert BR._version("16.5.0-rc.2") == (16, 5, 0) and BR._version("v17") == (17, 0, 0) and BR._version("") == (0,)


def test_release_17_brings_its_operating_model_check():
    import inspect

    from eax.testing import backup_restore as real
    assert ("17.0.0", "operating models in a project") in [(r, w) for r, w, _c in real.FEATURES]
    src = inspect.getsource(real._operating_model)
    for call in ("/operating-models", "/states", "/gaps?from=", "/tasks", "export?format=png", '"delete"'):
        assert call in src, call
    assert "features" in real.COMMANDS
