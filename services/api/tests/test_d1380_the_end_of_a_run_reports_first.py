"""D1380 (the server's full test, 31 Dec 2026: the end of the self-test took 70 minutes, 18:34 to 19:44, before its
report was written; owner, 20:46: "yes please fix it"): the report and the summary are written first and the run's test
data removed after; each part says how long it took, the slow deletes are named, and the projects' folders in
Documents get at most END_DOCUMENTS_SECONDS (a folder left is swept by the next run)."""

from __future__ import annotations

import contextlib
from pathlib import Path

from eax.testing import fixtures as fx
from eax.testing import run as R

REPO = Path(__file__).resolve().parents[3]


class _Eng:
    def begin(self):
        return contextlib.nullcontext(object())

    connect = begin


def test_the_report_and_summary_come_before_the_test_data_goes(monkeypatch, tmp_path, capsys):
    order = []
    monkeypatch.setattr(R.store, "finish", lambda conn, rid, e, s: "passed")
    monkeypatch.setattr(R.repeat, "mark_followed_up", lambda conn, rid: False)
    monkeypatch.setattr(R, "coverage_for", lambda conn, r: ({}, []))
    monkeypatch.setattr(R.report, "to_html", lambda conn, rid, f, p: order.append("report") or "")
    monkeypatch.setattr(R.report, "to_xlsx", lambda conn, rid, f, p: b"")
    from eax.testing import run_summary
    monkeypatch.setattr(run_summary, "api_rows", lambda conn, rid: [])
    monkeypatch.setattr(run_summary, "save", lambda *a: order.append("summary"))
    monkeypatch.setattr(R.store, "run_detail", lambda conn, rid, *a: {})
    monkeypatch.setattr(fx, "remove_at_end", lambda repo, rid, log: order.append("test data"))
    r = R.Run.__new__(R.Run)
    r.id, r.folder, r.dir, r.repo = 5, "f", tmp_path, _Eng()
    R._close(_Eng(), r)
    assert order == ["report", "summary", "test data"]
    out = capsys.readouterr().out
    for part in ("the report written in", "the summary kept in", "its test data removed in"):
        assert f"the end of the run: {part}" in out


def test_documents_get_a_time_limit_at_the_end_only_and_what_is_left_is_swept():
    src = (REPO / "services/api/eax/testing/fixtures.py").read_text(encoding="utf-8")
    assert 'purge(conn, run_id, "self-test (end of run)", documents_seconds=END_DOCUMENTS_SECONDS)' in src
    assert fx.END_DOCUMENTS_SECONDS <= 600
    # a purge from the screens (no limit) still deletes every folder
    assert "documents_seconds is not None and t_docs >= documents_seconds" in src
    # the next run sweeps the folders left, even when no earlier run left other test data
    cl = src[src.index("def clean_leftovers"):]
    first_return = cl[:cl.index("return total")]
    assert "sweep_documents(log)" in first_return


def test_the_end_says_each_parts_seconds_and_the_slow_deletes(monkeypatch):
    said = []
    monkeypatch.setattr(fx, "adopt_named", lambda *a: 0)
    monkeypatch.setattr(fx, "purge", lambda conn, rid, by, **k: {
        "models": 3, "projects": 2, "service_accounts": 1, "credentials": 1,
        "timings": {"accounts": 0.2, "documents": 300.4, "projects": 1.0, "models": 812.0},
        "notes": ["slow: history.row_versions 640 s", "Documents: 4 test project folder(s) left for the next run to delete",
                  "refused model x: not this run's"]})
    fx.remove_at_end(_Eng(), 7, said.append)
    assert "seconds: accounts 0, documents 300, projects 1, models 812" in said[0]
    assert "  slow: history.row_versions 640 s" in said and any(s.startswith("  Documents: 4") for s in said)
    assert not any("refused model" in s for s in said)
