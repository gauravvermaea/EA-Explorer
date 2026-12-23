"""D1269: TOGAF and ArchiMate books, and other reference material, uploaded to the Reference library as a zip or a
folder (owner, 23 Dec 2026, 08:16: "just the way we can upload TOGAF books, can we also add archimate books. Also add
the ability to add other reference material, which can be a folder or a zip").

What can be abused here: a folder's paths are the browser's word, so a path that climbs out ("../"), starts at the root
or a drive ("C:") is refused before anything is stored, as a zip's is; hidden files and __MACOSX are left out; 500 files
and 500 MB at most, as a zip; only Super Admins upload; an unknown collection is refused; The Open Group's books are kept
in the installation only (never written to a file of the repository, never published) and marked not for AI unless the
person uploading says the licence allows it; the screen never sends more than the front door's 100 MB in one request."""

from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest

from eax import permissions as perms
from eax import reference_library as rl
from eax.metamodel_edit import EditError
from eax.testing import ui_flows

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT.parent / "web" / "src"
ADMIN = SimpleNamespace(username="sa", roles=(perms.SUPER_ADMIN,))
ARCH = SimpleNamespace(username="ar", roles=("Architect",))


def _zip(files: dict) -> bytes:
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for k, v in files.items():
            z.writestr(k, v)
    return b.getvalue()


@pytest.fixture
def stored(monkeypatch):
    """add_file and new_version stood in for: what would be stored, and what is already there (by folder, name)."""
    got: dict = {"added": [], "versions": [], "there": {}}
    monkeypatch.setattr(rl, "add_file", lambda conn, user, d, name, data: got["added"].append((d, name, data)) or {"id": "x"})
    monkeypatch.setattr(rl, "new_version", lambda conn, user, eid, name, data, note="": got["versions"].append((eid, name, note)))
    monkeypatch.setattr(rl, "text_of", lambda name, data: data.decode(errors="ignore"))

    def one(conn, sql, **kw):
        if "search_text FROM" in sql:
            return {"search_text": got["there"].get(kw["g"], {}).get("text")}
        for guid, h in got["there"].items():
            if (h["folder"], h["name"]) == (kw.get("f"), kw.get("n")):
                return {"guid": guid, "size_bytes": h["size"], "mayan_document_id": 1}
        return None
    monkeypatch.setattr(rl, "_one", one)
    return got


# ---------------------------------------------------------------- the collections
def test_four_collections_each_with_its_own_folder_and_tag():
    assert set(rl.COLLECTIONS) == {"guides", "togaf", "archimate", "other"}
    assert rl.COLLECTIONS["togaf"]["folder"] == "Standards/TOGAF" and rl.COLLECTIONS["archimate"]["folder"] == "Standards/ArchiMate"
    assert rl.COLLECTIONS["guides"]["folder"] == rl.GUIDES_FOLDER and rl.COLLECTIONS["guides"]["tag"] == rl.GUIDE_TAG
    assert [k for k, c in rl.COLLECTIONS.items() if c["licensed"]] == ["togaf", "archimate"]


def test_archimate_books_from_a_zip_keep_their_folders_and_are_licensed_and_not_for_ai(stored):
    files = rl.zip_files(_zip({"Specification/C226.pdf": "spec", "Guides/Practitioner.pdf": "guide"}))
    r = rl.add_collection(None, ADMIN, "archimate", files)
    assert r["added"] == 2 and r["folder"] == "Standards/ArchiMate" and "The ArchiMate books are in" in r["message"]
    where = sorted((d["folder"], n) for d, n, _x in stored["added"])
    assert where == [("Standards/ArchiMate/Guides", "Practitioner.pdf"), ("Standards/ArchiMate/Specification", "C226.pdf")]
    d = stored["added"][0][0]
    assert d["tags"][:2] == ["ArchiMate book", rl.LICENSED_TAG] and rl.NOT_FOR_AI in d["description"]
    assert "never" not in d["source"] and d["source"].startswith("The Open Group")


def test_the_licence_may_allow_ai(stored):
    rl.add_collection(None, ADMIN, "togaf", [("", "C220.pdf", b"x")], {"ai": "true"})
    d = stored["added"][0][0]
    assert rl.NOT_FOR_AI not in d["description"] and "licensed copy" in d["description"] and "TOGAF book" in d["tags"]


def test_other_material_is_not_marked_licensed(stored):
    rl.add_collection(None, ADMIN, "other", [("Regulation", "POPIA.pdf", b"x")], {"tags": "Regulation"})
    d = stored["added"][0][0]
    assert d["folder"] == "Other reference material/Regulation" and rl.LICENSED_TAG not in d["tags"] and "Regulation" in d["tags"]
    assert rl.NOT_FOR_AI not in d["description"]


def test_uploading_again_keeps_a_version_of_what_changed_only(stored):
    stored["there"] = {"g1": {"folder": "Standards/TOGAF", "name": "C220.pdf", "size": 3, "text": "old"},
                       "g2": {"folder": "Standards/TOGAF", "name": "G210.pdf", "size": 4, "text": "same"}}
    r = rl.add_collection(None, ADMIN, "togaf", [("", "C220.pdf", b"new"), ("", "G210.pdf", b"same"), ("", "G21H.pdf", b"n")])
    assert (r["added"], r["updated"], r["unchanged"]) == (1, 1, 1)
    assert stored["versions"] == [("g1", "C220.pdf", "From the togaf book upload")]


