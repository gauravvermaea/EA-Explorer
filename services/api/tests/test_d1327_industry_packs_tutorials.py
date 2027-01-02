"""D1327: a new tutorials path, I · Industry packs (owner, 28 Dec 2026: "Make a tutorial out of this, how one can work with a
library pack, read it upload the metamodel and work with it. Create tests too"; "This i think should be a new card"; "make all
sample data etc").

  I-01 Find and read an industry pack     Check for packs, install the HR starter pack, read its tiles
  I-02 Open the reference model           HR reference model (Soetdoring Group), read-only: types, capabilities, links
  I-03 Upload a model package             i-03-soetdoring-hr.zip as a project model of your own
  I-04 Make the reference model yours     a copy with the data, five capabilities pasted, committed, compared

Checked here: the catalogue, the lessons (sections, menu paths, links, the numbers they give against the pack's own model),
the starting files, and the self-test that does the four lessons through the calls the screens make
(eax/testing/tutorials_packs.py), with the server faked. What can be abused: a test run installing a pack into a real
library (the self-test never calls install); a copy writing back into the model it came from (checked); a starting file
whose rows are already in the reference (then the comparison would show nothing new)."""

from __future__ import annotations

import csv
import importlib.util
import io
import re
import sys
import urllib.parse
import zipfile
from pathlib import Path

import pytest

from eax.testing import tutorials_check as TC
from eax.testing import tutorials_lessons as TL
from eax.testing import tutorials_packs as TP

REPO = Path(__file__).resolve().parents[3]
WEB = REPO / "services" / "web" / "src"
PACK = REPO / "industry-packs" / "hr-starter-pack"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


T = _load("tutorials_d1327", REPO / "tools" / "tutorials.py")
F = _load("tutorial_files_d1327", REPO / "tools" / "tutorial_files.py")
SLUGS = {"I-01": "i-01-find-and-read-an-industry-pack", "I-02": "i-02-open-the-reference-model",
         "I-03": "i-03-upload-a-model-package", "I-04": "i-04-make-the-reference-model-yours"}


def _where() -> Path:
    where = T.folder(REPO)
    if where is None:
        pytest.skip("the EA-Explorer-Tutorials repository is not next to this one")
    return where


def _lesson(tid: str) -> str:
    f = _where() / "lessons" / f"{SLUGS[tid]}.md"
    if not f.is_file():
        pytest.skip(f"{f.name} is not in the tutorials repository yet")
    return f.read_bytes().decode("utf-8")


def _package() -> dict[str, list[dict]]:
    """The HR reference model's entities by type, read from the pack's own package."""
    z = zipfile.ZipFile(PACK / "files" / "HR reference model.zip")
    out = {}
    for n in z.namelist():
        if n.startswith("entities/") and n.endswith(".csv"):
            out[n[9:-4]] = list(csv.DictReader(io.StringIO(z.read(n).decode("utf-8-sig"))))
    rels = list(csv.DictReader(io.StringIO(z.read("relationships.csv").decode("utf-8-sig"))))
    return {**out, "_relationships": rels}


# ---------------------------------------------------------------- the pack's model: the numbers the lessons and the self-test use
def test_the_numbers_are_the_pack_models_own():
    p = _package()
    rels = p.pop("_relationships")
    assert len(p) == TP.TYPES and sum(len(v) for v in p.values()) == TP.ENTITIES and len(rels) == TP.RELATIONSHIPS
    assert len(p["Capability"]) == TP.CAPABILITIES and len(p["ApplicationComponent"]) == TP.APPLICATIONS
    names = {e["name"] for v in p.values() for e in v}
    for name in ("Workforce Planning and the Establishment", "Hire to Retire", "Global Human Capital Suite"):
        assert name in names, name                                          # named in I-02 and I-04


