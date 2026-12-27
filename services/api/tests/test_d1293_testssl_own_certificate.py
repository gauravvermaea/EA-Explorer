"""D1293: testssl.sh's certificate revocation and its overall grade, when the grade is capped only for the certificate,
count as the own certificate's (the full test of 27 Dec 2026: the security gate failed on "testssl:cert_revocation"
and "testssl:overall_grade", the laptop's certificate from EA Explorer's own local authority). A grade capped for a
protocol, a cipher or a flaw still fails the gate. What can be abused here: only what an own certificate is by design
is lowered; a public certificate passes these checks anyway."""

from __future__ import annotations

from eax.testing import security_gate as G

OWN = [
    {"id": "cert_revocation", "severity": "HIGH", "finding": "Neither CRL nor OCSP URI provided"},
    {"id": "overall_grade", "severity": "CRITICAL", "finding": "T"},
    {"id": "grade_cap_reason_1", "severity": "INFO", "finding": "Grade capped to T. Issues with chain of trust (self signed CA in chain)"},
    {"id": "grade_cap_reason_2", "severity": "INFO", "finding": "Grade capped to M. Domain name mismatch"},
]


def _sev(rows, fid):
    return next(f["severity"] for f in G.from_testssl(rows) if f["id"] == f"testssl:{fid}")


def test_the_own_certificate_is_not_severe():
    assert _sev(OWN, "cert_revocation") == "medium"
    assert _sev(OWN, "overall_grade") == "medium"


def test_a_grade_capped_for_anything_else_stays():
    rows = OWN + [{"id": "grade_cap_reason_3", "severity": "INFO", "finding": "Grade capped to B. TLS 1.0 offered"}]
    assert _sev(rows, "overall_grade") == "critical"
    assert _sev([{"id": "overall_grade", "severity": "CRITICAL", "finding": "F"}], "overall_grade") == "critical"
