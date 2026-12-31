"""Industry packs from GitHub (Release 17, D1118; owner, 7 Dec 2026, 17:41: "we cant do a new build everytime new
industry packs come, can those be picked from a github url?"; 17:46: "Build the feature to accept new industry packs from
a new folder industry-packs and each industry pack in a subfolder in it with version etc ... They will be put in our
github repo, allow people to choose other github repos more than one to point to other industry packs ... Industry pack
can be checked after setup by admin to load more from default repo or after adding new repos").

    a source        a GitHub repository holding industry packs: its address, the branch and the folder (industry-packs by
                    default). EA Explorer's own repository is always there (the default, it can be switched off, not
                    removed); a Library Admin or Super Admin adds others, as many as needed, and switches them off or
                    removes them. Public repositories only: nothing is signed in to
    a pack          a subfolder of the source's folder with its pack.json: id, name, industry, version, what it is, the
                    EA Explorer version it needs, and its files (each with its kind, title, size and SHA-256). The
                    folder's index.json names the packs and their versions (tools/industry_packs_index.py writes both)
    checking        System admin's or the library's Check for packs reads every source switched on and lists each pack:
                    new, an update (a newer version than the one installed), installed, or needing a newer EA Explorer
    installing      each file fetched, its size and SHA-256 checked, refused when marked not for AI use (D547), then put
                    in Documents like the packs shipped with EA Explorer (core.industry_pack_files, the pack's id as its
                    industry) and shown as tiles in the library; installed again over itself for an update
    a model         a pack may carry model packages (kind model: the .zip or .xlsx EA Explorer's Download a model makes;
                    owner, 7 Dec 2026, 18:16: "If it can be done manually then why not just automate that step in import
                    of a model from github", D1119): installing imports each as a locked reference model in the library,
                    as Model Admin > Wizards > Upload a model does, under its root metamodel when this installation has it
                    and matches, else under Root as a root of its own; the pack's version is the model's version, so an
                    update adds the new version beside the old (models built on the old keep working); removing the pack
                    withdraws its models from the library, never deletes them

Nothing is fetched without an admin asking. Only https://github.com addresses are taken, turned into
raw.githubusercontent.com ones (no GitHub API, so no limit on calls). What is installed, from where and which version is
kept in core.settings (industry_pack_sources, industry_packs_installed), not a setting of the console. Rules here (D248).
"""

from __future__ import annotations

import hashlib
import json
import mimetypes
import os
import re
import urllib.error
import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import text

from .metamodel_edit import EditError

DEFAULT_REPO = os.environ.get("EAX_PACKS_DEFAULT_REPO", "") or "https://github.com/gauravvermaea/EA-Explorer"
DEFAULT_ID = "ea-explorer"
FOLDER = "industry-packs"
SOURCES_KEY = "industry_pack_sources"
INSTALLED_KEY = "industry_packs_installed"
RAW = "https://raw.githubusercontent.com"
TIMEOUT = 30
MAX_SOURCES = 20
MAX_FILES = 200                            # in one pack
MAX_FILE = 60 * 1024 * 1024                # one file
MAX_PACK = 500 * 1024 * 1024               # every file of a pack together
MAX_JSON = 1024 * 1024                     # index.json and pack.json
READERS = 8                                # pack.json files read at the same time (D1379)
# the kinds a pack file may be: the tiles of the library (core.industry_pack_files' kinds)
KINDS = ("readme", "book", "workbook", "metamodel", "metamodel_template", "template", "powerpoint", "example_views")
MODEL = "model"                            # a model package, imported into the library as a reference model (D1119)
PACK_ID = re.compile(r"^[a-z][a-z0-9-]{1,40}$")
VERSION = re.compile(r"^\d{1,4}\.\d{1,4}\.\d{1,4}$")
OWNER_REPO = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})/[A-Za-z0-9._-]{1,100}$")
BRANCH = re.compile(r"^[A-Za-z0-9._][A-Za-z0-9._/-]{0,99}$")
PATH = re.compile(r"^[A-Za-z0-9._ -]+(?:/[A-Za-z0-9._ -]+)*$")


