"""Industry packs from GitHub (owner, 7 Dec 2026, 17:41: "we cant do a new build everytime new industry packs come, can
those be picked from a github url?"; 17:46: "Build the feature to accept new industry packs from a new folder
industry-packs and each industry pack in a subfolder in it with version etc, for testing create an empty industry pack in
it with dummy files, call it sample-dummy-industry-pack ... allow people to choose other github repos more than one ...
Industry pack can be checked after setup by admin to load more from default repo or after adding new repos"; D1118)."""
from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import urllib.error
from pathlib import Path

import pytest

from eax import industry_packs as ip
from eax import pack_sources as ps
from eax.metamodel_edit import EditError

API = Path(__file__).resolve().parents[1]
REPO = API.parents[1]
PACKS = REPO / "industry-packs"
SAMPLE = "sample-dummy-industry-pack"


class User:
    username = "user_library_admin"


# ---------------------------------------------------------------- the folder in our repository
def test_the_folder_holds_the_sample_pack_and_its_index_is_up_to_date():
    spec = importlib.util.spec_from_file_location("industry_packs_index", REPO / "tools/industry_packs_index.py")
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    assert tool.main(["--check"]) == 0                       # sizes, SHA-256 and index.json written from the files
    idx = json.loads((PACKS / "index.json").read_text(encoding="utf-8"))
    assert [p["id"] for p in idx["packs"]] == [SAMPLE] or SAMPLE in [p["id"] for p in idx["packs"]]
    m = ps.check_manifest(json.loads((PACKS / SAMPLE / "pack.json").read_text(encoding="utf-8")), SAMPLE)
    assert m["version"] == "1.1.0" and {f["kind"] for f in m["files"]} == {"readme", "book", "template", "model"}   # 1.1.0: the model (D1119)
    for f in m["files"]:
        data = (PACKS / SAMPLE / f["path"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == f["sha256"] and len(data) == f["size"]
        assert f["kind"] == "model" or not ip.restricted(f["name"], data)
    assert "* -text" in (PACKS / ".gitattributes").read_text(encoding="utf-8")   # git keeps the bytes the SHA-256 is of
    assert "python tools/industry_packs_index.py" in (PACKS / "README.md").read_text(encoding="utf-8")


def test_a_pack_json_is_checked_before_anything_is_fetched():
    good = json.loads((PACKS / SAMPLE / "pack.json").read_text(encoding="utf-8"))
    for change, words in ((lambda m: m.update(id="Bad Id"), "small letters"), (lambda m: m.update(version="1.0"), "three numbers"),
                          (lambda m: m["files"][0].update(path="../../etc/passwd"), "not allowed"),
                          (lambda m: m["files"][0].update(path="/abs.md"), "not allowed"),
                          (lambda m: m["files"][0].update(kind="virus"), "kind is one of"),
                          (lambda m: m["files"][0].pop("sha256"), "sha256"),
                          (lambda m: m["files"][0].update(size=ps.MAX_FILE + 1), "size"),
                          (lambda m: m.update(files=[]), "1 to"), (lambda m: m.update(name=""), "no name")):
        m = json.loads(json.dumps(good))
        change(m)
        with pytest.raises(EditError, match=words):
            ps.check_manifest(m, SAMPLE)
    with pytest.raises(EditError, match="not its folder"):
        ps.check_manifest(good, "another-folder")


# ---------------------------------------------------------------- the sources
def test_a_source_is_a_public_github_repository_only():
    assert ps.parse_repo("https://github.com/acme/ea-packs") == ("acme/ea-packs", "", "")
    assert ps.parse_repo("https://github.com/acme/ea-packs.git") == ("acme/ea-packs", "", "")
    assert ps.parse_repo("acme/ea-packs") == ("acme/ea-packs", "", "")
    assert ps.parse_repo("https://github.com/acme/ea-packs/tree/release/packs/ours") == ("acme/ea-packs", "release", "packs/ours")
    for bad in ("http://github.com/acme/x", "https://gitlab.com/acme/x", "https://evil.example/acme/x", "acme", "", "file:///etc"):
        with pytest.raises(EditError):
            ps.parse_repo(bad)
    assert ps.raw_url(ps.default_source(), "index.json") == \
        "https://raw.githubusercontent.com/gauravvermaea/EA-Explorer/main/industry-packs/index.json"
    with pytest.raises(EditError):
        ps.raw_url(ps.default_source(), "../secrets")


class Conn:
    """core.settings and core.industry_pack_files, in memory."""

    def __init__(self):
        self.settings, self.rows, self.deleted = {}, [], []

    def execute(self, sql, params=None):
        q, p = str(sql), params or {}

        class R:
            def __init__(self, rows):
                self._rows = rows

            def scalar(self):
                return self._rows[0] if self._rows else None

            def mappings(self):
                return self

            def all(self):
                return self._rows

            def first(self):
                return self._rows[0] if self._rows else None

        if q.startswith("SET LOCAL"):                                 # the install's short waits (D1121)
            self.waits = getattr(self, "waits", []) + [q]
            return R([])
        if "SELECT code FROM core.data_types" in q:              # a model package's metamodel checked (D1119)
            return R([{"code": c} for c in ("text", "long_text", "integer", "decimal", "date", "boolean", "list", "url")])
        if "SELECT code FROM core.rule_types" in q:
            return R([{"code": c} for c in ("mandatory", "pattern", "range", "has_relationship")])
        if "SELECT value FROM core.settings" in q:
            v = self.settings.get(p["k"])
            return R([json.dumps(v)] if v is not None else [])
        if "INSERT INTO core.settings" in q:
            self.settings[p["k"]] = json.loads(p["v"])
            return R([])
        if "DELETE FROM core.industry_pack_files" in q:
            self.deleted.append(p)
            names = p.get("n")
            self.rows = [r for r in self.rows if not (r["industry"] == p["i"] and (names is None or r["file_name"] in names))]
            return R([])
        if "FROM core.industry_pack_files WHERE industry = :i ORDER BY" in q:
            return R([r for r in self.rows if r["industry"] == p["i"]])
        if "GROUP BY industry" in q:
            out = {}
            for r in self.rows:
                o = out.setdefault(r["industry"], {"industry": r["industry"], "files": 0, "size": 0})
                o["files"] += 1
                o["size"] += r["file_size"]
            return R(list(out.values()))
        raise AssertionError(q)


@pytest.fixture
def conn(monkeypatch):
    from eax import audit
    seen = []
    monkeypatch.setattr(audit, "record", lambda c, **k: seen.append(k))
    c = Conn()
    c.audit = seen
    return c


def test_eax_explorers_own_repository_is_always_there_and_others_are_added(conn):
    first = ps.sources(conn)
    assert len(first) == 1 and first[0]["default"] and first[0]["repo"] == "gauravvermaea/EA-Explorer" and first[0]["enabled"]
    a = ps.add_source(conn, User(), {"url": "https://github.com/acme/ea-packs", "name": "Acme's packs"})["id"]
    b = ps.add_source(conn, User(), {"url": "https://github.com/beta/more", "branch": "packs", "folder": "industry"})["id"]
    have = ps.sources(conn)
    assert [s["id"] for s in have] == ["ea-explorer", a, b]                         # more than one, EA Explorer's first
    assert have[2]["address"] == "https://github.com/beta/more/tree/packs/industry"
    with pytest.raises(EditError, match="already"):
        ps.add_source(conn, User(), {"url": "acme/ea-packs"})
    ps.change_source(conn, User(), "ea-explorer", {"enabled": False})
    assert ps.sources(conn)[0]["enabled"] is False and len(ps.sources(conn)) == 3       # switched off, still there
    with pytest.raises(EditError, match="cannot be removed"):
        ps.remove_source(conn, User(), "ea-explorer")
    ps.remove_source(conn, User(), a)
    assert [s["id"] for s in ps.sources(conn)] == ["ea-explorer", b]
    assert {x["action"] for x in conn.audit} >= {"industry_packs.source_added", "industry_packs.source_removed"}


# ---------------------------------------------------------------- checking and installing
def no_model(conn, m, f, package, actor):
    """The library left out (its own tests: test_d1119): the model's file was read and checked."""
    assert package["manifest"]["model"]["name"] == "Sample dummy industry model"
    return {"file": f["name"], "name": "Sample dummy industry model", "version": m["version"], "guid": "g-" + m["version"],
            "state": "imported"}


def github(folder: Path = PACKS, repo: str = "gauravvermaea/EA-Explorer", branch: str = "main", changes: dict | None = None,
           calls: list | None = None):
    """An opener serving a repository's industry-packs folder as raw.githubusercontent.com would."""
    base = f"{ps.RAW}/{repo}/{branch}/industry-packs/"

    def opener(url, timeout=None):
        if calls is not None:
            calls.append(url)
        if not url.startswith(base):
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
        rel = url[len(base):].replace("%20", " ")
        if changes and rel in changes:
            return io.BytesIO(changes[rel])
        f = folder / rel
        if not f.is_file():
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
        return io.BytesIO(f.read_bytes())
    return opener


def test_checking_lists_the_sample_pack_as_new_then_installed(conn, monkeypatch):
    monkeypatch.setattr(ps, "_running", lambda: "17.0.1")
    r = ps.check(conn, github())
    one = next(p for p in r["packs"] if p["id"] == SAMPLE)
    assert one["state"] == "new" and one["version"] == "1.1.0" and one["files"] == 4 and one["models"] == 1
    assert one["source"] == "ea-explorer"
    stored = []
    out = ps.install(conn, User(), "ea-explorer", SAMPLE, github(), store=lambda c, m, f, d, a: stored.append((f["name"], d)) or "loaded", import_model=no_model)
    assert out["loaded"] == 3 and "installed" in out["message"]
    assert sorted(n for n, _d in stored) == ["read-me-first.md", "sample-guide.md", "sample-template.csv"]
    assert ps.installed(conn)[SAMPLE]["version"] == "1.1.0" and ps.installed(conn)[SAMPLE]["source"] == "ea-explorer"
    assert ps.installed(conn)[SAMPLE]["files"] == ["read-me-first.md", "sample-guide.md", "sample-template.csv"]   # the model is not a tile
    assert next(p for p in ps.check(conn, github())["packs"] if p["id"] == SAMPLE)["state"] == "installed"


def test_a_newer_version_is_an_update_and_one_needing_a_newer_ea_explorer_waits(conn, monkeypatch):
    monkeypatch.setattr(ps, "_running", lambda: "17.0.1")
    ps.install(conn, User(), "ea-explorer", SAMPLE, github(), store=lambda *a: "loaded", import_model=no_model)
    m = json.loads((PACKS / SAMPLE / "pack.json").read_text(encoding="utf-8"))
    m["version"] = "1.2.0"
    m["files"] = m["files"][:2]                                        # the template and the model dropped in 1.2.0
    newer = github(changes={f"{SAMPLE}/pack.json": json.dumps(m).encode()})
    assert next(p for p in ps.check(conn, newer)["packs"] if p["id"] == SAMPLE)["state"] == "update"
    conn.rows = [{"industry": SAMPLE, "file_name": n, "file_size": 1} for n in ("read-me-first.md", "sample-guide.md", "sample-template.csv")]
    out = ps.install(conn, User(), "ea-explorer", SAMPLE, newer, store=lambda *a: "unchanged", import_model=no_model)
    assert out["removed"] == 1 and "updated" in out["message"] and ps.installed(conn)[SAMPLE]["version"] == "1.2.0"
    assert [r["file_name"] for r in conn.rows] == ["read-me-first.md", "sample-guide.md"]
    m["needs_ea_explorer"] = "99.0.0"
    later = github(changes={f"{SAMPLE}/pack.json": json.dumps(m).encode()})
    assert next(p for p in ps.check(conn, later)["packs"] if p["id"] == SAMPLE)["state"] == "needs EA Explorer 99.0.0"
    with pytest.raises(EditError, match="needs EA Explorer 99.0.0"):
        ps.install(conn, User(), "ea-explorer", SAMPLE, later, store=lambda *a: "loaded", import_model=no_model)


def test_a_file_that_is_not_what_pack_json_says_installs_nothing(conn, monkeypatch):
    monkeypatch.setattr(ps, "_running", lambda: "17.0.1")
    stored = []
    bad = github(changes={f"{SAMPLE}/files/sample-guide.md": b"# Changed on the way\n"})
    with pytest.raises(EditError, match="SHA-256 differs.*nothing was installed"):
        ps.install(conn, User(), "ea-explorer", SAMPLE, bad, store=lambda *a: stored.append(a) or "loaded", import_model=no_model)
    assert stored == [] and ps.installed(conn) == {}                  # every file checked before any is kept


def test_a_file_marked_not_for_ai_use_installs_nothing(conn, monkeypatch, tmp_path):
    monkeypatch.setattr(ps, "_running", lambda: "17.0.1")
    folder = tmp_path / "industry-packs" / "marked-pack"
    (folder / "files").mkdir(parents=True)
    data = b"NOT FOR AI USE OR AUTOMATED PROCESSING\nA restricted book.\n"
    (folder / "files" / "book.md").write_bytes(data)
    (folder / "pack.json").write_text(json.dumps({"id": "marked-pack", "name": "Marked", "version": "1.0.0", "files": [
        {"path": "files/book.md", "kind": "book", "title": "Book", "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}]}))
    with pytest.raises(EditError, match="not for AI use"):
        ps.install(conn, User(), "ea-explorer", "marked-pack", github(tmp_path / "industry-packs"), store=lambda *a: "loaded", import_model=no_model)


def test_a_source_that_cannot_be_read_is_said_and_the_others_still_listed(conn, monkeypatch):
    monkeypatch.setattr(ps, "_running", lambda: "17.0.1")
    ps.add_source(conn, User(), {"url": "https://github.com/acme/missing", "name": "Acme"})
    r = ps.check(conn, github())
    assert any(p["id"] == SAMPLE for p in r["packs"])
    assert r["problems"] and r["problems"][0]["source_name"] == "Acme" and "404" in r["problems"][0]["error"]
    assert "could not be read" in r["message"]


def test_only_github_is_fetched_and_never_more_than_allowed():
    with pytest.raises(EditError, match="Only GitHub"):
        ps._fetch("https://evil.example/index.json", 100, lambda u, timeout=None: io.BytesIO(b"{}"))
    with pytest.raises(EditError, match="larger than"):
        ps._fetch(f"{ps.RAW}/a/b/main/x", 1024 * 1024, lambda u, timeout=None: io.BytesIO(b"x" * (1024 * 1024 + 5)))


def test_a_pack_cannot_take_the_name_of_a_shipped_one_or_of_another_sources(conn, monkeypatch):
    monkeypatch.setattr(ps, "_running", lambda: "17.0.1")
    with pytest.raises(EditError, match="shipped with EA Explorer"):
        ps.install(conn, User(), "ea-explorer", "banking", github(), store=lambda *a: "loaded", import_model=no_model)
    ps.install(conn, User(), "ea-explorer", SAMPLE, github(), store=lambda *a: "loaded", import_model=no_model)
    other = ps.add_source(conn, User(), {"url": "https://github.com/acme/packs"})["id"]
    with pytest.raises(EditError, match="another source"):
        ps.install(conn, User(), other, SAMPLE, github(repo="acme/packs"), store=lambda *a: "loaded", import_model=no_model)


def test_an_installed_pack_shows_in_the_library_and_can_be_removed(conn, monkeypatch):
    monkeypatch.setattr(ps, "_running", lambda: "17.0.1")
    ps.install(conn, User(), "ea-explorer", SAMPLE, github(), store=lambda *a: "loaded", import_model=no_model)
    conn.rows = [{"id": "f1", "industry": SAMPLE, "kind": "readme", "title": "Read me first", "file_name": "read-me-first.md",
                  "content_type": "text/markdown", "file_size": 416, "versions": 1, "sample": False, "loaded_at": None,
                  "updated_at": None, "ready": True}]
    p = ip.pack(conn, SAMPLE)
    assert p["name"] == "Sample dummy industry pack" and p["from_github"]["version"] == "1.1.0"
    assert [t["kind"] for t in p["tiles"]] == ["readme"]                      # only the tiles it has files for
    listed = next(x for x in ip.listing(conn) if x["industry"] == SAMPLE)
    assert listed["from_github"] and listed["files"] == 1 and listed["version"] == "1.1.0"
    monkeypatch.setattr(ps, "_withdraw", lambda c, g, u: None)
    assert "removed" in ps.remove(conn, User(), SAMPLE)["message"]
    assert ps.installed(conn) == {} and conn.rows == []
    with pytest.raises(EditError):
        ip.pack(conn, SAMPLE)


# ---------------------------------------------------------------- the API and the screen
def test_the_routes_are_for_library_admins():
    src = (API / "eax/api/industry_packs.py").read_text(encoding="utf-8")
    for route in ('"/industry-packs/sources"', '"/industry-packs/sources/<string:source>"', '"/industry-packs/check"',
                  '"/industry-packs/install"', '"/industry-packs/installed/<string:pack>"'):
        block = src.split(f"@blp.route({route})", 1)[1].split("@blp.route(", 1)[0]
        assert block.count('@require_auth("library.curate")') == block.count("def "), route


def test_the_library_shows_the_packs_and_the_admins_check_and_install():
    web = REPO / "services/web/src"
    pack = (web / "IndustryPack.jsx").read_text(encoding="utf-8")
    assert "export function IndustryPacksFromGitHub()" in pack and '"/api/v1/industry-packs/check"' in pack
    assert '"/api/v1/industry-packs/install"' in pack and ">Add source</button>" in pack and "Check for packs" in pack
    assert "apiFetch(industry ? `/api/v1/industry-packs/${industry}`" in pack
    assert "<IndustryPacksFromGitHub />" in (web / "Library.jsx").read_text(encoding="utf-8")
    cat = json.loads((web / "help/catalogue.json").read_text(encoding="utf-8"))
    for key in ("button:Check for packs", "button:Add source", "button:Install", "button:Update", "button:Remove source",
                "button:Remove pack", "field:GitHub repository"):
        assert cat.get(key), key
