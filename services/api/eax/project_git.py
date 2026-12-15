"""A Lite project on GitHub (Release 16, R27.14; D1085). Owner, 3 Dec 2026, 11:27 to 11:29: "lets provide GitHub support
/ But only for the lite version / In lite version for every project which contains project models and everything else
including documents can be pushed to git / Can we make as much information as Json as possible and separate Jason so
that small files go / The user will put in GitHub repo details and every time they push they can put in credentials /
An existing project can be pulled from a GitHub repo / Seperate GitHub repo for each project / Assume one user per
project so no conflict management"; "We can also upload the project that we download as zip uploaded to git but as
separate files or something so that's it's small"; "We just don't want very large files".

What goes to the repository is the project's own backup file (project_backup.project_file: the project's rows, the
models it works on with their packages, the latest version of each document), taken apart into small files:

  eax-project.json                  what the repository holds and how to put the backup file together again
  README.md, .gitattributes         for a person reading it on GitHub; every file kept byte for byte (no line endings)
  backup.json, README.txt           the backup's own description, as in the file
  project/<table>/0001.json ...     each table's rows, at most ROWS rows a file, readable JSON
  models/<guid>.eaxbackup/...       each model's backup, taken apart the same way, its package.zip too
                                    (package/entities/<type>/0001.json ...)
  documents/<guid>/<file name>      each document's file as it is; a file over PART_BYTES in numbered parts
  library/...                       the project's library, when it has one

Getting it back puts the backup file together again, checks every piece against eax-project.json (a JSON piece must
give the very bytes it was taken from), and restores it with project_backup.restore: over the same project when it is
here, otherwise as a new project. One repository per project, one person per project: the push commits what the
project is now on top of the branch, with no merging (D1085).

The repository's address and branch are kept with the project (core.settings, key lite_git); the user name and token
are typed for each push and pull and used for that one call only: never kept, logged or written anywhere. Pure Python
git (dulwich), as eax/gitpackages.py (D746). Lite only: every other installation refuses it.
"""

from __future__ import annotations

import hashlib
import io
import json
import re
import shutil
import tempfile
import zipfile
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from typing import Any

from sqlalchemy import text

from . import __version__
from .gitpackages import _check, _plain
from .metamodel_edit import EditError

FORMAT = "eax-git-project/1"
MANIFEST = "eax-project.json"
ROWS = 100                         # rows in one JSON file
SMALL = 256 * 1024                 # a JSON value bigger than this is taken apart (its rows, or its keys)
PART_BYTES = 40 * 1024 * 1024      # a document over this goes in numbered parts (GitHub refuses files over 100 MB)
SETTING = "lite_git"
OWN = {MANIFEST, "README.md", ".gitattributes"}
_SAFE = re.compile(r"[^A-Za-z0-9._ ()+-]")


def sha(b: bytes) -> str:
    """The SHA-256 of some bytes, as hex: how every file pushed is checked when it comes back."""
    return hashlib.sha256(b).hexdigest()


def _dump(v: Any, style: str) -> bytes:
    if style == "indent2":
        return json.dumps(v, indent=2, ensure_ascii=False).encode("utf-8")
    return json.dumps(v, ensure_ascii=False).encode("utf-8")


def _pretty(v: Any) -> bytes:
    return (json.dumps(v, indent=1, ensure_ascii=False) + "\n").encode("utf-8")


def _safe_member(name: str) -> str:
    """A member's name as a path in the repository, refused when it could leave its folder."""
    p = PurePosixPath(name)
    if not name or name.startswith("/") or "\\" in name or ".." in p.parts or p.parts[0] == ".git":
        raise EditError(f"The backup holds a file named {name!r}, which cannot go to a repository.", 400)
    return name


# ---------------------------------------------------------------- taking a backup file apart (pure)