# ---------------------------------------------------------------- the catalogue and the lessons
def test_the_catalogue_has_the_industry_packs_card_after_model_admin():
    cat = T.load(_where())
    ids = [p["id"] for p in cat["paths"]]
    if "industry-packs" not in ids:
        pytest.skip("catalogue.json does not list the Industry packs path yet")
    assert ids.index("industry-packs") == ids.index("model-admin") + 1
    path = cat["paths"][ids.index("industry-packs")]
    assert path["letter"] == "I" and path["title"] == "Industry packs" and path["phase"] == 10
    by = {t["id"]: t for t in cat["tutorials"]}
    assert [t["id"] for t in cat["tutorials"] if t["path"] == "industry-packs"] == list(SLUGS)
    for tid, slug in SLUGS.items():
        assert by[tid]["slug"] == slug and by[tid]["phase"] == 10 and by[tid]["added"] == "2026-12-28"
    assert by["I-03"]["start"] == [TP.PACKAGE] and by["I-04"]["start"] == [TP.BOOK]
    assert by["I-01"]["start"] == by["I-02"]["start"] == []
    assert "15 paths, 90 tutorials" in cat["about"] and len(cat["paths"]) == 15 and len(cat["tutorials"]) == 90


@pytest.mark.parametrize("tid", list(SLUGS))
def test_a_lesson_has_its_front_matter_and_every_section(tid):
    text = _lesson(tid)
    assert text.startswith("---\r\n") and "\n" not in text.replace("\r\n", "")          # CRLF, as every lesson
    meta = dict(re.findall(r"^(id|title|summary): (.+?)\r?$", text.split("---")[1], re.M))
    assert meta["id"] == tid and meta["summary"]
    for heading in ("## What you will do", "## Before you start", "## Steps", "## Check your work", "## If something goes wrong",
                    "## What next"):
        assert heading in text, heading
    assert len(re.findall(r"^\d+\. ", text.split("## Steps")[1].split("## Check your work")[0], re.M)) >= 5
    assert "TOGAF" not in text and "Open Group" not in text


def test_the_lessons_name_only_screens_that_exist_and_link_only_pages_that_exist(tmp_path):
    (tmp_path / "lessons").mkdir()
    for tid, slug in SLUGS.items():
        (tmp_path / "lessons" / f"{slug}.md").write_text(_lesson(tid), encoding="utf-8")
    assert T.screen_problems(tmp_path, WEB) == []
    for tid in SLUGS:
        for page in re.findall(r"\[\[([^\]]+)\]\]", _lesson(tid)):
            assert list((REPO / "docs" / "site").glob(f"*/{page}.md")), f"{tid} links [[{page}]], which is no page"


def test_the_lessons_use_the_screens_own_words():
    packs = (WEB / "IndustryPack.jsx").read_text(encoding="utf-8")
    ops = (WEB / "ModelOps.jsx").read_text(encoding="utf-8")
    versions = (WEB / "Versions.jsx").read_text(encoding="utf-8")
    kinds = (REPO / "services" / "api" / "eax" / "industry_packs.py").read_text(encoding="utf-8")
    assert "Industry packs from GitHub" in packs and "Check for packs" in packs and '"Install"' in packs
    assert 'new: "New"' in packs and 'installed: "Installed"' in packs
    assert '"Read me first"' in kinds and '"The book"' in kinds and '"Metamodel Excel to study"' in kinds
    assert 'label="Upload it as"' in ops and "A project model (you become its Model Admin)" in ops and '"Upload"}' in ops
    assert 'label="What to create"' in ops and 'label="Copy"' in ops and '"With the data"' in ops
    assert 'label="Baseline (left)"' in versions and 'label="Target (right)"' in versions and "Compare with the defaults" in versions
    one = _lesson("I-01")
    for words in ("**Check for packs**", "**Install**", "**Installed**", "**Read me first**", "**Metamodel Excel to study**"):
        assert words in one, words
    three, four = _lesson("I-03"), _lesson("I-04")
    assert "**A project model (you become its Model Admin)**" in three and "**Upload**" in three
    assert "**With the data (228 entities, 168 relationships)**" in three
    for words in ("**What to create**", "**Copy**", "**With the data**", "**Baseline (left)**", "**Target (right)**",
                  "**Compare with the defaults**", "**+ Row**", "**Columns**"):
        assert words in four, words


