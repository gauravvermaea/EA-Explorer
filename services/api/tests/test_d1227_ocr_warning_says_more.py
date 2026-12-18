"""The OCR suite's O7 warning says enough to look into (D1227: the full test of 17 Dec 2026 gave only "not read yet")."""

from __future__ import annotations

import inspect
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from eaxcli import ocr_test  # noqa: E402


def test_the_warning_says_whether_it_was_asked_and_the_queue_now():
    src = inspect.getsource(ocr_test)
    assert "asked to read it: {'yes' if asked is True else asked}" in src
    assert "the OCR queue now: {q.get('waiting', '?')} waiting, {q.get('parked', '?')} parked" in src