def _split_value(v: Any, path: str, out: dict[str, bytes]) -> dict:
    """A JSON value as small files under path; what was written, to put it together again."""
    whole = _pretty(v)
    if isinstance(v, list) and len(v) > ROWS:          # a table: a hundred rows to a file, whatever its size (D1096)
        pass
    elif len(whole) <= SMALL or not isinstance(v, list | dict):
        out[f"{path}.json"] = whole
        return {"t": "file", "path": f"{path}.json"}
    if isinstance(v, list):
        parts = []
        for i in range(0, len(v), ROWS):
            p = f"{path}/{i // ROWS + 1:04d}.json"
            out[p] = _pretty(v[i:i + ROWS])
            parts.append(p)
        return {"t": "list", "parts": parts}
    keys = []
    for i, (k, val) in enumerate(v.items()):
        keys.append([k, _split_value(val, f"{path}/{i + 1:03d}-{_SAFE.sub('_', str(k))[:60] or 'key'}", out)])
    return {"t": "dict", "keys": keys}


def _json_style(b: bytes) -> tuple[Any, str] | None:
    """A member's JSON and how it was written, when writing it again gives the very same bytes; else None."""
    try:
        v = json.loads(b)
    except ValueError:
        return None
    for style in ("compact", "indent2"):
        if _dump(v, style) == b:
            return v, style
    return None


def explode(data: bytes, base: str = "", out: dict[str, bytes] | None = None) -> tuple[dict[str, bytes], dict]:
    """A zip file (a project backup) as small files, and the node that puts it together again (pure)."""
    out = {} if out is None else out
    members = []
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for info in z.infolist():
            if info.is_dir():
                continue
            name = _safe_member(info.filename)
            b = z.read(info)
            here = f"{base}{name}"
            # its time, compression and attributes kept, so the zip is made again byte for byte (the full test of 15 Dec
            # 2026: a zip inside, made again in another second, had other bytes and its backup.json another fingerprint)
            node: dict[str, Any] = {"name": name, "sha": sha(b), "time": list(info.date_time),
                                    "comp": info.compress_type, "attr": info.external_attr}
            if name.endswith(".zip") and zipfile.is_zipfile(io.BytesIO(b)):
                _f, sub = explode(b, f"{here[:-4]}/", out)
                node.update(kind="zip", members=sub["members"])
            elif name.endswith(".json") and (got := _json_style(b)) is not None:
                v, style = got
                node.update(kind="json", style=style, value=_split_value(v, here[:-5], out))
            elif len(b) > PART_BYTES:
                parts = []
                for i in range(0, len(b), PART_BYTES):
                    p = f"{here}.part{i // PART_BYTES + 1:03d}"
                    out[p] = b[i:i + PART_BYTES]
                    parts.append(p)
                node.update(kind="parts", parts=parts)
            else:
                out[here] = b
                node.update(kind="file", path=here)
            members.append(node)
    return out, {"kind": "zip", "members": members}


# ---------------------------------------------------------------- putting it together again (pure)

def _join_value(node: dict, read) -> Any:
    if node["t"] == "file":
        return json.loads(read(node["path"]))
    if node["t"] == "list":
        rows: list = []
        for p in node["parts"]:
            rows.extend(json.loads(read(p)))
        return rows
    return {k: _join_value(n, read) for k, n in node["keys"]}


def implode(node: dict, read) -> bytes:
    """The zip file again from its node and the repository's files (read(path) -> bytes). Every piece is checked against
    the sha it was taken with; a zip inside is made again, with each member's time, compression and attributes as they
    were taken (the same bytes), and the backup.json beside it is told its fingerprint all the same (D968), so the
    restore's own check passes for a tree pushed before those were kept too."""
    built: dict[str, bytes] = {}
    remade: dict[str, str] = {}
    for m in node["members"]:
        k = m["kind"]
        if k == "zip":
            b = implode(m, read)
            remade[m["name"]] = sha(b)
        elif k == "json":
            b = _dump(_join_value(m["value"], read), m["style"])
        elif k == "parts":
            b = b"".join(read(p) for p in m["parts"])
        else:
            b = read(m["path"])
        if k != "zip" and sha(b) != m["sha"]:
            if not (m["name"] == "backup.json" and remade):
                raise EditError(f"{m['name']} in the repository is not as EA Explorer pushed it (changed by hand?): "
                                "nothing was restored.", 409)
        built[m["name"]] = b
    if remade and "backup.json" in built:
        info = json.loads(built["backup.json"])
        if isinstance(info.get("files"), dict):
            info["files"].update({n: s for n, s in remade.items() if n in info["files"]})
            style = next(m["style"] for m in node["members"] if m["name"] == "backup.json")
            built["backup.json"] = _dump(info, style)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for m in node["members"]:
            if "time" in m:                  # as it was taken (trees pushed before 19.5.0 have no time: made now)
                zi = zipfile.ZipInfo(m["name"], date_time=tuple(m["time"]))
                zi.compress_type = int(m.get("comp", zipfile.ZIP_DEFLATED))
                zi.external_attr = int(m.get("attr", 0))
                z.writestr(zi, built[m["name"]])
            else:
                z.writestr(m["name"], built[m["name"]])
    return buf.getvalue()


