"""D1033 (the full test of 1 Dec 2026, backup and restore cases, C1: eax app-backup ended with a database error, "[parameters:
{'v': ''}]", and so did check-backup and the restores after it): one model's, project's or the organisation part's
database error left the whole transaction ended, so every later step, and the end of the backup itself, failed. Each is
now in a savepoint: it is listed as failed with its own error and the backup goes on."""
import contextlib
import types

import pytest

from eax import backup_check
from eax import backups as bk


class Conn:
    """A connection whose savepoints are counted; an error inside one is rolled back to it."""
    def __init__(self):
        self.savepoints = 0

    @contextlib.contextmanager
    def begin_nested(self):
        self.savepoints += 1
        yield


@pytest.fixture
def backup(monkeypatch, tmp_path):
    said = []
    monkeypatch.setattr(bk, "app_dir", lambda: tmp_path)
    monkeypatch.setattr(bk, "_bypass", lambda conn, on: said.append(on))
    monkeypatch.setattr(bk.repo, "_rows", lambda conn, sql, **p: [
        {"guid": "11111111-0000-0000-0000-000000000000", "name": "broken", "kind_code": "project"},
        {"guid": "22222222-0000-0000-0000-000000000000", "name": "fine", "kind_code": "project"}])

    def model_file(conn, guid, by, why):
        if guid.startswith("1111"):
            raise RuntimeError("current transaction is aborted")
        return b"zip", {"counts": {"entities": 3}}
    monkeypatch.setattr(bk, "model_file", model_file)
    monkeypatch.setattr(bk, "written_ok", lambda p: {"sha256": "x"})
    monkeypatch.setattr(bk, "_backup_projects", lambda *a, **k: None)
    monkeypatch.setattr(bk, "_backup_organisation", lambda *a, **k: None)
    monkeypatch.setattr(backup_check, "check_run", lambda folder: {"ok": True, "problems": []})
    monkeypatch.setattr(bk, "cleanup", lambda n: [])
    monkeypatch.setattr(bk, "keep", lambda conn: 3)
    return said


def test_one_models_error_does_not_end_the_others(backup):
    conn = Conn()
    msg, out = bk.application_backup(conn, types.SimpleNamespace(username="eax"), "t")
    assert conn.savepoints == 2                                   # each model in its own savepoint
    assert out["models"] == 1 and out["failed"] == 1 and "1 failed" in msg
    assert backup == [True, False]                                # the bypass on, then off


def test_the_bypass_ending_with_the_transaction_does_not_hide_the_backup(backup, monkeypatch):
    def bypass(conn, on):
        if not on:
            raise RuntimeError("current transaction is aborted")
    monkeypatch.setattr(bk, "_bypass", bypass)
    msg, out = bk.application_backup(Conn(), types.SimpleNamespace(username="eax"), "t")
    assert out["models"] == 1                                     # answered, not "[parameters: {'v': ''}]"


def test_an_error_outside_the_models_is_still_raised(backup, monkeypatch):
    def projects(*a, **k):
        raise RuntimeError("the projects' database is not there")
    monkeypatch.setattr(bk, "_backup_projects", projects)
    with pytest.raises(RuntimeError, match="projects' database"):
        bk.application_backup(Conn(), types.SimpleNamespace(username="eax"), "t")


def test_a_project_has_a_savepoint_on_each_database():
    core, projects = Conn(), Conn()
    with bk._savepoints(core, projects):
        pass
    assert (core.savepoints, projects.savepoints) == (1, 1)
    same = Conn()
    with bk._savepoints(same, same):
        pass
    assert same.savepoints == 1                                   # one database: one savepoint


def test_projects_and_the_organisation_part_use_them():
    import inspect
    src = inspect.getsource(bk._backup_projects) + inspect.getsource(bk._backup_organisation)
    assert src.count("_savepoints(conn, pc)") == 2
