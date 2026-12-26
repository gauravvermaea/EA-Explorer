"""Documents' (Mayan's) processes set on System Admin > Jobs, and more processes on a server than on a laptop (D1228;
owner, 18 Dec 2026, 07:12: "The DMS uses only one process on laptop, how will we increase the same in production ... Can
we have a number of process configurable on Mayan on the dashboard under the jobs"; "non laptop scripts need to have
more threads default enabled"; "Please make DMS fixes of processes in screen")."""

from __future__ import annotations

import importlib.util
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
WEB = REPO / "services" / "web" / "src"


def _ops(tmp_path, monkeypatch, config="EAX_HOSTNAME=now\n"):
    work = tmp_path / "work"
    work.mkdir()
    (work / "eaexplorer.env").write_text(config)
    monkeypatch.setenv("EAX_WORK_MOUNT", str(work))
    monkeypatch.setenv("EAX_BACKUP_MOUNT", str(tmp_path / "b"))
    monkeypatch.setenv("EAX_REPO_MOUNT", str(tmp_path / "r"))
    spec = importlib.util.spec_from_file_location("ops_dms_test", ROOT.parent / "ops" / "ops.py")
    ops = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ops)
    return ops, work


def test_the_numbers_are_read_from_the_config_file_in_range_only(tmp_path, monkeypatch):
    ops, _ = _ops(tmp_path, monkeypatch, "EAX_MAYAN_WEB_WORKERS=3\nEAX_MAYAN_WORKER_CONCURRENCY=0\n")
    d = ops.dms_workers()
    assert (d["web"], d["workers"], d["max"]) == (3, 0, 16)
    bad = ops.dms_workers(["EAX_MAYAN_WEB_WORKERS=0", "EAX_MAYAN_WORKER_CONCURRENCY=17"])
    assert bad["web"] is None and bad["workers"] is None
    assert ops.dms_workers(["# nothing"])["web"] is None


def test_set_replaces_the_lines_or_adds_them_with_what_they_are(tmp_path, monkeypatch):
    ops, _ = _ops(tmp_path, monkeypatch)
    out = ops.set_dms_workers(["A=1", "EAX_MAYAN_WEB_WORKERS=2", "B=2"], 4, 3)
    assert out[:3] == ["A=1", "EAX_MAYAN_WEB_WORKERS=4", "B=2"] and out[-1] == "EAX_MAYAN_WORKER_CONCURRENCY=3"
    assert any("System Admin > Jobs" in line for line in out)
    both = ops.set_dms_workers(["EAX_MAYAN_WEB_WORKERS=2", "EAX_MAYAN_WORKER_CONCURRENCY=1"], 5, 0)
    assert both == ["EAX_MAYAN_WEB_WORKERS=5", "EAX_MAYAN_WORKER_CONCURRENCY=0"]


def test_writing_the_config_file_writes_documents_file_too(tmp_path, monkeypatch):
    ops, work = _ops(tmp_path, monkeypatch)
    ops._write(ops.set_dms_workers(ops._read_config(), 3, 4))
    body = (work / "dms" / "workers.env").read_text()
    assert "EAX_MAYAN_WEB_WORKERS=3\n" in body and "EAX_MAYAN_WORKER_CONCURRENCY=4\n" in body
    assert "PASSWORD" not in body


def test_documents_is_restarted_only_when_it_runs(tmp_path, monkeypatch):
    ops, _ = _ops(tmp_path, monkeypatch)
    calls = []
    monkeypatch.setattr(ops, "docker", lambda *a, timeout=120: calls.append(a) or "")
    monkeypatch.setattr(ops, "containers", lambda: [{"id": "d1", "name": "eaexplorer-dms-1", "service": "dms", "state": "running"}])
    assert ops.restart_dms() == ["restarted eaexplorer-dms-1"] and calls == [("restart", "--time", "60", "d1")]
    monkeypatch.setattr(ops, "containers", lambda: [{"id": "d1", "name": "x", "service": "dms", "state": "exited"}])
    assert "apply when it starts" in ops.restart_dms()[0]
    monkeypatch.setattr(ops, "containers", lambda: [])
    with pytest.raises(RuntimeError):
        ops.restart_dms()


def test_the_helper_answers_and_refuses_numbers_out_of_range():
    src = (ROOT.parent / "ops" / "ops.py").read_text(encoding="utf-8")
    assert src.count('self.path == "/documents-workers"') == 2
    assert "if not 1 <= web <= DMS_MAX:" in src and "if not 0 <= workers <= DMS_MAX:" in src
    assert 'write_dms_workers_file()' in src.split('if __name__ == "__main__":')[1]


