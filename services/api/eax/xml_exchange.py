"""XML exchange (Release 19.8, D1255; owner, 19 Dec 2026, 15:02: "What I want is an internal XML model which mimics our
model ... Then there should be an xsd to convert it into the model you come up with. We can when the actual one comes
provide a mechanism to convert it into the actual xml format").

A model package (eax.model_ops: manifest, metamodel, entities, relationships) has a third form beside the zip and the
Excel workbook: **our own XML, eax-model/1** (exchange_formats/eax-model-1.xsd). It holds exactly what a package holds
without its history, views, icons and reports: like the ArchiMate 3.x exchange format, it carries no history (owner,
"Do the same about history what does today 3x line do?").

**Formats.** Every other XML format is an XSD and two XSLT files: one turns a file of that format into eax-model/1, the
other turns eax-model/1 into it. Python (lxml) runs them and checks each file against its XSD on the way in and on the
way out. Built in (exchange_formats/<code>/format.json): EA Explorer's own (eax) and the proposed ArchiMate 4 exchange
format (archimate4-draft, D1255). When The Open Group publishes its own ArchiMate 4 format, it is one more folder here.
Custom formats are added by Model Admins and kept in core.exchange_formats (owner: "model admins work on and yes
XSD and 2 xslt's").

**On the way in** a foreign format's metamodel is usually partial (only the types its file uses): such a file says so
(metamodel complete="false") and its metamodel is completed from the root metamodel it names (built_on), plus whatever
it uses that the root lacks. Then it is a package like any other: uploaded as a new model or merged into a model.

What can be abused here, and what stops it (each has a test in tests/test_d1255_xml_exchange.py):
  * entities and DTDs in an uploaded file (billion laughs, reading a file through an entity): refused, no DTD is read;
  * an XSLT that reads files or the network (document(), xsl:include of a path, EXSLT writes): every access denied;
  * an XSLT or a file too big, or recursing for ever: size limits and lxml's maximum depth;
  * a custom format added by anyone: only a Super Admin or the Model Admin of at least one model.
"""

from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path
from typing import Any

from .metamodel_edit import EditError

NS = "urn:eaexplorer:model:1"
FORMAT = "eax-model/1"
HERE = Path(__file__).resolve().parent / "exchange_formats"
EAX_XSD = HERE / "eax-model-1.xsd"
MAX_BYTES = 100 * 1024 * 1024            # an uploaded XML file
MAX_FORMAT_BYTES = 2 * 1024 * 1024       # each XSD or XSLT of a custom format
MAX_DEPTH = 2000                         # XSLT recursion (lxml's own limit is 3000)
CODE = re.compile(r"^[a-z][a-z0-9-]{1,39}$")

# ---------------------------------------------------------------- our XML: what each part holds
# (attributes in the order written, the fields kept as text elements, the yes/no and whole-number fields)
DOMAIN = (["code", "name", "colour"], ["description"])
PICK_LIST = (["code", "name"], ["description"])
ATTRIBUTE = (["code", "name", "data_type", "pick_list", "unit", "quality_weight"], ["description"])
ENTITY_TYPE = (["code", "name", "domain", "id_prefix", "aspect", "status", "content_area", "repository_area", "notation",
                "fill_colour", "connector", "base"], ["description"])
