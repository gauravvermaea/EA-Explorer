"""D1255 (Release 19.8): XML exchange. A model as EA Explorer's own XML (eax-model/1, mirroring a package), as the proposed
ArchiMate 4 exchange format, or as a custom format a Model Admin adds (an XSD and two XSLTs); uploaded as a new model or
merged into one like any package (owner, 19 Dec 2026, 15:02 to 15:19).

What can be abused here, each with a test below: entities and DTDs in a file (refused), an XSLT that reads files or the
network (denied), a custom format added by someone who is not a Model Admin (refused), a format that takes another's code
or namespace (refused)."""

from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

API = Path(__file__).resolve().parents[1]
REPO = API.parents[1]
sys.path.insert(0, str(API))
lxml = pytest.importorskip("lxml")

from eax import model_ops as mo  # noqa: E402
from eax import xml_exchange as X  # noqa: E402
from eax.metamodel_edit import EditError  # noqa: E402

SPEC={"format":"eax-metamodel/1","name":"Claims","framework":"ArchiMate 4","version":"1.0",
 "domains":[{"code":c,"name":n,"colour":"ECD678"} for c,n in [("common","Common"),("business","Business"),("application","Application"),("motivation","Motivation")]],
 "pick_lists":[{"code":"DomainList","name":"Domain","values":["Business","Application","Technology"]},{"code":"JunctionKind","name":"Junction Kind","values":["And","Or"]}],
 "attributes":[{"code":"Owner","name":"Owner","data_type":"text","description":"Who owns it","quality_weight":3},
               {"code":"AnnualCost","name":"Annual Cost","data_type":"currency"},
               {"code":"Domain","name":"Domain","data_type":"list","pick_list":"DomainList"},
               {"code":"JunctionKind","name":"Junction Kind","data_type":"list","pick_list":"JunctionKind"}],
 "entity_types":[
   {"code":"BusinessActor","name":"Business Actor","domain":"business","id_prefix":"BAC","notation":"BusinessActor","connector":False,"attributes":[{"attribute":"Owner","required":True,"section":"General","help":"Who"}]},
   {"code":"Process","name":"Process","domain":"common","id_prefix":"PRC","notation":"Process","connector":False,"attributes":[{"attribute":"Owner"},{"attribute":"Domain"}]},
   {"code":"BusinessObject","name":"Business Object","domain":"business","id_prefix":"BOB","notation":"BusinessObject","connector":False,"attributes":[]},
   {"code":"Contract","name":"Contract","domain":"business","id_prefix":"CTR","notation":"BusinessObject","connector":False,"description":"A formal agreement","attributes":[{"attribute":"AnnualCost"}]},
   {"code":"ApplicationComponent","name":"Application Component","domain":"application","id_prefix":"APP","notation":"ApplicationComponent","connector":False,"attributes":[{"attribute":"Owner"},{"attribute":"AnnualCost"}]},
   {"code":"Goal","name":"Goal","domain":"motivation","id_prefix":"GOL","notation":"Goal","connector":False,"attributes":[]},
   {"code":"Note","name":"Note","domain":"common","id_prefix":"NTE","notation":"","connector":False,"attributes":[]},
   {"code":"Junction","name":"Junction","domain":"common","id_prefix":"JNC","notation":"Junction","connector":True,"attributes":[{"attribute":"JunctionKind","required":True}]}],
 "relationship_types":[{"code":c,"name":c,"verb":c.lower(),"category":"Structural","directed":c!="Association"} for c in ["Assignment","Serving","Triggering","Association","Realization"]],
 "allowed":[{"source":"BusinessActor","relationship":"Assignment","target":"Process"},
            {"source":"ApplicationComponent","relationship":"Serving","target":"Process","source_multiplicity":"1..*","target_multiplicity":"*"},
            {"source":"Process","relationship":"Triggering","target":"Junction"},{"source":"Junction","relationship":"Triggering","target":"Process"},
            {"source":"Contract","relationship":"Association","target":"BusinessActor","target_multiplicity":"1"},
            {"source":"Process","relationship":"Realization","target":"Goal"},{"source":"Note","relationship":"Association","target":"Process"}],
 "rules":[{"entity_type":"BusinessActor","attribute":"Owner","rule_type":"mandatory","severity":"error","message":"Give it an owner"}]}
