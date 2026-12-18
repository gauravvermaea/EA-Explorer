"""What the full test of 17 Dec 2026 (14:21) found (D1221; owner, 17:46: "some bugs failed"): accepting a delivery commits
it already, so the commit after it found nothing (409); Documents stores files in the background, so a download right
after an upload or check-in answered 409; and the merged relationship missing from the parent is now read step by step."""

from __future__ import annotations

from eax.testing import api_scenarios as a
from eax.testing import content_checks as cc

IDS = {"sid": "abc123", "model": "m-1", "other_model": "m-2", "project": "p-1"}
CAT = {s["id"]: s for s in a.catalogue(IDS)}


def _steps(i):
    return CAT[i]["steps"]


def test_no_commit_after_an_accepted_delivery():
    for i in ("AS-133", "AS-134", "AS-135"):
        assert not any(x["what"].startswith("commit the") and "delivery" in x["what"] for x in _steps(i)), i


def test_the_first_delivery_is_checked_on_the_way_in():
    for i in ("AS-133", "AS-134", "AS-135"):
        s = _steps(i)
        pre = next(n for n, x in enumerate(s) if x.get("finds") == {"entity_type": "ApplicationComponent", "new": 3})
        assert s[pre + 1]["path"] == "/api/v1/loads/{load}/accept", i
        made = s[pre + 2]
        assert made["path"] == "/api/v1/loads/{load}" and made["hides"] == "could not be made", i


def test_the_merge_is_read_before_the_parent():
    s = _steps("AS-126")
    whats = [x["what"] for x in s]
    lists = whats.index("the request lists the relationship to make")
    merged = whats.index("merge what is accepted into the parent (one commit, tagged first)")
    made = whats.index("the merge made all it took: nothing failed or left out")
    parent = whats.index("related to the application it had")
    assert lists < merged < made < parent
    assert s[lists]["shows"] == '"kind": "relate"'
    assert s[made]["hides"] == ['"failed": [{', '"left_out": [{']


class _Api:
    """Documents still storing: 409 for the first two reads of each path, then the bytes."""

    def __init__(self, files):
        self.files, self.seen = files, {}

    def raw(self, method, path, body=None, ctype="", timeout=0):
        n = self.seen[path] = self.seen.get(path, 0) + 1
        if path not in self.files:
            return 404, b"no", ""
        return (409, b"still storing", "") if n <= 2 else (200, self.files[path], "text/plain")


def test_a_download_waits_while_documents_stores_the_file():
    api = _Api({"/d": b"two"})
    naps = []
    assert cc._stored(api, "/d", sleep=naps.append) == (200, b"two")
    assert len(naps) == 2


def test_a_download_waits_for_the_bytes_wanted():
    class Old(_Api):
        def raw(self, method, path, body=None, ctype="", timeout=0):
            n = self.seen[path] = self.seen.get(path, 0) + 1
            return 200, (b"one" if n < 3 else b"two"), ""
    naps = []
    assert cc._stored(Old({}), "/d", b"two", sleep=naps.append) == (200, b"two") and len(naps) == 2


def test_a_refusal_other_than_storing_is_answered_at_once():
    class Gone(_Api):
        def raw(self, *a, **k):
            return 403, b"no", ""
    naps = []
    assert cc._stored(Gone({}), "/d", sleep=naps.append) == (403, b"no") and naps == []


def test_a_document_that_never_stores_gives_up(monkeypatch):
    clock = iter(range(0, 10_000, 100))
    monkeypatch.setattr(cc.time, "time", lambda: next(clock))
    s, _got = cc._stored(_Api({}), "/never", seconds=300, sleep=lambda _s: None)
    assert s == 404


def test_the_same_file_checked_in_waits_for_version_2_and_survives_an_undo_refused():
    import inspect
    src = inspect.getsource(cc.documents)
    assert src.index('_stored(api, f"{b}/documents/{doc}", two') < src.index('"nothing really"')
    assert "could not be undone" in src
