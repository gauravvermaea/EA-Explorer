"""eax sync-demo (owner, 29 Nov 2026, 17:15; docs/sync-demo.md): what it prints for a change, and the random value it
sends, from a model backup file as a sync batch carries it (restore/side.json)."""
from __future__ import annotations

import io
import json
import random
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from eaxcli import sync_demo as D  # noqa: E402


def _model(entities: dict, rels: dict | None = None) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("backup.json", json.dumps({"format": "eax-model-backup/1", "model": {"id": "m1", "name": "M"}, "files": {}}))
        z.writestr("restore/side.json", json.dumps({"commit": 3, "snapshot": {"entities": entities, "relationships": rels or {}}}))
        z.writestr("package.zip", b"x")
    return buf.getvalue()


E1 = {"a": {"guid": "a", "name": "ClaimCentre", "entity_type": "Application Component", "description": "",
            "values": {"annual_cost": 1000, "lifecycle": "Plan"}}}


def test_a_change_is_shown_with_its_value_before_and_after():
    before = D.snapshot_of(_model(E1))
    after_e = json.loads(json.dumps(E1))
    after_e["a"]["values"]["lifecycle"] = "Live"
    after_e["b"] = {"guid": "b", "name": "Claims Analytics", "entity_type": "Capability", "values": {}}
    after = D.snapshot_of(_model(after_e, {"r": {"relationship_type": "Serving", "source_name": "ClaimCentre",
                                                 "target_name": "Claims Analytics"}}))
    lines = D.changes(before, after)
    assert any("lifecycle Plan -> Live" in x for x in lines)
    assert any(x.strip().startswith("+ Capability") and "Claims Analytics" in x for x in lines)
    assert any("+ Serving: ClaimCentre -> Claims Analytics" in x for x in lines)
    assert D.changes(after, before)[-1].strip().startswith("- Serving")
    first = D.changes(None, before)
    assert "holds 1 entities and 0 relationships" in first[0] and "Application Component" in first[1]


def test_a_random_value_changes_one_number_and_keeps_the_rest():
    new, what = D.randomise(_model(E1), random.Random(1))
    z = zipfile.ZipFile(io.BytesIO(new))
    e = json.loads(z.read("restore/side.json"))["snapshot"]["entities"]["a"]
    assert e["values"]["annual_cost"] != 1000 and e["values"]["lifecycle"] == "Plan" and "annual_cost 1000 ->" in what
    assert "files" not in json.loads(z.read("backup.json")) and z.read("package.zip") == b"x"


def test_without_a_number_the_description_changes():
    e1 = {"a": {**E1["a"], "values": {"lifecycle": "Plan"}}}
    new, what = D.randomise(_model(e1), random.Random(2))
    e = json.loads(zipfile.ZipFile(io.BytesIO(new)).read("restore/side.json"))["snapshot"]["entities"]["a"]
    assert e["description"].startswith("Set by eax sync-demo at") and "description" in what


def test_it_is_a_command_and_documented():
    assert '"sync-demo"' in (REPO / "eaxcli/main.py").read_text(encoding="utf-8")
    assert "### sync-demo [out|in|clean]" in (REPO / "eaxcli/help.txt").read_text(encoding="utf-8")
    assert (REPO / "docs/sync-demo.md").is_file() and '"sync-demo"' in (REPO / "eax.ps1").read_text(encoding="utf-8")


def test_the_key_names_its_pairing_as_ea_explorer_reads_it():
    """eax sync-demo in accepts the pairing the pasted key opens (owner, 29 Nov 2026, 17:32: "It asks me for key ... I
    paste it in the utility ... It generates random data")."""
    assert D.key_id("eaxp_" + "0123456789abcdef" * 2 + "_secretpart") == "01234567-89ab-cdef-0123-456789abcdef"
    for bad in ("", "nonsense", "eaxp_xyz_abc", "eaxp_" + "0" * 32):
        assert D.key_id(bad) == ""
