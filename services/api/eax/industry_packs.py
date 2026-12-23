"""The industry packs' files (phase 39; owner 10 Nov 2026, D546 to D549).

Each industry reference model has a **pack**: the files the owner wrote for that industry (the read-me, the book (learner
guide), the workbook, the metamodel Excel to study (the populated worked example the model was built from) and the empty
metamodel template, the Excel templates, the PowerPoints, and the worked example's ArchiMate 4 views). They are kept in
the repository under library/industry-packs/<Industry>/ (D546), mounted read-only into the API at /data/industry-packs,
and stored in Documents (Mayan) at start-up: one cabinet "EA Explorer industry packs" with a cabinet per industry, one
Mayan document per file. A file whose checksum is unchanged is skipped; a changed one becomes a new version of its
document. The library's Pack tab shows them as tiles to download, through the API (anyone signed in: the library is
everyone's). `eax packs load [folder]` or System admin loads another folder the same way.

Rules kept here (D248): which industry a folder is, what kind each file is (by its name), the AI-use check (a file
marked "NOT FOR AI USE OR AUTOMATED PROCESSING" or with an AI USE RESTRICTION clause is never loaded, D547), joining files
split into parts (a file over 50 MB is kept as `<name>.part01`, `.part02`... with `<name>.parts.json`, D546), the
checksum skip, and the tiles.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import logging
import mimetypes
import os
import re
import time
import zipfile
from pathlib import Path
from typing import Any

from sqlalchemy import text

from . import databases
from .metamodel_edit import EditError

log = logging.getLogger("eax.industry_packs")

PACKS_DIR = Path(os.environ.get("EAX_INDUSTRY_PACKS_DIR", "/data/industry-packs"))
EXTRA_DIR = Path(os.environ.get("EAX_PACKS_EXTRA_DIR", "/data/packs-extra"))
CABINET = "EA Explorer industry packs"

# (code, display name, folder names it may have, the reference model's industry code in seed/industries.py)
INDUSTRIES = [
    ("banking", "Banking", ("banking",), ("banking",)),
    ("government", "Government", ("government",), ("government",)),
    ("healthcare", "Healthcare", ("healthcare", "health care", "health"), ("healthcare",)),
    ("insurance", "Insurance", ("insurance",), ("meridian",)),
    ("logistics", "Logistics", ("logistics",), ("logistics",)),
    ("manufacturing", "Manufacturing", ("manufacturing", "manufacturing starter pack"), ("manufacturing",)),
    ("minerals-and-mining", "Minerals and Mining", ("minerals_and_mining", "minerals and mining", "minerals_mining",
                                                     "mining"), ("minerals_mining",)),
    ("pharmaceuticals", "Pharmaceuticals", ("pharmaceuticals", "pharma", "pharmaceuticals starter pack"), ("pharmaceuticals",)),
    ("retail", "Retail", ("retail", "retail starter pack"), ("retail",)),
    ("telecommunications", "Telecommunications", ("telecommunications", "telecoms", "telecom"), ("telecommunications",)),
]
BY_CODE = {c: (c, n, f, m) for c, n, f, m in INDUSTRIES}

# the tiles, in order: (kind, tile title, what it is)
KINDS = [
    ("readme", "Read me first", "What is in the pack and where to start"),
    ("book", "The book", "The learner guide: a starter pack for enterprise architects in this industry"),
    ("workbook", "The workbook", "Exercises and worked answers to go with the book"),
    ("metamodel", "Metamodel Excel to study", "The populated worked example this reference model was built from"),
    ("metamodel_template", "Metamodel template", "The same workbook, empty, to fill in for your own organisation"),
    ("example_views", "ArchiMate 4 views", "The worked example's views, as PowerPoint"),
    ("template", "Excel templates", "Comparison tool, maturity assessment, principles and standards, transcription forms, "
                                    "workshop capture"),
    ("powerpoint", "PowerPoints", "Executive briefing, view templates, workshop pack and how-to-use decks"),
]
KIND_TITLES = {k: t for k, t, _ in KINDS}
BOOK_KINDS = ("book", "workbook")      # the starter packs have these; the metamodel-only industries do not (D548)
AI_MARK = re.compile(r"NOT\s+FOR\s+AI\s+USE|AI\s+USE\s+RESTRICTION", re.I)
SPLIT_LIMIT = 50 * 1024 * 1024        # a file above this is kept in parts (no Git LFS, D546)
PART_SIZE = 45 * 1024 * 1024


# ---------------------------------------------------------------- reading a folder
def industry_of(folder_name: str) -> str | None:
    """The industry a pack's folder is for, by its name."""
    n = folder_name.strip().lower().replace("-", " ").replace("_", " ")
    for code, _name, names, _m in INDUSTRIES:
        if n in {x.replace("_", " ") for x in names} or n == code.replace("-", " "):
            return code
    return None


