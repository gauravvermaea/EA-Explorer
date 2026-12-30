"""D1360: a call any service throttles (HTTP 429) waits as asked and is made again, for every address EA Explorer opens
(httpopen.urlopen, which every client uses: Documents, sign-in, library, views, reports, webhooks, ...). The server's
full test, 30 Dec 2026: Documents (Mayan) answered "Request was throttled. Expected available in 1 second." to a
check-in and to a document from a template, and EA Explorer answered 502; the faster machine sent calls faster. The
owner: "fix it everywhere". What can be abused here: nothing new; at most THROTTLE_TRIES more calls, each after a wait of
at most THROTTLE_MAX seconds; a service asking for longer is answered at once, as before."""

from __future__ import annotations

import io
import json
import urllib.error
import urllib.request
from email.message import Message

import pytest

from eax import httpopen as H

SAID = b'{"detail": "Request was throttled. Expected available in 1 second."}'


class Answer:
    def __init__(self, body: dict):
        self.body = json.dumps(body).encode()
        self.headers = Message()

    def read(self):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def throttled(retry_after: str | None = None, body: bytes = SAID) -> urllib.error.HTTPError:
    h = Message()
    if retry_after is not None:
        h["Retry-After"] = retry_after
    return urllib.error.HTTPError("http://dms:8000/api/v4/x", 429, "Too Many Requests", h, io.BytesIO(body))


@pytest.fixture
def net(monkeypatch):
    waits, calls = [], []
    monkeypatch.setattr(H, "_sleep", waits.append)

    def answers(seq):
        def urlopen(req, *a, **k):
            calls.append((req.get_method(), req.full_url, req.data) if isinstance(req, urllib.request.Request) else req)
            item = seq.pop(0)
            if isinstance(item, Exception):
                raise item
            return item
        monkeypatch.setattr(H.urllib.request, "urlopen", urlopen)
    return answers, waits, calls


def test_a_throttled_call_waits_and_is_made_again(net):
    answers, waits, calls = net
    answers([throttled("1"), throttled(None, b'{"detail": "Request was throttled. Expected available in 2 seconds."}'),
             Answer({"id": 7})])
    req = urllib.request.Request("http://dms:8000/api/v4/cabinets/9/documents/add/", data=b'{"a": 1}', method="POST")
    with H.urlopen(req) as r:
        assert json.loads(r.read()) == {"id": 7}
    assert len(calls) == 3 and all(c == ("POST", req.full_url, b'{"a": 1}') for c in calls)     # the same call
    assert waits == [pytest.approx(1.0), pytest.approx(2.2)]


def test_after_the_last_try_the_refusal_stands_with_its_body(net):
    answers, waits, calls = net
    answers([throttled() for _ in range(H.THROTTLE_TRIES + 1)])
    with pytest.raises(urllib.error.HTTPError) as e:
        H.urlopen("http://dms:8000/api/v4/documents/3826/checkout/")
    assert e.value.code == 429 and e.value.read() == SAID                          # the caller still reads why
    assert len(calls) == H.THROTTLE_TRIES + 1 and len(waits) == H.THROTTLE_TRIES


def test_a_long_wait_or_another_refusal_is_answered_at_once(net):
    answers, waits, calls = net
    answers([throttled("120")])
    with pytest.raises(urllib.error.HTTPError) as e:
        H.urlopen("http://reports:8088/api/v1/x")
    assert e.value.code == 429 and len(calls) == 1 and waits == []
    answers([urllib.error.HTTPError("u", 404, "Not Found", Message(), io.BytesIO(b"{}"))])
    with pytest.raises(urllib.error.HTTPError):
        H.urlopen("http://views:8000/x")
    assert len(calls) == 2 and waits == []


def test_a_stream_is_not_sent_twice(net):
    answers, waits, calls = net
    answers([throttled("1")])
    req = urllib.request.Request("http://dms:8000/x", data=io.BytesIO(b"file"), method="POST")
    with pytest.raises(urllib.error.HTTPError):
        H.urlopen(req)
    assert len(calls) == 1 and waits == []


def test_the_wait():
    assert H.throttle_wait(throttled("1"), 0) == pytest.approx(1.0)
    assert H.throttle_wait(throttled(None, b"Expected available in 3 seconds."), 0) == pytest.approx(3.0)
    assert H.throttle_wait(throttled(None, b"nothing said"), 2) == pytest.approx(4.4)   # 1, 2, 4... when nothing said
    assert H.throttle_wait(throttled("0"), 0) == 0.5 and H.throttle_wait(throttled("soon"), 0) == 1.0
    assert H.throttle_wait(throttled("11"), 0) is None                              # longer than THROTTLE_MAX


def test_documents_gets_its_answer_after_being_throttled(net, monkeypatch):
    from eax import mayan as M
    answers, waits, calls = net
    monkeypatch.setattr(M, "enabled", lambda: True)
    monkeypatch.setattr(M, "_key", lambda: "k")
    answers([throttled("1"), Answer({"id": 3826})])
    assert M._json("POST", "/cabinets/9258/documents/add/", {"label": "x"}) == {"id": 3826} and len(waits) == 1
    answers([throttled() for _ in range(H.THROTTLE_TRIES + 1)])
    with pytest.raises(M.MayanError) as e:
        M._json("DELETE", "/documents/3826/checkout/")
    assert e.value.status == 502 and e.value.http == 429 and "throttled" in str(e.value)


def test_every_client_opens_through_it():
    from pathlib import Path
    eax = Path(H.__file__).parent
    direct = [p.name for p in eax.rglob("*.py") if "testing" not in p.parts and p.name != "httpopen.py"
              and "urllib.request.urlopen(" in p.read_text(encoding="utf-8")]
    assert direct == []
