"""An industry pack's reference model as a model package (D1265): the worked example's workbook in, an EA Explorer model
package (eax-package/1, the .zip Download a model makes) out, ready to go in a pack's files/ as its kind "model" file
(D1119). So a new industry is a folder and a push, with no release (D1118, D1123).

    python tools/industry_pack_model.py <Industry>_TOGAF_Metamodel.xlsx <out.zip> --industry Electricity
                                        --company "Alstroom Energy" --version 1.0.0 [--about "..."]

What is read is what tools/build_industry_models.py reads (its build()): capabilities with their levels and parents,
value streams, business services, processes, functions, products, business objects, the starter application landscape
and its services, technology services, actors and roles, and the relationships between them, on ArchiMate 4.

The package's metamodel is the part of EA Explorer's ArchiMate 4 metamodel (seed/archimate4.py) the model uses: those
entity types (names, domains, aspects, ID prefixes), the relationship types and the allowed relationships the content
has, and the attributes it carries. It does not match an installation's whole ArchiMate 4 metamodel, so installing the
pack puts the model under Root with its metamodel a root of its own (D1119, D1136), as the sample pack's model is.

The zip is the same bytes every time for the same workbook and arguments (fixed dates, sorted names), so the pack's
SHA-256 changes only when the content does. Keys are "<industry code>:<the pack's own ID>": the guids are made from them,
so an update of the pack keeps each element's identity.
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import io
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXED = (2026, 1, 1, 0, 0, 0)          # every member's date: the same bytes every time
README = ("EA Explorer model package (eax-package/1). manifest.json says what it is and what it is built on; metamodel.json "
          "is the metamodel (eax-metamodel/1); entities/<TypeCode>.csv hold the entities of each type (key, display_id, "
          "name, description, parent, status, then one column per attribute code); relationships.csv the relationships "
          "(key, type, source, target, name, description, status).\n")


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def archimate4():
    """The ArchiMate 4 seed module (its types and relationships), loaded from the code without the API's packages."""
    return _load("eax_archimate4", ROOT / "services/api/eax/seed/archimate4.py")


def builder():
    """tools/build_industry_models.py loaded as a module: the same builder the other industry models are made with."""
    return _load("build_industry_models", ROOT / "tools/build_industry_models.py")


def code_of(industry: str) -> str:
    """'Electricity' -> 'electricity'; 'Minerals and Mining' -> 'minerals-and-mining'."""
    return re.sub(r"[^a-z0-9]+", "-", industry.lower()).strip("-")


def _dtype(t: str) -> str:
    """archimate4's data type names as the metamodel document's codes (core.data_types)."""
    return {"Text": "text", "LongText": "long_text", "Integer": "integer", "Decimal": "decimal", "Currency": "currency",
            "Percent": "percent", "Date": "date", "Boolean": "boolean", "List": "list", "URL": "url", "Email": "email",
            "EntityRef": "entity_ref"}[t]


def metamodel(ents: list, rels: list, industry: str, version: str) -> dict:
    """The part of the ArchiMate 4 metamodel the content uses (eax-metamodel/1)."""
    a4 = archimate4()
    used_types = sorted({e[1] for e in ents})
    kinds = {e[0]: e[1] for e in ents}
    used_rels = sorted({r[1] for r in rels})
    allowed = sorted({(kinds[r[0]], r[1], kinds[r[2]]) for r in rels})
    used_attrs = sorted({k for e in ents for k in e[5]})
    types = {t[0]: t for t in a4.ENTITY_TYPES}
    missing = [t for t in used_types if t not in types]
    if missing:
        raise ValueError(f"not ArchiMate 4 entity types: {', '.join(missing)}")
    attrs = {a[0]: a for a in a4.ATTRS}
    lists = sorted({attrs[c][3] for c in used_attrs if attrs[c][3]})
    domains = sorted({types[t][2] for t in used_types}, key=list(a4.DOMAIN_COLOURS).index)
    rel_types = {r[0]: r for r in a4.REL_TYPES}
    name = f"{industry} reference metamodel"
    return {
        "format": "eax-metamodel/1", "name": name, "framework": "ArchiMate 4", "version": version,
        "domains": [{"code": d.replace(" & ", "_").replace(" ", "_"), "name": d, "colour": a4.DOMAIN_COLOURS[d],
                     "description": f"ArchiMate 4: the {d} elements"} for d in domains],
        "pick_lists": [{"code": c, "name": re.sub(r"(?<!^)(?=[A-Z])", " ", c), "description": "",
                        "values": list(a4.LISTS[c])} for c in lists],
        "attributes": [{"code": c, "name": attrs[c][1], "data_type": _dtype(attrs[c][2]),
                        **({"pick_list": attrs[c][3]} if attrs[c][3] else {}), "description": attrs[c][5]}
                       for c in used_attrs],
        "entity_types": [{"code": t, "name": types[t][1], "domain": types[t][2].replace(" & ", "_").replace(" ", "_"),
                          "aspect": types[t][3], "id_prefix": types[t][4], "description": f"ArchiMate 4 {types[t][1]}",
                          "attributes": [{"attribute": c} for c in used_attrs if any(e[1] == t and c in e[5] for e in ents)]}
                         for t in used_types],
        "relationship_types": [{"code": r, "name": rel_types[r][1], "verb": rel_types[r][1], "category": rel_types[r][2],
                                "directed": rel_types[r][3] == "Y", "description": rel_types[r][4], "attributes": []}
                               for r in used_rels],
        "allowed": [{"source": s, "relationship": r, "target": t} for s, r, t in allowed],
        "rules": [],
    }