def classify(file_name: str) -> str | None:
    """The kind of a pack file, from its name; None for anything that is not part of a pack."""
    n = file_name.lower()
    if n.endswith((".parts.json", ".zip")) or re.search(r"\.part\d+$", n):
        return None
    ext = n.rpartition(".")[2]
    if "read me first" in n or "read_me_first" in n or "readme" in n:
        return "readme" if ext in ("pdf", "md", "txt", "docx") else None
    if "a starter pack for enterprise architects" in n and ext == "pdf":
        return "book"
    if "the architecture workbook" in n and ext == "pdf":
        return "workbook"
    if ext == "xlsx" and "_togaf_metamodel" in n:
        return "metamodel"
    if ext == "xlsx" and "metamodel_template" in n:
        return "metamodel_template"
    if ext == "pptx" and "_archimate4_views" in n:
        return "example_views"
    if ext in ("xlsx", "xlsm"):
        return "template"
    if ext == "pptx":
        return "powerpoint"
    return None


def title_of(file_name: str, industry_name: str) -> str:
    """A readable title: "Healthcare EA Maturity Assessment" -> "Maturity Assessment"."""
    stem = file_name.rpartition(".")[0] or file_name
    stem = re.sub(r"^\d+\s+", "", stem).replace("_", " ")
    for prefix in (industry_name, industry_name.replace(" and ", " "), industry_name.split()[0]):
        if stem.lower().startswith(prefix.lower() + " "):
            stem = stem[len(prefix) + 1:]
            break
    stem = re.sub(r"^(EA|-)\s+", "", stem).strip(" -")
    stem = re.sub(r"\bTOGAF Metamodel\b", "TOGAF content metamodel (populated)", stem)
    stem = re.sub(r"\bArchiMate4\b", "ArchiMate 4", stem)
    return (stem[:1].upper() + stem[1:]) or file_name


FIRST_PAGE_CHARS = 3000                # a page's worth of text, where a file has no pages (Word, a sheet, plain text)


def _xml_text(xml: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", xml)).strip()


def _first_sheet(z: zipfile.ZipFile, names: list[str]) -> str:
    """A workbook's first sheet: its own words and the shared words its cells use, in cell order."""
    sheets = sorted((n for n in names if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n)),
                    key=lambda n: int(n[len("xl/worksheets/sheet"):-len(".xml")]))   # the number, as fullmatch found it
    shared = (re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode("utf-8", "ignore"), re.DOTALL)
              if "xl/sharedStrings.xml" in names else [])
    if not sheets:
        return " ".join(_xml_text(s) for s in shared[:200])
    out, size = [], 0
    for cell, kind in re.findall(r"<c\b([^>]*?)(?:/>|>(.*?)</c>)", z.read(sheets[0]).decode("utf-8", "ignore"), re.DOTALL):
        v = re.search(r"<v>(\d+)</v>", kind or "")
        word = _xml_text(shared[int(v.group(1))]) if 't="s"' in cell and v and int(v.group(1)) < len(shared) else _xml_text(kind or "")
        if word:
            out.append(word)
            size += len(word)
            if size >= FIRST_PAGE_CHARS:
                break
    return " ".join(out)


