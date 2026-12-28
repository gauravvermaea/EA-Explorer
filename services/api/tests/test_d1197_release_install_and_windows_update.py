"""D1197: what the full test of 15 Dec 2026 found on the way a release is installed, upgraded and tested, put right.

1. The test runner on a release installation: the basic install with /test ended "READY, but the smoke test failed" at
   once, on every release (the upgrade test of 15 Dec 2026, three times), because a release installation has nothing to
   build the runner from and the installer did not pull it. eax test pulls it there now; the basic installers pull it
   when the smoke test is asked for; the upgrade test pulls each older release's runner first.
2. eax update on Windows: the operations helper refused to start the updater (WINDOWS_REFUSED), so no Windows
   installation could be updated. Now it writes work/updates/host-run.json and eax.ps1 runs the updater on the computer
   itself (eaxcli/hostupdate.py), its calls to the helper and the API made through docker compose exec.
3. The upgrade test, for now, also goes from the newest 18 to the latest (owner, 15 Dec 2026, 09:33).
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from eaxcli import hostupdate as H  # noqa: E402
from eaxcli import updater as U  # noqa: E402
from eaxcli import upgrade_test as UT  # noqa: E402


def _text(rel: str) -> str:
    return (REPO / rel).read_text(encoding="utf-8")


# ---------------------------------------------------------------- 1. the test runner on a release installation
def test_eax_test_pulls_the_runner_on_a_release_installation_and_builds_it_from_code():
    ps1 = _text("eax.ps1")
    fn = ps1[ps1.index("function Get-TestRunner"):ps1.index("function Invoke-HostUpdate")]
    assert '(Get-Setting "EAX_IMAGES_FROM" "") -eq "registry"' in fn and "images pull --with-tests --missing" in fn
    assert 'Invoke-Compose @("--profile", "test", "build", "testrunner")' in fn          # from the code: built, as before
    test = ps1[ps1.index('"test" {     # the self-test'):ps1.index('"standby" {')]
    assert test.count("Get-TestRunner") == 2 and "build\", \"testrunner\")" not in test   # --build and a run alike
    sh = _text("eax.sh")
    fn = sh[sh.index("test_runner() {"):sh.index("\n}", sh.index("test_runner() {"))]
    assert '"$(setting EAX_IMAGES_FROM)" = registry' in fn and "images pull --with-tests --missing" in fn
    test = sh[sh.index("  test) shift"):sh.index("  standby)")]
    assert test.count("test_runner") == 2 and "compose --profile test build testrunner" not in test


def test_the_basic_installers_pull_the_runner_when_the_smoke_test_is_asked_for():
    cmd = _text("deploy/repo/downloads/ea-explorer-basic.cmd")
    assert '$Pull = if ($RunSmoke) { "eax.cmd images pull --missing --with-tests" } else { "eax.cmd images pull --missing" }' in cmd
    assert "(Run $Pull $Folder)" in cmd and cmd.index("$Pull =") < cmd.index('Run "eax.cmd test smoke"')
    sh = _text("deploy/repo/downloads/ea-explorer-basic.sh")
    assert '$D bash ./eax images pull --missing $([ -n "$TEST" ] && echo --with-tests)' in sh


def test_the_images_command_pulls_the_runner_with_with_tests(monkeypatch):
    from eaxcli import images as I
    ran = []
    monkeypatch.setattr(I, "wanted_version", lambda: "19.5.0")
    monkeypatch.setattr(I, "registry", lambda: "eaexplorer/")
    monkeypatch.setattr(I, "say", lambda *a, **k: None)

    def run(cmd):
        ran.append(cmd)
        return (1 if cmd[:3] == ["docker", "image", "inspect"] else 0), ""
    assert I.pull_main(["--with-tests", "--missing"], run=run) == 0
    assert ["docker", "pull", "--quiet", "eaexplorer/testrunner:19.5.0"] in ran
    assert ["docker", "tag", "eaexplorer/testrunner:19.5.0", "eaexplorer/testrunner:19.5.0"] in ran


# ---------------------------------------------------------------- 2. eax update on Windows
def _ops_updates(tmp_path, monkeypatch):
    monkeypatch.setenv("EAX_WORK_MOUNT", str(tmp_path / "work"))
    monkeypatch.setenv("EAX_REPO_MOUNT", str(REPO))
    spec = importlib.util.spec_from_file_location("ops_updates_d1197", REPO / "services" / "ops" / "updates.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_on_windows_the_helper_leaves_the_update_to_eax_in_powershell(tmp_path, monkeypatch):
    m = _ops_updates(tmp_path, monkeypatch)
    monkeypatch.setattr(m, "_me", lambda: {"project": "eaexplorer", "image": "eaexplorer/ops:19.5.0",
                                           "install": "C:/EA", "inside": "/eax-install", "windows": True})
    monkeypatch.setattr(m, "updater_running", lambda: None)
    with pytest.raises(RuntimeError, match="from PowerShell"):              # the web and the scheduler: refused, as before
        m._start_container("u1", ["run", "--id", "u1"])
    assert m._start_container("u1", ["run", "--id", "u1"], host=True) == "this window (Windows)"
    got = json.loads((tmp_path / "work" / "updates" / "host-run.json").read_text(encoding="utf-8"))
    assert got["id"] == "u1" and got["args"] == ["run", "--id", "u1"] and got["project"] == "eaexplorer"
    assert m._follow("u1", on_host=True) == 0                                 # nothing to follow: eax.ps1 runs it next


def test_eax_update_rollback_and_retry_ask_for_the_window_and_the_web_does_not():
    src = _text("services/ops/updates.py")
    cli = src[src.index("def cli(args"):]
    assert 'decide("rollback", who, host=True)' in cli and 'decide("retry", who, host=True)' in cli
    assert '"host": not at' in cli                                            # now, not scheduled (the helper starts those)
    api = src[:src.index("def cli(args")]
    assert "def start(body: dict)" in api and '**({"host": True} if body.get("host") else {})' in api


def test_eax_ps1_runs_the_prepared_update_in_its_window():
    ps1 = _text("eax.ps1")
    fn = ps1[ps1.index("function Invoke-HostUpdate"):ps1.index("function Invoke-Interactive")]
    assert 'Test-Path (Join-Path $PSScriptRoot "work/updates/host-run.json")' in fn
    assert '& (Join-Path $PSScriptRoot "eaxpy.ps1") update-here' in fn and "exit ${LASTEXITCODE}" in fn
    assert '"update" { Start-BackupHelpers; Invoke-Interactive @("ops", "python3", "/app/ops.py", "update") $RestArgs; Invoke-HostUpdate }' in ps1
    assert '"rollback" { Start-BackupHelpers; Invoke-Interactive @("ops", "python3", "/app/ops.py", "rollback") $RestArgs; Invoke-HostUpdate }' in ps1
    main = _text("eaxcli/main.py")
    assert 'command == "update-here"' in main and "hostupdate.main(rest)" in main


def _installation(tmp_path: Path) -> Path:
    root = tmp_path / "EA"
    (root / "work" / "updates").mkdir(parents=True)
    (root / "eaxcli").mkdir()
    (root / "eaxcli" / "updater.py").write_text("# the installation's own updater\n", encoding="utf-8")
    (root / "work" / "eaexplorer.env").write_text("EAX_DEPLOYMENT=laptop\n", encoding="utf-8")
    (root / "work" / "compose-project").write_text("eaexplorer-x\n", encoding="utf-8")
    return root


def test_the_prepared_update_runs_once_with_the_updater_copied_aside(tmp_path):
    root = _installation(tmp_path)
    f = root / "work" / "updates" / "host-run.json"
    f.write_text(json.dumps({"id": "20261215T1000-ab12", "args": ["run", "--id", "20261215T1000-ab12"],
                             "project": "eaexplorer-x"}), encoding="utf-8")
    seen = []

    def run(cmd, cwd, env):
        seen.append((cmd, cwd, env))
        return 0
    assert H.main([], root=root, run=run) == 0
    cmd, cwd, env = seen[0]
    copied = root / "work" / "updates" / "20261215T1000-ab12" / "runner" / "eaxcli" / "updater.py"
    assert cmd == [sys.executable, str(copied), "run", "--id", "20261215T1000-ab12"] and copied.is_file()
    assert cwd == str(root) and env["EAX_UPDATER_ON_HOST"] == "1" and env["COMPOSE_PROJECT_NAME"] == "eaexplorer-x"
    assert not f.exists()                                                      # once only
    assert H.main([], root=root, run=run) == 0 and len(seen) == 1              # nothing prepared: nothing run


def test_a_prepared_update_that_is_not_one_is_refused(tmp_path):
    root = _installation(tmp_path)
    (root / "work" / "updates" / "host-run.json").write_text(json.dumps({"id": "../x", "args": ["run"]}), encoding="utf-8")
    assert H.main([], root=root, run=lambda *a, **k: 0) == 1
    (root / "work" / "updates" / "host-run.json").write_text(json.dumps({"id": "u1", "args": ["rm", "-rf"]}), encoding="utf-8")
    assert H.main([], root=root, run=lambda *a, **k: 0) == 1


def test_an_older_installation_is_updated_with_this_releases_updater(tmp_path):
    """Releases before 19.5.0 on Windows: their helper still refuses, so --bootstrap writes the request as the helper
    would and runs this release's updater (eax test upgrade does so; the release notes give it to those who update by
    hand)."""
    root = _installation(tmp_path)
    seen = []
    assert H.main(["--bootstrap", "--to", "19.0.1", "--channel", "rc", "--root", str(root)],
                  run=lambda cmd, cwd, env: seen.append((cmd, env)) or 0) == 0
    cmd, env = seen[0]
    uid = cmd[-1]
    req = json.loads((root / "work" / "updates" / uid / "request.json").read_text(encoding="utf-8"))
    assert req["to"] == "19.0.1" and req["steps"] == ["v19.0.1"] and req["channel"] == "rc"
    assert req["url"] == "https://github.com/gauravvermaea/EA-Explorer"
    runner = root / "work" / "updates" / uid / "runner" / "eaxcli"
    assert cmd[1] == str(runner / "updater.py") and (runner / "hostupdate.py").is_file()   # this release's, not its own
    assert cmd[2:4] == ["run", "--id"] and env["EAX_UPDATER_ON_HOST"] == "1"
    assert H.main(["--bootstrap", "--to", "latest", "--root", str(root)], run=lambda *a, **k: 0) == 2
    assert H.main(["--bootstrap", "--to", "19.0.1", "--root", str(tmp_path / "nowhere")], run=lambda *a, **k: 0) == 2


def test_on_the_computer_the_updater_reaches_the_helper_through_docker_compose_exec(tmp_path, monkeypatch):
    root = _installation(tmp_path)
    monkeypatch.setenv("EAX_UPDATER_ON_HOST", "1")
    env = U.Env(root, "eaexplorer-x")
    calls = []

    class Done:
        returncode, stdout = 0, json.dumps({"status": 200, "body": json.dumps({"state": {"running": False}})}).encode()

    def fake_run(cmd, cwd, input, capture_output, timeout):
        calls.append((cmd, input))
        return Done()
    monkeypatch.setattr(U.subprocess, "run", fake_run)
    assert env.ops("POST", "/backups/backup", {"tag": "t"}) == {"state": {"running": False}}
    cmd, body = calls[0]
    assert cmd[:2] == ["docker", "compose"] and ["-p", "eaexplorer-x"] == cmd[cmd.index("-p"):cmd.index("-p") + 2]
    i = cmd.index("exec")
    assert cmd[i:i + 5] == ["exec", "-T", "ops", "python3", "-c"] and cmd[-3:] == ["POST", "http://127.0.0.1:8090/backups/backup", "30"]
    assert json.loads(body) == {"tag": "t"}
    assert "-e" not in cmd and not any(a.startswith("EAX_OPS_TOKEN=") for a in cmd)   # the token is read in the container
    assert "/run/secrets/EAX_OPS_TOKEN" in U.HTTP_IN_CONTAINER
    assert "headers['X-Ops-Token'] = token()" in U.HTTP_IN_CONTAINER and "127.0.0.1:8090/" in U.HTTP_IN_CONTAINER
    env.heartbeat()
    assert calls[1][0][i + 2] == "api" and calls[1][0][-2] == "http://127.0.0.1:8000/api/v1/heartbeat"

    class Refused:
        returncode, stdout = 0, json.dumps({"status": 409, "body": json.dumps({"message": "busy"})}).encode()
    monkeypatch.setattr(U.subprocess, "run", lambda *a, **k: Refused())
    with pytest.raises(U.UpdateError, match="refused /backups/backup: busy"):
        env.ops("POST", "/backups/backup", {})

    class Gone:
        returncode, stdout = 1, b""
    monkeypatch.setattr(U.subprocess, "run", lambda *a, **k: Gone())
    with pytest.raises(U.UpdateError, match="not reachable"):
        env.ops("GET", "/backups")
    assert env.heartbeat() == {}


def test_in_a_container_the_updater_calls_the_helper_as_before(tmp_path, monkeypatch):
    monkeypatch.delenv("EAX_UPDATER_ON_HOST", raising=False)
    assert not U.Env.on_host()
    src = _text("eaxcli/updater.py")
    assert 'os.environ.get("EAX_OPS_URL", "http://ops:8090") + path' in src


# ---------------------------------------------------------------- 3. the upgrade test
def rel(*versions: str) -> list[dict]:
    return [{"version": v, "tag": f"v{v}"} for v in versions]


def test_the_upgrade_test_also_goes_from_the_first_19():
    """D1253 (owner, 19 Dec 2026, 14:27: "The test we do from 18 to latest make that 19 to latest"): from 19.0.0, the
    first of Release 19, no longer from 18."""
    # D1296 (owner, 27 Dec 2026, 10:35: "Always do this for last 3 releases only"): no longer from 19.0.0 either; the
    # function stays for a major named again
    assert UT.ALSO_FROM == ()
    published = rel("17.1.1", "18.0.0", "18.0.1", "19.0.0", "19.0.1", "19.0.2")
    starts = UT.to_code_starts(published, "19.5.0")
    assert starts == ["19.0.2", "19.0.1"]
    assert UT.also_from(published, "19.5.0", starts) == []
    m = ("19",)
    assert UT.also_from(published, "19.5.0", starts, m) == ["19.0.0"]
    assert UT.also_from(published, "19.5.0", ["19.0.0"], m) == []           # a start already: not twice
    assert UT.path_from(published, "19.0.0", UT.CODE) == ["19.0.1", "19.0.2", UT.CODE]
    later = rel("18.0.1", "19.0.0", "19.0.1", "19.5.0", "19.7.0")
    assert UT.also_from(later, "20.0.0", UT.to_code_starts(later, "20.0.0"), m) == ["19.0.0"]
    assert "18.0.1" not in UT.also_from(published, "19.5.0", starts, m)


def test_on_windows_the_older_releases_are_updated_with_this_codes_updater():
    assert UT.needs_bootstrap("19.0.1", windows=True) and UT.needs_bootstrap("18.0.1", windows=True)
    assert UT.needs_bootstrap("19.5.0", windows=True) and UT.needs_bootstrap("19.6.0", windows=True)    # D1321
    assert not UT.needs_bootstrap("19.6.1", windows=True) and not UT.needs_bootstrap("19.0.1", windows=False)


def test_the_upgrade_test_pulls_each_releases_runner_and_builds_this_codes(monkeypatch, tmp_path):
    t = UT.Test(tmp_path / "f", tmp_path / "rep", True, run=None)
    seen = []

    def fake(cmd, cwd, env, seconds):
        seen.append(cmd)
        if cmd[:3] == ["docker", "image", "inspect"]:
            return 1, "No such image"
        return 0, "READY: the smoke test passed\n" if ("--silent" in cmd or "/silent" in cmd) else "ok"
    t.run_ = fake
    monkeypatch.setattr(UT.os, "name", "posix")
    (tmp_path / "f" / "work").mkdir(parents=True)
    (tmp_path / "f" / "work" / "eaexplorer.env").write_text("EAX_DEPLOYMENT=laptop\n", encoding="utf-8")
    assert UT.install(t, "19.0.1", {}, "2")
    assert ["docker", "image", "inspect", "eaexplorer/testrunner:19.0.1"] in seen
    assert any(c[:3] == ["docker", "pull", "--quiet"] and c[3].endswith("testrunner:19.0.1") for c in seen)
    assert seen.index(next(c for c in seen if c[:2] == ["docker", "pull"])) < \
        seen.index(next(c for c in seen if "/silent" in c or "--silent" in c))  # before its smoke test
    src = _text("eaxcli/upgrade_test.py")
    assert "from .release_test import bake_command" in src   # this code's runner built with its images, as published (D1319)


def test_the_step_up_on_windows_runs_this_codes_updater_then_the_smoke_test(monkeypatch, tmp_path):
    t = UT.Test(tmp_path / "f", tmp_path / "rep", True, run=None)
    seen = []
    t.run_ = lambda cmd, cwd, env, seconds: seen.append(cmd) or (0, "ok")
    monkeypatch.setattr(UT, "needs_bootstrap", lambda cur, windows=None: True)
    assert UT.step_up(t, "19.0.0", "19.0.1", {})[0] == 0
    up = next(c for c in seen if "hostupdate.py" in " ".join(c))
    assert up[1].endswith("hostupdate.py") and up[2:] == ["--bootstrap", "--root", str(tmp_path / "f"), "--to", "19.0.1",
                                                          "--channel", "rc"]
    assert seen[-1][-2:] == ["test", "smoke"]
    assert not any("upgrade" in c and "--from" in c for c in seen)


def test_the_step_up_on_windows_makes_the_dr_check_first_and_goes_on_when_it_fails(monkeypatch, tmp_path):
    """D1200: an older release's own eax upgrade would make the DR check first; its update by this code's updater must
    too, with the same options (strict, the smoke test on the DR copy, then back). D1249 (owner, 19 Dec 2026, 10:10:
    "if upgrade tests fail due to smoke test failing the next upgrade should still be done"): a DR check that fails is a
    warning and the upgrade goes on."""
    t = UT.Test(tmp_path / "f", tmp_path / "rep", True, run=None)
    seen = []
    t.run_ = lambda cmd, cwd, env, seconds: seen.append(cmd) or (0, "ok")
    monkeypatch.setattr(UT, "needs_bootstrap", lambda cur, windows=None: True)
    monkeypatch.setattr(UT.os, "name", "nt")
    assert UT.step_up(t, "19.0.0", "19.0.1", {})[0] == 0
    words = [" ".join(c) for c in seen]
    drill = next(i for i, w in enumerate(words) if "eax-drill.ps1" in w)
    assert drill < next(i for i, w in enumerate(words) if "hostupdate.py" in w)
    for opt in ("-Install", "-Dr", "-Temp", "-SmokeAfter", "-Strict", "-ThenBack"):
        assert opt in seen[drill]
    up = _text("eaxcli/upgrade.py")
    assert '"--smoke-after", "--strict", "--then-back"' in up and '"upgrade-dr"' in _text("eaxcli/upgrade_test.py")
    seen.clear()
    t.run_ = lambda cmd, cwd, env, seconds: seen.append(cmd) or ((1, "copy did not start") if "eax-drill" in " ".join(cmd)
                                                                  else (0, "ok"))
    code, _why = UT.step_up(t, "19.0.0", "19.0.1", {})
    assert code == 0 and any("hostupdate.py" in " ".join(c) for c in seen)
    assert any(r["ok"] == UT.WARN and "the DR check on 19.0.0" in r["name"] for r in t.results)


def test_the_upgrade_test_goes_back_only_from_a_dr_pack():
    """D1200 (owner, 15 Dec 2026, 10:40: "remove this rollback. As we had agreed we will do a dr to rollback not anything
    else"): no test runs eax rollback; the way back is a DR pack made before the upgrade, restored into a new folder."""
    for name in ("eaxcli/upgrade_test.py", "eaxcli/lifecycle_test.py"):
        src = _text(name)
        assert '"rollback"' not in src and "eax rollback --yes" not in src, name
    # the way back is proved by the lifecycle test (L2, L4), no longer by the upgrade test too (D1260)
    src = _text("eaxcli/upgrade_test.py")
    assert "way_back(" not in src and "back_from_pack(" not in src
    life = _text("eaxcli/lifecycle_test.py")
    assert "dr-pack" in life and "eax-dr" in life
