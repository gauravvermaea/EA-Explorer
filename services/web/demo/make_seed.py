"""The clickable demo's data, from EA Explorer's own seed (D1329): the ArchiMate 4 metamodel (domains, entity types,
relationship types, pick lists, attributes, which attributes each type has, rules, allowed relationships) and the Protea
Insurance demo estate (309 entities, 604 relationships), written to demo/seed.json for the demo's API in the browser.

    python services/web/demo/make_seed.py      (from the repository; standard library only)"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "api"))

from eax import notation  # noqa: E402

try:                                                   # needs the API's packages; without them the defaults are left empty
    from eax.content_framework import area_of_type, repo_of_type  # noqa: E402
except ImportError:  # pragma: no cover
    def area_of_type(code, name, area=""): return ([], "")
    def repo_of_type(*a): return ("", "")
from eax.seed import archimate4 as A  # noqa: E402
from eax.seed import demo_estate as D  # noqa: E402
from eax.seed.build import DATA_TYPES, INTERNAL_LISTS, RULE_TYPES, expand_allowed  # noqa: E402


def seed() -> dict:
    """Everything the demo's API serves, as plain JSON."""
    domains = [{"code": k.lower().replace(" & ", "_").replace(" ", "_"), "name": k, "colour": c} for k, c in A.DOMAIN_COLOURS.items()]
    colour = dict(A.DOMAIN_COLOURS)
    types = []
    for code, name, domain, aspect, prefix in A.ENTITY_TYPES:
        dflt = area_of_type(code, name)[0]
        t = {"code": code, "name": name, "domain": domain, "aspect": aspect, "id_prefix": prefix,
             "description": A.EXTENSION_DESCRIPTIONS.get(code, ""), "notation": notation.default_notation(code),
             "is_connector": code in A.CONNECTOR_TYPES, "content_default": ",".join(dflt),
             "repository_default": repo_of_type(code, name, "", dflt)[0]}
        t["drawio"] = notation.type_look({**t, "fill_colour": None, "domain_colour": colour[domain]})
        types.append(t)
    attrs = [{"code": c, "name": n, "data_type": DATA_TYPES[d], "pick_list": p if DATA_TYPES[d] == "list" else None,
              "unit": u, "description": ds} for c, n, d, p, u, ds in A.ATTRS]
    item_attrs = {}
    for t, mapped in A.MAP.items():
        first: dict = {}
        for a, mandatory, section in mapped:
            first.setdefault(a, [a, mandatory == "Y", section])
        item_attrs[t] = list(first.values())
    rules = [{"attr": a, "type": t, "rule": RULE_TYPES[r], "p1": p1, "p2": p2, "severity": s.lower(), "message": m}
             for a, t, r, p1, p2, s, m in A.RULES if a != "Status"]
    return {
        "domains": domains, "entity_types": types,
        "relationship_types": [{"code": c, "verb": v, "category": cat, "directed": d == "Y", "description": ds} for c, v, cat, d, ds in A.REL_TYPES],
        "pick_lists": {k: v for k, v in A.LISTS.items() if k not in INTERNAL_LISTS},
        "attribute_types": attrs, "item_attributes": item_attrs, "rules": rules,
        "allowed": [list(x) for x in expand_allowed()],
        "entities": [{"type": t, "name": n, "description": ds, "parent": p, "values": v} for t, n, ds, p, v in D.E],
        "relationships": [list(r) for r in D.R],
        "project_library": _project_library(),
    }


def _project_library() -> dict:
    """EA Explorer's own project template library (seed/project_library.json): the ADM phases, their steps and the
    deliverables and artifacts each phase makes."""
    lib = json.loads((HERE.parents[1] / "api" / "eax" / "seed" / "project_library.json").read_text(encoding="utf-8"))
    return {"phases": [{"code": p["code"], "name": p["name"], "workspace": p.get("workspace", ""), "objectives": p.get("objectives", "")} for p in lib["phases"]],
            "steps": [{"phase": s["phase"], "seq": s["seq"], "name": s["name"], "source": s.get("source", "")} for s in lib["steps"]],
            "items": [{"id": i["id"], "phase": i["phase"], "name": i["name"], "kind": i["kind"], "type": i.get("type", ""), "default": i.get("default", ""),
                       "folder": (i.get("sources") or [{}])[0].get("location", "")} for i in lib["items"]],
            "purposes": lib["purposes"], "folders": lib["folders"],
            "project_templates": json.loads((HERE.parents[1] / "api" / "eax" / "seed" / "project_templates.json").read_text(encoding="utf-8"))["templates"]}


if __name__ == "__main__":
    out = HERE / "seed.json"
    out.write_text(json.dumps(seed(), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size // 1024} KB)")
