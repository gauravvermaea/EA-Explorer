"""D1391: the site mirror test's simulated Site 2 printed a traceback each time Site 1 closed its connection
(BrokenPipeError, 45 in the full test of 1 Jan 2027, every check passed). Those are now quiet; anything else is still
printed."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
_spec = importlib.util.spec_from_file_location("sync_sim_d1391", REPO / "eaxcli" / "sync_sim.py")
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def _handled(exc, capsys):
    srv = S.QuietServer.__new__(S.QuietServer)
    try:
        raise exc
    except Exception:  # noqa: BLE001 - handle_error reads the exception being handled
        srv.handle_error(None, ("172.19.0.5", 51428))
    return capsys.readouterr()


def test_a_closed_connection_is_quiet(capsys):
    for exc in (BrokenPipeError(32, "Broken pipe"), ConnectionResetError(104, "reset")):
        out = _handled(exc, capsys)
        assert "Exception occurred" not in out.out + out.err


def test_anything_else_is_still_printed(capsys):
    out = _handled(ValueError("a real fault"), capsys)
    assert "Exception occurred" in out.out + out.err and "a real fault" in out.out + out.err


def test_site_2_uses_it():
    assert "QuietServer((\"0.0.0.0\", self.port), H)" in (REPO / "eaxcli" / "sync_sim.py").read_text(encoding="utf-8")
