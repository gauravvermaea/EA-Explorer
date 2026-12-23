"""The Electricity starter pack, as an industry pack from GitHub (owner, 22 Dec 2026: "Electricity pack has come, please
use it. This needs to be added to distributions" / "in the github"; D1265): industry-packs/electricity-starter-pack with
its read me, the book, the worked example's workbook and its reference model as a model package made by
tools/industry_pack_model.py. No release: installations find it with Check for packs (D1118, D1119, D1123).

What can be abused here: a pack is fetched from GitHub by anyone's installation, so every file is checked by size and
SHA-256 (the index tool writes them) and for the "not for AI use" mark, and the model package must hold only ArchiMate 4
types and allowed relationships, or the install refuses it before keeping anything."""
from __future__ import annotations

import importlib.util
import io
import json
import zipfile
from pathlib import Path

import pytest

from eax import model_ops as mo
from eax import pack_sources as ps
from eax.metamodel_edit import EditError

API = Path(__file__).resolve().parents[1]
REPO = API.parents[1]
PACK = REPO / "industry-packs" / "electricity-starter-pack"
MODEL = PACK / "files" / "Electricity reference model.zip"
DATA_TYPES = ["text", "long_text", "integer", "decimal", "currency", "percent", "date", "boolean", "list", "url", "email",
              "entity_ref"]