@pytest.mark.skipif(not shutil.which("bash"), reason="no bash")
def test_documents_start_reads_its_numbers(tmp_path):
    d = tmp_path / "dms"
    d.mkdir()
    (d / "workers.env").write_text("# made by EA Explorer\r\nEAX_MAYAN_WEB_WORKERS=3\nEAX_MAYAN_WORKER_CONCURRENCY=0\n")
    script = (REPO / "deploy/secrets/mayan-start.sh").read_text().replace("/eax-dms", str(d)).replace("/run/secrets", str(tmp_path / "none"))
    script = re.sub(r'^ENTRY=.*$', "ENTRY=env", script, flags=re.M)
    (tmp_path / "m.sh").write_text(script)
    env = {**os.environ, "MAYAN_GUNICORN_WORKERS": "1", "MAYAN_WORKER_A_CONCURRENCY": "1"}
    out = subprocess.run(["bash", str(tmp_path / "m.sh")], env=env, capture_output=True, text=True, check=True).stdout
    for line in ("MAYAN_GUNICORN_WORKERS=3", "MAYAN_WORKER_A_CONCURRENCY=0", "MAYAN_WORKER_B_CONCURRENCY=0",
                 "MAYAN_WORKER_C_CONCURRENCY=0"):
        assert line in out.splitlines(), line
    (d / "workers.env").write_text("EAX_MAYAN_WEB_WORKERS=99\nEAX_MAYAN_WORKER_CONCURRENCY=x\n")
    out = subprocess.run(["bash", str(tmp_path / "m.sh")], env=env, capture_output=True, text=True, check=True).stdout
    assert "MAYAN_GUNICORN_WORKERS=1" in out.splitlines() and "MAYAN_WORKER_A_CONCURRENCY=1" in out.splitlines()


def test_documents_gets_the_file_and_eax_up_writes_it():
    dms = yaml.safe_load((REPO / "docker-compose.yml").read_text())["services"]["dms"]
    assert "./work/dms:/eax-dms:ro" in dms["volumes"]
    stack = (REPO / "eaxcli" / "stack.py").read_text(encoding="utf-8")
    assert stack.count("    write_services_file()\n    write_dms_workers_file()\n") == 2


def test_a_server_runs_more_than_a_laptop():
    def values(name):
        out = {}
        for line in (REPO / "deploy" / "templates" / name).read_text(encoding="utf-8").splitlines():
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip()
        return out
    server = values("eaexplorer.server.env")
    assert int(server["EAX_MAYAN_WEB_WORKERS"]) >= 3 and int(server["EAX_MAYAN_WORKER_CONCURRENCY"]) >= 4
    for k, at_least in (("EAX_API_WORKERS", 3), ("EAX_API_THREADS", 12), ("EAX_SERVICE_WORKERS", 2), ("EAX_SERVICE_THREADS", 8),
                        ("EAX_LIBRARY_WORKERS", 3), ("EAX_VIEWS_WORKERS", 3), ("EAX_REPORTS_WORKERS", 4)):
        assert int(server[k]) >= at_least, k
    limits = yaml.safe_load((REPO / "deploy" / "compose" / "docker-compose.server.yml").read_text())["services"]
    assert limits["api"]["deploy"]["resources"]["limits"]["memory"] == "3g"
    assert limits["dms"]["deploy"]["resources"]["limits"]["memory"] == "6g"
    start = (REPO / "deploy" / "superset" / "reports-start.sh").read_text(encoding="utf-8")
    assert 'export SERVER_WORKER_AMOUNT="$EAX_REPORTS_WORKERS"' in start


def test_the_jobs_page_sets_them():
    jsx = (WEB / "Jobs.jsx").read_text(encoding="utf-8")
    assert "export function DocumentsWorkers()" in jsx and "<DocumentsWorkers />" in jsx
    assert 'apiFetch("/api/v1/admin/documents-workers", { method: "PUT"' in jsx
    assert "Save and restart Documents" in jsx and "0: one per CPU core" in jsx
    admin = (ROOT / "eax" / "api" / "admin.py").read_text(encoding="utf-8")
    assert '@blp.route("/admin/documents-workers")' in admin and 'action="system.documents_workers"' in admin


def test_the_laptop_stays_as_it_is():
    """Owner, 18 Dec 2026, 07:20: "I want laptop to remain as is. Its on Server that I want more threads and processes"."""
    laptop = {}
    for line in (REPO / "deploy" / "templates" / "eaexplorer.laptop.env").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            laptop[k.strip()] = v.strip()
    assert laptop["EAX_MAYAN_WEB_WORKERS"] == "2" and laptop["EAX_MAYAN_WORKER_CONCURRENCY"] == "1"
    for k in ("EAX_API_WORKERS", "EAX_API_THREADS", "EAX_SERVICE_WORKERS", "EAX_SERVICE_THREADS", "EAX_LIBRARY_WORKERS",
              "EAX_VIEWS_WORKERS", "EAX_REPORTS_WORKERS"):
        assert k not in laptop, k                     # the entrypoints' own defaults, as before
    dms = yaml.safe_load((REPO / "deploy" / "compose" / "docker-compose.laptop.yml").read_text())["services"]["dms"]
    assert dms["environment"]["MAYAN_GUNICORN_WORKERS"] == "2"
    assert all(dms["environment"][f"MAYAN_WORKER_{w}_CONCURRENCY"] == "1" for w in "ABCDE")
    assert dms["deploy"]["resources"]["limits"]["memory"] == "3584m"                 # 3g until D1279
