"""Five more starter packs as industry packs from GitHub (owner, 23 Dec 2026, 09:48: "do all of these", the other
starter packs among them; D1270): Manufacturing (Kestrel Industrial Group), Mining and Resources (Thabazibo Mining
Group), Retail (Halverson Stores Group), Telecommunications (Northwind Telecom) and Oil, Gas and Liquid Fuels
(Soutrivier Fuels Group), each with its read me, its book, its worked example's workbook and its reference model as a
model package made by tools/industry_pack_model.py, as the Electricity pack (D1265). No release: installations find them
with Check for packs.

Each pack's model is named "<Industry> reference model (<Company>)", so it never takes the name of the built-in
reference model of the same industry (Manufacturing, Retail and Telecommunications have one, D470): an install of the
pack adds a model, never "there already" on the built-in one.

What can be abused here: a pack is fetched from GitHub by anyone's installation, so every file is checked by size and
SHA-256 (the index tool writes them, after the books are copied in: documentation\\industry-packs\\add-books.ps1) and for
the "not for AI use" mark, and each model package must hold only ArchiMate 4 types and allowed relationships."""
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
# id, industry, the model file's stem, company, entities, relationships (as the workbooks of 23 Dec 2026 give them)
STARTER = [
    ("manufacturing-starter-pack", "Manufacturing", "Manufacturing", "Kestrel Industrial Group", 235, 156),
    ("mining-and-resources-starter-pack", "Mining and Resources", "Mining and Resources", "Thabazibo Mining Group", 232, 168),
    ("retail-starter-pack", "Retail", "Retail", "Halverson Stores Group", 236, 155),
    ("telecommunications-starter-pack", "Telecommunications", "Telecommunications", "Northwind Telecom", 251, 164),
    ("oil-gas-and-liquid-fuels-starter-pack", "Oil, Gas and Liquid Fuels", "Oil Gas and Liquid Fuels", "Soutrivier Fuels Group",
     228, 167),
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
    assert m["version"] == "1.0.0" and m["industry"] == industry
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


def test_the_books_script_copies_each_book_then_writes_the_index():
    ps1 = (REPO / "documentation" / "industry-packs" / "add-books.ps1")
    if not ps1.is_file():                     # documentation/ is the owner's, git-ignored: only on his laptop
        pytest.skip("documentation/ is not in this checkout")
    s = ps1.read_text(encoding="utf-8")
    assert s.lstrip().startswith("Set-Location") and "industry_packs_index.py" in s
    for pid, *_x in STARTER:
        assert pid in s
