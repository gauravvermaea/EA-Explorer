"""The organisation's reference library (owner, 8 Nov 2026, D300): one library for everyone, beside each project's own
Reference area (D296).

- Entries are documents (files) or links, in a free folder tree; each has a title, a description, its source and tags.
- A file keeps every version: each version is its own document in the document store (Mayan), so any version can be
  downloaded. The text inside the current version is read out (eax/text_extract.py) and kept for search.
- Search: title, description, source, tags and the text inside the documents (PostgreSQL full text, English), with a
  short excerpt around what matched.
- Everyone signed in reads it. Only Super Admins change it.
- A project links to an entry from its Reference area (a link to #/reference-library/<id>: it always opens the
  library's current version).
"""

from __future__ import annotations

import contextlib
import mimetypes
import re
from typing import Any

from sqlalchemy import text

from . import permissions as perms
from . import projects as pj
from .metamodel_edit import EditError
from .text_extract import text_of

_rows, _one = pj._rows, pj._one

_TSV = "to_tsvector('english', e.title || ' ' || e.description || ' ' || e.source || ' ' || e.search_text)"


def may_write(user) -> bool:
    """Whether the person may change the enterprise reference library (Super Admins)."""
    return perms.SUPER_ADMIN in (user.roles or ())


def _need_write(user) -> None:
    if not may_write(user):
        raise EditError("The reference library is changed by Super Admins; everyone reads it.", 403)


def clean_folder(path: str) -> str:
    """A folder path made safe."""
    parts = [re.sub(r"[^\w .()&,'-]+", "_", x).strip(" .")[:80] for x in str(path or "").replace("\\", "/").split("/")]
    return "/".join(x for x in parts if x)


def _tags(v: Any) -> list[str]:
    if isinstance(v, str):
        v = v.split(",")
    out = []
    for t in v or []:
        t = " ".join(str(t).split())[:40]
        if t and t.lower() not in {x.lower() for x in out}:
            out.append(t)
    return out[:30]


def _url(v: str) -> str:
    v = (v or "").strip()
    if not re.match(r"^https?://", v, re.I):
        raise EditError("A link's address starts with http:// or https://.")
    return v[:2000]


def _out(r: dict) -> dict:
    return {"id": str(r["guid"]), "folder": r["folder"], "kind": r["kind"], "title": r["title"], "description": r["description"],
            "source": r["source"], "tags": list(r["tags"] or []), "url": r["link_url"], "file_name": r["file_name"],
            "version": r["version"], "has_text": bool(r.get("has_text")), "created_by": r["created_by"], "created_at": r["created_at"],
            "modified_by": r["modified_by"] or r["created_by"], "modified_at": r["modified_at"] or r["created_at"],
            **({"excerpt": r["excerpt"]} if r.get("excerpt") else {})}


_COLS = """e.id, e.guid, e.folder, e.kind, e.title, e.description, e.source, e.tags, e.link_url, e.file_name, e.version,
           e.search_text <> '' AS has_text, e.created_by, e.created_at, e.modified_by, e.modified_at"""


