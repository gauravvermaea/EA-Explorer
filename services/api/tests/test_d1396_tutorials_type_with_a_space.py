"""D1396: the server's full test of 1 Jan 2027 (19.6.1) stopped the whole self-test at tutorial I-03: the lesson's check
asked for the grid of "Application Component" with the space as it is ("URL can't contain control characters"), and
the error ended the run, so no suite after the tutorials ran. The type's name is now encoded as a browser does, and a
lesson that breaks is one failure with why, never the end of the run."""

from __future__ import annotations

from eax.testing import tutorials_check as TC
from eax.testing import tutorials_lessons as TL


def test_a_type_with_a_space_is_encoded_in_the_grids_address():
    assert TL._grid("m-1", "Application Component") == "/api/v1/models/m-1/grids/entities/Application%20Component"
    assert TL._grid("m-1", "Claims Channel/Old") == "/api/v1/models/m-1/grids/entities/Claims%20Channel%2FOld"


def test_the_grid_helpers_ask_for_the_encoded_address(monkeypatch):
    asked = []

    def call(base, method, path, token, body=None, timeout=None):
        asked.append((method, path))
        return 200, {"rows": [{"name": "A"}], "attributes": [{"name": "Kind", "code": "kind"}]}
    monkeypatch.setattr(TL, "call", call)
    assert TL._entities("http://api", "t", "m-1", "Application Component") == {"A": {"name": "A"}}
    assert TL._codes("http://api", "t", "m-1", "Application Component") == {"Kind": "kind"}
    TL._save("http://api", "t", "m-1", "Application Component", [])
    assert all(p.endswith("/grids/entities/Application%20Component") for _m, p in asked) and len(asked) == 3


def test_a_lesson_that_breaks_is_a_failure_and_the_run_goes_on(monkeypatch):
    from eax.testing import tutorials_packs as TP
    got = []

    def breaks(*_a, **_k):
        raise ValueError("URL can't contain control characters")
    monkeypatch.setattr(TC, "_grid_lessons", breaks)
    monkeypatch.setattr(TP, "run", breaks)
    TC._lessons("http://api", "t", "s1", {"id": "root"}, {"tutorials": []}, {},
                lambda name, outcome, detail, t1, *a: got.append((name, outcome, detail)), lambda *a: None)
    assert [(n, o) for n, o, _d in got] == [("M-07 and M-08: the lessons", "failed"), ("I-01 to I-04: the lessons", "failed")]
    assert all("ValueError: URL can't contain control characters" in d for _n, _o, d in got)