def first_page_text(name: str, data: bytes) -> str:
    """The first page of a file, for the "not for AI use" check (owner, 23 Nov 2026: "no file should be checked in
    full ... only check 1st page of every document"): a PDF's first page; a slide deck's first slide; a workbook's
    first sheet; a Word file's headers, footers and opening text; anything else its opening text. Reading every page
    of the 500-page pack books took about ten minutes."""
    ext = name.lower().rpartition(".")[2]
    with contextlib.suppress(Exception):  # noqa: BLE001, S110 - an unreadable file is checked by its opening bytes
        if ext in ("xlsx", "xlsm", "pptx", "docx"):
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                names = z.namelist()
                if ext == "pptx" and "ppt/slides/slide1.xml" in names:
                    return _xml_text(z.read("ppt/slides/slide1.xml").decode("utf-8", "ignore"))[:FIRST_PAGE_CHARS]
                if ext in ("xlsx", "xlsm"):
                    return _first_sheet(z, names)[:FIRST_PAGE_CHARS]
                if ext == "docx" and "word/document.xml" in names:
                    edges = [n for n in names if re.fullmatch(r"word/(header|footer)\d*\.xml", n)]
                    head = " ".join(_xml_text(z.read(n).decode("utf-8", "ignore")) for n in edges)
                    return head + " " + _xml_text(z.read("word/document.xml").decode("utf-8", "ignore"))[:FIRST_PAGE_CHARS]
                xml = [n for n in names if n.endswith(".xml")]
                return " ".join(_xml_text(z.read(n).decode("utf-8", "ignore")) for n in xml)[:FIRST_PAGE_CHARS]
        if ext == "pdf":
            import pypdf
            pages = pypdf.PdfReader(io.BytesIO(data)).pages
            return (pages[0].extract_text() or "") if len(pages) else ""
    return data[:FIRST_PAGE_CHARS * 4].decode("utf-8", "ignore")


text_for_check = first_page_text    # the name the loader and its tests use


def restricted(name: str, content: bytes) -> bool:
    """D547: a file marked not for AI use or automated processing is never loaded. Its first page is read (D895)."""
    return bool(AI_MARK.search(text_for_check(name, content)))


def split_file(path: Path) -> list[Path]:
    """Keep a file over 50 MB as parts below 45 MB with a manifest (name, parts, sha256), so no Git LFS is needed (D546).
    Returns the files written (the parts and the manifest); the original is left for the caller to remove."""
    data = path.read_bytes()
    if len(data) <= SPLIT_LIMIT:
        return []
    parts = []
    for i in range(0, len(data), PART_SIZE):
        part = path.with_name(f"{path.name}.part{i // PART_SIZE + 1:02d}")
        part.write_bytes(data[i:i + PART_SIZE])
        parts.append(part)
    manifest = path.with_name(path.name + ".parts.json")
    manifest.write_text(json.dumps({"name": path.name, "parts": [p.name for p in parts], "size": len(data),
                                    "sha256": hashlib.sha256(data).hexdigest()}, indent=1), encoding="utf-8")
    return parts + [manifest]


def join_parts(manifest: Path) -> tuple[str, bytes]:
    """A large pack file put back together from its parts, its SHA-256 checked."""
    m = json.loads(manifest.read_text(encoding="utf-8"))
    data = b"".join((manifest.parent / p).read_bytes() for p in m["parts"])
    if hashlib.sha256(data).hexdigest() != m["sha256"]:
        raise EditError(f"{m['name']}: its parts do not join up (checksum differs); copy the pack again.", 422)
    return m["name"], data


class PackFile(dict):
    """One pack file found by scan: its industry, kind, name, title, checksum and size, and its content read only when
    asked for (f["content"]), never kept: holding all of them at once (about 180 MB of PDFs and workbooks) took the
    API container past its memory at start-up (R2.39, 12 Nov 2026: "api ... out of memory")."""

    def __getitem__(self, key):
        if key == "content":
            return dict.__getitem__(self, "read")()
        return dict.__getitem__(self, key)

    def get(self, key, default=None):
        """A pack file's field (its content read when asked for)."""
        return self[key] if key == "content" or key in self else default


def _sha_of_file(path: Path) -> tuple[str, int]:
    h, n = hashlib.sha256(), 0
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
            n += len(chunk)
    return h.hexdigest(), n


