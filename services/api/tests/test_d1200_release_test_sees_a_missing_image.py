"""D1200: the release test sees an image its installation would not pull.

The full test of 15 Dec 2026 found the test runner was not pulled by the basic install, but only an installation from a
published release showed it: the release test builds every image here, so they are all present. It now checks the deploy
repository it made: every image its compose file never builds nor pulls (pull_policy: never) is one its basic install
pulls when the smoke test is asked for.
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tools"))
import deploy_repo as D  # noqa: E402
from eaxcli import release_test as RT  # noqa: E402


def _text(rel: str) -> str:
    return (REPO / rel).read_text(encoding="utf-8")


def test_this_codes_installers_pull_every_image_the_smoke_test_needs():
    never = RT.never_pulled_by_compose(D.compose_for_deploy(_text("docker-compose.yml")))
    assert "testrunner" in never and "api" in never
    for inst in ("ea-explorer-basic.cmd", "ea-explorer-basic.sh"):
        got = RT.pulled_by_install(_text("eaxcli/images.py"), _text(f"deploy/repo/downloads/{inst}"))
        assert never <= got, (inst, never - got)


def test_an_installer_without_the_runner_is_caught():
    images = _text("eaxcli/images.py")
    cmd = _text("deploy/repo/downloads/ea-explorer-basic.cmd").replace(" --with-tests", "")
    sh = _text("deploy/repo/downloads/ea-explorer-basic.sh").replace(" --with-tests", "").replace("echo --with-tests", "echo")
    for inst in (cmd, sh):
        assert "testrunner" not in RT.pulled_by_install(images, inst)


def test_the_check_reads_the_deploy_repository_it_made(tmp_path):
    (tmp_path / "downloads").mkdir()
    (tmp_path / "eaxcli").mkdir()
    (tmp_path / "docker-compose.yml").write_text(D.compose_for_deploy(_text("docker-compose.yml")), encoding="utf-8")
    (tmp_path / "eaxcli" / "images.py").write_text(_text("eaxcli/images.py"), encoding="utf-8")
    for inst in ("ea-explorer-basic.cmd", "ea-explorer-basic.sh"):
        (tmp_path / "downloads" / inst).write_text(_text(f"deploy/repo/downloads/{inst}"), encoding="utf-8")
    assert RT.install_misses(tmp_path, windows=True) == [] and RT.install_misses(tmp_path, windows=False) == []
    sh = tmp_path / "downloads" / "ea-explorer-basic.sh"
    sh.write_text(sh.read_text(encoding="utf-8").replace("echo --with-tests", "echo"), encoding="utf-8")
    assert RT.install_misses(tmp_path, windows=False) == ["testrunner"]
    assert RT.install_misses(tmp_path / "nothing", windows=False)                      # nothing there: said, not passed


def test_the_release_test_records_the_check_before_the_install():
    src = _text("eaxcli/release_test.py")
    assert src.index("missing = install_misses(f)") < src.index("cmd = basic_command(f)")