def readme(project: str, when: str, by: str) -> str:
    """The repository's README.md: what it holds, and how to get the project back (never change it by hand)."""
    return (f"# {project}\n\nAn EA Explorer project, pushed from EA Explorer Lite {__version__} on {when} by {by}.\n\n"
            "Get it back in EA Explorer Lite: Projects › Get a project from GitHub (or the project's GitHub panel, Pull).\n"
            "Change nothing here by hand: every file is checked against `eax-project.json` when it comes back.\n\n"
            "- `project/`: the project's rows, a hundred to a file\n- `models/`: the models it works on\n"
            "- `documents/`: its documents' files\n")


def tree_for(data: bytes, info: dict, by: str) -> tuple[dict[str, bytes], dict]:
    """Every file the repository should hold for this backup file, and its manifest (pure)."""
    files, node = explode(data)
    when = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    project = info.get("project") or {}
    manifest = {"format": FORMAT, "version": __version__, "pushed": when, "by": by, "project": project,
                "counts": info.get("counts") or {}, "rows_per_file": ROWS, "root": node}
    files[MANIFEST] = _pretty(manifest)
    files["README.md"] = readme(project.get("name") or "EA Explorer project", when, by).encode()
    files[".gitattributes"] = b"* -text\n"                   # every file kept byte for byte on every computer
    return files, manifest


def from_tree(read) -> tuple[bytes, dict]:
    """The project backup file again from a repository's files (read(path) -> bytes), and its manifest (pure)."""
    try:
        manifest = json.loads(read(MANIFEST))
    except (FileNotFoundError, KeyError, ValueError) as exc:
        raise EditError(f"That repository holds no EA Explorer project ({MANIFEST} is missing or unreadable).", 404) from exc
    if manifest.get("format") != FORMAT:
        raise EditError(f"{MANIFEST} says {manifest.get('format')!r}: this EA Explorer reads {FORMAT}.", 409)
    return implode(manifest["root"], read), manifest


# ---------------------------------------------------------------- git

def _clone(repo_url: str, branch: str, username: str, token: str, porcelain):
    """The repository's branch in a new folder; an empty repository (a new one on GitHub) or a branch not there yet
    gives an empty one on that branch."""
    work = Path(tempfile.mkdtemp(prefix="eax-gitproject-"))
    branch = branch or "main"
    try:
        try:
            repo = porcelain.clone(repo_url, str(work), username=username or None, password=token or None,
                                   branch=branch.encode(), depth=1, errstream=io.BytesIO())
        except Exception:  # noqa: BLE001 - an empty repository, or no such branch yet: cloned as it is
            shutil.rmtree(work, ignore_errors=True)
            work.mkdir()
            repo = porcelain.clone(repo_url, str(work), username=username or None, password=token or None,
                                   errstream=io.BytesIO())
            repo.refs.set_symbolic_ref(b"HEAD", f"refs/heads/{branch}".encode())
    except Exception as exc:  # noqa: BLE001 - refused, not found
        shutil.rmtree(work, ignore_errors=True)
        raise EditError(f"The repository could not be read: {_plain(exc)}", 502) from exc
    return repo, work