def browse(conn, user, folder: str = "", q: str = "", tag: str = "", kind: str = "", deep: bool = False) -> dict:
    """The library: its folders (with how many entries each holds), its tags, and the entries of a folder, or every
    entry matching a search (q: words, searched in the documents' text too; tag; kind file or link)."""
    folder = clean_folder(folder)
    folders = _rows(conn, """SELECT f.path, f.description,
                                    (SELECT count(*) FROM proj.org_ref_entries e WHERE e.folder = f.path) AS entries
                               FROM proj.org_ref_folders f ORDER BY f.path""")
    tops = (_one(conn, "SELECT count(*) AS n FROM proj.org_ref_entries WHERE folder = ''") or {"n": 0})["n"]
    tags = _rows(conn, """SELECT t AS tag, count(*) AS n FROM proj.org_ref_entries, unnest(tags) AS t GROUP BY t ORDER BY lower(t)""")
    where, params = ["true"], {}
    q = (q or "").strip()[:200]
    if q:
        where.append(f"({_TSV} @@ websearch_to_tsquery('english', :q) OR e.title ILIKE :like OR array_to_string(e.tags, ' ') ILIKE :like)")
        params.update(q=q, like=f"%{q}%")
    if tag:
        where.append(":tag = ANY (e.tags)")
        params["tag"] = tag
    if kind in ("file", "link"):
        where.append("e.kind = :kind")
        params["kind"] = kind
    searching = bool(q or tag or kind)
    if folder or not searching:
        if deep or searching:
            where.append("(e.folder = :folder OR e.folder LIKE :under)" if folder else "true")
            params.update(folder=folder, under=f"{folder}/%")
        else:
            where.append("e.folder = :folder")
            params["folder"] = folder
    excerpt = (", ts_headline('english', e.search_text, websearch_to_tsquery('english', :q), "
               "'MaxFragments=2, MaxWords=18, MinWords=6, StartSel=«, StopSel=»') AS excerpt") if q else ""
    order = f"ts_rank({_TSV}, websearch_to_tsquery('english', :q)) DESC, lower(e.title)" if q else "e.folder, lower(e.title)"
    rows = _rows(conn, f"SELECT {_COLS}{excerpt} FROM proj.org_ref_entries e WHERE {' AND '.join(where)} ORDER BY {order} LIMIT 500",
                 **params)
    return {"folder": folder, "folders": [{**f, "entries": int(f["entries"])} for f in folders], "top_entries": int(tops),
            "tags": tags, "entries": [_out(r) for r in rows], "searching": searching, "may_write": may_write(user)}


def _entry(conn, eid: str) -> dict:
    r = _one(conn, f"SELECT {_COLS}, e.mayan_document_id FROM proj.org_ref_entries e WHERE e.guid = CAST(:g AS uuid)", g=eid)
    if not r:
        raise EditError("No such entry in the reference library.", 404)
    return r


def entry(conn, user, eid: str) -> dict:
    """One entry of the reference library with its versions."""
    r = _entry(conn, eid)
    versions = _rows(conn, """SELECT version, file_name, size_bytes, note, by_user, at FROM proj.org_ref_versions
                                WHERE entry_id = :e ORDER BY version DESC""", e=r["id"])
    return {**_out(r), "versions": versions, "may_write": may_write(user)}


def _ensure_folder(conn, user, folder: str) -> None:
    parts = folder.split("/") if folder else []
    for i in range(len(parts)):
        conn.execute(text("INSERT INTO proj.org_ref_folders (path, added_by) VALUES (:p, :u) ON CONFLICT DO NOTHING"),
                     {"p": "/".join(parts[: i + 1]), "u": user.username})


def add_folder(conn, user, path: str, description: str = "") -> dict:
    """Adds a folder to the reference library."""
    _need_write(user)
    path = clean_folder(path)
    if not path:
        raise EditError("Give the folder a name.")
    if _one(conn, "SELECT 1 AS x FROM proj.org_ref_folders WHERE path = :p", p=path):
        raise EditError(f"{path} is there already.", 409)
    _ensure_folder(conn, user, path)
    conn.execute(text("UPDATE proj.org_ref_folders SET description = :d WHERE path = :p"), {"d": (description or "").strip()[:500], "p": path})
    return {"path": path, "message": f"Folder {path} made."}


def delete_folder(conn, user, path: str) -> dict:
    """Deletes an empty folder of the reference library."""
    _need_write(user)
    path = clean_folder(path)
    n = (_one(conn, "SELECT count(*) AS n FROM proj.org_ref_entries WHERE folder = :p OR folder LIKE :u", p=path, u=f"{path}/%") or {"n": 0})["n"]
    if n:
        raise EditError(f"{path} holds {n} entr{'y' if n == 1 else 'ies'}: move or delete them first.", 409)
    conn.execute(text("DELETE FROM proj.org_ref_folders WHERE path = :p OR path LIKE :u"), {"p": path, "u": f"{path}/%"})
    return {"message": f"Folder {path} removed."}


