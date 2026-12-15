"""eax test release (D980): the release images built as GitHub Actions builds them, the deploy repository made beside
this installation, this one stopped, the basic install run there silently with its smoke test, then everything removed
and this installation started again; in eax test full after the DR drill. No Docker here: every command is faked."""
from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from eaxcli import release_test as R  # noqa: E402


def _deploy_files(f: Path) -> None:
    """What tools/deploy_repo.py makes that the release test reads (D1200): the compose file, eax images, the installers."""
    sys.path.insert(0, str(REPO / "tools"))
    import deploy_repo as D
    (f / "downloads").mkdir(parents=True, exist_ok=True)
    (f / "eaxcli").mkdir(parents=True, exist_ok=True)
    (f / "docker-compose.yml").write_text(D.compose_for_deploy((REPO / "docker-compose.yml").read_text(encoding="utf-8")),
                                          encoding="utf-8")
    (f / "eaxcli" / "images.py").write_bytes((REPO / "eaxcli" / "images.py").read_bytes())
    for inst in ("ea-explorer-basic.cmd", "ea-explorer-basic.sh"):
        (f / "downloads" / inst).write_bytes((REPO / "deploy" / "repo" / "downloads" / inst).read_bytes())


class Fake:
    """Every command answered as a working machine would; fail=<what>: that step fails."""

    def __init__(self, folder: Path, fail: str = "", downloads: bool = True):
        self.folder, self.fail, self.downloads, self.ran = folder, fail, downloads, []

    def __call__(self, cmd, cwd, env, seconds):
        self.ran.append(cmd)
        line = " ".join(cmd)
        if self.fail and self.fail in line:
            return 1, "it broke here"
        if cmd[:2] == ["docker", "version"]:
            return 0, "amd64\n"
        if cmd[:3] == ["docker", "image", "inspect"]:
            return (0, "sha256:before\n") if "eaexplorer/api:" in cmd[-1] else (1, "No such image")
        if "deploy_repo.py" in line and self.downloads:
            _deploy_files(self.folder)
        if "ea-explorer-basic" in line:
            return 0, "== 7 of 7: the smoke test\nREADY: the smoke test passed. The passwords: eax.cmd logins"
        if "logins" in cmd:
            return 0, "Keycloak administrator  kcadmin  x\nBreak-glass account  break-glass  y"
        return 0, ""


def _run(tmp_path, published=False, **kw):
    folder = tmp_path / "EA-release-test"
    fake = Fake(folder, **kw)
    t = R.Test(folder, tmp_path / "rep", published, run=fake)
    R.run(t, "14.8.0")
    return t, fake, R.report(t)


def test_it_passes_on_a_working_machine_and_does_every_step_in_order(tmp_path):
    t, fake, rep = _run(tmp_path)
    assert rep["passed"], t.results
    lines = [" ".join(c) for c in fake.ran]
    order = [next(i for i, ln in enumerate(lines) if w in ln) for w in
             ("buildx bake", "deploy_repo.py", " stop", "ea-explorer-basic", "logins --admins", "down -v", "up --wait-all")]
    assert order == sorted(order), lines
    assert (t.folder / "work" / "compose-project").read_text().strip() == R.PROJECT
    assert (t.folder / R.MARK).is_file()
    assert (tmp_path / "rep" / "report.md").read_text(encoding="utf-8").startswith("# eax test release")


def test_the_image_names_it_found_are_put_back(tmp_path):
    _t, fake, _rep = _run(tmp_path)
    assert ["docker", "tag", "sha256:before", "eaexplorer/api:14.8.0"] in fake.ran


def test_published_builds_nothing_and_puts_no_name_back(tmp_path):
    _t, fake, rep = _run(tmp_path, published=True)
    assert rep["passed"] and rep["published"]
    assert not any("bake" in " ".join(c) for c in fake.ran)
    assert not any(c[:2] == ["docker", "tag"] for c in fake.ran)


def test_a_failed_build_stops_before_this_installation_is_touched(tmp_path):
    _t, fake, rep = _run(tmp_path, fail="buildx bake")
    assert not rep["passed"]
    lines = [" ".join(c) for c in fake.ran]
    assert not any(ln.endswith(" stop") or "up --wait-all" in ln for ln in lines), "it stopped or started this installation"