def scan(root: Path) -> list[PackFile]:
    """Every pack file under root: {industry, kind, name, title, checksum, size, content (read when asked)}. Folders are
    industries; zips are opened (a starter pack's "complete set"); parts are joined; anything that is not a pack file is
    left out. Only one file's content is in memory at a time (R2.39)."""
    found: dict[tuple[str, str], PackFile] = {}
    if not root.is_dir():
        return []

    def keep(code: str, name: str, sha: str, size: int, read):
        kind = classify(name)
        if not kind or not size:
            return
        if any(f["checksum"] == sha and f["industry"] == code for f in found.values()):
            return                                   # the same file twice (e.g. a learner guide in two folders)
        found[(code, name)] = PackFile(industry=code, kind=kind, name=name, title=title_of(name, BY_CODE[code][1]),
                                       checksum=sha, size=size, read=read)

    for folder in sorted(p for p in root.iterdir() if p.is_dir()):
        code = industry_of(folder.name)
        if not code:
            continue
        for f in sorted(folder.rglob("*")):
            if not f.is_file():
                continue
            low = f.name.lower()
            if low.endswith(".parts.json"):
                m = json.loads(f.read_text(encoding="utf-8"))
                keep(code, m["name"], m["sha256"], int(m.get("size") or 1), lambda f=f: join_parts(f)[1])
            elif low.endswith(".zip"):
                with zipfile.ZipFile(f) as z:
                    for info in z.infolist():
                        if info.is_dir() or not classify(Path(info.filename).name):
                            continue
                        h = hashlib.sha256()
                        with z.open(info) as member:
                            for chunk in iter(lambda member=member: member.read(1 << 20), b""):
                                h.update(chunk)
                        keep(code, Path(info.filename).name, h.hexdigest(), info.file_size,
                             lambda f=f, n=info.filename: zipfile.ZipFile(f).read(n))
            else:
                sha, size = _sha_of_file(f)
                keep(code, f.name, sha, size, f.read_bytes)
    return list(found.values())


# ---------------------------------------------------------------- loading into Documents
def _cabinet(code: str) -> int:
    from . import mayan
    return mayan.cabinet(BY_CODE[code][1], mayan.cabinet(CABINET))


def load_folder(conn, root: Path, actor: str, dry_run: bool = False, begin=None, progress=None,
                deadline: float | None = None) -> dict:
    """Load every pack file under root into Documents: new files uploaded, changed ones a new version, unchanged ones
    skipped, restricted ones refused (D547). Returns what happened, file by file.

    begin (a transaction factory, e.g. get_engine().begin): each file is then written in a transaction of its own, so
    what is loaded stays loaded and shows at once, and one file that fails is reported and the rest carry on (R2.23:
    in one transaction for all 97 files, the start-up showed "0 of 97" until the very end, and one failure threw away
    the record of every file already uploaded, so the next start uploaded them all again). progress(done, total,
    label) is told after each file. deadline (time.monotonic()): past it, the files not reached are left for the next
    run (R5.32: a run never holds a job slot for hours)."""
    loaded, replaced, skipped, refused, failed, left = [], [], [], [], [], []
    files = scan(root)
    for n, f in enumerate(files, 1):
        label = f"{BY_CODE[f['industry']][1]}: {f['name']}"
        if deadline is not None and time.monotonic() > deadline:
            left = [f"{BY_CODE[x['industry']][1]}: {x['name']}" for x in files[n - 1:]]
            break
        if progress:
            progress(n - 1, len(files), label)
        try:
            _one_file(conn, begin, f, label, actor, dry_run, loaded, replaced, skipped, refused)
        except Exception as exc:  # noqa: BLE001 - with begin: one file never stops the others; the next start tries it
            if begin is None:
                raise
            failed.append(f"{label}: {str(exc).splitlines()[0] if str(exc) else type(exc).__name__}"[:300])
    if progress:
        progress(len(files), len(files), "")
    if not dry_run and (loaded or replaced or refused):
        from . import audit
        details = {"loaded": len(loaded), "replaced": len(replaced), "skipped": len(skipped), "refused": refused,
                   "failed": failed}
        if begin is not None:
            with begin() as c:
                audit.record(c, actor=actor, action="industry_packs.loaded", object_type="industry_packs",
                             object_id=str(root), details=details)
        else:
            audit.record(conn, actor=actor, action="industry_packs.loaded", object_type="industry_packs",
                         object_id=str(root), details=details)
    return {"folder": str(root), "loaded": loaded, "replaced": replaced, "unchanged": skipped, "refused": refused,
            "failed": failed, "left": left, "total": len(files),
            "message": (f"{len(loaded)} loaded, {len(replaced)} replaced, {len(skipped)} unchanged"
                        + (f", {len(refused)} refused (marked not for AI use)" if refused else "")
                        + (f", {len(failed)} failed (tried again at the next start)" if failed else "")
                        + (f", {len(left)} left for the next run" if left else "") + ".")}


