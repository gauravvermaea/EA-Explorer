"""D1160 (the full test of 11 Dec 2026): "GET /api/v1/documentation: every test role: super-admin: no answer" and
"write project repository: upload a file to the project: 503", with "Documents (Mayan) cannot be reached: timed out"
every minute for the run's own project.

The documentation list read every shipped document whole (decisions.md alone is near 1 MB) through the folder shared
from the host: it now reads the start of each, enough for the title and summary. Finding a folder in Documents asked
Mayan's API for a cabinet with its whole tree, or for every cabinet with each one's tree; it is now one query on Mayan's
own database, and the API only when that cannot be read."""

from __future__ import annotations

from eax import mayan
from eax import shipped_docs as D


# ---------------------------------------------------------------- the documentation list
def test_the_list_reads_only_the_start_of_each_document(tmp_path, monkeypatch):
    (tmp_path / "docs").mkdir()
    big = "# Decisions\n\nEvery decision, newest first.\n\n" + ("| D1 | a row |\n" * 200_000)
    (tmp_path / "docs" / "decisions.md").write_text(big, encoding="utf-8")
    (tmp_path / "README.md").write_text("# EA Explorer\n\nThe repository.\n", encoding="utf-8")
    monkeypatch.setenv("EAX_SHIPPED_DOCS", str(tmp_path))
    read = []
    real = D._head
    monkeypatch.setattr(D, "_head", lambda p: read.append(p.name) or real(p))
    out = D.listing()
    docs = {d["key"]: d for d in out["documents"]}
    assert docs["decisions"]["title"] == "Decisions" and docs["decisions"]["summary"] == "Every decision, newest first."
    assert docs["decisions"]["size"] == len(big.encode("utf-8"))               # the size is still the whole file's
    assert len(real(tmp_path / "docs" / "decisions.md")) <= D.HEAD_BYTES
    assert sorted(read) == ["README.md", "decisions.md"]


def test_a_character_cut_at_the_end_of_the_start_is_dropped(tmp_path):
    p = tmp_path / "x.md"
    p.write_bytes(b"# T\n" + b"a" * (D.HEAD_BYTES - 5) + "é".encode() * 10)   # the first é cut in two at the limit
    assert D._head(p) == "# T\n" + "a" * (D.HEAD_BYTES - 5)


def test_a_file_that_is_not_utf8_is_still_left_out(tmp_path, monkeypatch):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "latin.md").write_bytes("# Caf\xe9\n".encode("latin-1"))
    monkeypatch.setenv("EAX_SHIPPED_DOCS", str(tmp_path))
    assert [d["key"] for d in D.listing()["documents"]] == []


# ---------------------------------------------------------------- Documents' folders
def test_a_folder_is_found_in_mayans_database_not_through_its_whole_tree(monkeypatch):
    asked, calls = [], []
    monkeypatch.setattr(mayan, "_cabinets", {})
    monkeypatch.setattr(mayan, "_db_children", lambda parent: asked.append(parent) or (
        [{"id": 7, "label": "EA Explorer projects"}] if parent is None else [{"id": 31, "label": "Claims 2027"}]))
    monkeypatch.setattr(mayan, "_json", lambda *a, **k: calls.append(a) or {})
    root = mayan.cabinet("EA Explorer projects")
    assert root == 7 and mayan.cabinet("Claims 2027", root) == 31
    assert asked == [None, 7] and calls == []                                   # no API call at all


def test_a_missing_folder_is_made_once(monkeypatch):
    calls = []
    monkeypatch.setattr(mayan, "_cabinets", {})
    monkeypatch.setattr(mayan, "_db_children", lambda parent: [])
    monkeypatch.setattr(mayan, "_json", lambda m, path, body=None: calls.append((m, path, body)) or {"id": 40})
    assert mayan.cabinet("New project", 7) == 40 and mayan.cabinet("New project", 7) == 40
    assert calls == [("POST", "/cabinets/", {"label": "New project", "parent": 7})]


def test_when_the_database_cannot_be_read_the_api_is_asked_as_before(monkeypatch):
    calls = []
    monkeypatch.setattr(mayan, "_cabinets", {})
    monkeypatch.setattr(mayan, "_db_children", lambda parent: None)
    monkeypatch.setattr(mayan, "_json", lambda m, path, body=None: calls.append(path) or {
        "children": [{"id": 31, "label": "Claims 2027"}]})
    assert mayan.cabinet("Claims 2027", 7) == 31 and calls == ["/cabinets/7/"]
    assert mayan.cabinet_children(7) == [{"id": 31, "label": "Claims 2027"}]


def test_the_children_come_from_the_database(monkeypatch):
    monkeypatch.setattr(mayan, "_db_children", lambda parent: [{"id": 5, "label": "self_test_abc_3"}])
    monkeypatch.setattr(mayan, "_json", lambda *a, **k: (_ for _ in ()).throw(AssertionError("the API was asked")))
    assert mayan.cabinet_children(1) == [{"id": 5, "label": "self_test_abc_3"}]


def test_a_folder_is_deleted_with_its_tree_from_the_database(monkeypatch):
    tree = {1: [{"id": 2, "label": "a"}], 2: []}
    docs = {1: [11], 2: [12, 13]}
    deleted = []
    monkeypatch.setattr(mayan, "_cabinets", {})
    monkeypatch.setattr(mayan, "_db_children", lambda parent: tree.get(parent, []))
    monkeypatch.setattr(mayan, "cabinet_documents", lambda cid: docs[cid])
    monkeypatch.setattr(mayan, "delete_document", deleted.append)
    monkeypatch.setattr(mayan, "_json", lambda *a, **k: (_ for _ in ()).throw(AssertionError("the tree was asked for")))
    gone = []
    monkeypatch.setattr(mayan, "_request", lambda m, path, **k: gone.append((m, path)))
    assert mayan.delete_cabinet(1) == 3
    assert deleted == [12, 13, 11] and gone == [("DELETE", "/cabinets/2/"), ("DELETE", "/cabinets/1/")]


def test_a_folder_already_gone_is_not_an_error(monkeypatch):
    def gone_404(cid):
        err = mayan.MayanError("HTTP 404", 502)
        err.http = 404
        raise err
    monkeypatch.setattr(mayan, "_db_children", lambda parent: [])
    monkeypatch.setattr(mayan, "cabinet_documents", gone_404)
    assert mayan.delete_cabinet(99) == 0


def test_the_database_read_gives_none_when_it_cannot_connect(monkeypatch):
    monkeypatch.setenv("EAX_MAYAN_DB_PASSWORD", "x")
    monkeypatch.setattr(mayan, "_db_info", lambda: "host=127.0.0.1 port=1 dbname=mayan user=mayan connect_timeout=1")
    assert mayan._db_children(None) is None
