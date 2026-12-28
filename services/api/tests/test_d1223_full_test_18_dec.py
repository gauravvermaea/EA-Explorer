"""What the full test of 17 to 18 Dec 2026 (19:32 to 01:32) found (D1223; owner, 06:04: "please check if anything else
failed"): a relationship to an entity the child did not change was left out of the merge; the deliveries' Hosting values
were not on the template's pick list; and the browser journeys read again from the screens."""

from __future__ import annotations

import inspect
import io
import json
from pathlib import Path

import openpyxl
from test_merge_back import C1, C3, P1, _plan, ent, rel, snap

from eax import merge_back as mb
from eax.testing import ui_flows as F

DATA = Path(__file__).resolve().parents[3] / "testbench" / "data"
HOSTING = {"On-premises", "SaaS", "IaaS", "PaaS", "Hybrid"}          # the ArchiMate 4 template's pick list


def test_a_relationship_carries_its_ends_in_the_parent(monkeypatch):
    base = snap(ent(C1, "Claim", "", P1))
    child = snap(ent(C1, "Claim", "", P1), ent(C3, "Quote", "new one"), rels=[rel(C3, C1, "Quote", "Claim")])
    p = _plan(monkeypatch, base, child, snap(ent(P1, "Claim")))
    [r] = [c for c in p["changes"] if c["kind"] == "relate"]
    assert r["parent_target"] == P1 and r["parent_source"] is None     # the new end is made by the merge itself


def test_the_merge_finds_an_unchanged_end_from_the_plan():
    src = inspect.getsource(mb.merge)
    assert 'mapped_child(c["target"]) or (c.get("parent_target") or "")' in src
    assert 'mapped_child(c["source"]) or (c.get("parent_source") or "")' in src


def _hosting(name: str) -> set[str]:
    wb = openpyxl.load_workbook(io.BytesIO((DATA / "deliveries" / name).read_bytes()))
    ws = wb["ApplicationComponent"]
    col = [c.value for c in ws[2]].index("Hosting")
    return {r[col] for r in ws.iter_rows(min_row=3, values_only=True) if r[col]}


def test_the_deliveries_use_the_template_s_hosting_values():
    assert _hosting("good.xlsx") <= HOSTING and _hosting("values-win.xlsx") <= HOSTING
    assert not _hosting("with-errors.xlsx") <= HOSTING                  # its bad value is on purpose
    ents = json.loads((DATA / "entities" / "entities.json").read_text(encoding="utf-8"))["entities"]
    assert {e["attributes"]["Hosting"] for e in ents if "attributes" in e} <= HOSTING


def _text(name: str) -> str:
    return json.dumps(next(j for j in F.JOURNEYS if j["name"].startswith(name))["steps"], ensure_ascii=False)


def test_the_types_page_is_waited_for_by_its_words_not_a_placeholder():
    for name in ("metamodel: a type", "link attribute and extend"):
        t = _text(name)
        assert '"open": "#/metamodel/{m}/types", "expect": "Entity tree"' in t, name


def test_a_clash_with_other_journeys_changes_keeps_mine():
    steps = F._commit_mine("x")
    whats = [s.get("click") for s in steps]
    assert whats.index("All mine") == whats.index("Commit all") + 1
    assert all(s.get("optional") for s in steps if s.get("click") in ("All mine", "Commit with these choices"))


def test_a_check_in_compares_with_the_stored_file_while_its_checksum_is_being_worked_out():
    from eax import projects
    src = inspect.getsource(projects.check_in)
    assert 'hashlib.sha256(mayan.download(d["mayan_document_id"])[0]).hexdigest()' in src


def test_a_check_in_of_the_same_file_is_refused_before_its_checksum_is_there(monkeypatch):
    from eax import mayan, projects
    from eax.metamodel_edit import EditError
    same = b"two"
    doc = {"id": 1, "checked_out_by": "me", "mayan_document_id": 9, "versions": 2, "user_version": "0.2", "out_version": "",
           "file_name": "a.txt"}
    monkeypatch.setattr(projects, "project_row", lambda conn, p: {"id": "p"})
    monkeypatch.setattr(projects, "_need", lambda *a: None)
    monkeypatch.setattr(projects, "_doc", lambda *a: doc)
    monkeypatch.setattr(projects._iter, "guard_doc", lambda *a: None)
    monkeypatch.setattr(projects, "_not_link", lambda d: None)
    monkeypatch.setattr(mayan, "files", lambda i: [1, 2])
    monkeypatch.setattr(mayan, "latest", lambda i: {"file_id": 5, "checksum": None})
    monkeypatch.setattr(mayan, "download", lambda i: (same, "text/plain", "a.txt"))
    monkeypatch.setattr(mayan, "check_in", lambda i: (_ for _ in ()).throw(AssertionError("not checked in")))
    user = type("U", (), {"username": "me"})()
    try:
        projects.check_in(None, "p", user, "d", "a.txt", same, "again")
    except EditError as e:
        assert "the same as version 2" in str(e)
    else:
        raise AssertionError("the same file was taken")


def test_the_report_check_commits_its_own_change_alone():
    from eax.testing import reports_check as rc
    assert '{"changes": changes} if changes else {}' in inspect.getsource(rc._content)   # its own changes alone (D1308: with the loop)


def test_the_journeys_read_their_parts_of_the_page():
    assert '"within": ".designer table"' in _text("report designer")
    t = _text("reference folders")
    assert '"within": ".ref-main table"' in t and '"within": ".ref-tree"' in t
    assert 'li:has(button[aria-label=\\"Remove st{sid}\\"])' in _text("task statuses")
    assert '_wizard_on' not in _text("model copies") and '"#/model-admin/wizards?wizard=archive"' in _text("model copies")
    assert "!!ui.eax" in _text("own drawn view") and "drawio_ready" not in _text("own drawn view")
