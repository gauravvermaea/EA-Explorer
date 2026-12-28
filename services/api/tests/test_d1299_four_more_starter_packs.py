"""Four more starter packs as industry packs from GitHub (owner, 27 Dec 2026, 14:16: "the industry packs have changed.
Made some fixes in them new ones have also come. Please update all industry packs with latest versions, override them";
D1299): Logistics (Sandkruin Logistics Group), Public Sector (Nolwandle Metropolitan Municipality), Healthcare
(Ravensmere Health Network) and Pharmaceuticals (Calderon Therapeutics), each with its read me, its book, its worked
example's workbook and its reference model made by tools/industry_pack_model.py, as D1265 and D1270. The six packs
already there were compared with the owner's folder: their workbooks and models are the same bytes; their books are
copied again by the laptop script and a pack's version goes up only if its book changed.

What can be abused here: a pack is fetched from GitHub by anyone's installation, so every file is checked by size and
SHA-256 (the index tool writes them after the books are copied in: work\\update-industry-packs.ps1) and for the "not
for AI use" mark, and each model package must hold only ArchiMate 4 types and allowed relationships."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

from eax import model_ops as mo
from eax import pack_sources as ps
from eax.seed import industries

API = Path(__file__).resolve().parents[1]
REPO = API.parents[1]
PACKS = REPO / "industry-packs"
DATA_TYPES = ["text", "long_text", "integer", "decimal", "currency", "percent", "date", "boolean", "list", "url", "email",
              "entity_ref"]
# id, industry, the model file's stem, company, entities, relationships (as the workbooks of 27 Dec 2026 give them)
STARTER = [
    ("logistics-starter-pack", "Logistics", "Logistics", "Sandkruin Logistics Group", 228, 169),
    ("public-sector-starter-pack", "Public Sector", "Public Sector", "Nolwandle Metropolitan Municipality", 228, 167),
    ("healthcare-starter-pack", "Healthcare", "Healthcare", "Ravensmere Health Network", 236, 150),
    ("pharmaceuticals-starter-pack", "Pharmaceuticals", "Pharmaceuticals", "Calderon Therapeutics", 235, 162),
    # the finance function, cross-industry (D1316)
    ("finance-starter-pack", "Finance", "Finance", "Mispelhoek Industrial Holdings", 228, 169),
    # the people function, cross-industry: the second department set (D1326)
    ("hr-starter-pack", "HR", "HR", "Soetdoring Group", 228, 168),
]


def _tool():
    spec = importlib.util.spec_from_file_location("industry_pack_model", REPO / "tools/industry_pack_model.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _manifest(pid: str) -> dict:
    return json.loads((PACKS / pid / "pack.json").read_text(encoding="utf-8"))


def _pkg(pid: str, stem: str) -> dict:
    p = PACKS / pid / "files" / f"{stem} reference model.zip"
    return mo.read_package(p.read_bytes(), p.name)


@pytest.fixture
def no_db(monkeypatch):
    monkeypatch.setattr(mo, "_rows", lambda conn, sql, **p: [{"code": c} for c in (
        DATA_TYPES if "data_types" in sql else ["Mandatory", "List", "MinValue", "MaxValue", "Regex"])])


@pytest.mark.parametrize("pid, industry, stem, company, _e, _r", STARTER)
def test_each_pack_is_in_the_index_and_passes_the_install_checks(pid, industry, stem, company, _e, _r):
    idx = json.loads((PACKS / "index.json").read_text(encoding="utf-8"))
    assert pid in [p["id"] for p in idx["packs"]]
    m = ps.check_manifest(_manifest(pid), pid)
    assert m["version"].startswith("1.") and m["industry"] == industry
    assert [f["kind"] for f in m["files"]] == ["readme", "book", "metamodel", "model"]
    assert m["files"][-1]["model_name"] == f"{industry} reference model ({company})"


@pytest.mark.parametrize("pid, industry, stem, company, _e, _r", STARTER)
def test_no_pack_model_takes_a_built_in_models_name(pid, industry, stem, company, _e, _r):
    built_in = {industries.model_name(row[0]).lower() for row in industries.MODELS}
    assert _manifest(pid)["files"][-1]["model_name"].lower() not in built_in


@pytest.mark.parametrize("pid, industry, stem, company, _e, _r", STARTER)
def test_every_file_is_there_with_its_size_and_checksum_and_none_is_kept_from_ai(pid, industry, stem, company, _e, _r):
    import hashlib

    from eaxcli.packs import AI_MARK, first_page_text
    for f in _manifest(pid)["files"]:
        data = (PACKS / pid / f["path"]).read_bytes()
        assert len(data) == f["size"] and hashlib.sha256(data).hexdigest() == f["sha256"], f["path"]
        assert not AI_MARK.search(first_page_text(f["path"], data)), f["path"]


@pytest.mark.parametrize("pid, industry, stem, company, n_ents, n_rels", STARTER)
def test_each_model_reads_holds_its_worked_example_and_has_no_errors(no_db, pid, industry, stem, company, n_ents, n_rels):
    pkg = _pkg(pid, stem)
    assert pkg["manifest"]["format"] == "eax-package/1" and pkg["manifest"]["model"]["industry"] == industry
    assert [x for x in mo.validate_spec(None, pkg["spec"]) if x["level"] == "error"] == []
    assert sum(len(rows) for rows in pkg["entities"].values()) == n_ents and len(pkg["relationships"]) == n_rels
    assert pkg["entities"]["Capability"] and pkg["entities"]["ApplicationComponent"]


@pytest.mark.parametrize("pid, industry, stem, company, _e, _r", STARTER)
def test_every_key_parent_and_link_is_sound_and_archimate_4(pid, industry, stem, company, _e, _r):
    pkg, a4, code = _pkg(pid, stem), _tool().archimate4(), _tool().code_of(industry)
    kind = {}
    for t, rows in pkg["entities"].items():
        for r in rows:
            assert r["key"].startswith(f"{code}:") and r["key"] not in kind and r["name"].strip()
            kind[r["key"]] = t
    assert all(not r["parent"] or r["parent"] in kind for rows in pkg["entities"].values() for r in rows)
    allowed = {(a["source"], a["relationship"], a["target"]) for a in pkg["spec"]["allowed"]}
    for r in pkg["relationships"]:
        assert (kind[r["source"]], r["type"], kind[r["target"]]) in allowed
    assert {t["code"] for t in pkg["spec"]["entity_types"]} <= {t[0] for t in a4.ENTITY_TYPES}
    assert all("objective" not in json.dumps(rows).lower() for rows in pkg["entities"].values())


def test_the_laptop_script_copies_every_book_then_writes_the_index_and_pushes_one_file_at_a_time():
    ps1 = REPO / "work" / "update-industry-packs.ps1"
    if not ps1.is_file():                     # work/ is the owner's, git-ignored: only on his laptop
        pytest.skip("work/ is not in this checkout")
    s = ps1.read_text(encoding="utf-8")
    assert s.lstrip().startswith("#") and "Set-Location" in s and "industry_packs_books.py" in s


def _books_tool():
    spec = importlib.util.spec_from_file_location("industry_packs_books", REPO / "tools/industry_packs_books.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _fake_source(tmp_path, tool):
    src, packs = tmp_path / "src", tmp_path / "packs"
    for pid, _i, _s, _c, book, workbook in tool.STARTERS:
        for rel, data in ((book, f"book {pid}"), (workbook, f"workbook {pid}")):
            (src / rel).parent.mkdir(parents=True, exist_ok=True)
            (src / rel).write_text(data, encoding="utf-8")
        (packs / pid / "files").mkdir(parents=True)
        files = [{"path": "files/" + Path(book).name.replace(",", ""), "kind": "book", "sha256": "old"},
                 {"path": "files/" + Path(workbook).name, "kind": "metamodel", "sha256": "old"}]
        (packs / pid / "pack.json").write_text(json.dumps({"id": pid, "version": "1.0.0", "files": files}), encoding="utf-8")
    return src, packs


def test_the_books_tool_copies_over_bumps_what_changed_and_remakes_a_changed_model(tmp_path):
    tool = _books_tool()
    src, packs = _fake_source(tmp_path, tool)
    made = []
    changed, wrong = tool.update(src, packs, say=lambda *_: None, make_model=lambda *a: made.append(a[2:]))
    assert wrong == [] and len(changed) == len(tool.STARTERS)
    oil = packs / "oil-gas-and-liquid-fuels-starter-pack"
    assert (oil / "files" / "Oil Gas and Liquid Fuels - a starter pack for enterprise architects.pdf").read_text() == \
        "book oil-gas-and-liquid-fuels-starter-pack"                                  # no comma in the pack's path
    assert json.loads((oil / "pack.json").read_text())["version"] == "1.0.1"
    assert ("Oil, Gas and Liquid Fuels", "Soutrivier Fuels Group", "1.0.1") in made
    # run again: the same bytes, nothing changes, no version raised
    made.clear()
    for pid, *_x in tool.STARTERS:
        m = json.loads((packs / pid / "pack.json").read_text())
        for f in m["files"]:
            f["sha256"] = __import__("hashlib").sha256((packs / pid / f["path"]).read_bytes()).hexdigest()
        (packs / pid / "pack.json").write_text(json.dumps(m), encoding="utf-8")
    changed, wrong = tool.update(src, packs, say=lambda *_: None, make_model=lambda *a: made.append(a))
    assert changed == [] and wrong == [] and made == []
    assert json.loads((oil / "pack.json").read_text())["version"] == "1.0.1"


def test_a_missing_or_marked_source_file_is_never_copied(tmp_path, monkeypatch):
    tool = _books_tool()
    src, packs = _fake_source(tmp_path, tool)
    (src / tool.STARTERS[0][4]).unlink()
    monkeypatch.setattr(tool, "marked", lambda p: "Retail" in p.name)
    changed, wrong = tool.update(src, packs, say=lambda *_: None, make_model=lambda *a: None)
    assert any(w.startswith("electricity-starter-pack: not found") for w in wrong)
    assert any(w.startswith("retail-starter-pack: marked not for AI use") for w in wrong)
    assert not (packs / "retail-starter-pack" / "files" / "Retail_TOGAF_Metamodel.xlsx").exists()


def test_the_books_tool_knows_every_starter_pack_in_the_folder():
    tool = _books_tool()
    ids = {p["id"] for p in json.loads((PACKS / "index.json").read_text(encoding="utf-8"))["packs"]}
    assert {s[0] for s in tool.STARTERS} == ids - {"sample-dummy-industry-pack"}