def _one_file(conn, begin, f, label: str, actor: str, dry_run: bool, loaded: list, replaced: list, skipped: list,
              refused: list) -> None:
    """One pack file: unchanged ones are skipped without reading them; the content of the others is read now, for
    this file only (R2.39), checked for the not-for-AI mark (D547), then loaded in its own transaction when begin is
    given."""
    if begin is not None:
        with begin() as c:
            row = c.execute(text("""SELECT checksum, mayan_document_id FROM core.industry_pack_files
                                     WHERE industry = :i AND file_name = :n"""), {"i": f["industry"], "n": f["name"]}).mappings().first()
        if row and row["checksum"] == f["checksum"] and row["mayan_document_id"]:
            skipped.append(label)
            return
    one = {k: v for k, v in f.items() if k != "read"}
    one["content"] = f["content"]
    if restricted(one["name"], one["content"]):
        refused.append(label)
        return
    if begin is not None:
        with begin() as c:
            _load_one(c, one, label, actor, dry_run, loaded, replaced, skipped)
    else:
        _load_one(conn, one, label, actor, dry_run, loaded, replaced, skipped)


def _load_one(conn, f: dict, label: str, actor: str, dry_run: bool, loaded: list, replaced: list, skipped: list) -> None:
    """One pack file: skipped when unchanged, else a new version or a new document in Documents, and its row."""
    from . import mayan
    row = conn.execute(text("""SELECT id, checksum, mayan_document_id, versions FROM core.industry_pack_files
                                WHERE industry = :i AND file_name = :n"""), {"i": f["industry"], "n": f["name"]}).mappings().first()
    if row and row["checksum"] == f["checksum"] and row["mayan_document_id"]:
        skipped.append(label)
        return
    if dry_run:
        (replaced if row else loaded).append(label)
        return
    ctype = mimetypes.guess_type(f["name"])[0] or "application/octet-stream"
    if row and row["mayan_document_id"]:
        mayan.new_version(row["mayan_document_id"], f["name"], f["content"], f"{actor}: the pack file changed", ctype)
        conn.execute(text("""UPDATE core.industry_pack_files SET checksum = :c, file_size = :s, kind = :k, title = :t,
                                    content_type = :ct, versions = versions + 1, loaded_by = :u, updated_at = now(),
                                    sample = false, sample_content = NULL WHERE id = :id"""),
                     {"c": f["checksum"], "s": len(f["content"]), "k": f["kind"], "t": f["title"], "ct": ctype,
                      "u": actor, "id": row["id"]})
        replaced.append(label)
        return
    doc = mayan.upload(f["name"], f["content"], ctype, label=f"{BY_CODE[f['industry']][1]} pack: {f['title']}")
    mayan.add_to_cabinet(_cabinet(f["industry"]), doc["id"])
    conn.execute(text("""INSERT INTO core.industry_pack_files (industry, kind, title, file_name, content_type, file_size,
                                                                checksum, mayan_document_id, loaded_by)
                         VALUES (:i, :k, :t, :n, :ct, :s, :c, :m, :u)
                         ON CONFLICT (industry, file_name) DO UPDATE SET kind = EXCLUDED.kind, title = EXCLUDED.title,
                             content_type = EXCLUDED.content_type, file_size = EXCLUDED.file_size,
                             checksum = EXCLUDED.checksum, mayan_document_id = EXCLUDED.mayan_document_id,
                             loaded_by = EXCLUDED.loaded_by, updated_at = now(), sample = false,
                             sample_content = NULL"""),
                 {"i": f["industry"], "k": f["kind"], "t": f["title"], "n": f["name"], "ct": ctype,
                  "s": len(f["content"]), "c": f["checksum"], "m": doc["id"], "u": actor})
    loaded.append(label)


# ---------------------------------------------------------------- the tiles
def _code_for_model(conn, model: Any) -> str | None:
    """The pack of a reference model: by the model's industry code (seed/industries.py), else its industry name."""
    from .seed import build, industries
    row = conn.execute(text("SELECT guid::text AS guid, industry FROM core.models WHERE guid::text = :m OR id::text = :m"),
                       {"m": str(model)}).mappings().first()
    if not row:                                 # R4.14: a model that is not there is a 404, not "no industry pack"
        raise EditError("No such model.", 404)
    for code, *_rest in industries.MODELS:
        if build.gid("model", industries.key(code)) == row["guid"]:
            return next((c for c, _n, _f, models in INDUSTRIES if code in models), None)
    return industry_of(row["industry"] or "") if row["industry"] else None


