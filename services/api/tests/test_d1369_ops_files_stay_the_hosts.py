"""D1369: the files the ops helper (root, in its container) writes for eax up to write again are given the config file's
owner (the server's full test, 30 Dec 2026: the self-test set Documents' processes on System Admin > Jobs, the helper
wrote work/dms/workers.env as root, and "EA Explorer started again" stopped at "Permission denied: .../workers.env");
and the permissions check (D1354) looks at them before up."""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]


def _ops(tmp_path, monkeypatch):
    sys.path.insert(0, str(REPO / "services" / "ops"))
    spec = importlib.util.spec_from_file_location("ops_d1369", REPO / "services" / "ops" / "ops.py")
    ops = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ops)
    monkeypatch.setattr(ops, "DMS_FILE", str(tmp_path / "dms" / "workers.env"))
    monkeypatch.setattr(ops, "DB_FILE", str(tmp_path / "db" / "memory.env"))
    return ops


def test_both_files_and_their_folders_are_given_the_config_files_owner(tmp_path, monkeypatch):
    ops = _ops(tmp_path, monkeypatch)
    given = []
    monkeypatch.setattr(ops, "owned_like", lambda path, like="": given.append(os.path.relpath(path, tmp_path)))
    ops.write_dms_workers_file(["EAX_MAYAN_WEB_WORKERS=2"])
    ops.write_db_memory_file(["EAX_DB_SHARED_BUFFERS_MB=512"])
    assert given == ["dms", os.path.join("dms", "workers.env"), "db", os.path.join("db", "memory.env")]
    assert "EAX_MAYAN_WEB_WORKERS=2" in (tmp_path / "dms" / "workers.env").read_text()


def test_the_permissions_check_looks_at_them():
    from eaxcli import permissions_check as P
    assert {"work/dms", "work/db"} <= set(P.MINE_DIRS)
    assert {"work/dms/workers.env", "work/db/memory.env"} <= set(P.MINE_FILES)
