"""D1282: AS-107's watch polls before it starts (full test, 26 Dec 2026, 13:40: "step 7 (it keeps working ...): 200, but on
is False, not True"). Each API worker keeps its own copy of the settings for 15 seconds; a read 10 seconds after OCR was
switched on reached a worker that still had it off. The owner (13:48): "keep reading from memory copy and increase
timeout for that test". What can be abused here: nothing, a test's wait."""

from __future__ import annotations

from eax import settings as S
from eax.testing import api_scenarios as A


def _step7() -> dict:
    sc = next(s for s in A.catalogue(A.DOC_IDS) if s["id"] == "AS-107")
    return next(s for s in sc["steps"] if s["what"].startswith("it keeps working"))


def test_the_watch_polls_longer_than_a_workers_copy():
    s = _step7()
    assert s["poll"]["seconds"] > S.CACHE_SECONDS * 2 and s["watch"]["seconds"] == 150


def test_the_status_still_reads_the_copy():
    from pathlib import Path
    src = (Path(__file__).resolve().parents[1] / "eax" / "api" / "startup.py").read_text(encoding="utf-8")
    assert "docr.status(conn, S.values(conn))" in src