RELATIONSHIP_TYPE = (["code", "name", "verb", "category", "directed", "status"], ["description"])
ITEM = (["attribute", "required", "section", "default", "quality_weight"], ["help"])
ALLOWED = (["source", "relationship", "target", "source_multiplicity", "target_multiplicity"], ["note"])
LIMITED = (["attribute", "required"], [])
RULE = (["entity_type", "attribute", "field", "rule_type", "param1", "param2", "severity"], ["message"])
BOOLS = {"connector", "directed", "required"}
WHOLE = {"quality_weight"}
SECTIONS = [  # the metamodel's lists: (key in the spec, list element, item element, its fields)
    ("domains", "domains", "domain", DOMAIN),
    ("pick_lists", "pick_lists", "pick_list", PICK_LIST),
    ("attributes", "attributes", "attribute", ATTRIBUTE),
    ("entity_types", "entity_types", "entity_type", ENTITY_TYPE),
    ("relationship_types", "relationship_types", "relationship_type", RELATIONSHIP_TYPE),
    ("allowed", "allowed_relationships", "allowed", ALLOWED),
    ("rules", "rules", "rule", RULE),
]
ENTITY_FIXED = ["key", "display_id", "parent", "status"]          # attributes; name and description are text elements
REL_FIXED = ["key", "type", "source", "target", "status"]
MODEL_FIELDS = ["name", "kind", "version", "owner", "framework", "industry"]


def _lxml():
    try:
        from lxml import etree
    except ImportError as exc:      # the image is built with it (requirements.txt); a stale one is told so
        raise EditError("XML exchange needs lxml, which this installation's API does not have: rebuild it.", 500) from exc
    return etree


def parser():
    """The only parser used for XML from outside: no DTD, no entities, no network, no huge trees."""
    etree = _lxml()
    return etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True, huge_tree=False, dtd_validation=False,
                           remove_comments=True, remove_pis=True)


def parse(data: bytes, what: str = "The file"):
    """An XML document read safely; a DOCTYPE (where entities live) is refused outright."""
    etree = _lxml()
    if len(data) > MAX_BYTES:
        raise EditError(f"{what} is {len(data) // (1024 * 1024)} MB: XML files of at most {MAX_BYTES // (1024 * 1024)} MB.", 413)
    head = data[:4096].lstrip(b"\xef\xbb\xbf").lower()
    if b"<!doctype" in head or b"<!entity" in data[:65536].lower():
        raise EditError(f"{what} has a DOCTYPE or entities: EA Explorer reads XML without them.")
    try:
        return etree.fromstring(data, parser())
    except etree.XMLSyntaxError as exc:
        raise EditError(f"{what} is not well-formed XML: {exc}") from exc


def schema(xsd: bytes | Path, what: str = "The XSD"):
    """An XSD (its bytes or its file) loaded with the safe parser, ready to check documents against."""
    etree = _lxml()
    data = xsd.read_bytes() if isinstance(xsd, Path) else xsd
    try:
        return etree.XMLSchema(etree.fromstring(data, parser()))
    except (etree.XMLSchemaParseError, etree.XMLSyntaxError) as exc:
        raise EditError(f"{what} is not a usable XML schema: {exc}") from exc


def transform(xsl: bytes | Path, what: str = "The XSLT"):
    """An XSLT that can read nothing, write nothing and reach nothing outside the document it is given."""
    etree = _lxml()
    data = xsl.read_bytes() if isinstance(xsl, Path) else xsl
    if b"<!doctype" in data[:4096].lower():
        raise EditError(f"{what} has a DOCTYPE: not allowed.")
    try:
        doc = etree.fromstring(data, parser())
        return etree.XSLT(doc, access_control=etree.XSLTAccessControl.DENY_ALL)
    except (etree.XSLTParseError, etree.XMLSyntaxError) as exc:
        raise EditError(f"{what} is not a usable XSLT: {exc}") from exc


def check(sch, doc, what: str) -> None:
    """A document against its XSD; the first problems, with their lines."""
    if not sch.validate(doc):
        errs = [f"line {e.line}: {e.message}" for e in list(sch.error_log)[:5]]
        raise EditError(f"{what} does not match its XSD: " + "; ".join(errs))


def run(xslt, doc, what: str):
    """An XSLT run on a document; its messages and errors said plainly."""
    etree = _lxml()
    try:
        etree.XSLT.set_global_max_depth(MAX_DEPTH)
        out = xslt(doc)
    except etree.XSLTApplyError as exc:
        raise EditError(f"{what} stopped: {exc}") from exc
    if out.getroot() is None:
        raise EditError(f"{what} made no XML.")
    return out.getroot()


