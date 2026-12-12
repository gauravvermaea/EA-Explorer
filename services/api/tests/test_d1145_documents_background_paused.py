"""D1145 (Release 18; the DR drill of 9 Dec 2026: "documents in Documents: 4153 before, 4147 after", with their events,
pages and duplicates): the drill counted while Documents' own background (Mayan's Celery workers and scheduler) went on
emptying its trash, so the backup was of a later moment than the count. Now the quiet that every infrastructure backup,
the backup and restore test, the drill and a DR pack put on stops Documents' background too (its web server stays up),
and starts it again at the end; `eax maintenance clear` starts it again as well."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "services" / "ops"))
import brtest  # noqa: E402

STATUS = ("mayan-edms-gunicorn RUNNING pid 10, uptime 1:00:00\n"
          "mayan-edms-worker_a RUNNING pid 11, uptime 1:00:00\n"
          "mayan-edms-worker_b RUNNING pid 12, uptime 1:00:00\n"
          "mayan-edms-celery-beat RUNNING pid 13, uptime 1:00:00\n")


class _Run:
    def __init__(self, code: int = 0):
        self.calls, self.code = [], code

    def __call__(self, cmd, **kw):
        self.calls.append(cmd)
        out = STATUS if cmd[-1] == "status" else ""
        return subprocess.CompletedProcess(cmd, self.code, stdout=out, stderr="")


def _bind(monkeypatch, tmp_path, dms_state="running"):
    monkeypatch.setenv("EAX_WORK_MOUNT", str(tmp_path))
    monkeypatch.setitem(brtest.H, "PROXY_FLAG", str(tmp_path / "proxy" / "maintenance"))
    monkeypatch.setitem(brtest.H, "maintenance", lambda: None)
    monkeypatch.setitem(brtest.H, "_container", lambda s: {"id": "dms1", "state": dms_state} if s == "dms" else None)


def test_quiet_on_stops_the_documents_background_but_not_its_web_server(monkeypatch, tmp_path):
    _bind(monkeypatch, tmp_path)
    run = _Run()
    out = brtest.quiet("on", "drill", run=run)
    assert out["documents"] == "stopped" and json.loads((tmp_path / "quiet.json").read_text())["by"] == "drill"
    stop = run.calls[-1]
    assert stop[:5] == ["docker", "exec", "dms1", "supervisorctl", "stop"]
    assert "mayan-edms-gunicorn" not in stop and {"mayan-edms-worker_a", "mayan-edms-celery-beat"} <= set(stop)


def test_quiet_off_starts_it_again(monkeypatch, tmp_path):
    _bind(monkeypatch, tmp_path)
    brtest.quiet("on", "drill", run=_Run())
    run = _Run()
    out = brtest.quiet("off", "drill", run=run)
    assert out["quiet"] is False and out["documents"] == "started" and not (tmp_path / "quiet.json").exists()
    assert run.calls[-1][4] == "start"


def test_never_fails_the_backup_when_documents_cannot_be_reached(monkeypatch, tmp_path):
    _bind(monkeypatch, tmp_path, dms_state="exited")
    assert brtest.quiet("on", "backup", run=_Run())["documents"] == "not running"
    _bind(monkeypatch, tmp_path)
    assert "answered 1" in brtest.quiet("on", "backup", run=_Run(code=1))["documents"]

    def broken(cmd, **kw):
        raise subprocess.TimeoutExpired(cmd, 60)
    assert brtest.quiet("on", "backup", run=broken)["documents"].startswith("not changed")

    def not_a_process(cmd, **kw):          # a stand-in Popen without a with block (the full test of 10 Dec 2026, 19:35)
        raise TypeError("'Popen' object does not support the context manager protocol")
    assert brtest.quiet("on", "backup", run=not_a_process)["documents"].startswith("not changed")

    def no_containers(service):
        raise RuntimeError("docker is not there")
    monkeypatch.setitem(brtest.H, "_container", no_containers)
    assert brtest.quiet("on", "backup", run=_Run())["documents"].startswith("not changed")


def test_every_backup_and_the_drill_go_through_this_quiet():
    ops = (REPO / "services" / "ops" / "ops.py").read_text(encoding="utf-8")
    assert 'brtest.quiet("on", by or "backup"' in ops and 'brtest.quiet("off", by)' in ops
    stack = (REPO / "eaxcli" / "stack.py").read_text(encoding="utf-8")
    assert '["exec", "-T", "dms", "supervisorctl", "start", "all"]' in stack


def test_the_backup_and_restore_test_keeps_documents_running(monkeypatch, tmp_path):
    """D1157: it uploads a document inside its quiet, and Documents stores the file in its background."""
    _bind(monkeypatch, tmp_path)
    run = _Run()
    out = brtest.quiet("on", "eax test backup-restore", run=run, stop_documents=False)
    assert out["documents"].startswith("kept running") and run.calls == []
    src = (Path(__file__).resolve().parents[3] / "eaxcli" / "backup_restore.py").read_text(encoding="utf-8")
    assert 't.ops("quiet", "on", "--keep-documents")' in src
    ops = (Path(__file__).resolve().parents[3] / "services" / "ops" / "brtest.py").read_text(encoding="utf-8")
    assert "stop_documents=KEEP_DOCUMENTS not in rest" in ops