G=lambda n:f"00000000-0000-4000-8000-{n:012d}"
MAN={"format":"eax-package/1","exported_at":"2026-12-19T15:00:00+00:00","exported_by":"gaurav","product":"EA Explorer",
 "model":{"name":"Claims (sample) & more","kind":"project","description":"Claims handling","industry":"Insurance","version":"1.0","owner":"gaurav","framework":"ArchiMate 4"},
 "built_on":{"name":"ArchiMate 4","version":"4.0","guid":G(999)},"counts":{"entity_types":8,"entities":8,"relationships":7}}
CONTENT={"entities":{
  "BusinessActor":[{"key":G(1),"display_id":"BAC-0001","name":"Insurer","description":"","parent":"","status":"published","Owner":"Claims Ops"}],
  "Process":[{"key":G(2),"display_id":"PRC-0001","name":"Handle Claim","status":"published","Domain":"Business","Owner":"Ops"},
             {"key":G(3),"display_id":"PRC-0002","name":"Pay Claim","parent":G(2),"status":"draft","Domain":"Business"},
             {"key":G(4),"display_id":"PRC-0003","name":"Reject Claim","status":"published"}],
  "Contract":[{"key":G(5),"display_id":"CTR-0001","name":"Policy <A> & B","description":"multi\nline","status":"published","AnnualCost":"1200.50"}],
  "ApplicationComponent":[{"key":G(6),"display_id":"APP-0001","name":"Claims System","status":"published","AnnualCost":"50000"}],
  "Note":[{"key":G(7),"display_id":"NTE-0001","name":"A note","status":"published"}],
  "Junction":[{"key":G(8),"display_id":"JNC-0001","name":"","status":"published","JunctionKind":"Or"}]},
 "relationships":[
  {"key":G(101),"type":"Assignment","source":G(1),"target":G(2),"status":"published"},
  {"key":G(102),"type":"Serving","source":G(6),"target":G(2),"status":"published","name":"supports"},
  {"key":G(103),"type":"Triggering","source":G(2),"target":G(8),"status":"published"},
  {"key":G(104),"type":"Triggering","source":G(8),"target":G(3),"status":"published"},
  {"key":G(105),"type":"Triggering","source":G(8),"target":G(4),"status":"published"},
  {"key":G(106),"type":"Association","source":G(5),"target":G(1),"status":"published"},
  {"key":G(107),"type":"Association","source":G(7),"target":G(2),"status":"published"}]}


def nz(x):
    """Without the empty fields (a file leaves them out; a package row has them empty)."""
    if isinstance(x, dict):
        return {k: nz(v) for k, v in x.items() if v not in ("", None, [])}
    if isinstance(x, list):
        return [nz(i) for i in x]
    return x


# ---------------------------------------------------------------- our XML
def test_our_xml_holds_exactly_what_a_package_holds():
    data = X.write(None, MAN, SPEC, CONTENT, "eax")
    assert data.startswith(b"<?xml") and b'xmlns="urn:eaexplorer:model:1"' in data and b'format="eax-model/1"' in data
    pkg = X.read(data)
    assert pkg["xml_format"] == "eax" and pkg["format"] == "xml" and not pkg["partial"]
    assert nz(pkg["spec"]) == nz(SPEC)
    assert nz(pkg["entities"]) == nz(CONTENT["entities"]) and nz(pkg["relationships"]) == nz(CONTENT["relationships"])
    assert pkg["manifest"]["model"]["name"] == "Claims (sample) & more" and pkg["manifest"]["built_on"]["name"] == "ArchiMate 4"
    assert pkg["manifest"]["counts"] == {"entity_types": 8, "entities": 8, "relationships": 7}
    assert pkg["history"] == [] and pkg["views"] is None          # as the ArchiMate 3.x format: no history (owner, 15:06)


def test_text_with_markup_and_new_lines_comes_back_the_same():
    pkg = X.read(X.write(None, MAN, SPEC, CONTENT, "eax"))
    c = pkg["entities"]["Contract"][0]
    assert c["name"] == "Policy <A> & B" and c["description"] == "multi\nline"


