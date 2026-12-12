"""D1146 (17.2.0; the backup and restore test of 9 Dec 2026: "S1: the test's Architect account signs in | 599: no
answer: timed out", while every table and file came back): a restored database carries no planner statistics, so the
first searches on it were planned blind. restore.sh now runs ANALYZE on each restored database before it goes live, and
S1 tries an account's first call once more, 30 seconds later, when it had no answer at all (never after a refusal)."""

from __future__ import annotations

from pathlib import Path

from eax.testing import backup_restore as B

REPO = Path(__file__).resolve().parents[3]


class _Api:
    def __init__(self, answers):
        self.answers, self.paths = list(answers), []

    def rest(self, method, path, body=None):
        self.paths.append(path)
        return self.answers.pop(0)


def test_restore_makes_the_statistics_before_the_database_goes_live():
    sh = (REPO / "services" / "backup" / "restore.sh").read_text(encoding="utf-8")
    restored = sh.index('pg_restore --exit-on-error --single-transaction --dbname="${DB}__restoring"')
    analyze = sh.index('psql -qAtX -d "${DB}__restoring" -c "ANALYZE"')
    swap = sh.index("# ---------------------------------------------------------------- 3. swap")
    assert restored < analyze < swap
    assert "|| say" in sh[analyze:analyze + 200]                     # never fatal


def test_no_answer_is_tried_once_more_and_said():
    waited = []
    api = _Api([(599, {"text": "no answer: timed out"}), (200, {"results": []})])
    s, d = B.signs_in_again(api, sleep=waited.append)
    assert s == 200 and waited == [B.FIRST_CALL_WAIT] and len(api.paths) == 2
    assert B.signed_in(s, d).startswith("200 (the first try had no answer (no answer: timed out)")


def test_a_refusal_or_a_first_answer_is_never_tried_again():
    for answer in ((401, {"message": "no"}), (403, {}), (200, {"results": []})):
        api = _Api([answer])
        assert B.signs_in_again(api, sleep=lambda s: (_ for _ in ()).throw(AssertionError("waited")))[0] == answer[0]
        assert len(api.paths) == 1
    assert B.signed_in(200, {"results": []}) == "200"
    api = _Api([(599, {"text": "timed out"}), (599, {"text": "timed out"})])
    s, _d = B.signs_in_again(api, sleep=lambda s: None)
    assert s == 599                                                   # still nothing: the check fails, as before
