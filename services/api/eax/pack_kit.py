"""Making an industry pack of your own (D1273; owner, 23 Dec 2026: "There should be a whole new menu for industry
experts ... There should be sample templates for users to download and create. Once done it syncs up to github and the
model can be used by others"; 24 Dec 2026, 11:35: "If having this as a studio is difficult, just ask them a folder
location where a template will be setup and they can manage git themselves"; "Let them manage it with there own git
client, we just get them started").

An expert gives a folder; EA Explorer sets up a pack repository in it, ready for their own Git (GitHub, GitLab, Azure
DevOps: any host that serves raw files), with one pack started and a guide. They add their files, then build: the
sizes, the SHA-256 and index.json written, and every check an installation makes run first, so what they push is what
others can read with Model library > Industry packs from GitHub > Check for packs (D1118, D1119, D1123).

    python -m eax.pack_kit start /pack --name "Water utilities" --industry "Water" [--id water] [--company "..."]
                                       [--publisher "..."]
    python -m eax.pack_kit build /pack [--check]        --check: only say what is wrong or out of date, write nothing

Run by `eax packs start <folder> ...` and `eax packs build <folder>` in a short-lived setup container with the folder
mounted at /pack (the same image as the API, so the same checks). Plain lines out; 0 when all is well.

What can be abused here: a path that leaves the pack, a file too large, too many files, content marked not for AI use,
a model package that is not one or that takes a built-in reference model's name, a pack.json that is not what
installations accept: each refused with its reason before anything is pushed (installations check all of it again,
D1118). Nothing is sent anywhere: the expert pushes with their own Git client and their own credentials, which EA
Explorer never sees. start never overwrites: a pack folder that is already there is refused.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

from . import __version__ as VERSION_NOW

ABOUT_INDEX = ("The industry packs in this repository, for EA Explorer installations to read (D1118). Written by eax packs "
               "build: never by hand.")
GITATTRIBUTES = "# every file kept byte for byte: installations check each file's size and SHA-256 (D1118)\n* -text\n"


def _dump(obj) -> str:
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


def pack_id(name: str) -> str:
    """'Water utilities' -> 'water-utilities' (small letters, digits and hyphens, starting with a letter)."""
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    s = re.sub(r"^[^a-z]+", "", s)[:41].strip("-")
    return s or "my-pack"


def _readme(name: str, industry: str, company: str, publisher: str) -> str:
    who = f"{company}, an invented company" if company else "a worked example of your own"
    return f"""# {name}: read me first

The {industry.lower()} industry pack for EA Explorer{f', by {publisher}' if publisher else ''}.

## What is in it
- This read me.
- (Add) the book: the guide to the industry for enterprise architects.
- (Add) the workbook: the exercises.
- (Add) the reference model: a model package (.zip) made with EA Explorer's Download a model, from {who}.
- (Add) templates, slide decks and example views.

## How to use it
In EA Explorer: Model library > Industry packs from GitHub > add this repository as a source > Check for packs. The
reference model is installed read-only: copy it to start a model of your own.
"""


GUIDE = """# Making an industry pack for EA Explorer

This folder is a pack repository: put it under Git with your own client and push it to any host that serves raw files
(GitHub, GitLab, Azure DevOps, a company server). EA Explorer never sees your credentials.

## The layout
    index.json                 the packs in this repository (written by eax packs build)
    .gitattributes             keeps every file byte for byte (installations check sizes and SHA-256)
    <pack id>/pack.json        the pack: id, name, industry, version, about, publisher, files
    <pack id>/files/...        its files

## Each file in pack.json
    {"path": "files/<name>", "kind": "<kind>", "title": "<what people see>"}
The kinds: readme, book, workbook, metamodel, metamodel_template, template, powerpoint, example_views, and model (a model
package, .zip or .xlsx). size and sha256 are written by eax packs build: leave them out.

## The reference model
Build it in EA Explorer (import your workbook, or model it on the screens), then Download the model (.zip) and put the
zip in files/ with kind "model". Name it "<Industry> reference model (<Company>)": it must not take the name of a
reference model EA Explorer already has.

## Rules every pack keeps (checked by eax packs build, and again by every installation)
- Paths: letters, digits, spaces, dots, hyphens and underscores; no commas; nothing outside the pack's folder.
- At most 200 files, 60 MB a file, 500 MB a pack.
- Nothing marked "not for AI use" (checked on its first page): such a file is never loaded.
- Only what you have the right to publish: never another party's copyright (The Open Group's TOGAF templates included).
- The version is three numbers (1.0.0) and goes up with every change you push, so installations see the new one.