def _csv(rows: list[dict], cols: list[str]) -> bytes:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\r\n")
    w.writeheader()
    for r in rows:
        w.writerow({c: r.get(c, "") for c in cols})
    return ("\ufeff" + buf.getvalue()).encode("utf-8")


def package(ents: list, rels: list, *, industry: str, company: str, version: str, about: str = "") -> bytes:
    """The model package's bytes."""
    code = code_of(industry)
    spec = metamodel(ents, rels, industry, version)
    key = lambda k: f"{code}:{k}"  # noqa: E731
    model_name = f"{industry} reference model"
    manifest = {"format": "eax-package/1",
                "model": {"name": model_name, "kind": "reference", "industry": industry, "version": version,
                          "framework": "ArchiMate 4",
                          "description": about or (f"Industry reference model for the {industry.lower()} industry, from the "
                                                   f"{industry} starter pack's worked example ({company}, an invented "
                                                   "company), on ArchiMate 4. Read-only: copy it to start a model.")},
                "built_on": {"name": spec["name"], "version": version},
                "exported_at": "2026-01-01"}
    files: dict[str, bytes] = {"README.txt": README.encode("utf-8"),
                               "manifest.json": (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8"),
                               "metamodel.json": (json.dumps(spec, indent=2, ensure_ascii=False) + "\n").encode("utf-8")}
    for t in sorted({e[1] for e in ents}):
        attrs = [a["attribute"] for a in next(x for x in spec["entity_types"] if x["code"] == t)["attributes"]]
        rows = [{"key": key(k), "display_id": k, "name": n, "description": d, "parent": key(p) if p else "",
                 "status": "published", **{c: v for c, v in a.items()}}
                for k, tt, n, d, p, a in ents if tt == t]
        files[f"entities/{t}.csv"] = _csv(rows, ["key", "display_id", "name", "description", "parent", "status", *attrs])
    files["relationships.csv"] = _csv(
        [{"key": key(f"{s}:{r}:{t}"), "type": r, "source": key(s), "target": key(t), "name": n} for s, r, t, n in rels],
        ["key", "type", "source", "target", "name", "description", "status"])
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, FIXED)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, files[name])
    return out.getvalue()


def main(argv: list[str]) -> int:
    """Reads the pack's workbook and writes its reference model as a model package (D1265); 0 when written."""
    p = argparse.ArgumentParser(description="An industry pack's reference model as a model package (D1265).")
    p.add_argument("workbook")
    p.add_argument("out")
    p.add_argument("--industry", required=True)
    p.add_argument("--company", required=True)
    p.add_argument("--version", default="1.0.0")
    p.add_argument("--about", default="")
    a = p.parse_args(argv)
    if not re.fullmatch(r"\d{1,4}\.\d{1,4}\.\d{1,4}", a.version):
        print("industry pack model: --version is three numbers, for example 1.0.0")
        return 2
    ents, rels = builder().build(Path(a.workbook))
    if not ents:
        print(f"industry pack model: {a.workbook} has no content this tool reads; nothing written")
        return 1
    data = package(ents, rels, industry=a.industry, company=a.company, version=a.version, about=a.about)
    Path(a.out).write_bytes(data)
    print(f"industry pack model: {a.industry} ({a.company}): {len(ents)} entities, {len(rels)} relationships -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
