"""D1039: what the full test of 1 Dec 2026 found, fixed.

The release test's basic install hung (docker compose, started by cmd.exe, still creating containers an hour later):
at its time limit the command is now stopped with everything it started, so the test ends, cleans up and starts this
installation again. SonarQube's findings that were code to change: a promise left floating on the deploy page, an
address example that looked like a real network, two functions that always returned the same value from several places,
datetime.utcnow, and a browser test file Sonar did not see tests in."""
from __future__ import annotations

import ast
import json
import re
import sys
import time
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from eaxcli import release_test as R  # noqa: E402


# ---------------------------------------------------------------- the release test is never left waiting
def test_a_command_that_ends_gives_its_code_and_output(tmp_path):
    code, out = R.Test._run([sys.executable, "-c", "print('made'); raise SystemExit(3)"], tmp_path, None, 60)
    assert code == 3 and "made" in out


def test_a_missing_program_is_said(tmp_path):
    code, out = R.Test._run(["no-such-program-d1039"], tmp_path, None, 60)
    assert code == -2 and "is not here" in out


def test_at_the_time_limit_it_and_what_it_started_are_stopped(tmp_path):
    """The case of 1 Dec: the command starts a child that keeps the output open and never ends (cmd.exe and docker
    compose). Before D1039 the wait went on after the time limit; now it ends within seconds."""
    mark = tmp_path / "child.pid"
    parent = ("import subprocess, sys, time; "
              f"c = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(600)']); "
              f"open(r'{mark}', 'w').write(str(c.pid)); print('started', flush=True); time.sleep(600)")
    t0 = time.monotonic()
    code, out = R.Test._run([sys.executable, "-c", parent], tmp_path, None, 2)
    took = time.monotonic() - t0
    assert code == -1 and "everything it started were stopped" in out, out
    assert took < 90, f"the wait went on for {took:.0f} seconds after a 2 second limit"
    if sys.platform != "win32" and mark.exists():          # the child is gone too
        pid = int(mark.read_text())
        time.sleep(0.5)
        stat = Path(f"/proc/{pid}/stat")                    # no ps in the test runner (dev check, 1 Dec 2026)
        state = stat.read_text().rsplit(")", 1)[1].split()[0] if stat.exists() else ""
        assert state in ("", "Z", "X"), f"the child {pid} is still running ({state})"


def test_the_basic_install_has_a_time_limit_under_two_hours():
    src = (REPO / "eaxcli" / "release_test.py").read_text(encoding="utf-8")
    m = re.search(r't\.sh\("the basic install", cmd, cwd=f, env=env, seconds=([^)]+)\)', src)
    assert m and eval(m.group(1), {}) <= 90 * 60   # noqa: S307 - a number written in the code


def test_kill_tree_uses_the_whole_tree():
    src = (REPO / "eaxcli" / "release_test.py").read_text(encoding="utf-8")
    assert '"taskkill", "/PID", str(pid), "/T", "/F"' in src and "os.killpg" in src
    assert "CREATE_NEW_PROCESS_GROUP" in src and "start_new_session" in src


# ---------------------------------------------------------------- SonarQube's findings that were code
def _returns(path: Path, name: str) -> list[ast.Return]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name)
    return [n for n in ast.walk(fn) if isinstance(n, ast.Return)]


@pytest.mark.parametrize("path,name", [("deploy/repo/cloud/eax_cloud.py", "cmd_secret"), ("eaxcli/upgrade.py", "decide")])
def test_a_function_that_always_gives_the_same_value_returns_once(path, name):
    """python:S3516: one return, not the same value from several places."""
    assert len(_returns(REPO / path, name)) == 1


def test_the_secret_command_still_never_logs():
    src = (REPO / "deploy" / "repo" / "cloud" / "eax_cloud.py").read_text(encoding="utf-8")
    body = src[src.index("def cmd_secret("):src.index("def cmd_logs(")]
    assert "_secret_show(" in body and "_secret_set(" in body
    assert "run(" not in body.replace("subprocess.run(", "")
    assert 'print(f"{name}: {value}")' in body and "getpass" in body


def test_no_utcnow():
    """python:S6903: datetime.utcnow is naive and deprecated."""
    for p in ("deploy/repo/cloud/eax_cloud.py", "eaxcli/release_test.py", "eaxcli/upgrade.py"):
        assert "utcnow(" not in (REPO / p).read_text(encoding="utf-8"), p