# ---------------------------------------------------------------- package <-> our XML
def _q(tag: str) -> str:
    return f"{{{NS}}}{tag}"


def _text(v: Any) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    return str(v)


def _put(el, item: dict, fields: tuple) -> None:
    etree = _lxml()
    attrs, texts = fields
    for k in attrs:
        v = item.get(k)
        if v is not None and v != "":
            el.set(k, _text(v))
    for k in texts:
        v = item.get(k)
        if v is not None and v != "":
            etree.SubElement(el, _q(k)).text = _text(v)


def _get(el, fields: tuple) -> dict:
    attrs, texts = fields
    out: dict[str, Any] = {}
    for k in attrs:
        v = el.get(k)
        if v is None:
            continue
        out[k] = v == "true" if k in BOOLS else int(v) if k in WHOLE else v
    for k in texts:
        t = el.find(_q(k))
        if t is not None:
            out[k] = t.text or ""
    return out


def to_xml(manifest: dict, spec: dict, content: dict) -> bytes:
    """A package as eax-model/1."""
    etree = _lxml()
    root = etree.Element(_q("model"), nsmap={None: NS})
    root.set("format", FORMAT)
    man = etree.SubElement(root, _q("manifest"))
    for k in ("format", "exported_at", "exported_by", "product"):
        if manifest.get(k):
            man.set(k, str(manifest[k]))
    mm = manifest.get("model") or {}
    me = etree.SubElement(man, _q("model"))
    _put(me, mm, (MODEL_FIELDS, ["description"]))
    if manifest.get("built_on"):
        _put(etree.SubElement(man, _q("built_on")), manifest["built_on"], (["name", "version", "guid"], []))
    c = manifest.get("counts") or {}
    ce = etree.SubElement(man, _q("counts"))
    for k in ("entity_types", "entities", "relationships"):
        ce.set(k, str(c.get(k, 0)))
    meta = etree.SubElement(root, _q("metamodel"))
    for k in ("format", "name", "framework", "version"):
        if spec.get(k):
            meta.set(k, str(spec[k]))
    for key, list_tag, item_tag, fields in SECTIONS:
        lst = etree.SubElement(meta, _q(list_tag))
        for item in spec.get(key) or []:
            el = etree.SubElement(lst, _q(item_tag))
            _put(el, item, fields)
            if key == "pick_lists":
                for v in item.get("values") or []:
                    etree.SubElement(el, _q("value")).text = str(v)
            if key in ("entity_types", "relationship_types"):
                for i in item.get("attributes") or []:
                    _put(etree.SubElement(el, _q("item")), i, ITEM)
            if key == "allowed":
                for i in item.get("attributes") or []:
                    _put(etree.SubElement(el, _q("item")), i, LIMITED)
    cont = etree.SubElement(root, _q("content"))
    ents = etree.SubElement(cont, _q("entities"))
    for code, rows in (content.get("entities") or {}).items():
        for r in rows:
            el = etree.SubElement(ents, _q("entity"))
            el.set("type", code)
            _row(el, r, ENTITY_FIXED)
    rels = etree.SubElement(cont, _q("relationships"))
    for r in content.get("relationships") or []:
        _row(etree.SubElement(rels, _q("relationship")), r, REL_FIXED)
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", pretty_print=True)


def _row(el, r: dict, fixed: list[str]) -> None:
    etree = _lxml()
    for k in fixed:
        if r.get(k) not in (None, ""):
            el.set(k, str(r[k]))
    for k in ("name", "description"):
        if r.get(k) not in (None, ""):
            etree.SubElement(el, _q(k)).text = str(r[k])
    for k, v in r.items():
        if k in fixed or k in ("name", "description", "type") or v in (None, ""):
            continue
        ve = etree.SubElement(el, _q("value"))
        ve.set("attribute", k)
        ve.text = str(v)


