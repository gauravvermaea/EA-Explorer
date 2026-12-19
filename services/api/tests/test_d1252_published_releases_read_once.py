"""D1252 (the full test of 19 Dec 2026: the release pack and lifecycle tests both stopped at once: "GitHub refused: its
limit on calls without a sign-in is reached until 10:38 UTC"): during the release, upgrade, release pack and lifecycle
tests, GitHub's published releases are read once and kept for the run (EAX_RELEASES_MEMO, a file in work/tests), not
asked again by each test. A site's updater and the operations helper never set it, so they always ask GitHub.

What can be abused here: a stale or planted list of releases. It is used only while the full test has set the variable,
is at most MEMO_HOURS old, and is a file in the installation's own work folder; a fetcher passed in (the tests, a
mirror) never reads or writes it.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from eaxcli import releases as R  # noqa: E402

URL = R.DEFAULT_REPO
ROWS = [{"tag_name": "v19.0.1", "name": "19.0.1", "draft": False, "prerelease": False, "body": "", "published_at": "x"},
        {"tag_name": "v19.0.0", "name": "19.0.0", "draft": False, "prerelease": False, "body": "", "published_at": "x"}]


def test_read_once_then_kept_for_the_run(tmp_path, monkeypatch):
    memo = tmp_path / "published-releases.json"
    monkeypatch.setenv(R.MEMO, str(memo))
    calls = []

    def get(url, timeout=20):
        calls.append(url)
        return ROWS
    monkeypatch.setattr(R, "_get_json", get)
    first = R.github_releases(URL)
    assert [r["version"] for r in first] == ["19.0.1", "19.0.0"] and len(calls) == 1 and memo.is_file()

    def refused(url, timeout=20):
        raise R.ReleaseError("GitHub refused: its limit on calls without a sign-in is reached")
    monkeypatch.setattr(R, "_get_json", refused)
    assert R.github_releases(URL) == first                            # the run's other tests: no call to GitHub
    assert [r["version"] for r in R.offered_releases(URL, "prod")] == ["19.0.1", "19.0.0"]


def test_never_kept_outside_a_full_test(tmp_path, monkeypatch):
    monkeypatch.delenv(R.MEMO, raising=False)
    calls = []
    monkeypatch.setattr(R, "_get_json", lambda url, timeout=20: calls.append(url) or ROWS)
    R.github_releases(URL)
    R.github_releases(URL)
    assert len(calls) == 2                                            # a site always asks GitHub


def test_too_old_or_broken_is_read_again(tmp_path, monkeypatch):
    memo = tmp_path / "m.json"
    monkeypatch.setenv(R.MEMO, str(memo))
    memo.write_text(json.dumps({URL: {"at": time.time() - (R.MEMO_HOURS + 1) * 3600, "releases": []}}), encoding="utf-8")
    calls = []
    monkeypatch.setattr(R, "_get_json", lambda url, timeout=20: calls.append(url) or ROWS)
    assert len(R.github_releases(URL)) == 2 and len(calls) == 1
    memo.write_text("not json", encoding="utf-8")
    assert len(R.github_releases(URL)) == 2 and len(calls) == 2


def test_a_fetcher_passed_in_never_uses_it(tmp_path, monkeypatch):
    memo = tmp_path / "m.json"
    monkeypatch.setenv(R.MEMO, str(memo))
    R.github_releases(URL, fetcher=lambda url: ROWS)
    assert not memo.exists()


def test_the_full_test_sets_it_for_those_tests_only():
    src = (REPO / "eaxcli/main.py").read_text(encoding="utf-8")
    on = src.index("os.environ[MEMO] = str(WORK / \"tests\" / f\"published-releases-")
    off = src.index("os.environ.pop(MEMO, None)")
    assert src.index("os.environ[KEEP_STOPPED] = \"1\"") < on < src.index("release_test.main([])") < off
    assert src.index("lifecycle_test.main([])") < off