def test_the_xsd_names_every_field_a_package_metamodel_has():
    """A field metamodel_spec reads that our XML does not carry would be lost: every column it selects is in the XSD."""
    import re
    src = (API / "eax" / "model_ops.py").read_text(encoding="utf-8")
    body = src.split("def metamodel_spec(", 1)[1].split("\ndef ", 1)[0]
    names = set()
    for sel in re.findall(r"SELECT (.*?)\s+FROM", body, re.S):
        for col in sel.split(","):
            last = col.strip().split()[-1]
            names.add(last.split(".")[-1].strip('"'))
    names = {n for n in names if not n.startswith("_") and n not in ("x", "1")}
    xsd = X.EAX_XSD.read_text(encoding="utf-8")
    missing = sorted(n for n in names if f'name="{n}"' not in xsd)
    assert not missing, missing


def test_a_package_downloaded_as_xml_is_named_and_typed(monkeypatch):
    monkeypatch.setattr(mo, "metamodel_spec", lambda conn, m: SPEC)
    monkeypatch.setattr(mo, "package_content", lambda conn, m: CONTENT)
    monkeypatch.setattr(mo, "_manifest", lambda conn, m, s, c, a: MAN)
    monkeypatch.setattr(mo.repo, "get_model", lambda conn, m: {"name": "Claims", "version_label": "1.0", "kind": "project"})
    data, name, ctype = mo.export_package(None, "m", "xml", "gaurav", "content")
    assert (name, ctype) == ("Claims-1.0.xml", "application/xml") and b"eax-model/1" in data
    data, name, _ = mo.export_package(None, "m", "xml", "gaurav", "content", "archimate4-draft")
    assert name == "Claims-1.0-archimate4-draft.xml" and b"urn:archimate4-exchange:draft-1" in data
    assert mo.read_package(data, name)["xml_format"] == "archimate4-draft"


def test_a_file_that_is_not_a_package_says_what_is_read():
    with pytest.raises(EditError, match=r"\.zip, \.xlsx or \.xml"):
        mo.read_package(b"hello", "x.txt")
    with pytest.raises(EditError, match="no XML format for this file"):
        mo.read_package(b'<?xml version="1.0"?><x xmlns="urn:nobody"/>', "x.xml")
    with pytest.raises(EditError, match="does not match its XSD"):
        mo.read_package(b'<model xmlns="urn:eaexplorer:model:1" format="eax-model/1"><nothing/></model>', "x.xml")


# ---------------------------------------------------------------- ArchiMate 4 (the draft)
def archimate():
    return X.write(None, MAN, SPEC, CONTENT, "archimate4-draft")


def test_out_as_archimate_4_each_entity_is_its_element():
    from lxml import etree
    root = etree.fromstring(archimate())
    ns = {"a": "urn:archimate4-exchange:draft-1", "xsi": "http://www.w3.org/2001/XMLSchema-instance"}
    t = {e.get("identifier")[-2:]: e.get("{http://www.w3.org/2001/XMLSchema-instance}type") for e in root.iterfind(".//a:element", ns)}
    assert t == {"01": "BusinessActor", "02": "Process", "03": "Process", "04": "Process", "05": "BusinessObject",
                 "06": "ApplicationComponent", "08": "OrJunction"}            # 07, a Note (no notation), is not ArchiMate
    el = {e.get("identifier")[-2:]: e for e in root.iterfind(".//a:element", ns)}
    assert el["02"].get("domain") == "Business" and el["04"].get("domain") is None
    assert el["05"].get("specializationRef") == "sp-Contract"                 # a Contract: a Business Object, specialized
    sp = root.find(".//a:specialization", ns)
    assert (sp.get("identifier"), sp.get("conceptType")) == ("sp-Contract", "BusinessObject")
    rel = {r.get("identifier")[-3:]: r for r in root.iterfind(".//a:relationship", ns)}
    assert sorted(rel) == ["101", "102", "103", "104", "105", "106"]          # 107 ends at the note
    assert (rel["102"].get("sourceMultiplicity"), rel["102"].get("targetMultiplicity")) == ("1..*", "*")
    assert rel["106"].get("targetMultiplicity") == "1"