def _clean(s: Any, n: int = 300) -> str:
    return " ".join(str(s or "").split())[:n]


def version_tuple(v: str) -> tuple[int, ...]:
    """1.2.10 -> (1, 2, 10); anything else -> (0,)."""
    m = re.match(r"^v?(\d+)\.(\d+)\.(\d+)", str(v or "").strip())
    return tuple(int(x) for x in m.groups()) if m else (0,)


def _safe_path(p: str) -> str:
    """A file's path inside its pack: forward slashes, no .. and nothing absolute."""
    p = str(p or "").strip().replace("\\", "/")
    if not p or p.startswith("/") or ".." in p.split("/") or not PATH.match(p):
        raise EditError(f"A pack file's path is not allowed: {p!r} (a path inside the pack's folder).", 422)
    return p


# ---------------------------------------------------------------- the sources
def parse_repo(url: str) -> tuple[str, str, str]:
    """(owner/repo, branch, folder) from https://github.com/<owner>/<repo>[/tree/<branch>[/<folder>]] or <owner>/<repo>;
    anything else is refused in words."""
    u = str(url or "").strip().rstrip("/")
    if u.endswith(".git"):
        u = u[:-4]
    m = re.match(r"^(?:https://(?:www\.)?github\.com/)?([^/\s]+/[^/\s]+)(?:/tree/([^/\s]+)(?:/(\S+))?)?$", u)
    if not m or (u.startswith("http") and not u.startswith(("https://github.com/", "https://www.github.com/"))):
        raise EditError("A GitHub repository's address, for example https://github.com/your-organisation/your-packs "
                        "(public repositories only; https://github.com addresses only).")
    repo, branch, folder = m.group(1), m.group(2) or "", m.group(3) or ""
    if not OWNER_REPO.match(repo):
        raise EditError(f"{repo} is not a GitHub repository's owner and name.")
    return repo, branch, folder


def default_source() -> dict:
    """EA Explorer's own repository's industry-packs folder: always the first source (EAX_PACKS_DEFAULT_REPO moves it)."""
    repo, _b, _f = parse_repo(DEFAULT_REPO)
    return {"id": DEFAULT_ID, "name": "EA Explorer's own packs", "repo": repo, "branch": "main", "folder": FOLDER,
            "enabled": True, "default": True}


def _read(conn, key: str, empty: Any) -> Any:
    v = conn.execute(text("SELECT value FROM core.settings WHERE key = :k"), {"k": key}).scalar()
    if v is None:
        return empty
    return json.loads(v) if isinstance(v, str) else v


def _write(conn, key: str, value: Any, name: str) -> None:
    conn.execute(text("""INSERT INTO core.settings (key, value, name) VALUES (:k, CAST(:v AS jsonb), :n)
                         ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value, modified_at = now(),
                             modified_by = core.current_actor(), row_version = core.settings.row_version + 1"""),
                 {"k": key, "v": json.dumps(value), "n": name})


def sources(conn) -> list[dict]:
    """Every source, EA Explorer's own first (always there; only switched off or on)."""
    kept = [s for s in _read(conn, SOURCES_KEY, []) if isinstance(s, dict)]
    own = next((s for s in kept if s.get("id") == DEFAULT_ID), None)
    out = [{**default_source(), "enabled": bool(own.get("enabled", True)) if own else True}]
    out += [s for s in kept if s.get("id") != DEFAULT_ID]
    for s in out:
        s["address"] = f"https://github.com/{s['repo']}/tree/{s['branch']}/{s['folder']}"
    return out


def _save_sources(conn, items: list[dict]) -> None:
    keep = [{k: s[k] for k in ("id", "name", "repo", "branch", "folder", "enabled", "default") if k in s} for s in items]
    _write(conn, SOURCES_KEY, keep, "Industry pack sources")