def pack(conn, industry: str) -> dict:
    """The tiles of one industry's pack: one per kind, with its files; a kind the pack has no file for shows as not
    loaded yet, except the book and workbook for an industry that has none (metamodel-only packs, D548). A pack installed
    from GitHub (pack_sources, D1118) shows the tiles it has files for, with its version and where it came from."""
    github = None
    if industry not in BY_CODE:
        from . import pack_sources as ps
        github = ps.installed_or_none(conn).get(industry)
        if not github:
            raise EditError(f"No industry pack '{industry}'.", 404)
    rows = conn.execute(text("""SELECT guid::text AS id, kind, title, file_name, content_type, file_size, versions, sample,
                                       loaded_at, updated_at, mayan_document_id IS NOT NULL OR sample_content IS NOT NULL AS ready
                                  FROM core.industry_pack_files WHERE industry = :i ORDER BY kind, title"""),
                        {"i": industry}).mappings().all()
    files = [dict(r) for r in rows]
    for f in files:
        f["type"] = f["file_name"].rpartition(".")[2].upper()
        f["download"] = f"/api/v1/industry-packs/files/{f['id']}/download"
    starter = industry in STARTER_PACKS
    tiles = []
    for kind, title, about in KINDS:
        mine = [f for f in files if f["kind"] == kind]
        if not mine and (github or (not starter and kind not in ("metamodel", "example_views"))):
            continue                                  # a metamodel-only pack has no book, workbook or templates (D548)
        tiles.append({"kind": kind, "title": title, "about": about, "files": mine,
                      "state": "loaded" if mine else "not loaded"})
    out = {"industry": industry, "name": github["name"] if github else BY_CODE[industry][1], "tiles": tiles,
           "files": len(files), "size": sum(f["file_size"] for f in files)}
    if github:
        out["from_github"] = {k: github.get(k) for k in ("version", "source_name", "repo", "about", "installed_at", "installed_by")}
    return out


# the industries whose packs are full starter packs (the owner's Industry Specific Guidance, D546); the others have only
# the metamodel Excel and the ArchiMate 4 views (D548)
STARTER_PACKS = {"banking", "healthcare", "insurance", "manufacturing", "pharmaceuticals", "retail"}


def for_model(conn, model: Any) -> dict:
    """The industry pack's files for a library model, as tiles."""
    code = _code_for_model(conn, model)
    if not code:
        return {"industry": None, "tiles": [], "message": "This library model has no industry pack."}
    return pack(conn, code)


def listing(conn) -> list[dict]:
    """The industries with packs loaded, with how many files and how large."""
    rows = conn.execute(text("""SELECT industry, count(*) AS files, sum(file_size) AS size FROM core.industry_pack_files
                                 GROUP BY industry""")).mappings().all()
    have = {r["industry"]: r for r in rows}
    from . import pack_sources as ps
    github = ps.installed_or_none(conn)               # the packs installed from GitHub too (D1118)
    return ([{"industry": c, "name": n, "files": int(have[c]["files"]) if c in have else 0,
              "size": int(have[c]["size"] or 0) if c in have else 0} for c, n, _f, _m in INDUSTRIES]
            + [{"industry": c, "name": g.get("name", c), "files": int(have[c]["files"]) if c in have else 0,
                "size": int(have[c]["size"] or 0) if c in have else 0, "version": g.get("version"),
                "from_github": True} for c, g in sorted(github.items())])


def download(conn, file_id: str) -> tuple[bytes, str, str]:
    """One pack file to download (from Documents, or the sample kept)."""
    from . import mayan
    row = conn.execute(text("""SELECT file_name, content_type, mayan_document_id, sample_content FROM core.industry_pack_files
                                WHERE guid::text = :g"""), {"g": file_id}).mappings().first()
    if not row:
        raise EditError("No such pack file.", 404)
    if row["sample_content"] is not None and not row["mayan_document_id"]:
        return bytes(row["sample_content"]), row["content_type"], row["file_name"]
    if not row["mayan_document_id"]:
        raise EditError("This pack file is not in Documents yet: ask an admin to run `eax packs load`.", 409)
    content, _ctype, _name = mayan.download(row["mayan_document_id"])
    return content, row["content_type"], row["file_name"]


