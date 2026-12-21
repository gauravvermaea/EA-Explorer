"""D1254: the full test of 19 to 20 Dec 2026 (19.5.0 as published). What can be abused here: nothing new; the weekly
security test can no longer cut another run short, and a test run's clean-up never deletes a project that is not its own
(each tested below)."""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import time
from pathlib import Path

API = Path(__file__).resolve().parents[1]
REPO = API.parents[1]
sys.path.insert(0, str(API))


def _ops_module(name: str):
    sys.path.insert(0, str(REPO / "services" / "ops"))
    spec = importlib.util.spec_from_file_location(f"{name}_d1254", REPO / "services" / "ops" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- the weekly security test and a run still going
def test_a_new_run_never_removes_the_containers_of_a_run_still_going(monkeypatch):
    A = _ops_module("attackscans")
    removed = []

    def fake_run(args, **kw):
        if args[:2] == ["docker", "ps"]:
            assert "|{{.Label" in args[-1]
            return subprocess.CompletedProcess(args, 0, "eax-test-semgrep-LIVE-aa|LIVE\neax-test-zap-OLD-bb|OLD\n", "")
        if args[:2] == ["docker", "rm"]:
            removed.append(args[-1])
        return subprocess.CompletedProcess(args, 0, "", "")
    monkeypatch.setattr(A.subprocess, "run", fake_run)
    assert A.sweep(alive=lambda f: f == "LIVE") == ["eax-test-zap-OLD-bb"]
    assert removed == ["eax-test-zap-OLD-bb"]                        # the Semgrep of the run going stays


def test_still_going_is_a_heartbeat_of_the_last_minute(tmp_path, monkeypatch):
    T = _ops_module("testruns")
    monkeypatch.setattr(T, "WORK", str(tmp_path))
    (tmp_path / "tests" / "F1").mkdir(parents=True)
    beat = tmp_path / "tests" / "F1" / T.BEAT_FILE
    assert not T.still_going("F1")
    beat.write_text("1")
    assert T.still_going("F1")
    old = time.time() - 4 * T.BEAT_EVERY
    os.utime(beat, (old, old))
    assert not T.still_going("F1")


def test_the_weekly_security_test_waits_for_any_run_of_the_last_day():
    src = (API / "eax" / "jobs.py").read_text(encoding="utf-8")
    body = src.split("def security_weekly(", 1)[1].split("\ndef ", 1)[0]
    assert "interval '24 hours'" in body and "interval '3 hours'" not in body


# ---------------------------------------------------------------- a run's projects removed, children first
class _Conn:
    def __init__(self, tree):
        self.tree, self.sql = tree, []

    def execute(self, stmt, p=None):
        q = str(stmt)
        self.sql.append((q.split()[0], p))
        tree = self.tree

        class R:
            def mappings(self):
                return self

            def all(self):
                return tree
        return R()


def test_a_test_project_goes_with_its_sub_projects_and_never_takes_another(monkeypatch):
    from eax.testing import fixtures as F
    sid = "abc123abc123"
    tree = [{"id": 33, "name": f"self_test_{sid}_1 child", "depth": 2},
            {"id": 32, "name": "Someone's real project", "depth": 1},
            {"id": 31, "name": f"self_test_{sid}_1 parent", "depth": 0}]
    monkeypatch.setattr(F, "ours", lambda name, s: name.startswith(f"self_test_{s}"))
    conn, notes = _Conn(tree), []
    assert F._remove_project_tree(conn, 31, sid, notes) == 2
    done = [(verb, p["i"]) for verb, p in conn.sql[1:]]
    assert done == [("DELETE", 33), ("UPDATE", 32), ("DELETE", 31)]   # deepest first; not ours: detached, kept
    assert notes and "Someone's real project" in notes[0]
    assert "WITH RECURSIVE" in (API / "eax/testing/fixtures.py").read_text(encoding="utf-8")


# ---------------------------------------------------------------- a mount's look answered again from the last one
def test_the_same_look_into_a_mount_is_not_made_twice_in_a_minute():
    hw = _ops_module("hostwatch")
    runs, finds = [], []
    hw.mounts = lambda **k: finds.append(k) or {"mounts": [{"id": "m1", "source": "eax_db", "warnings": []}]}
    hw.hooks.update(me_image=lambda: "ops", docker=lambda *a, **k: runs.append(a) or '{"files": 1, "bytes": 2}')
    a = hw.probe("m1", "summary")
    b = hw.probe("m1", "summary")
    assert a == b and len(runs) == 1 and len(finds) == 1               # one container, one finding of the mounts
    hw.probe("m1", "search", {"name": "x"})
    assert len(runs) == 2 and len(finds) == 1                          # another look: looked at; the mounts kept
    hw._kept["look|m1|summary|{}"] = (time.time() - hw.LOOK_SECONDS - 1, a)
    hw.probe("m1", "summary")
    assert len(runs) == 3                                              # older than a minute: looked at again


# ---------------------------------------------------------------- SR-20 says how shared costs are counted
def test_cost_by_capability_says_a_shared_cost_counts_under_each_capability():
    from eax import report_about, report_defs
    d = next(r for r in report_defs.REPORTS if r["code"] == "SR-20")
    assert "counted in full under every capability" in d["about"]
    assert "do not add them up" in report_about.G["SR-20"][1]