def add_source(conn, user, data: dict) -> dict:
    """A GitHub repository to look in for packs {url, branch (main), folder (industry-packs), name}."""
    repo, branch, folder = parse_repo(data.get("url"))
    branch = _clean(data.get("branch")) or branch or "main"
    folder = (_clean(data.get("folder")) or folder or FOLDER).strip("/")
    if not BRANCH.match(branch) or ".." in branch:
        raise EditError(f"{branch} is not a branch's name.")
    _safe_path(folder)
    have = sources(conn)
    if len(have) >= MAX_SOURCES:
        raise EditError(f"At most {MAX_SOURCES} sources of industry packs.", 409)
    if any(s["repo"].lower() == repo.lower() and s["branch"] == branch and s["folder"] == folder for s in have):
        raise EditError(f"{repo} ({branch}, {folder}) is a source already.", 409)
    s = {"id": uuid.uuid4().hex[:12], "name": _clean(data.get("name"), 120) or repo, "repo": repo, "branch": branch,
         "folder": folder, "enabled": True, "default": False}
    _save_sources(conn, have + [s])
    _audit(conn, user, "industry_packs.source_added", s["id"], {"repo": repo, "branch": branch, "folder": folder})
    return {"id": s["id"], "message": f"{s['name']} added: Check for packs reads it now."}


def change_source(conn, user, sid: str, data: dict) -> dict:
    """Switches a source on or off {enabled}, or renames one {name}."""
    have = sources(conn)
    s = next((x for x in have if x["id"] == sid), None)
    if not s:
        raise EditError("No such source of industry packs.", 404)
    if "enabled" in data:
        s["enabled"] = bool(data["enabled"])
    if data.get("name") and not s.get("default"):
        s["name"] = _clean(data["name"], 120)
    _save_sources(conn, have)
    _audit(conn, user, "industry_packs.source_changed", sid, {"enabled": s["enabled"]})
    return {"id": sid, "message": f"{s['name']} {'switched on' if s['enabled'] else 'switched off'}."}


def remove_source(conn, user, sid: str) -> dict:
    """Removes a source added by an admin (EA Explorer's own is only switched off). Packs installed from it stay."""
    have = sources(conn)
    s = next((x for x in have if x["id"] == sid), None)
    if not s:
        raise EditError("No such source of industry packs.", 404)
    if s.get("default"):
        raise EditError("EA Explorer's own packs cannot be removed: switch the source off instead.", 409)
    _save_sources(conn, [x for x in have if x["id"] != sid])
    _audit(conn, user, "industry_packs.source_removed", sid, {"repo": s["repo"]})
    return {"id": sid, "message": f"{s['name']} removed; the packs installed from it stay in the library."}


# ---------------------------------------------------------------- reading GitHub
def raw_url(s: dict, path: str) -> str:
    """A file of a source on raw.githubusercontent.com: its repository, branch and folder, then the path inside it."""
    return f"{RAW}/{s['repo']}/{s['branch']}/{s['folder']}/{_safe_path(path)}".replace(" ", "%20")


def _fetch(url: str, limit: int, opener=None) -> bytes:
    """A file from raw.githubusercontent.com, at most limit bytes; EditError in words when it cannot be read."""
    from . import httpopen
    if not url.startswith(RAW + "/"):
        raise EditError("Only GitHub's own addresses are read.", 400)
    try:
        with (opener or httpopen.urlopen)(url, timeout=TIMEOUT) as r:
            data = r.read(limit + 1)
    except urllib.error.HTTPError as exc:
        raise EditError(f"GitHub answered {exc.code} for {url}" + (": not there, or the repository is private."
                                                                   if exc.code == 404 else "."), 502) from exc
    except (urllib.error.URLError, OSError, TimeoutError) as exc:
        raise EditError(f"GitHub could not be reached ({getattr(exc, 'reason', exc)}): check this server can reach "
                        "raw.githubusercontent.com.", 502) from exc
    if len(data) > limit:
        raise EditError(f"{url} is larger than {limit // (1024 * 1024)} MB.", 413)
    return data


