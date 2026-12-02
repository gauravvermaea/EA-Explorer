"""D1047 (run 10, 1 Dec 2026: AS-107 "the status reads on and working: after 180 s documents is None"): switching OCR on
asked every document already there one by one, inside one database transaction, and recorded the count only after the
last; on a laptop that took longer than three minutes, so the status had no count meanwhile, and switching off waited
behind it. Now the count is recorded at once, the documents are asked outside a transaction, and the asking stops when
OCR is switched off meanwhile."""
from __future__ import annotations

import pytest

from eax import mayan


@pytest.fixture
def docs(monkeypatch):
    seen: list = []

    def fake(method, path, body=None):
        seen.append((method, path))
        if path == "/documents/?page_size=1":
            return {"count": 250, "results": [{"id": 1}]}
        if path.startswith("/documents/?page_size="):
            page = int(path.rsplit("page=", 1)[1])
            return {"results": [{"id": page * 10 + i} for i in range(2)], "next": "more" if page < 3 else None}
        return {}
    monkeypatch.setattr(mayan, "_json", fake)
    return seen


def test_the_count_is_one_short_call(docs):
    assert mayan.document_count() == 250 and docs == [("GET", "/documents/?page_size=1")]


def test_every_document_is_asked_when_ocr_stays_on(docs):
    assert mayan.ocr_existing(keep_going=lambda: True) == 6
    assert len([p for m, p in docs if m == "POST"]) == 6


def test_the_asking_stops_when_ocr_is_switched_off_meanwhile(docs):
    answers = iter([True, False])
    assert mayan.ocr_existing(keep_going=lambda: next(answers)) == 2       # the first page only
    assert [p for m, p in docs if m == "GET"] == [f"/documents/?page_size={mayan.PAGE}&page=1"]


def test_without_a_check_it_asks_everything_as_before(docs):
    assert mayan.ocr_existing() == 6


def test_the_job_records_the_count_before_asking_and_outside_one_transaction():
    from pathlib import Path
    src = (Path(mayan.__file__).with_name("jobs.py")).read_text(encoding="utf-8")
    body = src[src.index("def documents_ocr(on: bool)"):src.index("def documents_ocr_tick(")]
    assert body.index("docr.started(conn, total)") < body.index("mayan.ocr_existing(keep_going=still_on)")
    begin = body.index("with get_engine().begin() as conn:\n                docr.started(conn, total)")
    assert body.index("n = mayan.ocr_existing(") > begin and "S.values(c, fresh=True)" in body
