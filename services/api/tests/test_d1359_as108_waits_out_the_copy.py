"""D1359: AS-108's "it is still off" polls (the server's full test, 30 Dec 2026, 09:45:02: "step 4 (it is still off, as
super-admin): 200, but on is True, not False"). AS-107 had just switched OCR off, in the same second; an API worker still
had its own settings copy (15 seconds, D1046) with it on. A test bug, as D1282 for AS-107: the refusals stay checked,
since a switch let through would keep it on past the poll. What can be abused here: nothing, a test's wait."""

from __future__ import annotations

from eax import settings as S
from eax.testing import api_scenarios as A


def _as108() -> dict:
    return next(s for s in A.catalogue(A.DOC_IDS) if s["id"] == "AS-108")


def test_still_off_polls_longer_than_a_workers_copy():
    step = next(s for s in _as108()["steps"] if s["what"] == "it is still off")
    assert step["has"] == {"on": False} and step["poll"]["seconds"] > S.CACHE_SECONDS * 2


def test_the_refusals_come_before_it_and_are_still_checked():
    whats = [s["what"] for s in _as108()["steps"]]
    assert whats.index("an Architect switches it on") < whats.index("a value that is not on or off") \
        < whats.index("it is still off") < whats.index("the settings hold it off")
    assert _as108()["steps"][0]["skip_if"] == {"on": True}                 # never changed when someone had it on
