"""Release 22 (D982): an installation upgrades one release at a time, from 14.8.0 on, by running the database scripts
of the next release in order. So every released migration is frozen: services/api/migrations/released.json keeps
each one's sum (line endings ignored), and this test fails when one is changed or deleted. Every release has its own
migration recording its version (even when nothing else changes), and each release's step starts at the release
before it, so an installation three releases behind applies three upgrades."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import tomllib
from pathlib import Path

API = Path(__file__).resolve().parents[1]
ROOT = API.parents[1]
MIGRATIONS = API / "migrations"
DOC = json.loads((MIGRATIONS / "released.json").read_text(encoding="utf-8"))


def _sums() -> dict[str, str]:
    out = {}
    for folder in ("versions", "sql"):
        for p in (MIGRATIONS / folder).glob("*"):
            if p.suffix in (".py", ".sql") and re.match(r"^\d{4}_", p.name):
                out[f"{folder}/{p.name}"] = hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    return out


def _frozen() -> dict[str, str]:
    out: dict[str, str] = {}
    for r in DOC["releases"]:
        out.update(r["files"])
    return out


def _release_tool():
    spec = importlib.util.spec_from_file_location("release_tool", ROOT / "tools" / "release.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_floor_is_14_8_0_and_the_first_release():
    assert DOC["floor"] == "14.8.0"
    assert DOC["releases"][0]["version"] == "14.8.0" and DOC["releases"][0]["from"] is None


def test_no_released_migration_was_changed_or_deleted():
    now = _sums()
    bad = [f"{n} {'is gone' if n not in now else 'was changed'}" for n, s in _frozen().items() if now.get(n) != s]
    assert not bad, ("a released migration must never change (D982); write a new migration instead: "
                     + "; ".join(bad))


def test_each_release_steps_from_the_one_before():
    rels = DOC["releases"]
    for before, after in zip(rels, rels[1:], strict=False):
        assert after["from"] == before["version"], f"{after['version']} must upgrade from {before['version']}"
    assert len({r["version"] for r in rels}) == len(rels)


def test_each_release_ends_with_its_own_version_migration():
    for r in DOC["releases"]:
        tag = "release_" + r["version"].replace(".", "_")
        assert r["head"].endswith(tag), f"{r['version']}'s newest migration is {r['head']}, not its own {tag}"
        sql = f"sql/{r['head']}.sql"
        assert sql in _frozen(), sql
        text = (MIGRATIONS / sql).read_text(encoding="utf-8")
        assert f"'{r['version']}'" in text and "core.schema_versions" in text, f"{sql} does not record {r['version']}"


def test_a_new_release_has_its_own_version_migration_before_it_is_frozen():
    version = tomllib.loads((API / "version.toml").read_text(encoding="utf-8"))["version"]
    last = DOC["releases"][-1]["version"]
    if version == last:
        return
    tag = "release_" + version.replace(".", "_")
    assert list((MIGRATIONS / "sql").glob(f"*_{tag}.sql")), (
        f"version.toml says {version}: add the release's own migration NNNN_{tag} recording it (D982)")


def test_new_migrations_come_after_the_last_release():
    frozen = _frozen()
    last_number = max(int(n.split("/")[1][:4]) for n in frozen)
    for name in _sums():
        if name not in frozen:
            assert int(name.split("/")[1][:4]) > last_number, f"{name} is numbered inside a release already out"


def test_next_release_is_one_step_and_refuses_below_the_floor():
    tool = _release_tool()
    doc = {"floor": "14.8.0", "releases": [
        {"version": "14.8.0", "from": None, "head": "x", "files": {}},
        {"version": "15.0.0", "from": "14.8.0", "head": "y", "files": {}},
        {"version": "15.1.0", "from": "15.0.0", "head": "z", "files": {}}]}
    assert tool.next_release("14.8.0", doc) == "15.0.0"
    assert tool.next_release("15.0.0", doc) == "15.1.0"
    assert tool.next_release("15.1.0", doc) == ""
    for old in ("14.5.0", "14.0.0", "nonsense"):
        try:
            tool.next_release(old, doc)
        except SystemExit as e:
            assert "14.8.0" in str(e)
        else:
            raise AssertionError(f"{old} should be refused")


def test_the_release_tool_reads_the_same_sums():
    tool = _release_tool()
    assert tool.migration_sums() == _sums()
    assert tool.changed_frozen(DOC, _sums()) == []