def _meta(d: dict, base: dict | None = None) -> dict:
    v = {**(base or {}), **{k: d[k] for k in ("title", "description", "source", "tags", "folder") if k in d}}
    title = " ".join((v.get("title") or "").split())
    if not title:
        raise EditError("Give the entry a title.")
    return {"title": title[:300], "description": (v.get("description") or "").strip()[:4000], "source": (v.get("source") or "").strip()[:200],
            "tags": _tags(v.get("tags")), "folder": clean_folder(v.get("folder") or "")}


def add_link(conn, user, d: dict) -> dict:
    """Adds a link to the reference library."""
    _need_write(user)
    m = _meta(d)
    url = _url(d.get("url"))
    _ensure_folder(conn, user, m["folder"])
    g = conn.execute(text("""INSERT INTO proj.org_ref_entries (folder, kind, title, description, source, tags, link_url, created_by)
                             VALUES (:folder, 'link', :title, :description, :source, CAST(:tags AS text[]), :url, :u) RETURNING guid::text"""),
                     {**m, "url": url, "u": user.username}).scalar()
    return {"id": g, "message": f"Link {m['title']} added."}


def add_file(conn, user, d: dict, file_name: str, content: bytes) -> dict:
    """Adds a file to the reference library (kept in Documents)."""
    from . import mayan
    _need_write(user)
    if not file_name or not content:
        raise EditError("Choose a file to upload.")
    m = _meta({"title": file_name.rsplit(".", 1)[0].replace("_", " "), **{k: v for k, v in d.items() if v}})
    _ensure_folder(conn, user, m["folder"])
    doc = mayan.upload(file_name, content, mimetypes.guess_type(file_name)[0] or "application/octet-stream", label=f"Reference library: {m['title']}")
    r = _one(conn, """INSERT INTO proj.org_ref_entries (folder, kind, title, description, source, tags, file_name, mayan_document_id, version,
                                                        search_text, created_by)
                      VALUES (:folder, 'file', :title, :description, :source, CAST(:tags AS text[]), :f, :m, 1, :t, :u)
                      RETURNING id, guid::text AS guid""",
             **m, f=file_name[:300], m=doc["id"], t=text_of(file_name, content), u=user.username)
    conn.execute(text("""INSERT INTO proj.org_ref_versions (entry_id, version, file_name, size_bytes, mayan_document_id, note, by_user)
                         VALUES (:e, 1, :f, :s, :m, :n, :u)"""),
                 {"e": r["id"], "f": file_name[:300], "s": len(content), "m": doc["id"], "n": (d.get("note") or "").strip()[:500], "u": user.username})
    return {"id": r["guid"], "message": f"{m['title']} added to the reference library."}


# ---------------------------------------------------------------- the organisation's own guides, as a zip (Release 12, R12.12)
GUIDES_FOLDER = "Organisation guides"
GUIDE_TAG = "Organisation guide"
ZIP_MAX_FILES, ZIP_MAX_BYTES, ZIP_MAX_RATIO = 500, 500 * 1024 * 1024, 200


def zip_files(content: bytes) -> list[tuple[str, str, bytes]]:
    """The files of an uploaded zip as (folder inside it, file name, bytes), checked first: no path that climbs out or
    starts at the root, no more than 500 files or 500 MB unpacked, nothing that unpacks to 200 times its size; the
    folders a computer adds of its own (__MACOSX, hidden files) are left out."""
    import io
    import posixpath
    import zipfile
    try:
        z = zipfile.ZipFile(io.BytesIO(content))
    except zipfile.BadZipFile as exc:
        raise EditError("That is not a zip file.") from exc
    items = [i for i in z.infolist() if not i.is_dir()]
    items = [i for i in items if not any((p.startswith(".") and p not in (".", "..")) or p == "__MACOSX"
                                         for p in i.filename.replace("\\", "/").split("/"))]
    if not items:
        raise EditError("The zip holds no files.")
    if len(items) > ZIP_MAX_FILES:
        raise EditError(f"The zip holds {len(items)} files: {ZIP_MAX_FILES} at most at a time.")
    total = sum(i.file_size for i in items)
    if total > ZIP_MAX_BYTES:
        raise EditError(f"The zip unpacks to {total // (1024 * 1024)} MB: {ZIP_MAX_BYTES // (1024 * 1024)} MB at most at a time.")
    out = []
    for i in items:
        name = i.filename.replace("\\", "/")
        norm = posixpath.normpath(name)
        if name.startswith("/") or norm.startswith("..") or "/../" in f"/{norm}/" or ":" in name.split("/")[0]:
            raise EditError(f"The zip has a path that leaves its folder ({name}): it is not unpacked.")
        if i.compress_size and i.file_size / i.compress_size > ZIP_MAX_RATIO:
            raise EditError(f"{name} unpacks to far more than its size in the zip: it is not unpacked.")
        folder, _, file_name = norm.rpartition("/")
        out.append((folder, file_name, z.read(i)))
    return out