def test_the_upgrade_still_asks_and_leaves_or_rolls_back(monkeypatch):
    from eaxcli import upgrade as U
    u = U.Upgrade.__new__(U.Upgrade)
    u.steps, u.unattended = [], False
    answers = iter(["maybe", "LEAVE"])
    u.ask = lambda _q: next(answers)
    monkeypatch.setattr(U, "say", lambda *a, **k: None)
    assert u.decide("14.8.0", "The upgrade") == 1
    assert u.steps[-1][2] == "the person chose to leave it"
    u.steps, u.unattended = [], True
    assert u.decide("14.8.0", "The upgrade") == 1 and "no one to ask" in u.steps[-1][2]


@pytest.mark.parametrize("path", ["deploy/repo/index.html", "services/web/public/deploy/deploy.js"])
def test_the_deploy_page_marks_its_unawaited_promise(path):
    """javascript:S9383: loadReleases catches its own errors; its promise is marked as not awaited."""
    src = (REPO / path).read_text(encoding="utf-8")
    assert "\nvoid loadReleases();" in src and not re.search(r"^loadReleases\(\);", src, re.M)


def test_the_address_example_is_a_documentation_range():
    """javascript:S1313: the setup guide's example (eaxcli/setup.py, copied into deploy.js) is RFC 5737's, not a
    network someone might have."""
    from eaxcli import setup as S
    assert S.PARAMS["ADDRESS"][1] == "192.0.2.0/24"
    js = (REPO / "services/web/public/deploy/deploy.js").read_text(encoding="utf-8")
    assert '"example":"192.0.2.0/24"' in js and "10.20.0.0/16" not in js
    assert "10.20.0.0/16" not in (REPO / "eaxcli/setup.py").read_text(encoding="utf-8")


def test_the_error_words_browser_test_is_written_as_tests():
    """javascript:S2187: node:test tests, so Sonar sees them; node still runs them as before (D1007's test)."""
    src = (REPO / "services/web/tests/error_text.test.mjs").read_text(encoding="utf-8")
    assert 'import test from "node:test";' in src and src.count("\ntest(") >= 4
    assert "process.exit" not in src


# ---------------------------------------------------------------- accepted in the owner's words (1 Dec 2026, 11:12)
def _accepted():
    return json.loads((REPO / "services/api/eax/testing/sonar_accepted.json").read_text(encoding="utf-8"))["accepted"]


@pytest.mark.parametrize("rule,file", [
    ("python:S5332", "deploy/repo/cloud/eax_cloud.py"), ("python:S5332", "tools/cloud_spec.py"),
    ("python:S5332", "eaxcli/remote_test.py"), ("python:S5332", "eaxcli/sync_sim.py"),
    ("python:S5332", "services/api/eax/testing/replication.py"),
    ("terraform:S6258", "deploy/repo/cloud/terraform/aws/main.tf"), ("terraform:S6383", "deploy/repo/cloud/terraform/azure/main.tf"),
    ("terraform:S8847", "deploy/repo/cloud/terraform/azure/main.tf"), ("terraform:S6378", "deploy/repo/cloud/terraform/azure/main.tf"),
    ("terraform:S6382", "deploy/repo/cloud/terraform/azure/main.tf")])
def test_the_http_and_terraform_findings_are_accepted_with_the_owners_words(rule, file):
    from eax.testing import sonar
    a = sonar.is_accepted({"rule": rule, "component": "eax:" + file, "file": file, "line": 1}, _accepted())
    assert a and "owner, 1 Dec 2026, 11:12" in a["by"] and ("http findings" in a["by"] or "terraform" in a["by"])


@pytest.mark.parametrize("rule,file", [("python:S5527", "services/api/eax/app.py"), ("python:S4830", "eaxcli/core.py"),
                                       ("python:S5332", "services/api/eax/app.py"), ("terraform:S6258", "deploy/terraform/main.tf")])
def test_nothing_else_is_accepted_by_these_words(rule, file):
    """The owner's words cover http, the cloud's Terraform and eax test --url --insecure: nothing elsewhere."""
    from eax.testing import sonar
    a = sonar.is_accepted({"rule": rule, "component": "eax:" + file, "file": file, "line": 1}, _accepted())
    assert not a or "D1039" not in a.get("by", "")


@pytest.mark.parametrize("rule", ["python:S5527", "python:S4830"])
def test_the_insecure_option_is_accepted_with_the_owners_choice(rule):
    from eax.testing import sonar
    a = sonar.is_accepted({"rule": rule, "component": "eax:eaxcli/remote_test.py", "line": 52}, _accepted())
    assert a and "owner, 1 Dec 2026, 14:05" in a["by"] and "--insecure" in a["by"]