def _row_back(el, fixed: list[str]) -> dict:
    r = {k: el.get(k, "") for k in fixed if k != "type"}
    for k in ("name", "description"):
        t = el.find(_q(k))
        r[k] = (t.text or "") if t is not None else ""
    for v in el.findall(_q("value")):
        r[v.get("attribute")] = v.text or ""
    return r


def from_xml(root) -> dict:
    """eax-model/1 (already checked against its XSD) as a package: {manifest, spec, entities, relationships, ...}."""
    man_el = root.find(_q("manifest"))
    manifest: dict[str, Any] = {k: man_el.get(k) for k in ("format", "exported_at", "exported_by", "product") if man_el.get(k)}
    manifest.setdefault("format", "eax-package/1")
    me = man_el.find(_q("model"))
    manifest["model"] = _get(me, (MODEL_FIELDS, ["description"])) if me is not None else {}
    bo = man_el.find(_q("built_on"))
    manifest["built_on"] = _get(bo, (["name", "version", "guid"], [])) if bo is not None else None
    meta = root.find(_q("metamodel"))
    spec: dict[str, Any] = {"format": meta.get("format") or "eax-metamodel/1", "name": meta.get("name", ""),
                            "framework": meta.get("framework", ""), "version": meta.get("version", "")}
    for key, list_tag, item_tag, fields in SECTIONS:
        lst = meta.find(_q(list_tag))
        items = []
        for el in (lst.findall(_q(item_tag)) if lst is not None else []):
            item = _get(el, fields)
            if key == "pick_lists":
                item["values"] = [v.text or "" for v in el.findall(_q("value"))]
            if key in ("entity_types", "relationship_types"):
                item["attributes"] = [_get(i, ITEM) for i in el.findall(_q("item"))]
            if key == "allowed":
                lim = [_get(i, LIMITED) for i in el.findall(_q("item"))]
                if lim:
                    item["attributes"] = lim
            items.append(item)
        spec[key] = items
    entities: dict[str, list[dict]] = {}
    rels: list[dict] = []
    cont = root.find(_q("content"))
    if cont is not None:
        for el in cont.iter(_q("entity")):
            entities.setdefault(el.get("type"), []).append(_row_back(el, ENTITY_FIXED))
        for el in cont.iter(_q("relationship")):
            r = _row_back(el, REL_FIXED)
            r["type"] = el.get("type", "")
            rels.append(r)
    counts = {"entity_types": len(spec["entity_types"]), "entities": sum(len(v) for v in entities.values()),
              "relationships": len(rels)}
    manifest["counts"] = counts
    manifest["includes"] = {"data": bool(counts["entities"]), "history": False, "metamodel_history": False, "views": False,
                            "icons": False}
    partial = meta.get("complete") == "false"
    if partial:
        _once(spec)
    return {"manifest": manifest, "spec": spec, "entities": entities, "relationships": rels, "history": [], "views": None,
            "icons": None, "reports": None, "standard_versions": None, "format": "xml", "partial": partial}


def _once(spec: dict) -> None:
    """A partial metamodel (a foreign file's: one entry per use) with each code once: a type keeps every attribute any of
    its uses had; an allowed relationship keeps the first multiplicity given."""
    for key in ("domains", "pick_lists", "attributes", "entity_types", "relationship_types"):
        seen: dict[str, dict] = {}
        for item in spec.get(key) or []:
            c = str(item.get("code", "")).lower()
            if c not in seen:
                seen[c] = item
            elif "attributes" in item:
                have = {str(i.get("attribute", "")).lower() for i in seen[c].get("attributes") or []}
                seen[c].setdefault("attributes", []).extend(
                    i for i in item["attributes"] if str(i.get("attribute", "")).lower() not in have)
        for item in seen.values():                       # and each attribute once within a type
            if item.get("attributes"):
                one: dict[str, dict] = {}
                for i in item["attributes"]:
                    one.setdefault(str(i.get("attribute", "")).lower(), i)
                item["attributes"] = list(one.values())
        spec[key] = list(seen.values())
    allowed: dict[tuple, dict] = {}
    for a in spec.get("allowed") or []:
        k = (a["source"].lower(), a["relationship"].lower(), a["target"].lower())
        if k not in allowed:
            allowed[k] = a
        else:
            for end in ("source_multiplicity", "target_multiplicity"):
                if a.get(end) and not allowed[k].get(end):
                    allowed[k][end] = a[end]
    spec["allowed"] = list(allowed.values())