def test_the_lessons_give_the_pack_models_numbers():
    assert "228 and 168" in _lesson("I-01")
    two = _lesson("I-02")
    assert "There are 84" in two and "16 applications" in two
    assert "228 entities and 168 relationships" in _lesson("I-03")
    four = _lesson("I-04")
    assert "**Protea People** has 89 capabilities" in four
    assert f"from **{F.I04_ROWS[0][0]}** to **{F.I04_ROWS[-1][0]}**" in four


# ---------------------------------------------------------------- the starting files
def test_the_package_is_the_packs_own_model_byte_for_byte():
    data = F.extra_files()[f"files/I-03/{TP.PACKAGE}"]
    assert data == (PACK / "files" / "HR reference model.zip").read_bytes()
    manifest = zipfile.ZipFile(io.BytesIO(data)).read("manifest.json").decode()
    assert '"HR reference model"' in manifest


def test_the_capabilities_file_holds_five_rows_none_already_in_the_reference():
    data = F.extra_files()[f"files/I-04/{TP.BOOK}"]
    rows = TL.table_rows(data, TP.SHEET)                                       # read as the self-test reads it
    assert rows[0] == list(F.I04_HEADERS) == ["Name", "Description"]
    assert [tuple(r) for r in rows[1:]] == list(F.I04_ROWS) and len(rows) == 6
    have = {e["name"] for e in _package()["Capability"]}
    assert not have & {r[0] for r in F.I04_ROWS}                               # else Compare would not show them as new


# ---------------------------------------------------------------- the self-test, with the server faked
class Server:
    """The calls the four lessons make, answered as EA Explorer answers them."""

    def __init__(self, check=None, compare_extra=0, copy_writes_back=False):
        self.calls: list[tuple[str, str]] = []
        self.models: dict[str, list[str]] = {}
        self.check = check if check is not None else (200, {"packs": [
            {"id": "hr-starter-pack", "name": "HR starter pack", "version": "1.0.0", "state": "new", "size": 1234,
             "source": "eax", "source_name": "EA Explorer"}], "problems": []})
        self.compare_extra = compare_extra
        self.copy_writes_back = copy_writes_back
        self.reference = [e["name"] for e in _package()["Capability"]]

    def call(self, base, method, path, token, body=None, timeout=60):
        self.calls.append((method, path))
        if path == "/api/v1/industry-packs/check":
            return self.check
        if path == "/api/v1/models" and method == "POST":
            mid = "m-copy"
            self.models[mid] = list(self.models[body["source"]]) if body.get("copy") == "content" else []
            return 201, {"model": {"id": mid, "kind": "project"}}
        m = re.match(r"/api/v1/models/([^/]+)/grids/entities/(.+)", urllib.parse.unquote(path))   # as the API reads it (D1396)
        if m and method == "GET":
            mid, kind = m.groups()
            names = self.models.get(mid, []) if kind == "Capability" else [f"app {i}" for i in range(TP.APPLICATIONS)]
            return 200, {"rows": [{"id": n, "name": n} for n in names], "attributes": []}
        if m and method == "POST":
            mid = m.group(1)
            for r in body["rows"]:
                self.models[mid].append(r["name"])
                if self.copy_writes_back:
                    self.models["m-uploaded"].append(r["name"])
            return 200, {"rows": [{"row": i + 1, "ok": True} for i in range(len(body["rows"]))]}
        if path.endswith("/changes/commit"):
            return 200, {"committed": 5}
        if path.startswith("/api/v1/compare"):
            left, right = self.models[body["left"]["id"]], self.models[body["right"]["id"]]
            items = [{"status": "new", "name": n} for n in right if n not in left]
            return 200, {"items": items, "totals": {"new": len(items), "changed": self.compare_extra, "eliminated": 0}}
        return 404, {"error": path}

    def upload_parts(self, base, path, token, parts, fields, timeout=330):
        self.calls.append(("POST", path))
        if path.startswith("/api/v1/packages/analyse"):
            return 200, {"counts": {"entity_types": 10, "entities": 228, "relationships": 168}, "errors": 0,
                         "placements": [{"code": "own_root", "root_id": None, "matches": True}]}
        if path.startswith("/api/v1/packages/import"):
            assert fields["as_kind"] == "project" and fields["content"] == "content" and fields["placement"] == "own_root"
            self.models["m-uploaded"] = list(self.reference)
            return 201, {"model": {"id": "m-uploaded", "kind": "project"}}
        return 404, {}


