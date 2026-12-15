"""D1085 (Release 16, R27.14): EA Explorer Lite keeps a project on GitHub, one repository per project, as small JSON
files: the project backup file taken apart (its rows, models and documents) and put together again byte for byte."""
from __future__ import annotations

import hashlib
import io
import json
import zipfile
from pathlib import Path

import pytest

from eax import project_git as pg
from eax.metamodel_edit import EditError

REPO = Path(__file__).resolve().parents[3]


def _zip(members: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, b in members.items():
            z.writestr(name, b)
    return buf.getvalue()


def _fingerprinted(members: dict[str, bytes], kind: str) -> bytes:
    files = {n: hashlib.sha256(b).hexdigest() for n, b in members.items()}
    return _zip({"backup.json": json.dumps({"format": kind, "files": files}, indent=2).encode(), **members})


def _backup() -> bytes:
    """A project backup like project_backup.project_file makes: rows, a model backup (a zip in the zip), documents."""
    rows = [{"id": i, "name": f"Element {i}", "note": "é" * 20} for i in range(450)]
    model = _fingerprinted({"package.zip": _zip({"model.json": json.dumps({"elements": rows}).encode()})}, "eax-model")
    return _fingerprinted({
        "project/elements.json": json.dumps(rows, ensure_ascii=False, default=str).encode(),
        "project/project.json": json.dumps({"name": "Pilot", "phase": "B"}).encode(),
        "models/abc.eaxbackup.zip": model,
        "documents/d1/brief.pdf": b"%PDF-1.7 " + bytes(range(256)) * 50,
        "library/library.json": json.dumps({"items": []}, indent=2).encode(),
        "README.txt": b"A project backup.\r\n",
    }, "eax-project-backup/2")


def _members(data: bytes) -> dict[str, bytes]:
    out = {}
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for info in z.infolist():
            b = z.read(info)
            out[info.filename] = _members(b) if info.filename.endswith(".zip") else b
    return out


def test_a_project_comes_back_from_its_small_files_as_it_went():
    data = _backup()
    files, manifest = pg.tree_for(data, {"project": {"name": "Pilot", "guid": "g1"}}, "eaadmin")
    again, got = pg.from_tree(lambda p: files[p])
    assert _members(again) == _members(data) and got["project"]["guid"] == "g1"


def test_the_rows_go_as_small_json_files_of_a_hundred_rows():
    files, _m = pg.tree_for(_backup(), {"project": {"name": "Pilot"}}, "eaadmin")
    parts = [p for p in files if p.startswith("project/elements/") and p.endswith(".json")]
    assert len(parts) >= 5                                                   # 450 rows, 100 to a file
    assert all(len(json.loads(files[p])) <= pg.ROWS for p in parts)
    assert any(p.startswith("models/abc.eaxbackup/") for p in files)         # the model's zip taken apart too
    assert max(len(b) for b in files.values()) < pg.SMALL


def test_the_repository_keeps_every_file_byte_for_byte():
    files, _m = pg.tree_for(_backup(), {"project": {}}, "eaadmin")
    assert files[".gitattributes"] == b"* -text\n" and pg.MANIFEST in files and "README.md" in files


def test_a_big_document_goes_in_parts(monkeypatch):
    monkeypatch.setattr(pg, "PART_BYTES", 1000)
    files, _m = pg.tree_for(_backup(), {"project": {}}, "eaadmin")
    assert any(".part00" in p for p in files)
    again, _g = pg.from_tree(lambda p: files[p])
    assert _members(again) == _members(_backup())


def test_a_file_changed_in_the_repository_is_caught():
    files, _m = pg.tree_for(_backup(), {"project": {}}, "eaadmin")
    name = next(p for p in files if p.startswith("project/elements/"))
    files[name] = files[name].replace(b"Element", b"Elemenx", 1)
    with pytest.raises(EditError):
        pg.from_tree(lambda p: files[p])


def test_a_repository_without_a_project_is_refused():
    with pytest.raises(EditError):
        pg.from_tree(lambda p: (_ for _ in ()).throw(FileNotFoundError(p)))
    with pytest.raises(EditError):
        pg.from_tree(lambda p: json.dumps({"format": "something-else"}).encode())


def test_no_user_name_or_token_is_kept_with_the_repository():
    assert pg.checked_details({"repo": "https://github.com/me/pilot.git"}) == {"repo": "https://github.com/me/pilot.git",
                                                                               "branch": "main"}
    with pytest.raises(EditError):
        pg.checked_details({"repo": "https://me:ghp_secret@github.com/me/pilot.git"})
    with pytest.raises(EditError):
        pg.checked_details({"repo": "https://github.com/me/pilot.git", "branch": "../x"})


def test_github_is_on_lite_only(client, monkeypatch):
    monkeypatch.setenv("EAX_DEPLOYMENT", "laptop")
    assert client.get("/api/v1/projects/any/git").status_code == 404
    assert client.post("/api/v1/projects/git/pull", json={}).status_code == 404


def test_the_screens_offer_github_on_lite_only():
    tabs = (REPO / "services" / "web" / "src" / "ProjectTabs.jsx").read_text(encoding="utf-8")
    assert "{LITE && (liteOk(\"project.git\") ? <ProjectGitPanel p={p} />" in tabs   # greyed in the Lab (D1171)
    assert "GetProjectFromGit" in tabs
    panel = (REPO / "services" / "web" / "src" / "LiteGit.jsx").read_text(encoding="utf-8")
    assert 'type="password"' in panel and "localStorage" not in panel                 # the token is never kept


def test_lite_gives_a_push_time_to_finish():
    text = (REPO / "deploy" / "templates" / "eaexplorer.lite.env").read_text(encoding="utf-8")
    assert "EAX_API_TIMEOUT=300" in text


def test_a_zip_inside_comes_back_byte_for_byte():
    """The full test of 15 Dec 2026 (the dev check): a model's zip inside the project's, made again in another second,
    had other bytes, so its backup.json another fingerprint, and the project came back changed. Each member's time,
    compression and attributes are kept now: an old backup (made in 2001) comes back exactly as it went."""
    def old_zip(members: dict[str, bytes]) -> bytes:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            for name, b in members.items():
                zi = zipfile.ZipInfo(name, date_time=(2001, 1, 1, 0, 0, 0))
                zi.compress_type, zi.external_attr = zipfile.ZIP_DEFLATED, 0o600 << 16
                z.writestr(zi, b)
        return buf.getvalue()
    inner = old_zip({"model.json": b'{"elements": []}'})
    model = old_zip({"backup.json": json.dumps({"format": "eax-model", "files": {"package.zip": hashlib.sha256(inner).hexdigest()}}).encode(),
                     "package.zip": inner})
    data = old_zip({"backup.json": b'{"format": "eax-project-backup/2", "files": {}}', "models/m.eaxbackup.zip": model})
    files, _manifest = pg.tree_for(data, {"project": {"name": "Pilot", "guid": "g1"}}, "eaadmin")
    again, _got = pg.from_tree(lambda p: files[p])
    assert again == data
