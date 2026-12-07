"""The industry packs' index (D1118): run after adding or changing a pack in industry-packs/, before committing.

  python tools/industry_packs_index.py            writes each pack.json's file sizes and SHA-256 and industry-packs/index.json
  python tools/industry_packs_index.py --check    says what is out of date and fails (the tests run this)

Each pack is a subfolder of industry-packs/ named by its id, with its pack.json (id, name, industry, version, about,
publisher, needs_ea_explorer, files [{path, kind, title}]) and its files. Installations read index.json, then each
pack.json, then the files, from GitHub (raw.githubusercontent.com), and check each file's size and SHA-256 against
pack.json: so both must be written by this tool from the files as they are committed (industry-packs/.gitattributes
keeps git from changing them).
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKS = ROOT / "industry-packs"


def _dump(obj) -> str:
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


def made(root: Path = PACKS) -> dict[Path, str]:
    """Every file this tool writes, with what it should hold."""
    out: dict[Path, str] = {}
    packs = []
    for folder in sorted(p for p in root.iterdir() if p.is_dir() and (p / "pack.json").is_file()):
        m = json.loads((folder / "pack.json").read_text(encoding="utf-8"))
        for f in m.get("files") or []:
            data = (folder / f["path"]).read_bytes()
            f["size"] = len(data)
            f["sha256"] = hashlib.sha256(data).hexdigest()
        out[folder / "pack.json"] = _dump(m)
        packs.append({"id": m.get("id"), "folder": folder.name, "name": m.get("name"), "version": m.get("version")})
    out[root / "index.json"] = _dump({"_about": "The industry packs in this folder, for EA Explorer installations to read "
                                                "(D1118). Written by python tools/industry_packs_index.py: never by hand.",
                                      "packs": packs})
    return out


def main(argv: list[str]) -> int:
    """Writes what is out of date (0), or with --check only says what is and fails (1)."""
    stale = [p for p, want in made().items() if not p.is_file() or p.read_text(encoding="utf-8") != want]
    if "--check" in argv:
        for p in stale:
            print(f"industry packs: {p.relative_to(ROOT)} is out of date: python tools/industry_packs_index.py")
        return 1 if stale else 0
    for p, want in made().items():
        if p in stale:
            p.write_bytes(want.encode("utf-8"))           # LF, as GitHub keeps it (.gitattributes: -text)
            print(f"industry packs: {p.relative_to(ROOT)} written")
    print(f"industry packs: {len(made()) - 1} pack(s) in the index")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