class Screens:
    """The browser faked (tutorials_film.PackScreens): each step sends what its screen sends to the faked server and
    shows what its screen shows."""

    def __init__(self, server: Server):
        self.s, self.steps, self.rows, self.mid = server, [], [], None

    def start_chain(self, chain, mid):
        self.steps.append(("start", chain))

    def end_chain(self, chain):
        self.steps.append(("end", chain))
        return ""

    def packs_check(self):
        st, out = self.s.call("http://x", "POST", "/api/v1/industry-packs/check", "t", {})
        if st != 200:
            return [], ["EA Explorer: cannot be read"], ""
        state = {"new": "New", "update": "Update", "installed": "Installed"}
        return ([{"name": p.get("name") or p.get("id"), "state": state.get(p.get("state"), p.get("state"))} for p in out["packs"]],
                [x.get("error", "") for x in out.get("problems") or []], "")

    def package_read(self, file, content):
        st, a = self.s.upload_parts("http://x", "/api/v1/packages/analyse", "t", {"file": (file, content)}, {})
        c = a["counts"]
        return f"HR model · {c['entity_types']} entity types · {c['entities']} entities · {c['relationships']} relationships", bool(a["errors"]), ""

    def package_upload(self, name):
        self.steps.append(("upload", name))
        st, out = self.s.upload_parts("http://x", "/api/v1/packages/import", "t", {},
                                      {"placement": "own_root", "as_kind": "project", "content": "content", "name": name})
        return out["model"]["id"], ""

    def create_from(self, mid, name):
        self.steps.append(("create from", mid, name))
        st, out = self.s.call("http://x", "POST", "/api/v1/models", "t", {"source": mid, "copy": "content", "kind": "project", "name": name})
        return out["model"]["id"], ""

    def grid_open(self, mid, type_name, keep):
        self.steps.append(("grid", type_name, tuple(keep)))
        self.mid = mid
        return ""

    def grid_paste(self, rows):
        self.rows = [{"name": r[0], "description": r[1]} for r in rows]
        return ""

    def grid_save(self):
        st, out = self.s.call("http://x", "POST", f"/api/v1/models/{self.mid}/grids/entities/Capability", "t", {"rows": self.rows})
        return f"Saved {len(self.rows)} rows.", ""

    def commit(self, mid, message):
        self.steps.append(("commit", message))
        self.s.call("http://x", "POST", f"/api/v1/models/{mid}/changes/commit", "t", {"message": message})
        return ""

    def compare(self, left, right):
        self.steps.append(("compare", left, right))
        st, out = self.s.call("http://x", "POST", "/api/v1/compare", "t",
                              {"left": {"kind": "model", "id": "m-uploaded"}, "right": {"kind": "model", "id": "m-copy"}})
        return out["totals"], [i["name"] for i in out["items"]], ""


def _run(monkeypatch, server: Server, screens="fake"):
    monkeypatch.setattr(TP, "call", server.call)
    monkeypatch.setattr(TP, "upload_parts", server.upload_parts)
    monkeypatch.setattr(TL, "call", server.call)
    results, made = [], []
    files = {f"I-03/{TP.PACKAGE}": F.extra_files()[f"files/I-03/{TP.PACKAGE}"],
             f"I-04/{TP.BOOK}": F.extra_files()[f"files/I-04/{TP.BOOK}"]}
    cat = {"tutorials": [{"id": t} for t in SLUGS]}
    TP.run("http://x", "t", "s1", cat, files, lambda what, status, detail="", *a: results.append((what, status, detail)),
           lambda kind, oid, name: made.append((kind, oid, name)), Screens(server) if screens == "fake" else screens)
    return results, made