def missing_shipped(conn) -> list[str]:
    """Names of shipped pack files not in Documents yet (a quick look by name, no checksums): for the job that loads them
    once Documents answers, when the start-up step ran before it was up."""
    if not PACKS_DIR.is_dir():
        return []
    have = {(r[0], r[1]) for r in conn.execute(text(
        "SELECT industry, file_name FROM core.industry_pack_files WHERE mayan_document_id IS NOT NULL")).all()}
    out = []
    for folder in PACKS_DIR.iterdir():
        code = industry_of(folder.name) if folder.is_dir() else None
        for f in (folder.iterdir() if code else []):
            name = f.name[:-len(".parts.json")] if f.name.endswith(".parts.json") else f.name
            if f.is_file() and classify(name) and (code, name) not in have:
                out.append(f"{code}/{name}")
    return out


def load_shipped(conn, actor: str = "system:seed") -> dict:
    """The packs shipped in the repository, into Documents when missing or changed, in the caller's transaction."""
    return load_folder(conn, PACKS_DIR, actor)


LOCK_KEY = 7_465_546            # one loader at a time across the start-up step, the 10-minute job and the API servers
RUN_BUDGET = 8 * 60             # a run loads for at most 8 minutes, the next 10-minute run carries on (R5.32)
UPLOAD_TIMEOUT = 120            # one file to Documents: given up after 2 minutes, tried again next run (was 5, R5.32)


def another_running(engine) -> bool:
    """Whether another loader holds the packs' lock now (R5.32): looked at without taking it and without waiting."""
    from sqlalchemy import text as _t
    with engine.connect() as c:
        return bool(c.execute(_t("""SELECT EXISTS (SELECT 1 FROM pg_locks WHERE locktype = 'advisory' AND granted
                                             AND objid = :k AND classid = 0)"""), {"k": LOCK_KEY}).scalar())


def timeouts(conn) -> None:
    """Short waits for the loader's own connection (R5.32): a lock it cannot get in 30 s or a statement over 2 minutes is
    an error, logged and tried again next run, never a job slot held for hours."""
    from sqlalchemy import text as _t
    conn.execute(_t("SET lock_timeout = '30s'"))
    conn.execute(_t("SET statement_timeout = '120s'"))
PART = "packs"


def _part(engine, state: str, done: int, total: int, detail: str, start: bool = False, finish: bool = False) -> None:
    """The 'packs' row of operations.startup_parts: what the start-up status shows for the industry packs."""
    with engine.begin() as c:
        c.execute(text("SET LOCAL lock_timeout = '30s'"))      # never a job slot held waiting on this row (R5.32)
        databases.on("operations", c).execute(text("""INSERT INTO operations.startup_parts (part, name, state, done, total, detail, started_at, finished_at, updated_at)
                          VALUES (:p, 'Industry packs', :s, :d, :t, :x, now(), NULL, now())
                          ON CONFLICT (part) DO UPDATE SET state = :s, done = :d, total = :t, detail = :x, updated_at = now(),
                              started_at = CASE WHEN :start THEN now() ELSE operations.startup_parts.started_at END,
                              finished_at = CASE WHEN :finish THEN now() WHEN :start THEN NULL
                                                 ELSE operations.startup_parts.finished_at END"""),
                  {"p": PART, "s": state, "d": done, "t": total, "x": detail[:1000], "start": start, "finish": finish})


