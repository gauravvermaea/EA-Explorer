"""D1283: AS-146 step 10 checks what the package check answers (full test, 26 Dec 2026, 14:45: "another bug please check
its for XML": "200, but the answer does not hold 'Self-test data CRM'"). /packages/analyse answers a package's summary
(manifest, counts, checks, placements), never its entities' names; the Acme file is read right (both elements and the
relationship). What can be abused here: nothing, a test's expectation."""

from __future__ import annotations

from pathlib import Path

from eax import xml_exchange as X
from eax.testing import api_scenarios as A

DATA = Path(__file__).resolve().parents[3] / "testbench" / "data" / "xml"


def _step() -> dict:
    sc = next(s for s in A.catalogue(A.DOC_IDS) if s["id"] == "AS-146")
    return next(s for s in sc["steps"] if s["what"].startswith("a file in it is read"))


def test_the_step_asks_for_the_summary():
    s = _step()
    assert s["shows"] == "Self-test data model from another tool"
    assert s["has"] == {"counts.entities": 2, "counts.relationships": 1, "errors": 0}


def test_the_acme_file_reads_as_that():
    root = X.parse((DATA / "acme-cmdb-model.xml").read_bytes())
    X.check(X.schema((DATA / "acme-cmdb.xsd").read_bytes(), "xsd"), root, "the file")
    ours = X.run(X.transform((DATA / "acme-cmdb-to-eax.xsl").read_bytes(), "xslt"), root, "the conversion")
    pkg = X.from_xml(ours)
    assert pkg["manifest"]["model"]["name"] == "Self-test data model from another tool"
    assert sum(len(v) for v in pkg["entities"].values()) == 2 and len(pkg["relationships"]) == 1