def test_the_self_test_does_the_four_lessons_and_never_installs(monkeypatch):
    server = Server()
    results, made = _run(monkeypatch, server)
    assert [s for _, s, _ in results] == ["passed"] * 8, results
    assert not any("install" in p for _, p in server.calls)                    # the self-test never installs a pack
    assert [m[1] for m in made] == ["m-uploaded", "m-copy"]                     # both removed at the end of the run
    assert all(m[2].startswith("self_test_s1 ") for m in made)


def test_github_unreachable_or_no_hr_pack_is_skipped_not_failed(monkeypatch):
    results, _ = _run(monkeypatch, Server(check=(599, "no answer: timed out")))
    assert results[0][1] == "skipped" and "GitHub" in results[0][2]
    assert [s for _, s, _ in results[1:]] == ["passed"] * 7                    # the rest needs no GitHub
    results, _ = _run(monkeypatch, Server(check=(200, {"packs": [{"id": "insurance-starter-pack"}], "problems": []})))
    assert results[0][1] == "skipped" and "no source offers it" in results[0][2]


def test_a_comparison_showing_more_than_the_five_fails(monkeypatch):
    results, _ = _run(monkeypatch, Server(compare_extra=2))
    assert dict((w, s) for w, s, _ in results)["I-04 Compare models shows the five as new, nothing else"] == "failed"


def test_a_copy_that_writes_back_into_its_source_fails(monkeypatch):
    results, _ = _run(monkeypatch, Server(copy_writes_back=True))
    assert dict((w, s) for w, s, _ in results)["I-04 the model it came from is unchanged"] == "failed"


def test_the_lessons_are_done_on_the_screens_as_they_say(monkeypatch):
    """D1341 (owner, 28 Dec 2026, 21:33: "fix them too please"): the Model library, the upload dialog, Actions > Create a
    model from this, the grid (Name and Description), the Changes tab and Compare, in the browser."""
    server = Server()
    screens = Screens(server)
    results, _ = _run(monkeypatch, server, screens)
    assert [s for _, s, _ in results] == ["passed"] * 8, results
    kinds = [x[0] for x in screens.steps]
    assert kinds == ["start", "upload", "create from", "grid", "commit", "compare", "end"]
    assert ("grid", "Capability", ("Name", "Description")) in screens.steps
    assert screens.steps[5][1:] == ("self_test_s1 I-03 Soetdoring HR (uploaded)", "self_test_s1 I-04 Protea People")


def test_without_a_browser_the_lessons_fail_and_say_why_never_done_through_the_api(monkeypatch):
    server = Server()
    results, made = _run(monkeypatch, server, screens=type("NoScreens", (), {"why": "the browser did not start: boom"})())
    assert results and all(s == "failed" and "work on the screens" in d and "boom" in d for _, s, d in results), results
    assert made == [] and not [c for c in server.calls if c[1] != "/api/v1/industry-packs/check"]


def test_the_screens_follow_words_that_are_on_the_screens():
    from eax.testing import tutorials_film as TF
    web = Path(TC.__file__).resolve().parents[4] / "services" / "web" / "src"
    for screen in ("IndustryPack.jsx", "Library.jsx", "ModelOps.jsx", "Versions.jsx"):
        src = (web / screen).read_text(encoding="utf-8")
        for w in TF.SCREEN_WORDS[screen]:
            assert w in src, (screen, w)


def test_the_tutorials_suite_runs_the_industry_packs_lessons_even_without_m07():
    src = Path(TC.__file__).read_text(encoding="utf-8")
    assert "tutorials_packs as tp" in src and "tp.run(base, token, sid, cat, files, rec, register, doer)" in src
    # M-07's lessons stopping does not stop I-01 to I-04: each part is kept apart, a failure with why (D1396)
    part = src.split("def _lessons")[1].split("def _grid_lessons")[0]
    assert part.index("_grid_lessons(") < part.index("except Exception") < part.index("tp.run(")