def add_zip(conn, user, content: bytes, d: dict | None = None) -> dict:
    """The organisation's own guides, uploaded as a zip (owner, 23 Nov 2026: "People should be able to upload it as a
    zip we need to unpack it in the folder and upload it", D885): unpacked into the Reference library under a folder
    (Organisation guides unless another is given) keeping the zip's folders, each file stored in Documents (Mayan) and
    tagged "Organisation guide". A file already there with the same name in the same folder gets a new version when it
    has changed, and is left alone when it has not, so the same zip can be uploaded again after changes."""
    return add_collection(conn, user, "guides", zip_files(content) if may_write(user) else [], d)


# ---------------------------------------------------------------- TOGAF and ArchiMate books, and other reference material (D1269)
# Owner, 23 Dec 2026, 08:16: "just the way we can upload TOGAF books, can we also add archimate books. Also add the
# ability to add other reference material, which can be a folder or a zip". Each collection is uploaded as a zip or as a
# folder (the browser's folder picker: every file with its path inside the folder), unpacked under its own folder in the
# Reference library with the folders inside kept, each file stored in Documents. The books are the organisation's own
# licensed copies of The Open Group's publications: kept in this installation only, never copied, published or sent
# anywhere by EA Explorer, and marked not for AI unless the person uploading says the licence allows it.
NOT_FOR_AI = "NOT FOR AI USE OR AUTOMATED PROCESSING"
LICENSED_TAG = "Licensed copy"
COLLECTIONS: dict[str, dict] = {
    "guides": {"folder": GUIDES_FOLDER, "tag": GUIDE_TAG, "source": "The organisation", "licensed": False,
               "what": "The guides"},
    "togaf": {"folder": "Standards/TOGAF", "tag": "TOGAF book", "source": "The Open Group (your licensed copy)",
              "licensed": True, "what": "The TOGAF books"},
    "archimate": {"folder": "Standards/ArchiMate", "tag": "ArchiMate book", "source": "The Open Group (your licensed copy)",
                  "licensed": True, "what": "The ArchiMate books"},
    "other": {"folder": "Other reference material", "tag": "Reference material", "source": "The organisation",
              "licensed": False, "what": "The reference material"},
}


def licence_note(ai_allowed: bool) -> str:
    """What a licensed book says about itself: whose copy it is and, unless the licence allows it, not for AI."""
    note = "Your organisation's licensed copy, for reading in this installation only: not to be copied or published."
    return note if ai_allowed else f"{note} {NOT_FOR_AI}."


