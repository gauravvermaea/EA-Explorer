"""The database's cache memory set on System Admin > Health and monitoring > Containers (db), more on a server, the laptop as it is (D1229;
owner, 18 Dec 2026, 11:20: "Put these in container config page for DB cache and set from there")."""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
WEB = REPO / "services" / "web" / "src"
START = REPO / "deploy" / "postgres" / "start" / "db-start.sh"


def _ops(tmp_path, monkeypatch, config="EAX_HOSTNAME=now\n"):
    work = tmp_path / "work"
    work.mkdir()
    (work / "eaexplorer.env").write_text(config)
    monkeypatch.setenv("EAX_WORK_MOUNT", str(work))
    monkeypatch.setenv("EAX_BACKUP_MOUNT", str(tmp_path / "b"))
    monkeypatch.setenv("EAX_REPO_MOUNT", str(tmp_path / "r"))
    spec = importlib.util.spec_from_file_location("ops_db_memory_test", ROOT.parent / "ops" / "ops.py")
    ops = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ops)
    return ops, work


class _Loader(yaml.SafeLoader):
    """Compose's own tags (!override, !reset) read as their plain values."""


_Loader.add_multi_constructor("!", lambda loader, _tag, node: (loader.construct_sequence(node) if isinstance(node, yaml.SequenceNode)
                                                               else loader.construct_mapping(node) if isinstance(node, yaml.MappingNode)
                                                               else loader.construct_scalar(node)))


def _compose(path: Path) -> dict:
    return yaml.load(path.read_text(encoding="utf-8"), Loader=_Loader)  # noqa: S506 - a safe loader with compose's tags


def _values(name: str) -> dict:
    out = {}
    for line in (REPO / "deploy" / "templates" / name).read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def test_the_numbers_are_read_from_the_config_file_in_range_only(tmp_path, monkeypatch):
    ops, _ = _ops(tmp_path, monkeypatch, "EAX_DB_SHARED_BUFFERS_MB=2048\nEAX_DB_EFFECTIVE_CACHE_SIZE_MB=6144\n")
    d = ops.db_memory()
    assert (d["shared_buffers_mb"], d["effective_cache_size_mb"]) == (2048, 6144)
    assert (d["default_shared_buffers_mb"], d["default_effective_cache_size_mb"]) == (128, 4096) and d["own_database"]
    bad = ops.db_memory(["EAX_DB_SHARED_BUFFERS_MB=64", "EAX_DB_EFFECTIVE_CACHE_SIZE_MB=x"])
    assert bad["shared_buffers_mb"] is None and bad["effective_cache_size_mb"] is None
    assert ops.db_memory(["# nothing"])["shared_buffers_mb"] is None
    assert ops.db_memory(["EAX_COMPOSE_EXTRA=standby, external-db"])["own_database"] is False


def test_set_replaces_the_lines_or_adds_them_with_what_they_are(tmp_path, monkeypatch):
    ops, _ = _ops(tmp_path, monkeypatch)
    out = ops.set_db_memory(["A=1", "EAX_DB_SHARED_BUFFERS_MB=128", "B=2"], 1024, 3072)
    assert out[:3] == ["A=1", "EAX_DB_SHARED_BUFFERS_MB=1024", "B=2"] and out[-1] == "EAX_DB_EFFECTIVE_CACHE_SIZE_MB=3072"
    assert any("System Admin > Health and monitoring > Containers" in line for line in out)
    both = ops.set_db_memory(["EAX_DB_SHARED_BUFFERS_MB=1", "EAX_DB_EFFECTIVE_CACHE_SIZE_MB=2"], 512, 2048)
    assert both == ["EAX_DB_SHARED_BUFFERS_MB=512", "EAX_DB_EFFECTIVE_CACHE_SIZE_MB=2048"]


def test_numbers_that_cannot_work_are_refused_with_why(tmp_path, monkeypatch):
    ops, _ = _ops(tmp_path, monkeypatch)
    assert ops.db_memory_problem(2048, 6144, 16384) == ""
    assert ops.db_memory_problem(2048, 6144, 0) == ""                  # the machine's memory not known: the ranges only
    assert "between 128" in ops.db_memory_problem(64, 4096, 0)
    assert "effective_cache_size: between" in ops.db_memory_problem(128, 100, 0)
    assert "at least as large" in ops.db_memory_problem(4096, 2048, 0)
    assert "more than half" in ops.db_memory_problem(8192, 8192, 8192)