def test_archimate_4_comes_back_as_the_same_entities_and_relationships():
    pkg = X.read(archimate())
    assert pkg["xml_format"] == "archimate4-draft" and pkg["partial"]          # completed from the root on a server
    keep = {k: v for k, v in CONTENT["entities"].items() if k != "Note"}
    assert nz(pkg["entities"]["Junction"])[0] == {**nz(keep.pop("Junction"))[0], "name": "Or junction"}
    assert {k: nz(v) for k, v in pkg["entities"].items() if k != "Junction"} == nz(keep)
    assert nz(pkg["relationships"]) == nz(CONTENT["relationships"][:6])
    types = {t["code"]: t for t in pkg["spec"]["entity_types"]}
    assert types["Contract"]["notation"] == "BusinessObject" and types["Contract"]["domain"] == "business"
    assert {i["attribute"] for i in types["Process"]["attributes"]} == {"Domain", "Owner"}
    assert len(pkg["spec"]["entity_types"]) == len(types)                      # each type once
    allowed = {(a["source"], a["relationship"], a["target"]): a for a in pkg["spec"]["allowed"]}
    assert allowed[("ApplicationComponent", "Serving", "Process")]["source_multiplicity"] == "1..*"


def test_a_partial_metamodel_is_completed_from_its_root(monkeypatch):
    root = {"id": "r1", "name": "ArchiMate 4", "version_label": "4.0", "top": False}
    base = {**SPEC, "entity_types": [dict(t, attributes=[a for a in t["attributes"] if a["attribute"] != "Domain"])
                                     for t in SPEC["entity_types"] if t["code"] != "Contract"],
            "allowed": SPEC["allowed"][:2]}
    monkeypatch.setattr(mo, "_roots", lambda conn: [root])
    monkeypatch.setattr(X, "formats", lambda conn=None: X.builtin_formats())
    monkeypatch.setattr(mo, "metamodel_spec", lambda conn, m: {k: (list(v) if isinstance(v, list) else v) for k, v in base.items()})
    pkg = X.read(archimate(), conn=object())
    assert not pkg["partial"] and pkg["manifest"]["built_on"]["guid"] == "r1"
    codes = [t["code"] for t in pkg["spec"]["entity_types"]]
    assert "Note" in codes and "Contract" in codes and len(codes) == len(set(codes))   # the root's, plus what the file adds
    proc = next(t for t in pkg["spec"]["entity_types"] if t["code"] == "Process")
    assert "Domain" in {i["attribute"] for i in proc["attributes"]}           # used by the file, added to the root's type


def test_a_file_of_another_tool_reads_too():
    """Identifiers without EA Explorer's id-, a specialization of another tool, a property of its own."""
    f = b"""<?xml version="1.0"?>
<model xmlns="urn:archimate4-exchange:draft-1" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" identifier="m1" archimateVersion="4.0">
  <name xml:lang="en">From another tool</name>
  <elements>
    <element identifier="e1" xsi:type="ApplicationComponent" specializationRef="s1"><name>CRM</name>
      <properties><property propertyDefinitionRef="p-1"><value>Sales</value></property></properties></element>
    <element identifier="e2" xsi:type="Service" domain="Application"><name>Leads</name></element>
  </elements>
  <relationships><relationship identifier="r1" xsi:type="Realization" source="e1" target="e2"/></relationships>
  <propertyDefinitions><propertyDefinition identifier="p-1" type="string"><name>Owner team</name></propertyDefinition></propertyDefinitions>
  <specializations><specialization identifier="s1" conceptType="ApplicationComponent"><name>SaaS App</name></specialization></specializations>
</model>"""
    pkg = X.read(f)
    assert pkg["entities"]["SaaS_App"][0] == {"key": "e1", "display_id": "", "parent": "", "status": "", "name": "CRM",
                                              "description": "", "p_1": "Sales"}
    assert pkg["entities"]["Service"][0]["Domain"] == "Application"
    assert pkg["relationships"][0]["source"] == "e1"
    attr = {a["code"]: a for a in pkg["spec"]["attributes"]}
    assert attr["p_1"]["name"] == "Owner team" and attr["p_1"]["data_type"] == "text"
    assert {t["code"]: t["notation"] for t in pkg["spec"]["entity_types"]} == {"SaaS_App": "ApplicationComponent", "Service": "Service"}