def test_a_failed_install_still_cleans_up_and_starts_this_installation_again(tmp_path):
    _t, fake, rep = _run(tmp_path, fail="ea-explorer-basic")
    assert not rep["passed"]
    lines = [" ".join(c) for c in fake.ran]
    assert any("down -v" in ln and R.PROJECT in ln for ln in lines)
    assert any("up --wait-all" in ln for ln in lines)


def test_only_its_own_project_is_removed(tmp_path):
    _t, fake, _rep = _run(tmp_path)
    downs = [c for c in fake.ran if "down" in c]
    assert downs and all(c[:4] == ["docker", "compose", "-p", R.PROJECT] for c in downs), downs


def test_a_folder_that_is_not_its_own_is_never_emptied(tmp_path):
    folder = tmp_path / "EA-release-test"
    folder.mkdir()
    (folder / "someone's.txt").write_text("keep")
    fake = Fake(folder)
    t = R.Test(folder, tmp_path / "rep", True, run=fake)
    R.run(t, "14.8.0")
    assert (folder / "someone's.txt").read_text() == "keep"
    assert any(r["ok"] is False and "not this test's" in r["detail"] for r in t.results)
    assert not any(" stop" in " ".join(c) for c in fake.ran)


def test_the_folder_is_beside_this_one_never_inside():
    f = R.release_folder(Path("/x/EA-Enterpise"))
    assert f == Path("/x/EA-Enterpise-release-test")


def test_the_basic_install_of_this_machine_is_run_silently():
    win = R.basic_command(Path("C:/t"), windows=True)
    assert win[:2] == ["cmd.exe", "/c"] and win[2].endswith("ea-explorer-basic.cmd") and win[3] == "/silent"
    lin = R.basic_command(Path("/t"), windows=False)
    assert lin[0] == "bash" and lin[1].endswith("ea-explorer-basic.sh") and lin[2] == "--silent"


def test_the_images_are_built_as_the_published_workflow_builds_them():
    cmd = R.bake_command()
    assert cmd[:5] == ["docker", "buildx", "bake", "-f", "deploy/release/docker-bake.hcl"] and "--load" in cmd
    env = R.bake_env("14.8.0", "arm64")
    assert env["VERSION"] == "14.8.0" and env["HUB"] == "eaexplorer/" and env["GHCR"] == "" and env["PLATFORMS"] == "linux/arm64"
    bake = (REPO / "deploy" / "release" / "docker-bake.hcl").read_text(encoding="utf-8")
    for n in R.IMAGES:
        assert f'target "{n}"' in bake, n


def test_both_basic_installs_have_a_silent_mode_that_says_ready():
    cmd = (REPO / "deploy" / "repo" / "downloads" / "ea-explorer-basic.cmd").read_text(encoding="utf-8")
    sh = (REPO / "deploy" / "repo" / "downloads" / "ea-explorer-basic.sh").read_text(encoding="utf-8")
    assert 'if /i "%~1"=="/silent"' in cmd and "EAX_BASIC_SILENT" in cmd and "READY: the smoke test passed" in cmd
    assert '"${1:-}" = "--silent"' in sh and "READY: the smoke test passed" in sh
    assert "eaexplorer-release-test" in cmd and "eaexplorer-release-test" in sh, "the release test's project is not 'another one'"


def test_it_is_a_step_of_the_full_test_and_a_command_in_every_form():
    main = (REPO / "eaxcli" / "main.py").read_text(encoding="utf-8")
    assert 'rest[:1] == ["release"]' in main and 'full_step("release test"' in main and '"--no-release"' in main
    assert main.index('full_step("DR drill"') < main.index('full_step("release test"')
    assert '" test release "' in (REPO / "eax.sh").read_text(encoding="utf-8")
    assert '$RestArgs[0] -eq "release"' in (REPO / "eax.ps1").read_text(encoding="utf-8")
    text = (REPO / "eaxcli" / "help.txt").read_text(encoding="utf-8")
    for w in ("  release  the release as other people get it", "--published", "--no-release", "$ {eax} test release"):
        assert w in text, w