# ---------------------------------------------------------------- formats
def builtin_formats() -> list[dict]:
    """The formats that come with EA Explorer: EA Explorer's own first, then each folder with a format.json."""
    out = [{"code": "eax", "name": "EA Explorer XML (eax-model/1)", "description": "EA Explorer's own XML: everything a model "
            "package holds (the metamodel and the content), without history.", "namespace": NS, "builtin": True,
            "extension": "xml"}]
    for f in sorted(HERE.glob("*/format.json")):
        meta = json.loads(f.read_text(encoding="utf-8"))
        out.append({**meta, "code": f.parent.name, "builtin": True, "_dir": f.parent})
    return out


def formats(conn=None) -> list[dict]:
    """Every format this installation knows: the built-in ones, then the custom ones (core.exchange_formats)."""
    out = builtin_formats()
    if conn is not None:
        from sqlalchemy import text
        for r in conn.execute(text("""SELECT guid, code, name, description, namespace, created_by, created_at
                                        FROM core.exchange_formats WHERE NOT is_deleted ORDER BY name""")).mappings():
            out.append({"id": str(r["guid"]), "code": r["code"], "name": r["name"], "description": r["description"] or "",
                        "namespace": r["namespace"], "builtin": False, "extension": "xml", "created_by": r["created_by"],
                        "created_at": r["created_at"].isoformat() if r["created_at"] else None})
    return out


def listed(conn=None) -> list[dict]:
    """The formats as the API and screens show them (no files)."""
    return [{k: v for k, v in f.items() if not k.startswith("_")} for f in formats(conn)]


def _parts(conn, f: dict) -> tuple[bytes, bytes, bytes]:
    """A format's XSD, its XSLT into eax-model/1 and its XSLT out of it."""
    if f.get("_dir"):
        d = f["_dir"]
        return (d / f["xsd"]).read_bytes(), (d / f["to_eax"]).read_bytes(), (d / f["from_eax"]).read_bytes()
    from sqlalchemy import text
    r = conn.execute(text("""SELECT xsd, to_eax, from_eax FROM core.exchange_formats WHERE code = :c AND NOT is_deleted"""),
                     {"c": f["code"]}).mappings().first()
    return r["xsd"].encode("utf-8"), r["to_eax"].encode("utf-8"), r["from_eax"].encode("utf-8")


def find(conn, code: str) -> dict:
    """The format with this code, built in or custom; a plain refusal naming the ones there are."""
    for f in formats(conn):
        if f["code"] == code:
            return f
    raise EditError(f"There is no XML format {code!r}: choose one of " + ", ".join(f["code"] for f in formats(conn)) + ".", 404)


def is_xml(data: bytes, filename: str = "") -> bool:
    """Whether an uploaded file is XML: it starts with < (after a byte order mark) or is named .xml."""
    head = data[:512].lstrip(b"\xef\xbb\xbf").lstrip()
    return head.startswith(b"<") or filename.lower().endswith(".xml")