def _tool():
    spec = importlib.util.spec_from_file_location("industry_pack_model", REPO / "tools/industry_pack_model.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _index_tool():
    spec = importlib.util.spec_from_file_location("industry_packs_index", REPO / "tools/industry_packs_index.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def no_db(monkeypatch):
    """validate_spec reads the data and rule types from the database: the migration's rows instead."""
    monkeypatch.setattr(mo, "_rows", lambda conn, sql, **p: [{"code": c} for c in (
        DATA_TYPES if "data_types" in sql else ["Mandatory", "List", "MinValue", "MaxValue", "Regex"])])


def _pkg() -> dict:
    return mo.read_package(MODEL.read_bytes(), MODEL.name)


# ---------------------------------------------------------------- the pack in the repository
def test_the_pack_is_in_the_index_and_its_manifest_passes_the_install_checks():
    idx = json.loads((REPO / "industry-packs" / "index.json").read_text(encoding="utf-8"))
    assert "electricity-starter-pack" in [p["id"] for p in idx["packs"]]
    m = ps.check_manifest(json.loads((PACK / "pack.json").read_text(encoding="utf-8")), "electricity-starter-pack")
    assert m["version"] == "1.0.0" and m["industry"] == "Electricity"
    assert {f["kind"] for f in m["files"]} == {"readme", "book", "metamodel", "model"}
    assert _index_tool().main(["--check"]) == 0              # sizes and SHA-256 written from the files as committed


def test_every_file_is_there_with_its_size_and_checksum():
    import hashlib
    m = json.loads((PACK / "pack.json").read_text(encoding="utf-8"))
    for f in m["files"]:
        data = (PACK / f["path"]).read_bytes()
        assert len(data) == f["size"] and hashlib.sha256(data).hexdigest() == f["sha256"], f["path"]


def test_no_file_is_marked_not_for_ai_use():
    from eaxcli.packs import AI_MARK, first_page_text
    for f in json.loads((PACK / "pack.json").read_text(encoding="utf-8"))["files"]:
        data = (PACK / f["path"]).read_bytes()
        assert not AI_MARK.search(first_page_text(f["path"], data)), f["path"]


def test_the_model_package_reads_and_its_metamodel_has_no_errors(no_db):
    pkg = _pkg()
    assert pkg["manifest"]["format"] == "eax-package/1"
    assert pkg["manifest"]["model"]["name"] == "Electricity reference model"
    assert pkg["manifest"]["model"]["industry"] == "Electricity"
    assert [x for x in mo.validate_spec(None, pkg["spec"]) if x["level"] == "error"] == []


def test_the_model_holds_the_worked_example():
    pkg = _pkg()
    counts = {t: len(rows) for t, rows in pkg["entities"].items()}
    assert counts["Capability"] == 84 and counts["ValueStream"] == 6 and counts["ApplicationComponent"] == 16
    assert sum(counts.values()) == 228 and len(pkg["relationships"]) == 168
    levels = {r["CapabilityLevel"] for r in pkg["entities"]["Capability"]}
    assert levels <= {"1", "2", "3", "4"} and "1" in levels


def test_every_key_is_unique_every_parent_and_end_is_there_and_every_link_is_allowed():
    pkg = _pkg()
    kind = {}
    for t, rows in pkg["entities"].items():
        for r in rows:
            assert r["key"].startswith("electricity:") and r["key"] not in kind and r["name"].strip()
            kind[r["key"]] = t
    for rows in pkg["entities"].values():
        for r in rows:
            assert not r["parent"] or r["parent"] in kind
    allowed = {(a["source"], a["relationship"], a["target"]) for a in pkg["spec"]["allowed"]}
    keys = set()
    for r in pkg["relationships"]:
        assert r["source"] in kind and r["target"] in kind and r["key"] not in keys
        keys.add(r["key"])
        assert (kind[r["source"]], r["type"], kind[r["target"]]) in allowed


def test_only_archimate_4_types_and_the_word_outcome():
    a4 = _tool().archimate4()
    pkg = _pkg()
    assert {t["code"] for t in pkg["spec"]["entity_types"]} <= {t[0] for t in a4.ENTITY_TYPES}
    assert {r["code"] for r in pkg["spec"]["relationship_types"]} <= {r[0] for r in a4.REL_TYPES}
    assert all("objective" not in json.dumps(rows).lower() for rows in pkg["entities"].values())


# ---------------------------------------------------------------- the tool
ENTS = [("C1", "Capability", "Run the plant", "Generate", None, {"CapabilityLevel": 1}),
        ("C1.1", "Capability", "Dispatch", "Respond", "C1", {"CapabilityLevel": 2}),
        ("V1", "ValueStream", "Supply power", "", None, {}),
        ("D1", "BusinessObject", "Meter reading", "", None, {"DataClassification": "Internal"}),
        ("A1", "ApplicationComponent", "Metering system", "", None, {})]
RELS = [("C1", "Serving", "V1", ""), ("A1", "Access", "D1", "")]


def test_the_tool_makes_the_same_bytes_every_time():
    t = _tool()
    one = t.package(ENTS, RELS, industry="Electricity", company="Acme", version="1.0.0")
    assert one == t.package(ENTS, RELS, industry="Electricity", company="Acme", version="1.0.0")
    assert one != t.package(ENTS, RELS, industry="Electricity", company="Acme", version="1.0.1")


def test_the_tools_package_is_one_an_installation_reads(no_db):
    data = _tool().package(ENTS, RELS, industry="Water and Sanitation", company="Acme", version="2.1.0")
    pkg = mo.read_package(data, "m.zip")
    assert mo.validate_spec(None, pkg["spec"]) == []
    assert pkg["manifest"]["built_on"] == {"name": "Water and Sanitation reference metamodel", "version": "2.1.0"}
    assert pkg["entities"]["Capability"][1]["parent"] == "water-and-sanitation:C1"
    assert {a["relationship"] for a in pkg["spec"]["allowed"]} == {"Serving", "Access"}
    assert {p["code"] for p in pkg["spec"]["pick_lists"]} == {"DataClassification"}
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        assert all(".." not in n and not n.startswith("/") for n in z.namelist())


def test_the_tool_refuses_a_type_archimate_4_does_not_have():
    with pytest.raises(ValueError, match="not ArchiMate 4"):
        _tool().package([("X1", "Spaceship", "Nope", "", None, {})], [], industry="E", company="A", version="1.0.0")


def test_the_tool_refuses_a_version_that_is_not_three_numbers(tmp_path, capsys):
    assert _tool().main([str(tmp_path / "x.xlsx"), str(tmp_path / "o.zip"), "--industry", "E", "--company", "A",
                         "--version", "1.0"]) == 2
    assert "three numbers" in capsys.readouterr().out and not (tmp_path / "o.zip").exists()


def test_code_of_an_industry():
    t = _tool()
    assert t.code_of("Electricity") == "electricity" and t.code_of("Minerals and Mining") == "minerals-and-mining"


def test_a_model_file_that_is_not_a_package_is_refused_by_the_install_check():
    m = json.loads((PACK / "pack.json").read_text(encoding="utf-8"))
    m["files"][-1]["path"] = "files/Electricity reference model.pdf"
    with pytest.raises(EditError, match="model package"):
        ps.check_manifest(m, "electricity-starter-pack")