def test_writing_the_config_file_writes_the_databases_file_too(tmp_path, monkeypatch):
    ops, work = _ops(tmp_path, monkeypatch)
    ops._write(ops.set_db_memory(ops._read_config(), 1024, 3072))
    body = (work / "db" / "memory.env").read_text()
    assert "EAX_DB_SHARED_BUFFERS_MB=1024\n" in body and "EAX_DB_EFFECTIVE_CACHE_SIZE_MB=3072\n" in body
    assert "PASSWORD" not in body
    ops._write(["EAX_HOSTNAME=now"])                                     # nothing set: the file says nothing
    assert "EAX_DB_" not in (work / "db" / "memory.env").read_text()


def test_the_database_is_restarted_only_when_it_runs(tmp_path, monkeypatch):
    ops, _ = _ops(tmp_path, monkeypatch)
    calls = []
    monkeypatch.setattr(ops, "docker", lambda *a, timeout=120: calls.append(a) or "")
    monkeypatch.setattr(ops, "containers", lambda: [{"id": "p1", "name": "eaexplorer-db-1", "service": "db", "state": "running"}])
    assert ops.restart_db() == ["restarted eaexplorer-db-1"] and calls == [("restart", "--time", "60", "p1")]
    monkeypatch.setattr(ops, "containers", lambda: [{"id": "p1", "name": "x", "service": "db", "state": "exited"}])
    assert "apply when it starts" in ops.restart_db()[0]
    monkeypatch.setattr(ops, "containers", lambda: [])
    with pytest.raises(RuntimeError):
        ops.restart_db()


def test_the_helper_answers_refuses_and_writes_the_file_as_it_starts():
    src = (ROOT.parent / "ops" / "ops.py").read_text(encoding="utf-8")
    assert src.count('self.path == "/database-memory"') == 2
    assert "why = db_memory_problem(shared, effective, now[\"memory_mb\"])" in src
    assert 'if not now["own_database"]:' in src and '_in_background("db-memory"' in src
    assert "write_db_memory_file()" in src.split('if __name__ == "__main__":')[1]


def _start(tmp_path, env_text: str | None, *args: str) -> list[str]:
    d = tmp_path / "eax-db"
    d.mkdir(exist_ok=True)
    f = d / "memory.env"
    if env_text is None:
        f.unlink(missing_ok=True)
    else:
        f.write_text(env_text)
    script = START.read_text().replace("/eax-db/memory.env", str(f)).replace('exec docker-entrypoint.sh "$@"', 'printf "%s\\n" "$@"')
    (tmp_path / "s.sh").write_text(script)
    out = subprocess.run(["sh", str(tmp_path / "s.sh"), *args], capture_output=True, text=True, check=True).stdout.splitlines()
    assert out[0].startswith("db-start: cache memory")
    return out[1:]


@pytest.mark.skipif(not shutil.which("sh"), reason="no sh")
def test_the_databases_start_adds_its_numbers_after_the_command(tmp_path):
    got = _start(tmp_path, "# made by EA Explorer\r\nEAX_DB_SHARED_BUFFERS_MB=2048\r\nEAX_DB_EFFECTIVE_CACHE_SIZE_MB=6144",
                 "postgres", "-c", "ssl=on")
    assert got == ["postgres", "-c", "ssl=on", "-c", "shared_buffers=2048MB", "-c", "effective_cache_size=6144MB"]
    assert _start(tmp_path, "EAX_DB_SHARED_BUFFERS_MB=99999999\nEAX_DB_EFFECTIVE_CACHE_SIZE_MB=1x\n", "postgres") == ["postgres"]
    assert _start(tmp_path, None, "postgres") == ["postgres"]          # no file (a laptop): PostgreSQL as before