def test_the_archimate_files_are_valid_against_their_xsd():
    d = X.HERE / "archimate4-draft"
    sch = X.schema(d / "archimate4-draft.xsd")
    X.check(sch, X.parse(archimate()), "out")
    for f in ("from-eax.xsl", "to-eax.xsl"):
        X.transform(d / f)


# ---------------------------------------------------------------- what can be abused
def test_entities_and_dtds_are_refused():
    laughs = b"""<?xml version="1.0"?><!DOCTYPE lolz [<!ENTITY lol "lol"><!ENTITY lol2 "&lol;&lol;&lol;&lol;">]>
<model xmlns="urn:eaexplorer:model:1">&lol2;</model>"""
    with pytest.raises(EditError, match="DOCTYPE or entities"):
        X.read(laughs)
    secret = b"""<?xml version="1.0"?><!DOCTYPE m [<!ENTITY x SYSTEM "file:///etc/passwd">]><m>&x;</m>"""
    with pytest.raises(EditError, match="DOCTYPE or entities"):
        X.parse(secret)


def test_an_xslt_reads_no_file_and_no_network():
    reads = b"""<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:template match="/"><x><xsl:copy-of select="document('file:///etc/hostname')"/></x></xsl:template></xsl:stylesheet>"""
    with pytest.raises(EditError, match="stopped"):
        X.run(X.transform(reads), X.parse(b"<a/>"), "it")
    includes = b"""<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:include href="file:///etc/other.xsl"/></xsl:stylesheet>"""
    with pytest.raises(EditError, match="not a usable XSLT"):
        X.transform(includes)
    net = b"""<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:template match="/"><x><xsl:copy-of select="document('http://example.com/x.xml')"/></x></xsl:template></xsl:stylesheet>"""
    with pytest.raises(EditError, match="stopped"):
        X.run(X.transform(net), X.parse(b"<a/>"), "it")


def test_an_xslt_that_never_ends_is_stopped():
    loop = b"""<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:template match="/"><xsl:call-template name="f"/></xsl:template>
  <xsl:template name="f"><xsl:call-template name="f"/></xsl:template></xsl:stylesheet>"""
    with pytest.raises(EditError, match="stopped"):
        X.run(X.transform(loop), X.parse(b"<a/>"), "it")


class FakeConn:
    """Just enough of a connection for the custom formats: the Model Admin count and the rows."""
    def __init__(self, admin_of=0):
        self.admin_of, self.rows, self.sql = admin_of, [], []

    def execute(self, stmt, p=None):
        q = str(stmt)
        self.sql.append(q)
        conn = self
        class R:
            def scalar(self):
                return conn.admin_of
            def mappings(self):
                return self
            def all(self):
                return []
            def first(self):
                if "INSERT" in q:
                    conn.rows.append(dict(p))
                    return {"guid": "g1", "created_at": None}
                return next(({"xsd": r["x"], "to_eax": r["t"], "from_eax": r["f"]} for r in conn.rows if r["c"] == p["c"]), None)
            def __iter__(self):
                return iter([{"guid": "g1", "code": r["c"], "name": r["n"], "description": r["d"], "namespace": r["ns"],
                              "created_by": r["by"], "created_at": None} for r in conn.rows])
            rowcount = 1
        return R()


def custom_files():
    d = X.HERE / "archimate4-draft"
    xsd = (d / "archimate4-draft.xsd").read_bytes().replace(b"urn:archimate4-exchange:draft-1", b"urn:acme:arch:1")
    to = (d / "to-eax.xsl").read_bytes().replace(b"urn:archimate4-exchange:draft-1", b"urn:acme:arch:1")
    frm = (d / "from-eax.xsl").read_bytes().replace(b"urn:archimate4-exchange:draft-1", b"urn:acme:arch:1")
    return xsd, to, frm