def folder_files(paths: list[str], datas: list[bytes]) -> list[tuple[str, str, bytes]]:
    """The files of an uploaded folder, as (folder inside it, file name, bytes): each path checked as a zip's is (none
    that climbs out or starts at the root or a drive), the same limits (500 files, 500 MB), hidden files and the
    folders a computer adds of its own left out. The top folder (the one chosen) is dropped: its name is the
    collection's folder."""
    import posixpath
    if len(paths) != len(datas):
        raise EditError("Each file of the folder needs its path.")
    out = []
    for raw, data in zip(paths, datas, strict=True):
        name = str(raw or "").replace("\\", "/")
        parts = name.split("/")
        if not name or any((p.startswith(".") and p not in (".", "..")) or p == "__MACOSX" for p in parts):
            continue
        norm = posixpath.normpath(name)
        if name.startswith("/") or norm.startswith("..") or "/../" in f"/{norm}/" or ":" in parts[0]:
            raise EditError(f"The folder has a path that leaves it ({name}): nothing is uploaded.")
        out.append((norm, data))
    if not out:
        raise EditError("The folder holds no files.")
    if len(out) > ZIP_MAX_FILES:
        raise EditError(f"The folder holds {len(out)} files: {ZIP_MAX_FILES} at most at a time.")
    total = sum(len(d) for _n, d in out)
    if total > ZIP_MAX_BYTES:
        raise EditError(f"The folder holds {total // (1024 * 1024)} MB: {ZIP_MAX_BYTES // (1024 * 1024)} MB at most at a time.")
    tops = {n.split("/", 1)[0] for n, _d in out}
    drop = len(tops) == 1 and all("/" in n for n, _d in out)
    files = []
    for n, d in out:
        n = n.split("/", 1)[1] if drop else n
        folder, _, file_name = n.rpartition("/")
        files.append((folder, file_name, d))
    return files


def add_collection(conn, user, collection: str, files: list[tuple[str, str, bytes]], d: dict | None = None) -> dict:
    """A collection's files (from a zip or a folder) unpacked into the Reference library under the collection's folder
    (or another given), the folders inside kept, each file stored in Documents, tagged with the collection's tag. A
    file already there with the same name in the same folder gets a new version when it has changed and is left alone
    when it has not, so the same zip or folder can be uploaded again after changes. Licensed books are tagged Licensed
    copy and say so, not for AI unless {ai: true}."""
    _need_write(user)
    c = COLLECTIONS.get(collection or "")
    if not c:
        raise EditError(f"Upload to one of: {', '.join(COLLECTIONS)}.")
    d = d or {}
    base = clean_folder(d.get("folder") or c["folder"]) or c["folder"]
    ai_ok = str(d.get("ai") or "").lower() in ("1", "true", "yes", "on")
    tags = _tags([c["tag"], *([LICENSED_TAG] if c["licensed"] else []), *(_tags(d.get("tags")) or [])])
    description = (d.get("description") or "").strip()
    if c["licensed"]:
        description = f"{description} {licence_note(ai_ok)}".strip()
    if not files:
        raise EditError("Nothing to upload.")
    added = updated = same = 0
    for folder, file_name, data in files:
        where = clean_folder(f"{base}/{folder}" if folder else base)
        have = _one(conn, """SELECT e.guid::text AS guid, v.size_bytes, e.mayan_document_id FROM proj.org_ref_entries e
                               LEFT JOIN proj.org_ref_versions v ON v.entry_id = e.id AND v.version = e.version
                              WHERE e.folder = :f AND e.kind = 'file' AND e.file_name = :n""", f=where, n=file_name[:300])
        if have:
            if have.get("size_bytes") == len(data) and text_of(file_name, data) == (_one(
                    conn, "SELECT search_text FROM proj.org_ref_entries WHERE guid = CAST(:g AS uuid)", g=have["guid"]) or {}).get("search_text"):
                same += 1
                continue
            new_version(conn, user, have["guid"], file_name, data, f"From the {c['tag'].lower()} upload")
            updated += 1
            continue
        add_file(conn, user, {"folder": where, "source": d.get("source") or c["source"], "tags": tags,
                              "description": description}, file_name, data)
        added += 1
    parts = [f"{added} added"] + ([f"{updated} updated (a new version kept)"] if updated else []) + ([f"{same} unchanged"] if same else [])
    return {"folder": base, "collection": collection, "added": added, "updated": updated, "unchanged": same,
            "message": f"{c['what']} are in the Reference library under {base}: {', '.join(parts)}."}