def test_every_way_the_database_starts_goes_through_it():
    first = ["/bin/sh", "/eax-pg-start/db-start.sh", "postgres"]
    base = yaml.safe_load((REPO / "docker-compose.yml").read_text())["services"]["db"]
    assert base["command"] == first and "entrypoint" not in base
    assert "./deploy/postgres/start:/eax-pg-start:ro" in base["volumes"] and "./work/db:/eax-db:ro" in base["volumes"]
    for overlay in ("auth/docker-compose.certificate.yml", "scale/docker-compose.standby.yml"):
        cmd = yaml.safe_load((REPO / "deploy" / "compose" / overlay).read_text())["services"]["db"]["command"]
        assert cmd[:3] == first and "wal_level=replica" in cmd, overlay        # their own settings kept, after it
    # the customer's own server (D750) and the cloud: the relay's command replaces it, and no entrypoint is left behind
    ext = (REPO / "deploy" / "compose" / "scale" / "docker-compose.external-db.yml").read_text()
    assert "TCP-LISTEN:5432" in ext and "entrypoint" not in ext
    stack = (REPO / "eaxcli" / "stack.py").read_text(encoding="utf-8")
    assert stack.count("    write_dms_workers_file()\n    write_db_memory_file()\n") == 2


def test_the_laptop_lite_and_the_lab_stay_as_they_are():
    """Owner, 18 Dec 2026, 07:20: "I want laptop to remain as is. Its on Server that I want more"."""
    for name in ("eaexplorer.laptop.env", "eaexplorer.lite.env", "eaexplorer.lab.env"):
        path = REPO / "deploy" / "templates" / name
        if path.exists():
            v = _values(name)
            assert "EAX_DB_SHARED_BUFFERS_MB" not in v and "EAX_DB_EFFECTIVE_CACHE_SIZE_MB" not in v, name
    for overlay in ("docker-compose.laptop.yml", "docker-compose.lite.yml", "docker-compose.lab.yml"):
        db = (_compose(REPO / "deploy" / "compose" / overlay)["services"] or {}).get("db") or {}
        assert "command" not in db and "environment" not in db, overlay


def test_a_server_has_more_cache():
    server = _values("eaexplorer.server.env")
    assert int(server["EAX_DB_SHARED_BUFFERS_MB"]) >= 1024
    assert int(server["EAX_DB_EFFECTIVE_CACHE_SIZE_MB"]) >= 3 * int(server["EAX_DB_SHARED_BUFFERS_MB"])


def test_the_api_says_what_the_database_runs_with_now():
    from eax.api import admin

    class Row:
        def __init__(self, v):
            self.v = v

        def one(self):
            return self.v

    class Conn:
        def __init__(self, hit):
            self.answers = [Row((2048 * 1048576, 6144 * 1048576)), Row(hit)]

        def execute(self, *_a, **_k):
            return self.answers.pop(0)

    assert admin.database_memory_now(Conn((990, 1000))) == {"shared_buffers_mb": 2048, "effective_cache_size_mb": 6144,
                                                             "cache_hit_percent": 99.0}
    assert admin.database_memory_now(Conn((None, None)))["cache_hit_percent"] is None


def test_the_containers_page_sets_them():
    jsx = (WEB / "ContainerConsole.jsx").read_text(encoding="utf-8")
    assert "export function DatabaseMemory()" in jsx and '{service === "db" && <DatabaseMemory />}' in jsx
    assert 'apiFetch("/api/v1/admin/database-memory", { method: "PUT"' in jsx
    assert "Save and restart the database" in jsx and "shared_buffers" in jsx and "effective_cache_size" in jsx
    admin = (ROOT / "eax" / "api" / "admin.py").read_text(encoding="utf-8")
    assert '@blp.route("/admin/database-memory")' in admin and 'action="system.database_memory"' in admin
    assert "test_lock.active(conn)" in admin.split('@blp.route("/admin/database-memory")')[1].split("@blp.route")[0]
    run = (ROOT / "eax" / "testing" / "run.py").read_text(encoding="utf-8")
    assert '("eax/api/admin.py", "/admin/database-memory", {"put"}' in run
    # database maintenance's advice on a low cache hit rate points here, not at the compose file
    dbmaint = (ROOT / "eax" / "dbmaint.py").read_text(encoding="utf-8")
    assert dbmaint.count("System Admin > Health and monitoring > Containers (db)") == 2 and "postgres -c shared_buffers" not in dbmaint