def test_only_super_admins_and_only_known_collections(stored):
    with pytest.raises(EditError) as e:
        rl.add_collection(None, ARCH, "togaf", [("", "a.pdf", b"x")])
    assert e.value.args[1] == 403 if len(e.value.args) > 1 else True
    with pytest.raises(EditError, match="Upload to one of"):
        rl.add_collection(None, ADMIN, "secrets", [("", "a.pdf", b"x")])
    with pytest.raises(EditError, match="Nothing to upload"):
        rl.add_collection(None, ADMIN, "other", [])
    assert not stored["added"]


# ---------------------------------------------------------------- a folder
def test_a_folder_drops_its_own_name_and_keeps_its_sub_folders():
    out = rl.folder_files(["ArchiMate/Spec/C226.pdf", "ArchiMate/Notes.md", "ArchiMate/.DS_Store", "ArchiMate/__MACOSX/x"],
                          [b"a", b"b", b"c", b"d"])
    assert sorted((f, n) for f, n, _d in out) == [("", "Notes.md"), ("Spec", "C226.pdf")]


def test_loose_files_keep_their_paths():
    out = rl.folder_files(["a.pdf", "Sub/b.pdf"], [b"1", b"2"])
    assert sorted((f, n) for f, n, _d in out) == [("", "a.pdf"), ("Sub", "b.pdf")]


@pytest.mark.parametrize("paths, says", [
    (["Top/../../etc/passwd"], "leaves it"),
    (["/root/x.pdf"], "leaves it"),
    (["C:/Windows/x.pdf"], "leaves it"),
    (["..\\up.pdf"], "leaves it"),
    ([".hidden"], "holds no files"),
])
def test_unsafe_folders_are_refused(paths, says):
    with pytest.raises(EditError, match=says):
        rl.folder_files(paths, [b"x"] * len(paths))


def test_a_folder_has_the_zips_limits(monkeypatch):
    with pytest.raises(EditError, match="needs its path"):
        rl.folder_files(["a"], [b"1", b"2"])
    monkeypatch.setattr(rl, "ZIP_MAX_FILES", 2)
    with pytest.raises(EditError, match="3 files: 2 at most"):
        rl.folder_files(["a", "b", "c"], [b"1", b"2", b"3"])
    monkeypatch.setattr(rl, "ZIP_MAX_FILES", 500)
    monkeypatch.setattr(rl, "ZIP_MAX_BYTES", 3)
    with pytest.raises(EditError, match="MB at most"):
        rl.folder_files(["a", "b"], [b"12", b"34"])


# ---------------------------------------------------------------- the API, the screen and its help
def test_the_api_takes_a_zip_or_a_folder():
    api = (ROOT / "eax" / "api" / "projects.py").read_text(encoding="utf-8")
    route = api[api.index('"/reference-library/collections/<string:collection>"'):][:2600]
    assert 'request.files.getlist("files")' in route and 'request.form.getlist("paths")' in route
    assert "rl.folder_files(paths, datas)" in route and "rl.zip_files(data)" in route
    assert "rl.ZIP_MAX_BYTES" in route and "write=True" in route


def test_the_screen_offers_each_and_stays_under_the_front_doors_limit():
    ui = (WEB / "ReferenceLibrary.jsx").read_text(encoding="utf-8")
    for b in ("⬆ TOGAF books", "⬆ ArchiMate books", "⬆ Other reference material", "⬆ Guides"):
        assert f">{b}</button>" in ui
    assert 'webkitdirectory=""' in ui and "webkitRelativePath" in ui and "/api/v1/reference-library/collections/" in ui
    assert "const PART = 80 * 1024 * 1024" in ui and "const ONE = 95 * 1024 * 1024" in ui
    proxy = (ROOT.parents[1] / "deploy" / "proxy" / "templates" / "default.conf.template").read_text(encoding="utf-8")
    assert "client_max_body_size 100m;" in proxy          # PART and ONE stay under it
    assert "never copies, publishes or sends them anywhere" in ui
    cat = json.loads((WEB / "help" / "catalogue.json").read_text(encoding="utf-8"))
    for b in ("⬆ TOGAF books", "⬆ ArchiMate books", "⬆ Other reference material", "⬆ Guides"):
        assert f"button:{b}" in cat


def test_a_journey_opens_each_dialog():
    j = [f for f in ui_flows.JOURNEYS if f["name"].startswith("reference library: TOGAF and ArchiMate")]
    assert j and j[0]["refused"]["role"] == "architect"
    clicks = [s.get("click") for s in j[0]["steps"]]
    assert "⬆ TOGAF books" in clicks and "⬆ ArchiMate books" in clicks and "a folder" in clicks


def test_no_book_is_kept_in_the_repository():
    """The Open Group's books are uploaded by each organisation: none is ever in the code or the deploy repository."""
    repo = ROOT.parents[1]
    books = [p for p in repo.rglob("*.pdf") if p.name.upper().startswith(("C220", "C226", "C23", "G2"))
             and ".git" not in p.parts]
    assert not books, books
