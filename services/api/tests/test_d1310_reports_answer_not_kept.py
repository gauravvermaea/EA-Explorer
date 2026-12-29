"""D1310: an answer the browser let go of before the test read it is not a failed report.

The owner, 27 Dec 2026, 19:27: "FAILED reports: GR-02 Gaps by domain and type as super-admin: HTTP 0:
ImplToApiMapping.wrapper_func: Protocol error (Network.getResponseBody): No resource with given identifier found" (five
times, one per chart). Superset had answered; Chromium had let go of the answers' bodies before they were read. Now the
status is kept, the dashboard is opened once more, and an answer still not kept whose status was 200 is counted and said
in the detail. Any other status still fails, and a chart that cannot be drawn is still caught on the page (D1308).
What can be abused: nothing; test code only.
"""
from __future__ import annotations

import inspect

from eax.testing import reports_check as R

SAID = ("ImplToApiMapping.wrapper_func: Protocol error (Network.getResponseBody): No resource with given identifier "
        "found")


def test_the_error_is_known():
    assert R.body_gone(SAID) and R.body_gone("No data found for resource with given identifier")
    assert not R.body_gone("Timeout 30000ms exceeded") and not R.body_gone("") and not R.body_gone(None)


def test_answered_but_not_kept_counts_as_an_answer():
    assert R.chart_answer(200, R.BODY_GONE) == (True, "", [])


def test_not_kept_with_another_status_still_fails():
    ok, why, _ = R.chart_answer(500, R.BODY_GONE)
    assert not ok and "HTTP 500" in why
    ok, why, _ = R.chart_answer(0, R.BODY_GONE)
    assert not ok and "HTTP 0" in why


def test_unread_counts_them():
    assert R.unread([(200, R.BODY_GONE), (200, "{}"), (200, R.BODY_GONE)]) == 2 and R.unread([]) == 0


class _Resp:
    def __init__(self, status, text=None, boom=None):
        self.status, self._text, self.boom = status, text, boom

    def text(self):
        if self.boom:
            raise RuntimeError(self.boom)
        return self._text


class _Req:
    url = "https://r/api/v1/chart/data?form_data=1"

    def __init__(self, resp):
        self.resp = resp

    def response(self):
        return self.resp


def _session():
    s = R.Session.__new__(R.Session)
    s.pending, s.answers, s.of, s.gen, s.last = set(), [], {}, 1, 0
    return s


def _done(s, resp):
    req = _Req(resp)
    s.of[id(req)] = s.gen
    s.pending.add(req)
    s._done(req)


def test_a_body_let_go_keeps_its_status():
    s = _session()
    _done(s, _Resp(200, boom=SAID))
    assert s.answers == [(200, R.BODY_GONE)]


def test_other_reading_errors_still_fail_the_chart():
    s = _session()
    _done(s, _Resp(200, boom="Target page, context or browser has been closed"))
    assert s.answers == [(0, "Target page, context or browser has been closed")]


def test_an_ordinary_answer_and_no_response():
    s = _session()
    _done(s, _Resp(200, text='{"result": []}'))
    _done(s, None)
    assert s.answers == [(200, '{"result": []}'), (0, "no response")]


def test_gr02_as_it_was_now_passes_and_says_so():
    answers = [(200, R.BODY_GONE)] * 5
    errors = [why for st, b in answers for ok, why, _ in [R.chart_answer(st, b)] if not ok]
    outcome, _ = R.verdict(4000, errors, len(answers))
    assert errors == [] and outcome == "passed"


def test_the_suite_opens_it_once_more_and_says_what_was_not_kept():
    src = inspect.getsource(R.run)
    assert "answer(s) not kept by the browser to read (HTTP 200: answered)" in src
    assert "open_dashboard(s, d, log, fired=fired)" in src          # the dashboard's tries, watched (D1345)
    own = inspect.getsource(R._open_watched)
    i = own.index("or unread(answers):")
    assert own.index("ms, answers = s.open(d)", i) > i
