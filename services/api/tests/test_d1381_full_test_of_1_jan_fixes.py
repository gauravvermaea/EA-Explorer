"""D1381: the server's full test of 1 Jan 2027, its test bugs fixed (D1199).

- S8 compared the second restore of B1 with the first restore's fingerprint, which held 2 history rows EA Explorer wrote
  after it started: B1 restored twice now compares with B1 itself, as the first restore does.
- A dashboard's second try, in a new Chromium, was closed again by the guard's memory limit that the runner itself was
  still above (the Application architect dashboard: "the page stopped answering while its charts were drawn (0 s, then
  closed"): that try is now watched for its time only.
- A chart that drew the front door's busy answer (SR-07: "SupersetApiError: 503 Service Temporarily Unavailable") is
  opened again, as a busy answer already is (D1345).
"""

import inspect
from pathlib import Path

from eax.testing import reports_check as R

ROOT = Path(__file__).resolve().parents[3]


def test_s8_compares_with_b1_itself():
    src = (ROOT / "eaxcli" / "backup_restore.py").read_text(encoding="utf-8")
    at = src.index('"fingerprint after restoring B1 again"')
    s8 = src[at:src.index('"S8: the same backup restored twice loses nothing"', at)]
    assert "same(f1, f3b, moving)" in s8 and "same(f3, f3b" not in s8


class _Guard:
    made: list = []

    def __init__(self, s, log):
        self.why, self.mb, self.used = "", 3000, lambda: 3121
        _Guard.made.append(self)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class _S:
    def open(self, d):
        return 10, [(200, "{}")]


def test_second_try_watched_for_time_only_when_the_runner_is_still_big():
    said = []
    _Guard.made = []
    R.open_dashboard(_S(), {"slug": "x"}, said.append, guard=_Guard, fired=["the runner held 3121 MB"])
    assert _Guard.made[0].mb == 0 and any("time only" in m for m in said)


def test_first_try_keeps_its_memory_limit():
    _Guard.made = []
    R.open_dashboard(_S(), {"slug": "x"}, print, guard=_Guard, fired=[])
    assert _Guard.made[0].mb == 3000


def test_second_try_keeps_the_limit_when_the_runner_came_down():
    _Guard.made = []

    class Small(_Guard):
        def __init__(self, s, log):
            super().__init__(s, log)
            self.used = lambda: 1200

    R.open_dashboard(_S(), {"slug": "x"}, print, guard=Small, fired=["the runner held 3121 MB"])
    assert _Guard.made[0].mb == 3000


def test_busy_drawn():
    assert R.busy_drawn(["SR-07 chart: Unexpected error SupersetApiError: 503 Service Temporarily Unavailable See more"])
    assert R.busy_drawn(["a chart: 502 Bad Gateway", "b chart: 504 Gateway Time-out"])
    assert not R.busy_drawn([])
    assert not R.busy_drawn(["a chart: 503 Service Temporarily Unavailable", "b chart: column x does not exist"])
    assert not R.busy_drawn(["a chart: 5030 rows"])


def test_a_busy_drawing_opens_again():
    src = inspect.getsource(R)
    assert "if busy_drawn(errors):" in src and "errors, rows = read_answers(s, answers)" in src
