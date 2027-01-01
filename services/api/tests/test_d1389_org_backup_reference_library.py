"""D1389: every application backup's organisation part asked for proj.org_ref_folders ORDER BY id, a table whose key
is its path (no id column, migration 0030). The read failed, the transaction was aborted, the reference library's
entries and versions came back empty and their files were left out (the server's full test of 1 Jan 2027, in the
database's log: column "id" does not exist, then current transaction is aborted)."""

from __future__ import annotations

import re
from pathlib import Path

from eax import org_backup as ob
from eax import projects as pj

ROOT = Path(__file__).resolve().parents[3]
MIGRATIONS = ROOT / "services" / "api" / "migrations" / "sql"


def _columns(table: str) -> set[str]:
    """The columns a table is made with, read from the migrations (CREATE TABLE and ADD COLUMN)."""
    cols: set[str] = set()
    schema, name = table.split(".")
    for f in sorted(MIGRATIONS.glob("*.sql")):
        sql = f.read_text(encoding="utf-8")
        m = re.search(rf"CREATE TABLE (?:IF NOT EXISTS )?{schema}\.{name} \((.*?)\n\);", sql, re.S)
        if m:
            for line in m.group(1).splitlines():
                w = line.strip().split()
                if w and not w[0].upper().startswith(("PRIMARY", "UNIQUE", "CONSTRAINT", "CHECK", "FOREIGN", "--")):
                    cols.add(w[0].strip('"'))
        for m in re.finditer(rf"ALTER TABLE (?:IF EXISTS )?{schema}\.{name}\s+ADD COLUMN (?:IF NOT EXISTS )?(\w+)", sql):
            cols.add(m.group(1))
    return cols


def test_every_table_is_ordered_by_a_column_it_has():
    for group in (ob.PROJ_TABLES, ob.CORE_TABLES, ob.PERSONAL_TABLES):
        for part, (sql, _key) in group.items():
            m = re.search(r"FROM (\w+)\.(\w+).*ORDER BY (\w+)", sql)
            if not m or m.group(1) == "personal":
                continue
            have = _columns(f"{m.group(1)}.{m.group(2)}")
            assert have, f"{part}: {m.group(1)}.{m.group(2)} not found in the migrations"
            assert m.group(3) in have, f"{part}: ORDER BY {m.group(3)}, a column {m.group(1)}.{m.group(2)} does not have"


def test_the_reference_folders_are_read_by_their_path():
    assert ob.PROJ_TABLES["org_ref_folders"][0] == "SELECT * FROM proj.org_ref_folders ORDER BY path"
    assert "id" not in _columns("proj.org_ref_folders") and "path" in _columns("proj.org_ref_folders")


class _Savepoint:
    def __init__(self, log):
        self.log = log

    def __enter__(self):
        self.log.append("savepoint")
        return self

    def __exit__(self, kind, exc, tb):
        self.log.append("rolled back" if kind else "released")
        return False


class _Conn:
    """A connection whose first table is missing: each read in its own savepoint, so the others are still read."""

    def __init__(self):
        self.log: list[str] = []

    def begin_nested(self):
        return _Savepoint(self.log)


def test_one_missing_table_leaves_the_others_read(monkeypatch):
    def rows(conn, sql, **_k):
        if "board_members" in sql:
            raise RuntimeError("relation proj.board_members does not exist")
        return [{"sql": sql}]
    monkeypatch.setattr(pj, "_rows", rows)
    c = _Conn()
    assert ob._read(c, ob.PROJ_TABLES["board_members"][0]) == []
    assert ob._read(c, ob.PROJ_TABLES["org_ref_entries"][0]) == [{"sql": ob.PROJ_TABLES["org_ref_entries"][0]}]
    assert c.log == ["savepoint", "rolled back", "savepoint", "released"]


def test_a_connection_without_savepoints_is_still_read(monkeypatch):
    monkeypatch.setattr(pj, "_rows", lambda conn, sql, **_k: [{"n": 1}])
    assert ob._read(object(), "SELECT 1") == [{"n": 1}]