def _json(data: bytes, what: str) -> Any:
    try:
        return json.loads(data.decode("utf-8-sig"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise EditError(f"{what} is not valid JSON: {exc}", 422) from exc


def check_manifest(m: Any, folder: str = "") -> dict:
    """A pack.json checked and cleaned: id, name, industry, version, about, needs, files [{path, kind, title, size,
    sha256}]; EditError naming what is wrong."""
    if not isinstance(m, dict):
        raise EditError("The pack's pack.json must be an object: check the file in the repository.", 422)
    pid = str(m.get("id") or "")
    if not PACK_ID.match(pid):
        raise EditError(f"The pack's id {pid!r} in pack.json: small letters, digits and hyphens, 2 to 41, starting with a letter.", 422)
    if folder and pid != folder:
        raise EditError(f"The pack's id {pid} in pack.json is not its folder's name ({folder}): make them the same.", 422)
    if not VERSION.match(str(m.get("version") or "")):
        raise EditError(f"{pid}: its version must be three numbers, for example 1.0.0.", 422)
    name = _clean(m.get("name"), 200)
    if not name:
        raise EditError(f"{pid}: pack.json has no name.", 422)
    needs = str(m.get("needs_ea_explorer") or "")
    if needs and not VERSION.match(needs):
        raise EditError(f"{pid}: needs_ea_explorer must be a version, for example 17.0.0.", 422)
    files = m.get("files")
    if not isinstance(files, list) or not files or len(files) > MAX_FILES:
        raise EditError(f"{pid}: files must list 1 to {MAX_FILES} files.", 422)
    out, seen, total = [], set(), 0
    for f in files:
        if not isinstance(f, dict):
            raise EditError(f"{pid}: each file is an object.", 422)
        path = _safe_path(f.get("path"))
        kind = str(f.get("kind") or "")
        if kind not in KINDS + (MODEL,):
            raise EditError(f"{pid}: {path}'s kind is one of {', '.join(KINDS + (MODEL,))}.", 422)
        if kind == MODEL and not path.lower().endswith((".zip", ".xlsx")):
            raise EditError(f"{pid}: {path} is a model, so a model package: the .zip or .xlsx Download a model makes.", 422)
        sha = str(f.get("sha256") or "").lower()
        if not re.fullmatch(r"[0-9a-f]{64}", sha):
            raise EditError(f"{pid}: {path} has no sha256 (run python tools/industry_packs_index.py).", 422)
        size = f.get("size")
        if not isinstance(size, int) or not 0 < size <= MAX_FILE:
            raise EditError(f"{pid}: {path}'s size must be 1 byte to {MAX_FILE // (1024 * 1024)} MB.", 422)
        name_ = path.rsplit("/", 1)[-1]
        if name_.lower() in seen:
            raise EditError(f"{pid}: two files are called {name_}.", 422)
        seen.add(name_.lower())
        total += size
        out.append({"path": path, "name": name_, "kind": kind, "title": _clean(f.get("title"), 300) or name_,
                    "size": size, "sha256": sha, "model_name": _clean(f.get("model_name"), 200) if kind == MODEL else ""})
    if total > MAX_PACK:
        raise EditError(f"{pid}: its files come to more than {MAX_PACK // (1024 * 1024)} MB.", 413)
    return {"id": pid, "name": name, "industry": _clean(m.get("industry"), 120) or name, "version": m["version"],
            "about": _clean(m.get("about"), 2000), "publisher": _clean(m.get("publisher"), 200), "needs": needs,
            "files": out}


def read_source(s: dict, opener=None) -> list[dict]:
    """The packs one source offers: its index.json, then each pack's pack.json."""
    idx = _json(_fetch(raw_url(s, "index.json"), MAX_JSON, opener), f"{s['name']}'s index.json")
    packs = idx.get("packs") if isinstance(idx, dict) else None
    if not isinstance(packs, list):
        raise EditError(f"{s['name']}'s index.json has no list of packs.", 422)
    wanted = [(p or {}, folder) for p in packs[:MAX_FILES]
              if PACK_ID.match(folder := str((p or {}).get("folder") or (p or {}).get("id") or ""))]

    def one(item: tuple[dict, str]) -> dict:
        p, folder = item
        try:
            m = check_manifest(_json(_fetch(raw_url(s, f"{folder}/pack.json"), MAX_JSON, opener), f"{folder}/pack.json"), folder)
            return {**m, "folder": folder}
        except EditError as exc:
            return {"id": folder, "folder": folder, "name": folder, "version": str(p.get("version") or ""), "error": str(exc)}
    # every pack's pack.json read at the same time, in the index's order: Check for packs waits for the slowest file, not
    # for all of them one after the other (D1379; the server's full test, 31 Dec 2026: on a slow line to GitHub the
    # check took longer than a minute)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=max(1, min(READERS, len(wanted)))) as pool:
        return list(pool.map(one, wanted))


def installed(conn) -> dict:
    """The packs installed from GitHub: {id: {name, industry, version, source, repo, installed_at, installed_by, files}}."""
    v = _read(conn, INSTALLED_KEY, {})
    return v if isinstance(v, dict) else {}


def installed_or_none(conn) -> dict:
    """installed(), or nothing when it cannot be read: the library's tiles never fail over the GitHub packs."""
    try:
        return installed(conn)
    except Exception:  # noqa: BLE001 - the shipped packs still show
        return {}


def state_of(p: dict, have: dict, running: str) -> str:
    """new | update | installed | newer installed | needs a newer EA Explorer | error."""
    if p.get("error"):
        return "error"
    if p.get("needs") and version_tuple(running) < version_tuple(p["needs"]):
        return "needs EA Explorer " + p["needs"]
    mine = have.get(p["id"])
    if not mine:
        return "new"
    a, b = version_tuple(p["version"]), version_tuple(mine.get("version", ""))
    return "update" if a > b else ("installed" if a == b else "newer installed")


def _running() -> str:
    from . import __version__  # version.toml, kept with the code
    return __version__


def check(conn, opener=None) -> dict:
    """Every source switched on, read now: each pack with its state against what is installed."""
    have, running, out, problems = installed(conn), _running(), [], []
    for s in sources(conn):
        if not s.get("enabled"):
            continue
        try:
            for p in read_source(s, opener):
                out.append({**{k: v for k, v in p.items() if k != "files"}, "files": len(p.get("files") or []),
                            "models": sum(f["kind"] == MODEL for f in p.get("files") or []),
                            "size": sum(f["size"] for f in p.get("files") or []), "source": s["id"],
                            "source_name": s["name"], "installed_version": have.get(p["id"], {}).get("version"),
                            "installed_from": have.get(p["id"], {}).get("source"), "state": state_of(p, have, running)})
        except EditError as exc:
            problems.append({"source": s["id"], "source_name": s["name"], "error": str(exc)})
    return {"packs": out, "problems": problems, "running": running, "installed": len(have),
            "message": (f"{len(out)} pack{'' if len(out) == 1 else 's'} found"
                        + (f", {sum(p['state'] in ('new', 'update') for p in out)} to install or update" if out else "")
                        + (f"; {len(problems)} source{'' if len(problems) == 1 else 's'} could not be read" if problems else "")
                        + ".")}


# ---------------------------------------------------------------- installing
def install(conn, user, source_id: str, pack_id: str, opener=None, store=None, import_model=None) -> dict:
    """Installs (or updates) one pack from a source: every file fetched, its size and SHA-256 checked, refused when
    marked not for AI use (D547), each model package read and its metamodel checked, then the files into Documents as
    the library's tiles and the models into the library (D1119). store(conn, pack, file, content, actor) puts one file
    away (Documents by default); import_model(conn, pack, file, package, actor) one model (the library by default)."""
    from . import industry_packs as ip
    s = next((x for x in sources(conn) if x["id"] == source_id), None)
    if not s:
        raise EditError("No such source of industry packs.", 404)
    # a lock this cannot get, or a statement that runs on, is said in words in a minute or two, never a request
    # left waiting (the owner's run, 8 Dec 2026: the install answered 500 after five minutes)
    conn.execute(text("SET LOCAL lock_timeout = '30s'"))
    conn.execute(text("SET LOCAL statement_timeout = '180s'"))
    if not PACK_ID.match(str(pack_id or "")):
        raise EditError("No such pack.", 404)
    if pack_id in ip.BY_CODE:
        raise EditError(f"{pack_id} is the name of a pack shipped with EA Explorer: give the GitHub pack another id.", 409)
    m = check_manifest(_json(_fetch(raw_url(s, f"{pack_id}/pack.json"), MAX_JSON, opener), f"{pack_id}/pack.json"), pack_id)
    if m["needs"] and version_tuple(_running()) < version_tuple(m["needs"]):
        raise EditError(f"{m['name']} {m['version']} needs EA Explorer {m['needs']} or later.", 409)
    have = installed(conn)
    other = have.get(pack_id)
    if other and other.get("source") != source_id:
        raise EditError(f"{pack_id} is installed from another source ({other.get('source_name')}): remove it there first.", 409)
    contents = []
    for f in m["files"]:                                      # all fetched and checked before anything is kept
        data = _fetch(raw_url(s, f"{pack_id}/{f['path']}"), MAX_FILE, opener)
        if len(data) != f["size"] or hashlib.sha256(data).hexdigest() != f["sha256"]:
            raise EditError(f"{m['name']}: {f['path']} is not the file pack.json describes (its size or SHA-256 "
                            "differs): nothing was installed.", 422)
        if f["kind"] == MODEL:
            package = _read_model(conn, m, f, data)
            contents.append((f, package))
            continue
        if ip.restricted(f["name"], data):
            raise EditError(f"{m['name']}: {f['path']} is marked not for AI use or automated processing (D547): "
                            "nothing was installed.", 422)
        contents.append((f, data))
    put = store or _to_documents
    loaded = replaced = unchanged = 0
    for f, data in contents:
        if f["kind"] == MODEL:
            continue
        r = put(conn, m, f, data, user.username)
        loaded += r == "loaded"
        replaced += r == "replaced"
        unchanged += r == "unchanged"
    models = list((other or {}).get("models") or [])
    made_models = []
    for f, package in contents:
        if f["kind"] != MODEL:
            continue
        try:
            got = (import_model or _to_library)(conn, m, f, package, user.username)
        except EditError:
            raise
        except Exception as exc:  # noqa: BLE001 - said in words: which model, and why, with nothing installed
            raise EditError(f"{m['name']}: its model {f['name']} could not be put in the library "
                            f"({exc.__class__.__name__}: {' '.join(str(exc).split())[:400]}): nothing was installed.",
                            500) from exc
        made_models.append(got)
        models = [x for x in models if not (x.get("guid") == got.get("guid"))] + [got]
    gone = [n for n in (other or {}).get("files", []) if n not in {f["name"] for f in m["files"] if f["kind"] != MODEL}]
    if gone:                                                  # a file the new version no longer has
        conn.execute(text("DELETE FROM core.industry_pack_files WHERE industry = :i AND file_name = ANY(:n)"),
                     {"i": pack_id, "n": gone})
    have[pack_id] = {"name": m["name"], "industry": m["industry"], "version": m["version"], "about": m["about"],
                     "source": source_id, "source_name": s["name"], "repo": s["repo"],
                     "installed_at": datetime.now(UTC).isoformat(timespec="seconds"),
                     "installed_by": user.username, "files": [f["name"] for f in m["files"] if f["kind"] != MODEL],
                     "models": models}
    _write(conn, INSTALLED_KEY, have, "Industry packs installed from GitHub")
    _audit(conn, user, "industry_packs.installed", pack_id, {"version": m["version"], "source": s["repo"],
                                                              "from": (other or {}).get("version")})
    what = "updated" if other else "installed"
    new_models = [x for x in made_models if x.get("state") == "imported"]
    return {"id": pack_id, "version": m["version"], "loaded": loaded, "replaced": replaced, "unchanged": unchanged,
            "removed": len(gone), "models": made_models,
            "message": f"{m['name']} {m['version']} {what}: {loaded} file{'' if loaded == 1 else 's'} new, {replaced} "
                       f"changed, {unchanged} unchanged" + (f", {len(gone)} no longer in the pack removed" if gone else "")
                       + (f"; {len(new_models)} model{'' if len(new_models) == 1 else 's'} in the library: "
                          + ", ".join(f"{x['name']} {x['version']}" for x in new_models) if new_models else "") + "."}


def _read_model(conn, m: dict, f: dict, data: bytes) -> dict:
    """A pack's model package, read and its metamodel checked before anything is installed."""
    from . import model_ops as mo
    try:
        package = mo.read_package(data, f["name"])
    except Exception as exc:  # noqa: BLE001 - a broken zip, missing parts, bad JSON: all "not a package"
        raise EditError(f"{m['name']}: {f['path']} is not a model package EA Explorer can read ({exc}): nothing was "
                        "installed.", 422) from exc
    errors = [x for x in mo.validate_spec(conn, package["spec"]) if x["level"] == "error"]
    if errors:
        raise EditError(f"{m['name']}: {f['path']}'s metamodel has errors ("
                        + "; ".join(f"{e['where']}: {e['message']}" for e in errors[:3]) + "): nothing was installed.", 422)
    return package


def _to_library(conn, m: dict, f: dict, package: dict, actor: str) -> dict:
    """One model package into the library as a locked reference model at the pack's version (D1119): under its root
    metamodel when this installation has it and matches, else under Root as a root of its own; there already (the same
    name and version), it is left as it is."""
    from . import model_ops as mo
    man = package.setdefault("manifest", {})
    mm = man.setdefault("model", {})
    name = f.get("model_name") or mm.get("name") or m["name"]
    conn.execute(text("SELECT set_config('eax.rls_bypass', 'on', true)"))      # every model counts, as a restore's check
    have = conn.execute(text("""SELECT guid::text AS guid, library_state FROM core.models WHERE NOT is_deleted
                                   AND lower(name) = lower(:n) AND version_label = :v"""),
                        {"n": name, "v": m["version"]}).mappings().first()
    conn.execute(text("SELECT set_config('eax.rls_bypass', '', true)"))
    if have:                                   # installed before: put back in the library if the pack was removed
        if have["library_state"] == "withdrawn":
            mo.withdraw(conn, have["guid"], actor, restore=True)
        return {"file": f["name"], "name": name, "version": m["version"], "guid": have["guid"], "state": "there already"}
    mm.update(kind="reference", version=m["version"], industry=mm.get("industry") or m["industry"])
    conn.execute(text("SAVEPOINT pack_model_root"))          # as a restore does (backups.py): a try under the root undone
    try:
        out = mo.import_package(conn, package, "root", actor, name=name, as_kind="library")
        conn.execute(text("RELEASE SAVEPOINT pack_model_root"))
        placed = "under " + (out.get("root") or {}).get("name", "its root metamodel")
    except EditError as exc:
        if getattr(exc, "status", 400) != 409:
            raise
        conn.execute(text("ROLLBACK TO SAVEPOINT pack_model_root"))
        out = mo.import_package(conn, package, "own_root", actor, name=name, as_kind="library")
        placed = "under Root, its metamodel a root of its own"
        _publish(conn, out["root"], actor, m)
    _publish(conn, out["model"], actor, m)
    return {"file": f["name"], "name": name, "version": m["version"], "guid": str(out["model"]["id"]), "state": "imported",
            "placed": placed, "counts": {k: v for k, v in (out.get("counts") or {}).items() if isinstance(v, int)}}


def _publish(conn, model: dict, actor: str, m: dict) -> None:
    """A model from a pack, published into the library and locked, as a Library Admin's approval does (model_ops.publish)."""
    from . import model_ops as mo
    mid = model.get("_id") or conn.execute(text("SELECT id FROM core.models WHERE guid::text = :g"),
                                           {"g": str(model["id"])}).scalar()
    note = f"From the industry pack {m['name']} {m['version']} (D1119)"
    row = conn.execute(text("SELECT is_draft, approval_state FROM core.models WHERE id = :i"), {"i": mid}).mappings().first()
    if row and row["is_draft"] and row["approval_state"] != "requested":
        # a draft (the metamodel made for a pack's model that is a root of its own starts as one, as every new model
        # does) is asked for, then approved, as a Library Admin does it: the database refuses a draft published
        # without a request (D134; the full test of 9 Dec 2026: the sample pack's install answered 500, D1136)
        conn.execute(text("UPDATE core.models SET approval_state = 'requested' WHERE id = :i"), {"i": mid})
        mo._publish_event(conn, mid, "requested", note, actor)
    conn.execute(text("UPDATE core.models SET is_locked = true, library_state = 'published' WHERE id = :i"), {"i": mid})
    mo._publish_event(conn, mid, "approved", note, actor)


def _to_documents(conn, m: dict, f: dict, data: bytes, actor: str) -> str:
    """One file into Documents (a cabinet per pack under EA Explorer industry packs) and core.industry_pack_files."""
    from . import industry_packs as ip
    from . import mayan
    row = conn.execute(text("""SELECT id, checksum, mayan_document_id FROM core.industry_pack_files
                                WHERE industry = :i AND file_name = :n"""), {"i": m["id"], "n": f["name"]}).mappings().first()
    if row and row["checksum"] == f["sha256"] and row["mayan_document_id"]:
        conn.execute(text("UPDATE core.industry_pack_files SET kind = :k, title = :t WHERE id = :id"),
                     {"k": f["kind"], "t": f["title"], "id": row["id"]})
        return "unchanged"
    ctype = mimetypes.guess_type(f["name"])[0] or "application/octet-stream"
    if row and row["mayan_document_id"]:
        mayan.new_version(row["mayan_document_id"], f["name"], data, f"{actor}: {m['name']} {m['version']}", ctype)
        doc_id = row["mayan_document_id"]
        result = "replaced"
    else:
        doc = mayan.upload(f["name"], data, ctype, label=f"{m['name']}: {f['title']}")
        mayan.add_to_cabinet(mayan.cabinet(m["name"], mayan.cabinet(ip.CABINET)), doc["id"])
        doc_id = doc["id"]
        result = "loaded"
    conn.execute(text("""INSERT INTO core.industry_pack_files (industry, kind, title, file_name, content_type, file_size,
                                                                checksum, mayan_document_id, loaded_by)
                         VALUES (:i, :k, :t, :n, :ct, :s, :c, :m, :u)
                         ON CONFLICT (industry, file_name) DO UPDATE SET kind = EXCLUDED.kind, title = EXCLUDED.title,
                             content_type = EXCLUDED.content_type, file_size = EXCLUDED.file_size,
                             checksum = EXCLUDED.checksum, mayan_document_id = EXCLUDED.mayan_document_id,
                             loaded_by = EXCLUDED.loaded_by, updated_at = now(),
                             versions = core.industry_pack_files.versions + 1, sample = false, sample_content = NULL"""),
                 {"i": m["id"], "k": f["kind"], "t": f["title"], "n": f["name"], "ct": ctype, "s": len(data),
                  "c": f["sha256"], "m": doc_id, "u": actor})
    return result


def remove(conn, user, pack_id: str) -> dict:
    """Takes a pack installed from GitHub out of the library (its files' rows; Documents keeps the documents)."""
    have = installed(conn)
    if pack_id not in have:
        raise EditError("No such pack installed from GitHub.", 404)
    gone = have.pop(pack_id)
    conn.execute(text("DELETE FROM core.industry_pack_files WHERE industry = :i"), {"i": pack_id})
    withdrawn = 0
    for x in gone.get("models") or []:                       # withdrawn from the library, never deleted (D1119)
        try:
            _withdraw(conn, x["guid"], user)
            withdrawn += 1
        except EditError:
            pass
    _write(conn, INSTALLED_KEY, have, "Industry packs installed from GitHub")
    _audit(conn, user, "industry_packs.removed", pack_id, {"version": gone.get("version")})
    return {"id": pack_id, "withdrawn": withdrawn,
            "message": f"{gone.get('name', pack_id)} removed from the library"
                       + (f"; {withdrawn} model{'' if withdrawn == 1 else 's'} withdrawn (models built on "
                          f"{'it' if withdrawn == 1 else 'them'} keep working)" if withdrawn else "") + "."}


def _withdraw(conn, guid: str, user) -> None:
    from . import model_ops as mo
    mo.withdraw(conn, guid, getattr(user, "username", str(user)))


def _audit(conn, user, action: str, oid: str, details: dict) -> None:
    from . import audit
    audit.record(conn, actor=getattr(user, "username", str(user)), action=action, object_type="industry_packs",
                 object_id=str(oid), details=details)