def test_only_a_model_admin_or_super_admin_adds_a_format():
    nobody = SimpleNamespace(username="arch", roles=["user"])
    with pytest.raises(EditError, match="Only a Model Admin") as e:
        X.add(FakeConn(0), nobody, "acme", "Acme", "", *custom_files())
    assert e.value.status == 403
    conn = FakeConn(1)
    out = X.add(conn, nobody, "acme", "Acme", "Acme's tool", *custom_files())
    assert out["namespace"] == "urn:acme:arch:1" and conn.rows[0]["by"] == "arch"
    boss = SimpleNamespace(username="boss", roles=["super-admin"])
    assert X.add(FakeConn(0), boss, "acme2", "Acme 2", "", *custom_files())["code"] == "acme2"


def test_a_custom_format_downloads_and_uploads():
    conn = FakeConn(1)
    X.add(conn, SimpleNamespace(username="arch", roles=[]), "acme", "Acme", "", *custom_files())
    out = X.write(conn, MAN, SPEC, CONTENT, "acme")
    assert b"urn:acme:arch:1" in out
    pkg = X.read(out, conn)                                 # found by its namespace
    assert pkg["xml_format"] == "acme" and pkg["entities"]["Contract"][0]["name"] == "Policy <A> & B"
    assert [f["code"] for f in X.listed(conn)] == ["eax", "archimate4-draft", "acme"]


def test_a_custom_format_is_checked_before_it_is_kept():
    who = SimpleNamespace(username="arch", roles=["super-admin"])
    xsd, to, frm = custom_files()
    for code, args, words in [
        ("Bad Code", (xsd, to, frm), "small letters"),
        ("eax", (xsd, to, frm), "already a format"),
        ("archimate4-draft", (xsd, to, frm), "already a format"),
        ("acme", (b"<nope", to, frm), "not well-formed|not a usable XML schema"),
        ("acme", (xsd, b"<x/>", frm), "not a usable XSLT"),
        ("acme", ((X.HERE / "archimate4-draft" / "archimate4-draft.xsd").read_bytes(), to, frm), "namespace"),
        ("acme", (xsd.replace(b' targetNamespace="urn:acme:arch:1"', b""), to, frm), "targetNamespace|not a usable"),
        ("acme", (xsd, b"", frm), "missing"),
    ]:
        with pytest.raises(EditError, match=words):
            X.add(FakeConn(1), who, code, "A", "", *args)


def test_the_built_in_formats_cannot_be_removed():
    with pytest.raises(EditError, match="comes with EA Explorer"):
        X.remove(FakeConn(1), SimpleNamespace(username="a", roles=["super-admin"]), "archimate4-draft")


# ---------------------------------------------------------------- where it is wired in
def test_the_api_the_upload_and_the_merge_read_xml():
    api = (API / "eax" / "api" / "models.py").read_text(encoding="utf-8")
    assert '@blp.route("/exchange-formats")' in api and '@blp.route("/exchange-formats/<string:code>")' in api
    assert "mo.read_package(f.read(), f.filename or \"\", conn)" in api and 'xml_format = fields.String' in api
    assert "mo.read_package(data, filename, conn)" in (API / "eax" / "merge.py").read_text(encoding="utf-8")
    assert "mo.read_package(data, name, conn)" in (API / "eax" / "background.py").read_text(encoding="utf-8")
    req = (API / "requirements.txt").read_text(encoding="utf-8")
    assert "\nlxml>=" in req


def test_the_migration_keeps_custom_formats():
    sql = (API / "migrations/sql/0154_r19_8_xml_exchange.sql").read_bytes()
    assert b"CREATE TABLE IF NOT EXISTS core.exchange_formats" in sql
    assert b"\r\n" not in sql or b"\n" not in sql.replace(b"\r\n", b"")  # one line ending throughout (git keeps LF, a Windows checkout CRLF: either is right, never a mix)
    for col in (b"code", b"namespace", b"xsd", b"to_eax", b"from_eax", b"is_deleted", b"created_by"):
        assert col in sql
    py = (API / "migrations/versions/0154_r19_8_xml_exchange.py").read_text(encoding="utf-8")
    assert 'revision = "0154_r19_8_xml_exchange"' in py and 'down_revision = "0153_tradeoffs"' in py