def load_shipped_each(actor: str = "system:seed", engine=None) -> dict:
    """The shipped packs into Documents, each file in its own transaction, with the start-up status kept up to date
    file by file ("loading 12 of 97", then "97 files loaded"); one loader at a time (R2.23). When Documents does not
    answer yet, the status says so and the 10-minute job tries again."""
    from . import mayan
    from .db import get_engine
    engine = engine or get_engine()
    if not PACKS_DIR.is_dir():
        return {"message": f"no folder {PACKS_DIR}; nothing to load", "skipped": True}
    if actor == "system:seed":                         # a start: OCR's config value applied once, by the first load (D1044)
        try:
            from . import documents_ocr as docr
            with engine.begin() as c:
                docr.start_pending(c)
        except Exception as exc:  # noqa: BLE001 - the packs load either way
            log.warning("industry packs: OCR's start not marked (%s)", exc)
    # R5.38: the lock's connection is in autocommit, so it sits "idle", never "idle in transaction" for the whole load
    # (the start-up load has no 8-minute budget and ran for about an hour on 15 Nov 2026): database maintenance ends
    # sessions idle in a transaction longer than its setting (30 minutes by default), and it ended this one, so the
    # unlock at the end failed with AdminShutdown and the packs showed "down" although every file had loaded.
    with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as lock:
        if not lock.execute(text("SELECT pg_try_advisory_lock(:k)"), {"k": LOCK_KEY}).scalar():
            return {"message": "being loaded already (another server or the job)", "skipped": True}
        try:
            if not mayan.enabled():
                _part(engine, "skipped", 0, 0, "Documents is switched off: no packs to load", finish=True)
                return {"message": "Documents is switched off", "skipped": True}
            why = "" if mayan.ping() else (mayan.why_not_up() or "it does not answer")
            if why:                                  # what Documents said, so a fault is not taken for a slow start (D893)
                _part(engine, "starting", 0, 0, f"waiting for Documents to answer ({why[:300]}); tried again every 10 minutes")
                return {"message": f"Documents is not up ({why[:300]}); tried again every 10 minutes", "skipped": True}
            _part(engine, "starting", 0, 0, "reading the pack files", start=True)
            # Documents' OCR as the config file says (EAX_DOCUMENTS_OCR, D1035), before a single file goes in: off, the
            # packs' pages are not queued (an hour or more on a laptop); on, the documents already there are asked first
            try:
                from . import documents_ocr as docr
                with engine.begin() as c:
                    log.info("industry packs: %s", docr.apply_at_start(c))
            except Exception as exc:  # noqa: BLE001 - the packs load either way
                log.warning("industry packs: Documents' OCR setting not applied (%s)", exc)

            def told(done: int, total: int, label: str) -> None:
                if done < total:
                    _part(engine, "starting", done, total, f"loading ({done} of {total}): {label}"[:300])
            out = load_folder(None, PACKS_DIR, actor, begin=engine.begin, progress=told,
                              deadline=time.monotonic() + RUN_BUDGET if actor == "system:job" else None)
            total = out["total"]
            if out.get("left"):                            # its time was up: the next run carries on (R5.32)
                _part(engine, "starting", total - len(out["left"]), total,
                      f"{total - len(out['left'])} of {total} loaded; the rest in the next 10 minutes")
            elif out["failed"]:
                _part(engine, "down", total, total, f"{len(out['failed'])} not loaded, tried again in 10 minutes: "
                      + "; ".join(out["failed"][:3]), finish=True)
            else:
                _part(engine, "up", total, total, f"{total - len(out['refused'])} files loaded"
                      + (f" ({len(out['refused'])} marked not for AI use, not loaded)" if out["refused"] else ""), finish=True)
            return out
        finally:
            _unlock(lock)


def _unlock(lock) -> None:
    """The loader's lock given back; a connection already gone has given it back already (PostgreSQL frees a session's
    advisory locks when it ends), so that is never an error for the packs (R5.38)."""
    try:
        lock.execute(text("SELECT pg_advisory_unlock(:k)"), {"k": LOCK_KEY})
    except Exception:  # noqa: BLE001 - the session ended: its lock went with it
        log.info("industry packs: the lock's connection had ended; its lock went with it")


def main(argv: list[str]) -> int:
    """`python -m eax.industry_packs load [folder] [--dry-run]` (eax packs load / reload): load a folder of packs (the
    shipped ones by default, or the extra folder EAX_PACKS_DIR mounts) into Documents."""
    from .db import get_engine
    args = [a for a in argv if not a.startswith("--")]
    if not args or args[0] not in ("load", "reload", "status"):
        print("Usage: python -m eax.industry_packs load [shipped|extra|<folder in the container>] [--dry-run] | status")
        return 2
    with get_engine().begin() as conn:
        if args[0] == "status":
            for p in listing(conn):
                print(f"{p['name']:<22} {p['files']:>3} files  {p['size'] / 1048576:7.1f} MB")
            return 0
        where = args[1] if len(args) > 1 else "shipped"
        root = PACKS_DIR if where == "shipped" else EXTRA_DIR if where == "extra" else Path(where)
        out = load_folder(conn, root, os.environ.get("EAX_ACTOR", "eax packs"), dry_run="--dry-run" in argv)
        for k in ("loaded", "replaced", "refused"):
            for x in out[k]:
                print(f"  {k}: {x}")
        print(out["message"])
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main(sys.argv[1:]))