def push(data: bytes, info: dict, repo_url: str, branch: str, username: str, token: str, by: str,
         message: str = "", porcelain=None) -> dict:
    """The project's backup file, taken apart, committed on top of the branch and pushed; the token is never kept."""
    if porcelain is None:
        from dulwich import porcelain
    _check(repo_url)
    branch = branch or "main"
    files, manifest = tree_for(data, info, by)
    repo, work = _clone(repo_url, branch, username, token, porcelain)
    try:
        tracked = {p.decode() for p in repo.open_index()}
        for f in work.rglob("*"):
            if f.is_file() and ".git" not in f.relative_to(work).parts:
                f.unlink()
        for path, b in files.items():
            target = work / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b)
        gone = sorted(tracked - set(files))
        if gone:
            porcelain.remove(repo, paths=[str(work / p) for p in gone], cached=True)
        porcelain.add(repo, paths=[str(work / p) for p in sorted(files)])
        index_tree = repo.open_index().commit(repo.object_store)
        try:
            head_tree = repo[repo.head()].tree
        except KeyError:
            head_tree = None
        name = (info.get("project") or {}).get("name") or "the project"
        if head_tree == index_tree:
            return {"pushed": False, "message": f"Nothing changed in {name} since its last push.", "repository": repo_url,
                    "branch": branch, "files": len(files)}
        who = f"{by} <{re.sub(r'[^A-Za-z0-9._-]', '', by) or 'eax'}@ea-explorer>".encode()
        words = (message or "").strip()[:200] or f"{name}: pushed from EA Explorer Lite"
        commit = porcelain.commit(repo, message=words.encode(), author=who, committer=who)
        try:
            porcelain.push(repo, repo_url, branch.encode(), username=username or None, password=token or None,
                           errstream=io.BytesIO())
        except Exception as exc:  # noqa: BLE001
            raise EditError(f"The git server refused the push: {_plain(exc)}", 502) from exc
        return {"pushed": True, "commit": commit.decode() if isinstance(commit, bytes) else str(commit),
                "message": f"{name} pushed: {len(files)} files, {len(gone)} removed.", "repository": repo_url,
                "branch": branch, "files": len(files)}
    finally:
        shutil.rmtree(work, ignore_errors=True)


def pull(repo_url: str, branch: str, username: str, token: str, porcelain=None) -> tuple[bytes, dict]:
    """The project's backup file put together again from the branch's newest commit, and its manifest."""
    if porcelain is None:
        from dulwich import porcelain
    _check(repo_url)
    _repo, work = _clone(repo_url, branch or "main", username, token, porcelain)
    try:
        def read(path: str) -> bytes:
            p = (work / path).resolve()
            if work.resolve() not in p.parents or not p.is_file():
                raise EditError(f"{path} is missing from the repository: nothing was restored.", 409)
            return p.read_bytes()
        return from_tree(read)
    finally:
        shutil.rmtree(work, ignore_errors=True)


# ---------------------------------------------------------------- the project's repository details (not secret)

def details(conn, project_guid: str) -> dict:
    """A project's repository as kept on this installation: address, branch, last push and pull (no secret)."""
    v = conn.execute(text("SELECT value FROM core.settings WHERE key = :k"), {"k": SETTING}).scalar() or {}
    return dict((v if isinstance(v, dict) else {}).get(project_guid) or {})


def save(conn, project_guid: str, changes: dict) -> dict:
    """Keeps changes to a project's repository details in core.settings (lite_git) and returns them, whole."""
    v = conn.execute(text("SELECT value FROM core.settings WHERE key = :k"), {"k": SETTING}).scalar() or {}
    v = dict(v) if isinstance(v, dict) else {}
    mine = {**(v.get(project_guid) or {}), **changes}
    v[project_guid] = mine
    conn.execute(text("""INSERT INTO core.settings (key, value, name) VALUES (:k, CAST(:v AS jsonb), 'Projects on GitHub (Lite)')
                         ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value, modified_at = now(),
                             modified_by = core.current_actor(), row_version = core.settings.row_version + 1"""),
                 {"k": SETTING, "v": json.dumps(v)})
    return mine


def checked_details(data: dict) -> dict:
    """The repository's address and branch as typed, checked (pure): no token or user name kept in them."""
    url = str(data.get("repo") or "").strip()
    branch = str(data.get("branch") or "main").strip() or "main"
    _check(url)
    if "@" in url.split("/")[2]:
        raise EditError("Leave the user name and token out of the address: they are asked for at each push.", 400)
    if not re.match(r"^[A-Za-z0-9._/-]{1,100}$", branch) or ".." in branch:
        raise EditError("Not a branch name.", 400)
    return {"repo": url, "branch": branch}
