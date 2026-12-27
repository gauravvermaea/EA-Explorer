"""D1290: ZAP's Java gets a ceiling (owner, 27 Dec 2026, 06:34: "Yes add ZAP cealing"). zap.sh gives Java a quarter of the
machine's memory; the full test of 27 Dec peaked at 12.9 GB in ZAP's full scan, 4.5 to 6 GB of it ZAP's. Every ZAP scan
(baseline, signed-in, full) passes "-z -Xmx2g": the packaged scans hand -z to zap.sh, which takes an argument starting
with -Xmx as Java's. Nothing is stopped or capped from outside. What can be abused here: EAX_TEST_ZAP_MEMORY reaches a
command line only as a number and m or g."""

from __future__ import annotations

import importlib.util
from pathlib import Path

OPS = Path(__file__).resolve().parents[3] / "services" / "ops"


def _mod(name: str):
    spec = importlib.util.spec_from_file_location(f"{name}_d1290", OPS / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_every_zap_scan_has_the_ceiling():
    tr = (OPS / "testruns.py").read_text(encoding="utf-8")
    assert tr.count("*zap_memory()]") == 2                       # the baseline and the signed-in scan
    at = (OPS / "attackscans.py").read_text(encoding="utf-8")
    assert '"-m", "10", "-T", "60", *_zap_memory()]' in at       # the full scan


def test_the_size_is_checked(monkeypatch):
    at = _mod("attackscans")
    monkeypatch.delenv("EAX_TEST_ZAP_MEMORY", raising=False)
    assert at._zap_memory() == ["-z", "-Xmx2g"]
    monkeypatch.setenv("EAX_TEST_ZAP_MEMORY", "1536m")
    assert at._zap_memory() == ["-z", "-Xmx1536m"]
    for bad in ("2g -Dx=1", "-1g", "0g", "lots", "2g; rm"):
        monkeypatch.setenv("EAX_TEST_ZAP_MEMORY", bad)
        assert at._zap_memory() == []                            # never on a command line: ZAP sizes itself


def test_never_a_docker_memory_cap():
    for f in ("testruns.py", "attackscans.py"):
        src = (OPS / f).read_text(encoding="utf-8")
        assert '"--memory"' not in src and "--memory=" not in src