def new_version(conn, user, eid: str, file_name: str, content: bytes, note: str = "") -> dict:
    """Adds a new version of a reference library file."""
    from . import mayan
    _need_write(user)
    r = _entry(conn, eid)
    if r["kind"] != "file":
        raise EditError("A link has no file: change its address instead.")
    if not file_name or not content:
        raise EditError("Choose a file to upload.")
    v = int(r["version"]) + 1
    doc = mayan.upload(file_name, content, mimetypes.guess_type(file_name)[0] or "application/octet-stream",
                       label=f"Reference library: {r['title']} v{v}")
    conn.execute(text("""UPDATE proj.org_ref_entries SET file_name = :f, mayan_document_id = :m, version = :v, search_text = :t,
                                modified_by = :u, modified_at = now() WHERE id = :i"""),
                 {"f": file_name[:300], "m": doc["id"], "v": v, "t": text_of(file_name, content), "u": user.username, "i": r["id"]})
    conn.execute(text("""INSERT INTO proj.org_ref_versions (entry_id, version, file_name, size_bytes, mayan_document_id, note, by_user)
                         VALUES (:e, :v, :f, :s, :m, :n, :u)"""),
                 {"e": r["id"], "v": v, "f": file_name[:300], "s": len(content), "m": doc["id"], "n": (note or "").strip()[:500], "u": user.username})
    return {"id": eid, "version": v, "message": f"{r['title']}: version {v} kept (the earlier versions stay)."}


def update(conn, user, eid: str, d: dict) -> dict:
    """Changes a reference library entry's title, description, source, tags or folder."""
    _need_write(user)
    r = _entry(conn, eid)
    m = _meta(d, {k: r[k] for k in ("title", "description", "source", "tags", "folder")})
    url = _url(d["url"]) if r["kind"] == "link" and "url" in d else r["link_url"]
    _ensure_folder(conn, user, m["folder"])
    conn.execute(text("""UPDATE proj.org_ref_entries SET title = :title, description = :description, source = :source,
                                tags = CAST(:tags AS text[]), folder = :folder, link_url = :url, modified_by = :u, modified_at = now()
                          WHERE id = :i"""), {**m, "url": url, "u": user.username, "i": r["id"]})
    return {"id": eid, "message": f"{m['title']} saved."}


def delete(conn, user, eid: str) -> dict:
    """Deletes a reference library entry (its file from Documents too)."""
    from . import mayan
    _need_write(user)
    r = _entry(conn, eid)
    docs = [x["m"] for x in _rows(conn, "SELECT mayan_document_id AS m FROM proj.org_ref_versions WHERE entry_id = :e", e=r["id"]) if x["m"]]
    conn.execute(text("DELETE FROM proj.org_ref_entries WHERE id = :i"), {"i": r["id"]})
    for m in docs:                          # to the document store's trash (it can be got back from there)
        with contextlib.suppress(Exception):  # noqa: BLE001 - the entry is gone either way
            mayan.trash(m)
    return {"message": f"{r['title']} deleted from the reference library{' (its files are in the document store trash)' if docs else ''}."}


def file_of(conn, user, eid: str, version: int | None = None) -> tuple[bytes, str, str]:
    """A reference library file (its newest version, or the one asked for)."""
    from . import mayan
    r = _entry(conn, eid)
    if r["kind"] != "file":
        raise EditError("A link has no file.")
    v = _one(conn, "SELECT mayan_document_id AS m, file_name FROM proj.org_ref_versions WHERE entry_id = :e AND version = :v",
             e=r["id"], v=int(version or r["version"]))
    if not v or not v["m"]:
        raise EditError("No such version.", 404)
    content, ctype, _name = mayan.download(v["m"])
    return content, ctype, v["file_name"]


def pick_list(conn, user, q: str = "") -> list[dict]:
    """Entries a project may link to from its Reference area (title, folder, kind), for the picker."""
    return [{"id": e["id"], "title": e["title"], "folder": e["folder"], "kind": e["kind"], "tags": e["tags"]}
            for e in browse(conn, user, "", q, deep=True)["entries"]]