def write(conn, manifest: dict, spec: dict, content: dict, code: str = "eax") -> bytes:
    """A package written in a format: our XML, checked, then (another format) turned into it and checked again."""
    ours = to_xml(manifest, spec, content)
    etree = _lxml()
    doc = etree.fromstring(ours, parser())
    check(schema(EAX_XSD), doc, "EA Explorer's XML")
    if code == "eax":
        return ours
    f = find(conn, code)
    xsd, _to, frm = _parts(conn, f)
    out = run(transform(frm, f"{f['name']}: its XSLT out of EA Explorer's XML"), doc, f"{f['name']}: the conversion")
    check(schema(xsd, f"{f['name']}: its XSD"), out, f"The {f['name']} file made")
    return etree.tostring(out, xml_declaration=True, encoding="UTF-8", pretty_print=True)


def read(data: bytes, conn=None, code: str | None = None) -> dict:
    """An uploaded XML file as a package. Its format: the one asked for, else found by the namespace of its root."""
    root = parse(data)
    ns = root.nsmap.get(root.prefix)
    fmts = formats(conn)
    f = next((x for x in fmts if x["code"] == code), None) if code else next((x for x in fmts if x.get("namespace") == ns), None)
    if f is None:
        known = ", ".join(f"{x['name']} ({x.get('namespace')})" for x in fmts)
        raise EditError(f"EA Explorer has no XML format for this file (namespace {ns or 'none'}). It reads: {known}."
                        + ("" if conn is not None else " Custom formats are read where the upload names its format."))
    if f["code"] == "eax":
        check(schema(EAX_XSD), root, "The file")
        pkg = from_xml(root)
    else:
        xsd, to, _frm = _parts(conn, f)
        check(schema(xsd, f"{f['name']}: its XSD"), root, f"The file ({f['name']})")
        ours = run(transform(to, f"{f['name']}: its XSLT into EA Explorer's XML"), root, f"{f['name']}: the conversion")
        check(schema(EAX_XSD), ours, f"The conversion of the {f['name']} file")
        pkg = from_xml(ours)
    pkg["xml_format"] = f["code"]
    if pkg.get("partial") and conn is not None:
        complete(conn, pkg)
    return pkg


def complete(conn, pkg: dict) -> None:
    """A partial metamodel (a foreign format's file) completed from the root metamodel it names: the root's metamodel, plus
    whatever the file uses that the root lacks. Without that root it stays as it came (it can still be merged)."""
    from . import model_ops as mo
    want = str((pkg["manifest"].get("built_on") or {}).get("name") or "").lower()
    root = next((r for r in mo._roots(conn) if not r["top"] and r["name"].lower() == want), None)
    if root is None:
        return
    base = mo.metamodel_spec(conn, str(root["id"]))
    part = pkg["spec"]
    for key in ("domains", "pick_lists", "attributes", "entity_types", "relationship_types"):
        mine = {str(i.get("code", "")).lower(): i for i in base[key]}
        for i in part.get(key) or []:
            c = str(i.get("code", "")).lower()
            if c not in mine:
                base[key].append(i)
            elif key in ("entity_types", "relationship_types"):     # an attribute the file uses that the root's type lacks
                have = {str(x.get("attribute", "")).lower() for x in mine[c].get("attributes") or []}
                mine[c].setdefault("attributes", []).extend(
                    x for x in i.get("attributes") or [] if str(x.get("attribute", "")).lower() not in have)
    have = {(a["source"].lower(), a["relationship"].lower(), a["target"].lower()) for a in base["allowed"]}
    for a in part.get("allowed") or []:
        k = (a["source"].lower(), a["relationship"].lower(), a["target"].lower())
        if k not in have:
            base["allowed"].append(a)
            have.add(k)
    pkg["spec"] = base
    pkg["manifest"]["built_on"] = {"name": root["name"], "version": root["version_label"], "guid": str(root["id"])}
    pkg["partial"] = False


# ---------------------------------------------------------------- custom formats (Model Admins)
def may_manage(conn, user) -> str | None:
    """Why the user may not add or remove a format, or None: a Super Admin, or the Model Admin of at least one model."""
    from . import permissions as perms
    if perms.SUPER_ADMIN in user.roles:
        return None
    from sqlalchemy import text
    n = conn.execute(text("""SELECT count(*) FROM core.model_users WHERE username = lower(:u) AND role = :r"""),
                     {"u": user.username, "r": perms.MODEL_ADMIN}).scalar()
    return None if n else "Only a Model Admin (of any model) or a Super Admin adds or removes XML formats."


