"""The starter packs in industry-packs/ brought up to date from the owner's folder (D1299; owner, 27 Dec 2026, 14:16:
"Please update all industry packs with latest versions, override them"), on his laptop:

    python tools/industry_packs_books.py [<the folder: Enterprise_Architecture\\Industry Specific Guidance>]

For each starter pack: its book (the learner guide) and its worked example's workbook copied over what the pack has,
whatever is there (the books, about 6 MB each, are too big for Claude's link to the laptop, so this runs there). When a
pack's book or workbook changed, its version goes up (1.0.0 -> 1.0.1), and a changed workbook makes its reference model
again (tools/industry_pack_model.py, the model's version the pack's). Then the index (tools/industry_packs_index.py):
each pack.json's sizes and SHA-256, and index.json. A file marked not for AI use is never copied (D547). Prints what
changed; exit 1 when a source file is missing or marked.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKS = ROOT / "industry-packs"
SOURCE = Path.home() / "Enterprise_Architecture" / "Industry Specific Guidance"

# id, industry, the model file's stem, company, the book (in the source; kept in the pack without commas), the workbook
STARTERS = [
    ("electricity-starter-pack", "Electricity", "Electricity", "Alstroom Energy",
     "Electricity starter pack/01 Learner guide/Electricity - a starter pack for enterprise architects.pdf",
     "Electricity starter pack/05 Worked example - Alstroom Energy/Electricity_TOGAF_Metamodel.xlsx"),
    ("manufacturing-starter-pack", "Manufacturing", "Manufacturing", "Kestrel Industrial Group",
     "Manufacturing starter pack/Manufacturing starter pack/01 Learner guide/Manufacturing - a starter pack for enterprise architects.pdf",
     "Manufacturing starter pack/Manufacturing starter pack/05 Worked example - Kestrel Industrial Group/Manufacturing_TOGAF_Metamodel.xlsx"),
    ("mining-and-resources-starter-pack", "Mining and Resources", "Mining and Resources", "Thabazibo Mining Group",
     "Mining and Resources starter pack/01 Learner guide/Mining and Resources - a starter pack for enterprise architects.pdf",
     "Mining and Resources starter pack/05 Worked example - Thabazibo Mining Group/Mining_TOGAF_Metamodel.xlsx"),
    ("oil-gas-and-liquid-fuels-starter-pack", "Oil, Gas and Liquid Fuels", "Oil Gas and Liquid Fuels", "Soutrivier Fuels Group",
     "Oil Gas and Liquid Fuels starter pack/01 Learner guide/Oil, Gas and Liquid Fuels - a starter pack for enterprise architects.pdf",
     "Oil Gas and Liquid Fuels starter pack/05 Worked example - Soutrivier Fuels Group/OilGas_TOGAF_Metamodel.xlsx"),
    ("retail-starter-pack", "Retail", "Retail", "Halverson Stores Group",
     "Retail starter pack/Retail starter pack/01 Learner guide/Retail - a starter pack for enterprise architects.pdf",
     "Retail starter pack/Retail starter pack/05 Worked example - Halverson Stores Group/Retail_TOGAF_Metamodel.xlsx"),
    ("telecommunications-starter-pack", "Telecommunications", "Telecommunications", "Northwind Telecom",
     "Telecommunications starter pack/01 Learner guide/Telecommunications - a starter pack for enterprise architects.pdf",
     "Telecommunications starter pack/05 Worked example - Northwind Telecom/Telecommunications_TOGAF_Metamodel.xlsx"),
    ("logistics-starter-pack", "Logistics", "Logistics", "Sandkruin Logistics Group",
     "Logistics starter pack/01 Learner guide/Logistics - a starter pack for enterprise architects.pdf",
     "Logistics starter pack/05 Worked example - Sandkruin Logistics Group/Logistics_TOGAF_Metamodel.xlsx"),
    ("public-sector-starter-pack", "Public Sector", "Public Sector", "Nolwandle Metropolitan Municipality",
     "Public Sector starter pack/01 Learner guide/Public Sector - a starter pack for enterprise architects.pdf",
     "Public Sector starter pack/05 Worked example - Nolwandle Metropolitan Municipality/Municipal_TOGAF_Metamodel.xlsx"),
    ("healthcare-starter-pack", "Healthcare", "Healthcare", "Ravensmere Health Network",
     "Health Care/01 Learner guide/Healthcare - a starter pack for enterprise architects.pdf",
     "Health Care/05 Worked example - Ravensmere Health Network/Healthcare_TOGAF_Metamodel.xlsx"),
    ("pharmaceuticals-starter-pack", "Pharmaceuticals", "Pharmaceuticals", "Calderon Therapeutics",
     "Pharma/Pharmaceuticals starter pack/Pharmaceuticals starter pack/01 Learner guide/Pharmaceuticals - a starter pack for enterprise architects.pdf",
     "Pharma/Pharmaceuticals starter pack/Pharmaceuticals starter pack/05 Worked example - Calderon Therapeutics/Pharmaceuticals_TOGAF_Metamodel.xlsx"),
    # the finance function, cross-industry (owner, 27 Dec 2026, 21:17: "added a new industry pack on finance"; D1316)
    ("finance-starter-pack", "Finance", "Finance", "Mispelhoek Industrial Holdings",
     "Finance starter pack/01 Learner guide/Finance - a starter pack for enterprise architects.pdf",
     "Finance starter pack/05 Worked example - Mispelhoek Industrial Holdings/Finance_TOGAF_Metamodel.xlsx"),
    ("hr-starter-pack", "HR", "HR", "Soetdoring Group",
     "HR starter pack/01 Learner guide/HR - a starter pack for enterprise architects.pdf",
     "HR starter pack/05 Worked example - Soetdoring Group/HR_TOGAF_Metamodel.xlsx"),
]


def _tool(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else ""


def bump(version: str) -> str:
    """1.0.0 -> 1.0.1."""
    a, b, c = (int(x) for x in version.split("."))
    return f"{a}.{b}.{c + 1}"


def marked(p: Path) -> bool:
    """A file marked not for AI use or automated processing (D547)."""
    sys.path.insert(0, str(ROOT))
    from eaxcli.packs import AI_MARK, first_page_text
    return bool(AI_MARK.search(first_page_text(p.name, p.read_bytes())))


def update(source: Path = SOURCE, packs: Path = PACKS, say=print, make_model=None) -> tuple[list[str], list[str]]:
    """Every starter pack from source; (what changed, what went wrong)."""
    changed: list[str] = []
    wrong: list[str] = []
    for pid, industry, stem, company, book, workbook in STARTERS:
        folder = packs / pid
        manifest_p = folder / "pack.json"
        if not manifest_p.is_file():
            wrong.append(f"{pid}: no pack.json in {folder}")
            continue
        manifest = json.loads(manifest_p.read_text(encoding="utf-8"))
        files = folder / "files"
        pack_book = files / Path(book).name.replace(",", "")          # a pack file's path holds no comma (D1270)
        pack_wb = files / Path(workbook).name
        src_book, src_wb = source / book, source / workbook
        missing = [str(p) for p in (src_book, src_wb) if not p.is_file()]
        if missing:
            wrong.append(f"{pid}: not found: {', '.join(missing)}")
            continue
        bad = [p.name for p in (src_book, src_wb) if marked(p)]
        if bad:
            wrong.append(f"{pid}: marked not for AI use, not copied: {', '.join(bad)}")
            continue
        book_new, wb_new = _sha(src_book) != _sha(pack_book), _sha(src_wb) != _sha(pack_wb)
        shutil.copyfile(src_book, pack_book)                           # over what is there, whatever it is
        shutil.copyfile(src_wb, pack_wb)
        if not (book_new or wb_new):
            say(f"  {pid}: the same as the folder")
            continue
        # a pack never yet indexed (no SHA-256 yet) keeps its first version
        first = not any(f.get("sha256") for f in manifest["files"] if f["kind"] in ("book", "metamodel"))
        if not first:
            manifest["version"] = bump(manifest["version"])
            manifest_p.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        if wb_new or first:
            (make_model or _make_model)(pack_wb, files / f"{stem} reference model.zip", industry, company, manifest["version"])
        what = " and ".join(x for x, y in (("its book", book_new), ("its workbook (and its model)", wb_new)) if y)
        changed.append(f"{pid} {manifest['version']}: {what}")
        say(f"  {pid}: {what} changed: version {manifest['version']}")
    return changed, wrong


def _make_model(workbook: Path, out: Path, industry: str, company: str, version: str) -> None:
    rc = _tool("industry_pack_model").main([str(workbook), str(out), "--industry", industry, "--company", company,
                                           "--version", version])
    if rc:
        raise RuntimeError(f"the reference model of {industry} was not made")


def main(argv: list[str]) -> int:
    """Run by the laptop script (work\\update-industry-packs.ps1)."""
    source = Path(argv[0]) if argv else SOURCE
    print(f"The starter packs from {source}:")
    changed, wrong = update(source)
    for w in wrong:
        print(f"  ERROR {w}")
    if wrong:
        return 1
    rc = _tool("industry_packs_index").main([])
    if rc:
        return rc
    print(f"{len(changed)} pack(s) changed" + (": " + "; ".join(changed) if changed else ""))
    return _tool("industry_packs_index").main(["--check"])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
