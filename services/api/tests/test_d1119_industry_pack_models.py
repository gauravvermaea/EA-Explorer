"""A model in an industry pack, put in the library when the pack is installed (owner, 7 Dec 2026, 18:16: "If it can be
done manually then why not just automate that step in import of a model from github", "Yes build it", "ensure it is
tested in full test"; D1119). The pack carries the package Download a model makes; Install imports it as Upload a model
does, as a locked reference model at the pack's version; an update adds the new version beside the old; removing the
pack withdraws it. The full test's API scenarios AS-111 and AS-112 run it against EA Explorer's own repository."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from eax import model_ops as mo
from eax import pack_sources as ps
from eax.metamodel_edit import EditError

API = Path(__file__).resolve().parents[1]
REPO = API.parents[1]
SAMPLE = REPO / "industry-packs" / "sample-dummy-industry-pack"


def _t():
    import importlib
    return importlib.import_module("tests.test_d1118_industry_packs_from_github")


def _manifest() -> dict:
    return json.loads((SAMPLE / "pack.json").read_text(encoding="utf-8"))


def test_the_sample_pack_carries_a_model_package_eax_explorer_reads():
    m = ps.check_manifest(_manifest(), SAMPLE.name)
    (model,) = [f for f in m["files"] if f["kind"] == ps.MODEL]
    assert model["model_name"] == "Sample dummy industry model" and m["version"] == "1.1.0" and m["needs"] == "17.0.1"
    pkg = mo.read_package((SAMPLE / model["path"]).read_bytes(), model["name"])
    assert pkg["manifest"]["model"]["kind"] == "reference"
    assert {t["code"] for t in pkg["spec"]["entity_types"]} == {"Capability", "ValueStream"}
    assert len(pkg["entities"]["Capability"]) == 2 and len(pkg["relationships"]) == 2
    assert "sample-dummy-model.zip" in (SAMPLE / "files" / "read-me-first.md").read_text(encoding="utf-8")


def test_a_model_file_must_be_a_package():
    m = _manifest()
    m["files"][-1]["path"] = "files/model.csv"
    with pytest.raises(EditError, match="model package"):
        ps.check_manifest(m, SAMPLE.name)


def test_installing_reads_and_checks_the_model_before_anything_is_kept(monkeypatch):
    T = _t()
    conn = T.Conn()
    from eax import audit
    monkeypatch.setattr(audit, "record", lambda c, **k: None)
    monkeypatch.setattr(ps, "_running", lambda: "17.0.1")
    stored, imported = [], []
    out = ps.install(conn, T.User(), "ea-explorer", SAMPLE.name, T.github(),
                     store=lambda c, m, f, d, a: stored.append(f["name"]) or "loaded",
                     import_model=lambda c, m, f, pkg, a: imported.append((f["model_name"], m["version"], len(pkg["entities"])))
                     or {"file": f["name"], "name": f["model_name"], "version": m["version"], "guid": "g1", "state": "imported"})
    assert "sample-dummy-model.zip" not in stored and imported == [("Sample dummy industry model", "1.1.0", 2)]
    assert "1 model in the library: Sample dummy industry model 1.1.0" in out["message"]
    assert ps.installed(conn)[SAMPLE.name]["models"][0]["guid"] == "g1"
    # a package EA Explorer cannot read, or whose metamodel has errors: nothing stored, nothing imported
    for bad, words in ((b"PK not a zip at all", "not a model package"), (None, "metamodel has errors")):
        data = bad
        if data is None:
            import io
            import zipfile
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w") as z:
                z.writestr("manifest.json", json.dumps({"format": "eax-package/1", "model": {"name": "x", "kind": "reference"}}))
                z.writestr("metamodel.json", json.dumps({"format": "eax-metamodel/1", "entity_types": [{"code": "1bad", "name": ""}]}))
            data = buf.getvalue()
        m = _manifest()
        mf = m["files"][-1]
        import hashlib
        mf["size"], mf["sha256"] = len(data), hashlib.sha256(data).hexdigest()
        opener = T.github(changes={f"{SAMPLE.name}/pack.json": json.dumps(m).encode(), f"{SAMPLE.name}/{mf['path']}": data})
        stored.clear()
        imported.clear()
        fresh = T.Conn()
        with pytest.raises(EditError, match=words):
            ps.install(fresh, T.User(), "ea-explorer", SAMPLE.name, opener, store=lambda *a: stored.append(a) or "loaded",
                       import_model=lambda *a: imported.append(a))
        assert stored == [] and imported == [] and ps.installed(fresh) == {}


class LibConn:
    """core.models and the publish events, for _to_library."""

    def __init__(self, there=None):
        self.there, self.sql = there, []

    def execute(self, sql, params=None):
        q = str(sql)
        self.sql.append((q, params or {}))

        class R:
            def __init__(self, rows):
                self.rows = rows

            def mappings(self):
                return self

            def first(self):
                return self.rows[0] if self.rows else None

            def scalar(self):
                return self.rows[0] if self.rows else None
        if "FROM core.models WHERE NOT is_deleted" in q:
            return R([self.there] if self.there else [])
        return R([])


def _pkg():
    return mo.read_package((SAMPLE / "files" / "sample-dummy-model.zip").read_bytes(), "sample-dummy-model.zip")


def test_the_model_goes_in_the_library_locked_at_the_packs_version(monkeypatch):
    calls, published = [], []

    def imp(conn, pkg, placement, actor, name=None, as_kind=None, **k):
        calls.append((placement, name, as_kind, pkg["manifest"]["model"]["version"], pkg["manifest"]["model"]["kind"]))
        if placement == "root":
            raise EditError("This installation has no root metamodel called Sample dummy industry metamodel.", 409)
        return {"model": {"_id": 7, "id": "model-guid", "name": name}, "root": {"_id": 6, "id": "root-guid", "name": "x"},
                "counts": {"entities": 3, "relationships": 2}}
    monkeypatch.setattr(mo, "import_package", imp)
    monkeypatch.setattr(mo, "_publish_event", lambda c, mid, a, n, w: published.append((mid, a)))
    c = LibConn()
    m = {"name": "Sample dummy industry pack", "version": "1.1.0", "industry": "Sample industry"}
    f = {"name": "sample-dummy-model.zip", "model_name": "Sample dummy industry model"}
    out = ps._to_library(c, m, f, _pkg(), "user_library_admin")
    # its root metamodel first; this installation has none: under Root as a root of its own, both published and locked
    assert [x[0] for x in calls] == ["root", "own_root"] and calls[1][1:] == ("Sample dummy industry model", "library", "1.1.0", "reference")
    order = [q for q, _p in c.sql if "SAVEPOINT" in q or "rls_bypass" in q]           # as a restore does (D1121)
    assert order == ["SELECT set_config('eax.rls_bypass', 'on', true)", "SELECT set_config('eax.rls_bypass', '', true)",
                     "SAVEPOINT pack_model_root", "ROLLBACK TO SAVEPOINT pack_model_root"]
    assert out["state"] == "imported" and out["guid"] == "model-guid" and out["version"] == "1.1.0" and "own" in out["placed"]
    locks = [p["i"] for q, p in c.sql if "SET is_locked = true, library_state = 'published'" in q]
    assert sorted(locks) == [6, 7] and sorted(published) == [(6, "approved"), (7, "approved")]


def test_a_model_there_already_is_left_or_put_back(monkeypatch):
    monkeypatch.setattr(mo, "import_package", lambda *a, **k: pytest.fail("imported twice"))
    back = []
    monkeypatch.setattr(mo, "withdraw", lambda c, g, a, restore=False: back.append((g, restore)))
    m = {"name": "P", "version": "1.1.0", "industry": "x"}
    f = {"name": "a.zip", "model_name": "Sample dummy industry model"}
    assert ps._to_library(LibConn({"guid": "g", "library_state": "published"}), m, f, _pkg(), "u")["state"] == "there already"
    assert back == []
    ps._to_library(LibConn({"guid": "g", "library_state": "withdrawn"}), m, f, _pkg(), "u")
    assert back == [("g", True)]                                   # the pack installed again: its model back in the library


def test_an_update_adds_the_new_version_beside_the_old_and_removing_withdraws_them(monkeypatch):
    T = _t()
    conn = T.Conn()
    from eax import audit
    monkeypatch.setattr(audit, "record", lambda c, **k: None)
    monkeypatch.setattr(ps, "_running", lambda: "17.0.1")
    imp = lambda c, m, f, pkg, a: {"file": f["name"], "name": f["model_name"], "version": m["version"], "guid": "g-" + m["version"],  # noqa: E731
                                   "state": "imported"}
    ps.install(conn, T.User(), "ea-explorer", SAMPLE.name, T.github(), store=lambda *a: "loaded", import_model=imp)
    m = _manifest()
    m["version"] = "1.2.0"
    ps.install(conn, T.User(), "ea-explorer", SAMPLE.name, T.github(changes={f"{SAMPLE.name}/pack.json": json.dumps(m).encode()}),
               store=lambda *a: "unchanged", import_model=imp)
    assert [x["version"] for x in ps.installed(conn)[SAMPLE.name]["models"]] == ["1.1.0", "1.2.0"]   # both kept, side by side
    withdrawn = []
    monkeypatch.setattr(ps, "_withdraw", lambda c, g, u: withdrawn.append(g))
    out = ps.remove(conn, T.User(), SAMPLE.name)
    assert withdrawn == ["g-1.1.0", "g-1.2.0"] and "2 models withdrawn" in out["message"]


def test_the_full_test_installs_the_sample_pack_with_its_model():
    from eax.testing import api_scenarios as a
    cat = {s["id"]: s for s in a.catalogue({"sid": "t", "model": "m", "other_model": "o", "project": "p"})}
    pos, neg = cat["AS-111"], cat["AS-112"]
    paths = [s["path"] for s in pos["steps"] + pos["cleanup"]]
    assert "/api/v1/industry-packs/check" in paths and "/api/v1/industry-packs/install" in paths
    assert any("Sample dummy industry model" in (s.get("shows") or []) for s in pos["steps"])
    assert "/api/v1/industry-packs/installed/sample-dummy-industry-pack" in paths
    assert neg["kind"] == "negative" and any(s.get("refused") for s in neg["steps"])
    doc = (REPO / "docs" / "api-scenarios.md").read_text(encoding="utf-8")
    assert "AS-111" in doc and "AS-112" in doc


def test_whatever_stops_a_model_is_said_in_words_and_installs_nothing(monkeypatch):
    """The owner's run, 8 Dec 2026: the install answered 500 after five minutes with no why (D1121). Now short waits,
    a database refusal in words, and anything else stopping the model named with its reason."""
    T = _t()
    conn = T.Conn()
    from eax import audit
    monkeypatch.setattr(audit, "record", lambda c, **k: None)
    monkeypatch.setattr(ps, "_running", lambda: "17.0.1")

    def broken(*a):
        raise RuntimeError("duplicate key value violates unique constraint models_name_version")
    stored = []
    with pytest.raises(EditError, match="its model sample-dummy-model.zip could not be put in the library .*duplicate key.*nothing was installed"):
        ps.install(conn, T.User(), "ea-explorer", SAMPLE.name, T.github(), store=lambda *a: stored.append(a) or "loaded",
                   import_model=broken)
    assert ps.installed(conn) == {}
    assert conn.waits == ["SET LOCAL lock_timeout = '30s'", "SET LOCAL statement_timeout = '180s'"]
    api = (API / "eax/api/industry_packs.py").read_text(encoding="utf-8")
    assert "except DBAPIError as exc:" in api and "message=_db_message(exc)" in api
