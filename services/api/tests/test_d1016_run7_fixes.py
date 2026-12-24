"""D1016: what run 7 (30 Nov 2026) found. The scheduled 08:00 smoke test and the full test's self-test ended each other
(the full test now waits for a self-test that is running); the smoke test swept every pop-up (only the full one does
now); backup-cases recorded its folder as a Windows path (a name now); the deploy repository's compose file had an
empty volumes: for Library (taken out now, so the basic install starts); a refused save in the content framework
picker became a script error; and SonarQube's code findings in the code written this week."""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eaxcli import stack  # noqa: E402

WEB = ROOT / "services/web/src"


def test_the_full_test_waits_for_a_self_test_that_is_running(monkeypatch, tmp_path):
    monkeypatch.setattr(stack, "WORK", tmp_path)
    said = []
    assert stack.wait_for_self_test(lambda *a: said.append(a[0])) is True and said == []
    beat = tmp_path / "tests" / "20261130T060233Z" / ".alive"
    beat.parent.mkdir(parents=True)
    beat.write_text("1")
    clock = [1000.0]

    def sleep(s):
        clock[0] += s
        if clock[0] > 1100:                                 # the smoke test finishes: its heartbeat stops
            old = time.time() - 10 * 60
            os.utime(beat, (old, old))
    assert stack.wait_for_self_test(lambda *a: said.append(a[0]), clock=lambda: clock[0], sleep=sleep) is True
    assert said[0].startswith("Another self-test is running (20261130T060233Z)") and "it has finished" in said[-1]


def test_it_goes_on_beside_one_that_never_ends(monkeypatch, tmp_path):
    monkeypatch.setattr(stack, "WORK", tmp_path)
    beat = tmp_path / "tests" / "x" / ".alive"
    beat.parent.mkdir(parents=True)
    beat.write_text("1")
    clock = [0.0]

    def sleep(s):
        clock[0] += s
        beat.write_text("1")                                # still beating
    said = []
    assert stack.wait_for_self_test(lambda *a: said.append(a[0]), minutes=2, clock=lambda: clock[0], sleep=sleep) is False
    assert "still running after 2 minutes" in said[-1]


def test_every_eax_test_waits_before_building_the_runner():
    src = (ROOT / "eaxcli/main.py").read_text(encoding="utf-8")
    assert src.index("stack.wait_for_self_test(say)") < src.index('say("Preparing the test runner...')


def test_a_smoke_test_does_not_sweep_the_pop_ups():
    src = (ROOT / "services/api/eax/testing/ui_journeys.py").read_text(encoding="utf-8")
    assert "if not repeat and not smoke:" in src


def test_backup_cases_records_its_folder_by_name():
    src = (ROOT / "eaxcli/backup_cases.py").read_text(encoding="utf-8")
    assert '"folder": c.folder.name' in src and '"folder": str(c.folder)' not in src


def test_a_refused_save_in_the_area_picker_is_never_a_script_error():
    s = (WEB / "CfAreaPicker.jsx").read_text(encoding="utf-8")
    assert "try { await onSave(list); setOpen(false); } catch { /* shown on top already */ } finally" in s


def _deploy():
    import importlib.util
    spec = importlib.util.spec_from_file_location("deploy_repo", ROOT / "tools/deploy_repo.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_a_volumes_key_left_empty_is_taken_out():
    d = _deploy()
    lines = ["services:", "  library:", "    image: x", "    volumes:", "      # the documents (in the image)",
             "    networks: [a]", "  api:", "    volumes:", "      - ./a:/a", "volumes:", "  db-data:"]
    assert d.drop_empty_keys(lines) == ["services:", "  library:", "    image: x", "    networks: [a]", "  api:",
                                        "    volumes:", "      - ./a:/a", "volumes:", "  db-data:"]


def test_the_deploy_repositorys_compose_file_has_no_empty_volumes():
    yaml = pytest.importorskip("yaml")
    d = _deploy()
    y = yaml.safe_load(d.compose_for_deploy((ROOT / "docker-compose.yml").read_text(encoding="utf-8")))
    bad = [k for k, v in y["services"].items() if v and "volumes" in v and not isinstance(v["volumes"], list)]
    assert not bad, bad


def test_sonarqubes_code_findings_of_this_week_are_fixed():
    # Viewpoints.jsx, which no screen showed (D1203), is gone (19.6.1): nothing may bring it back by an import
    assert not (WEB / "Viewpoints.jsx").exists()
    assert not [f.name for f in WEB.glob("*.js*") if '"./Viewpoints"' in f.read_text(encoding="utf-8")]
    assert 'm.replace(/\\.+$/, "")' not in (WEB / "errorText.js").read_text(encoding="utf-8")
    src = (ROOT / "services/api/eax/testing/ui_popups.py").read_text(encoding="utf-8")
    assert 'r"^pop-up: .* \\((#/' not in src and 'n.rfind(" (#/")' in src
