"""D1298: the dev check of 27 Dec 2026 (before the full test, on the owner's Windows laptop) failed 8 tests that pass
elsewhere. Two were test faults, fixed here: the test bench's data compared byte for byte, so the 5 XML and Markdown
files a Windows checkout writes with CRLF were "not as built"; and the change log's owner tests set
EAX_CHANGELOG_DB_URL empty, which in the dev check's container fell back to that installation's own setting through
its Docker secret (config._env). The other 6 need the owner: Viewpoints.jsx still on the laptop (git rm, 3 tests) and
three guides changed since printed (eax site pdfs, 1 test; the popups 2 go with Viewpoints.jsx).
What can be abused here: nothing: test code and a comparison that ignores line endings only in text files."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from testbench.data import build as B  # noqa: E402


def test_a_windows_checkout_of_the_test_bench_data_is_as_built(tmp_path):
    for name, (data, _w, _u) in B.files().items():
        p = tmp_path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        # as a Windows checkout writes it: CRLF once (a file read from a Windows checkout has CRLF already: the dev check
        # of 28 Dec 2026 made it CR CR LF, D1330)
        p.write_bytes(data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n") if name.endswith(B.TEXT) else data)
    assert B.check(tmp_path) == []
    xml = next(n for n in B.files() if n.endswith(".xml"))
    (tmp_path / xml).write_bytes(b"<changed/>")
    assert B.check(tmp_path) == [xml]                              # what changes is still found


def test_the_change_log_tests_read_no_docker_secret():
    src = (ROOT / "services/api/tests/test_d1274_database_owner.py").read_text(encoding="utf-8")
    assert 'monkeypatch.setattr(config, "secret", lambda name: "")' in src