## The steps
1. Add your files to <pack id>/files/ and list each in pack.json.
2. Run: eax packs build "<this folder>"  (it writes the sizes, the SHA-256 and index.json, and runs every check).
3. Commit and push with your own Git client.
4. In EA Explorer: Model library > Industry packs from GitHub > add the repository > Check for packs.
"""


def kit(root: Path, *, name: str, industry: str, pid: str = "", company: str = "", publisher: str = "") -> list[Path]:
    """A pack repository set up in root with one pack started; the files written. Never overwrites a pack folder."""
    from .metamodel_edit import EditError
    pid = pid or pack_id(name)
    if not re.fullmatch(r"[a-z][a-z0-9-]{1,40}", pid):
        raise EditError(f"The pack's id {pid!r}: small letters, digits and hyphens, 2 to 41, starting with a letter.", 422)
    if not name.strip() or not industry.strip():
        raise EditError("Give the pack a name and its industry.", 422)
    if (root / pid).exists():
        raise EditError(f"{root / pid} is already there: nothing changed. Choose another --id or folder.", 409)
    root.mkdir(parents=True, exist_ok=True)
    made: list[Path] = []

    def put(path: Path, text: str, *, keep: bool) -> None:
        if keep and path.exists():
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))            # LF: kept byte for byte by Git (.gitattributes)
        made.append(path)

    put(root / ".gitattributes", GITATTRIBUTES, keep=True)
    put(root / "HOW-TO-MAKE-A-PACK.md", GUIDE, keep=True)
    put(root / "README.md", "# Industry packs for EA Explorer\n\nSee HOW-TO-MAKE-A-PACK.md. Each folder with a pack.json "
        "is one pack; index.json lists them.\n", keep=True)
    put(root / pid / "files" / "read-me-first.md", _readme(name.strip(), industry.strip(), company.strip(), publisher.strip()),
        keep=False)
    manifest = {"id": pid, "name": name.strip(), "industry": industry.strip(), "version": "1.0.0",
                "about": f"The {industry.strip().lower()} industry pack.", "publisher": publisher.strip(),
                "needs_ea_explorer": VERSION_NOW,
                "files": [{"path": "files/read-me-first.md", "kind": "readme", "title": "Read me first"}]}
    put(root / pid / "pack.json", _dump(manifest), keep=False)
    for p, text in index(root).items():
        put(p, text, keep=False)
    return made


def index(root: Path) -> dict[Path, str]:
    """Every file build writes, with what it should hold: each pack.json with its files' sizes and SHA-256, and
    index.json (as tools/industry_packs_index.py does for the main repository's packs)."""
    out: dict[Path, str] = {}
    packs = []
    for folder in sorted(p for p in root.iterdir() if p.is_dir() and (p / "pack.json").is_file()):
        try:
            m = json.loads((folder / "pack.json").read_text(encoding="utf-8"))
        except ValueError:
            continue                                      # problems() says so
        for f in m.get("files") or []:
            p = folder / str(f.get("path") or "")
            if isinstance(f, dict) and p.is_file() and p.resolve().is_relative_to(folder.resolve()):
                data = p.read_bytes()
                f["size"] = len(data)
                f["sha256"] = hashlib.sha256(data).hexdigest()
        out[folder / "pack.json"] = _dump(m)
        packs.append({"id": m.get("id"), "folder": folder.name, "name": m.get("name"), "version": m.get("version")})
    out[root / "index.json"] = _dump({"_about": ABOUT_INDEX, "packs": packs})
    return out


def builtin_model_names() -> set[str]:
    """The reference models' names EA Explorer has of its own (seed.industries, the insurance reference model): a pack's
    model may not take one."""
    from .seed import industries
    names = {industries.model_name(m[0]).strip().lower() for m in industries.MODELS}
    return names | {"insurance reference model"}


def problems(root: Path) -> list[str]:
    """What is wrong in the pack repository, each with its pack and reason; empty when every pack is right."""
    from . import industry_packs, model_ops, pack_sources
    from .metamodel_edit import EditError
    out: list[str] = []
    if not (root / ".gitattributes").is_file():
        out.append(".gitattributes is missing: Git may change the files and installations would refuse them (eax packs "
                   "start writes it).")
    folders = sorted(p for p in root.iterdir() if p.is_dir() and (p / "pack.json").is_file())
    if not folders:
        out.append(f"No pack here: a pack is a folder with a pack.json (eax packs start \"{root}\" --name ... --industry ...).")
    builtin = builtin_model_names()
    for folder in folders:
        try:
            m = json.loads((folder / "pack.json").read_text(encoding="utf-8"))
        except ValueError as exc:
            out.append(f"{folder.name}: pack.json is not JSON ({exc}).")
            continue
        try:
            files = pack_sources.check_manifest({**m, "files": [{**f, "size": f.get("size") or 1, "sha256": f.get("sha256") or "0" * 64}
                                                               for f in m.get("files") or [] if isinstance(f, dict)]},
                                                folder.name)["files"]
        except EditError as exc:
            said = str(exc)
            out.append(said if said.startswith(f"{folder.name}: ") else f"{folder.name}: {said}")
            continue
        total = 0
        for f in files:
            p = folder / f["path"]
            if "," in f["path"]:
                out.append(f"{folder.name}: {f['path']}: no comma in a path.")
            if not p.is_file():
                out.append(f"{folder.name}: {f['path']} is listed in pack.json but not there.")
                continue
            if not p.resolve().is_relative_to(folder.resolve()):
                out.append(f"{folder.name}: {f['path']} is outside the pack.")
                continue
            data = p.read_bytes()
            total += len(data)
            if len(data) > pack_sources.MAX_FILE:
                out.append(f"{folder.name}: {f['path']} is {len(data) // 2**20} MB; at most {pack_sources.MAX_FILE // 2**20} MB a file.")
                continue
            if industry_packs.restricted(p.name, data):
                out.append(f"{folder.name}: {f['path']} is marked not for AI use: no installation would load it. Leave it out.")
            if f["kind"] == pack_sources.MODEL:
                try:
                    pkg = model_ops.read_package(data, p.name)
                    mname = str((pkg.get("manifest") or {}).get("model", {}).get("name") or "").strip()
                    if mname.lower() in builtin:
                        out.append(f"{folder.name}: the model's name {mname!r} is a reference model EA Explorer already has: "
                                   "name it \"<Industry> reference model (<Company>)\".")
                except Exception as exc:  # noqa: BLE001 - whatever is wrong with it, it is not a model package
                    out.append(f"{folder.name}: {f['path']} is not a model package EA Explorer can read ({str(exc)[:200]}).")
        if total > pack_sources.MAX_PACK:
            out.append(f"{folder.name}: {total // 2**20} MB in all; at most {pack_sources.MAX_PACK // 2**20} MB a pack.")
    return out


def build(root: Path, write: bool = True) -> tuple[list[Path], list[str]]:
    """(the files written or out of date, the problems): the index brought up to date, then every check."""
    stale = [p for p, want in index(root).items() if not p.is_file() or p.read_text(encoding="utf-8") != want]
    if write:
        for p, want in index(root).items():
            if p in stale:
                p.write_bytes(want.encode("utf-8"))
    return stale, problems(root)


def main(argv: list[str]) -> int:
    """python -m eax.pack_kit start|build: plain lines; 0 when all is well."""
    from .metamodel_edit import EditError
    p = argparse.ArgumentParser(prog="eax packs", description="Make an industry pack of your own (D1273).")
    sub = p.add_subparsers(dest="action", required=True)
    s = sub.add_parser("start")
    s.add_argument("folder")
    s.add_argument("--name", required=True)
    s.add_argument("--industry", required=True)
    s.add_argument("--id", default="")
    s.add_argument("--company", default="")
    s.add_argument("--publisher", default="")
    b = sub.add_parser("build")
    b.add_argument("folder")
    b.add_argument("--check", action="store_true")
    a = p.parse_args(argv)
    root = Path(a.folder)
    if a.action == "start":
        try:
            made = kit(root, name=a.name, industry=a.industry, pid=a.id, company=a.company, publisher=a.publisher)
        except EditError as exc:
            print(f"Not started: {exc}")
            return 1
        for f in made:
            print(f"  written: {f.relative_to(root)}")
        print(f"Pack started. Add its files to {pack_id(a.name) if not a.id else a.id}/files, list them in its pack.json, "
              "then eax packs build. HOW-TO-MAKE-A-PACK.md says the rest.")
        return 0
    if not root.is_dir():
        print(f"No folder {root}.")
        return 1
    stale, wrong = build(root, write=not a.check)
    for f in stale:
        print(f"  {'out of date' if a.check else 'written'}: {f.relative_to(root)}")
    for w in wrong:
        print(f"  PROBLEM: {w}")
    if wrong:
        print(f"{len(wrong)} problem(s): put them right, then eax packs build again. Do not push until there are none.")
        return 1
    if a.check and stale:
        print("Out of date: eax packs build (without --check) writes them.")
        return 1
    print("Every pack is right and the index is up to date: commit and push with your own Git client.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