def add(conn, user, code: str, name: str, description: str, xsd: bytes, to_eax: bytes, from_eax: bytes) -> dict:
    """A custom format: its XSD and both XSLTs checked (each must load, and the XSD must name a target namespace), then
    kept. A code already taken (built in or custom) is refused."""
    why = may_manage(conn, user)
    if why:
        raise EditError(why, 403)
    code = (code or "").strip().lower()
    if not CODE.match(code):
        raise EditError("A format's code is 2 to 40 small letters, digits or dashes, starting with a letter (for example acme-cmdb).")
    if not (name or "").strip():
        raise EditError("Give the format a name.")
    if any(f["code"] == code for f in formats(conn)):
        raise EditError(f"There is already a format {code!r}: choose another code, or remove that one first.", 409)
    for what, b in (("The XSD", xsd), ("The XSLT into EA Explorer's XML", to_eax), ("The XSLT out of EA Explorer's XML", from_eax)):
        if not b:
            raise EditError(f"{what} is missing.")
        if len(b) > MAX_FORMAT_BYTES:
            raise EditError(f"{what} is larger than {MAX_FORMAT_BYTES // (1024 * 1024)} MB.", 413)
    schema(xsd)
    transform(to_eax, "The XSLT into EA Explorer's XML")
    transform(from_eax, "The XSLT out of EA Explorer's XML")
    ns = parse(xsd, "The XSD").get("targetNamespace")
    if not ns:
        raise EditError("The XSD names no targetNamespace: EA Explorer knows a file's format by its namespace.")
    if ns == NS or any(f.get("namespace") == ns for f in formats(conn)):
        raise EditError(f"Another format already uses the namespace {ns}.", 409)
    from sqlalchemy import text
    row = conn.execute(text("""INSERT INTO core.exchange_formats (code, name, description, namespace, xsd, to_eax, from_eax,
                                                                 created_by)
                               VALUES (:c, :n, :d, :ns, :x, :t, :f, :by) RETURNING guid, created_at"""),
                       {"by": user.username, "c": code, "n": name.strip(), "d": (description or "").strip(), "ns": ns, "x": xsd.decode("utf-8"),
                        "t": to_eax.decode("utf-8"), "f": from_eax.decode("utf-8")}).mappings().first()
    return {"id": str(row["guid"]), "code": code, "name": name.strip(), "namespace": ns, "builtin": False}


def remove(conn, user, code: str) -> dict:
    """A custom format removed (kept as is_deleted); the built-in ones cannot be."""
    why = may_manage(conn, user)
    if why:
        raise EditError(why, 403)
    if any(f["code"] == code and f["builtin"] for f in formats(conn)):
        raise EditError(f"{code} comes with EA Explorer and cannot be removed.", 409)
    from sqlalchemy import text
    n = conn.execute(text("UPDATE core.exchange_formats SET is_deleted = true WHERE code = :c AND NOT is_deleted"), {"c": code}).rowcount
    if not n:
        raise EditError(f"There is no custom format {code!r}.", 404)
    return {"removed": code}


def files_of(conn, code: str) -> dict:
    """A format's XSD and XSLTs, to download and look at or to build another from."""
    f = find(conn, code)
    if f["code"] == "eax":
        return {"xsd": EAX_XSD.read_text(encoding="utf-8")}
    xsd, to, frm = _parts(conn, f)
    return {"xsd": xsd.decode("utf-8"), "to_eax": to.decode("utf-8"), "from_eax": frm.decode("utf-8")}


def stamp() -> str:
    """Now, in UTC, to the second: when a file was made."""
    return dt.datetime.now(dt.UTC).isoformat(timespec="seconds")
