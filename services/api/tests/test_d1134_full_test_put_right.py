"""D1134 (owner, 9 Dec 2026, 04:36: "Please check test results doesnt look like everything ran"; 04:44: "yes fix them"):
the full test's SonarQube findings in code put right without changing what the code does."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from eaxcli import fullreport as F  # noqa: E402

spec = importlib.util.spec_from_file_location("build_website_d1134", REPO / "tools" / "build_website.py")
W = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = W       # its dataclasses look their module up
spec.loader.exec_module(W)


def test_pytests_summary_line_is_read_line_by_line(tmp_path):
    log = tmp_path / "dev.log"
    log.write_text("== test session starts ==\nFAILED tests/a.py::x - why (in 2s)\n"
                   "================ 3 failed, 10 passed, 2 errors in 41.20s ================\nafter\n", encoding="utf-8")
    assert F.unit_counts(log) == (5, 10)
    log.write_text("=== 16 failed, 4657 passed in 900.1s ===\n", encoding="utf-8")
    assert F.unit_counts(log) == (16, 4657)
    log.write_text("no summary here\n", encoding="utf-8")
    assert F.unit_counts(log) is None
    assert F.unit_counts(tmp_path / "missing.log") is None


def test_the_builders_notes_in_brackets_come_out_and_nothing_else():
    md = ("Every feature (D863), on one page (R16.3; owner, 22 Nov 2026). Made with care (and coffee), "
          "since phase 13 (phase 13.0.4) and MOD-12 (MOD-12). A model (the ArchiMate 4 one) stays.")
    out = W.without_notes(md)
    assert out == "Every feature, on one page. Made with care (and coffee), since phase 13 and MOD-12. A model (the ArchiMate 4 one) stays."
    assert not hasattr(W, "NOTES")


def test_the_operating_models_form_has_no_key_handler_on_its_box_and_no_autofocus():
    jsx = (REPO / "services" / "web" / "src" / "OperatingModels.jsx").read_text(encoding="utf-8")
    assert '<div className="om-form">' in jsx and "autoFocus=" not in jsx
    assert 'document.addEventListener("keydown", esc)' in jsx and "mainRef.current?.focus()" in jsx
    assert 'import { useEffect, useRef, useState } from "react";' in jsx


def test_sonarqube_does_not_read_the_ignored_folders():
    props = (REPO / "sonar-project.properties").read_text(encoding="utf-8")
    line = next(x for x in props.splitlines() if x.startswith("sonar.exclusions="))
    for folder in ("lite/build/**", "videos/**", "documentation/**", "library/**", "channel/**"):
        assert folder in line, folder
