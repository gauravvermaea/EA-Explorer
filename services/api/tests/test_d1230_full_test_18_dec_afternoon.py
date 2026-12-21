"""What the full test of 18 Dec 2026 (run 6, from 12:02) found, put right (D1230): the documents' list and a document's
download kept a few minutes instead of found again on every call; a look into a large mount stops after a time and says
so; five browser journeys read again from the screens."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
WEB = REPO / "services" / "web" / "src"


# ---------------------------------------------------------------- the shipped documents, kept a few minutes
def _docs(tmp_path, monkeypatch):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "guide.md").write_text("# A guide\n\nHow to.\n", encoding="utf-8")
    (tmp_path / "README.md").write_text("# EA Explorer\n\nThe repository.\n", encoding="utf-8")
    monkeypatch.setenv("EAX_SHIPPED_DOCS", str(tmp_path))
    from eax import shipped_docs as D
    D._cache.clear()
    return D


def test_the_documents_are_found_once_and_shared(tmp_path, monkeypatch):
    D = _docs(tmp_path, monkeypatch)
    calls = []
    real = D._find_sources
    monkeypatch.setattr(D, "_find_sources", lambda base: calls.append(base) or real(base))
    first = D.listing()
    assert [d["key"] for d in first["documents"]] == ["readme", "guide"]
    assert D.listing() is first and D.find("guide")[0] == "guide" and D.raw("guide")[0] == "guide.md"
    assert len(calls) == 1                                      # the list, a document and its download: one search


def test_a_new_document_shows_at_once_and_an_old_list_is_built_again(tmp_path, monkeypatch):
    D = _docs(tmp_path, monkeypatch)
    D.listing()
    (tmp_path / "docs" / "new.md").write_text("# New\n\nJust added.\n", encoding="utf-8")
    sig = D._signature(tmp_path)
    for key in list(D._cache):                                  # the folder's own time may not move within a tick
        t, _old, v = D._cache[key]
        D._cache[key] = (t, ("before",), v)
    assert "new" in [d["key"] for d in D.listing()["documents"]]
    assert D._cache[("listing", str(tmp_path))][1] == sig
    now = [D._cache[("listing", str(tmp_path))][0] + D.CACHE_SECONDS + 1]
    monkeypatch.setattr(D.time, "monotonic", lambda: now[0])
    calls = []
    real = D._build_listing
    monkeypatch.setattr(D, "_build_listing", lambda base: calls.append(base) or real(base))
    kept = D.listing()
    assert kept["documents"]                                    # older than CACHE_SECONDS: the kept one at once (D1254)
    for _ in range(100):                                        # and built again in the background
        if calls:
            break
        __import__("time").sleep(0.05)
    assert calls == [tmp_path]


def test_a_rebuild_never_keeps_the_others_waiting(tmp_path, monkeypatch):
    """D1254: the full test of 19 to 20 Dec 2026 found GET /documentation unanswered after 60 s again: an old list is
    answered at once while one thread makes it again; only the very first build (or a changed folder) is waited for."""
    import threading
    import time as t

    from eax import shipped_docs as D
    D._cache.clear()
    gate = threading.Event()
    made = []
    monkeypatch.setattr(D, "_signature", lambda base: ("same",))
    D._cache[("w", str(tmp_path))] = (t.monotonic() - D.CACHE_SECONDS - 5, ("same",), "old")

    def slow():
        gate.wait(5)
        made.append(1)
        return "new"
    began = t.monotonic()
    assert D._cached("w", tmp_path, slow) == "old" and D._cached("w", tmp_path, slow) == "old"
    assert t.monotonic() - began < 1                            # nobody waited for the slow build
    gate.set()
    for _ in range(100):
        if D._cache[("w", str(tmp_path))][2] == "new":
            break
        t.sleep(0.05)
    assert D._cache[("w", str(tmp_path))][2] == "new" and made == [1]   # made once, not once per visitor


def test_the_list_is_ready_before_its_first_visitor():
    app = (ROOT / "eax" / "app.py").read_text(encoding="utf-8")
    assert "threading.Thread(target=shipped_docs.warm" in app and "if not testing:" in app
    from eax import shipped_docs as D
    assert D.CACHE_SECONDS >= 60


# ---------------------------------------------------------------- a mount looked into for a time, then said so
def _probe_script(root: Path) -> str:
    src = (REPO / "services" / "ops" / "hostwatch.py").read_text(encoding="utf-8")
    return re.search(r"PROBE = r'''(.*?)'''", src, re.S).group(1).replace('"/m"', json.dumps(str(root)))


def test_a_large_mount_is_looked_into_for_a_time_then_it_says_so(tmp_path):
    for i in range(1200):
        (tmp_path / f"f{i}.txt").write_text("x")
    script = _probe_script(tmp_path)

    def run(mode, arg):
        out = subprocess.run([sys.executable, "-c", script, mode, json.dumps(arg)], capture_output=True, text=True, check=True)
        return json.loads(out.stdout.strip().splitlines()[-1])
    late = run("summary", {"budget": 1e-9})
    assert late["partial"] is True and late["files"] < 1200 and "seconds" in late
    whole = run("summary", {"budget": 600})
    assert whole["partial"] is False and whole["files"] == 1200
    found = run("search", {"name": "f1", "budget": 1e-9})
    assert found["partial"] is True
    assert run("search", {"name": "f11", "budget": 600})["partial"] is False


def test_the_helper_gives_every_look_its_time(monkeypatch):
    sys.path.insert(0, str(REPO / "services" / "ops"))
    import hostwatch as hw
    hw._kept.clear()                                # nothing an earlier test kept (D1254)
    calls = []
    monkeypatch.setitem(hw.hooks, "me_image", lambda: "eaexplorer/ops:dev")
    monkeypatch.setitem(hw.hooks, "docker", lambda *a, **k: calls.append(a) or json.dumps({"found": [], "partial": False}))
    monkeypatch.setattr(hw, "mounts", lambda with_sizes=True: {"mounts": [{"id": "abc123abc123", "source": "eax_db", "warnings": []}]})
    hw.probe("abc123abc123", "search", {"name": "x"})
    assert json.loads(calls[0][-1]) == {"name": "x", "budget": hw.BUDGET} and 0 < hw.BUDGET < 60


def test_the_mounts_page_says_when_it_stopped():
    jsx = (WEB / "Hosts.jsx").read_text(encoding="utf-8")
    assert "{d.partial &&" in jsx and "{found?.partial &&" in jsx and "found.found.length" in jsx


# ---------------------------------------------------------------- the browser journeys, read again from the screens
def _journey(name: str) -> list[dict]:
    from eax.testing import ui_flows as F
    flows = [f for f in F.JOURNEYS if f["name"].startswith(name)]
    assert flows, name
    return flows[0]["steps"]


def _index(steps: list[dict], pred) -> int:
    return next(i for i, s in enumerate(steps) if pred(s))


def test_a_roll_back_is_committed_before_the_old_value_is_gone():
    steps = _journey("entity history: changed, rolled back")
    back = _index(steps, lambda s: s.get("click") == "Roll back")
    gone = _index(steps, lambda s: s.get("expect_not") == "self_test_{sid} changed")
    between = steps[back:gone]
    assert {"expect": "uncommitted", "timeout": 15000} in between
    assert any(s.get("click") == "Commit all" for s in between)


def test_the_metamodel_tabs_mapping_is_given_its_source():
    steps = _journey("metamodel: a type of the run's own")
    i = _index(steps, lambda s: s.get("click") == "+ Mapping")
    assert steps[i + 1] == {"select": "Source entity type", "option": "Self-test type {sid}", "within": "[role=dialog]"}


def test_a_merge_takes_three_nexts_after_reading_both_models():
    from eax.testing import ui_flows as F
    steps = F._merge_through("to-child", "x", True)
    read = _index(steps, lambda s: s.get("click") == "Read and compare")
    merge = _index(steps, lambda s: s.get("click") == "Merge")
    assert [s.get("click") for s in steps[read + 1:merge]] == ["Next", "Next", "Next"]
    jsx = (WEB / "ModelAdmin.jsx").read_text(encoding="utf-8")
    assert 'const STEPS = ["What and how", "By type", "By item", "Conflicts", "Confirm"];' in jsx and "setStep(1);" in jsx


def test_the_move_to_the_archive_is_waited_for():
    steps = _journey("model copies: a separate copy made")
    i = _index(steps, lambda s: s.get("click") == "Move to the archive")
    assert steps[i + 1] == {"expect_not": "Type the model's name", "timeout": 180000}
    assert steps[i + 2]["open"] == "#/archive"
    assert 'window.location.hash = "#/archive"; onClose();' in (WEB / "Archive.jsx").read_text(encoding="utf-8")


def test_the_gaps_journey_shows_the_runs_models_first():
    steps = _journey("gaps into a plan")
    shown = _index(steps, lambda s: s.get("choose") == "Show self-test runs")
    store = _index(steps, lambda s: s.get("select") == "Store the gaps in")
    assert shown < store


def test_a_long_document_is_made_a_pdf_from_its_start_only():
    sys.path.insert(0, str(ROOT / "tests"))
    from test_r5_6_documents_as_pdf import CHARS, _start
    text = "\n".join("x" * 5000 for _ in range(200))              # decisions.md: few lines, each very long
    out = _start(text)
    assert len(out) <= CHARS and out.splitlines()[0] == "x" * 5000 and len(out.splitlines()) == CHARS // 5001
