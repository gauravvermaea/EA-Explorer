"""D1358: on Linux the SonarQube scan's test runner steps, and the website's pictures, run as this folder's user.

The server, 30 Dec 2026 (the clean restart's scan before up): "Permission denied: '/results/sonar/admin'": the test
runner's own user (10001) could not write work/tests, which is the host user's. The dev check's runner has run as this
folder's user since D1353 (dev_cli.as_host_user); the scan's steps and the site pictures did not.
"""

from __future__ import annotations

import pytest


@pytest.fixture
def linux(monkeypatch):
    from eaxcli import dev_cli
    monkeypatch.setattr(dev_cli.sys, "platform", "linux")
    monkeypatch.setattr(dev_cli.os, "getuid", lambda: 1000, raising=False)
    monkeypatch.setattr(dev_cli.os, "getgid", lambda: 1000, raising=False)
    monkeypatch.setenv("USER", "gaurav")


def test_the_scan_steps_run_as_the_folders_user_on_linux(linux):
    from eaxcli import sonar
    args = sonar.runner(["ready"])
    i = args.index("-u")
    assert args[i + 1] == "1000:1000" and "HOME=/tmp" in args and "USER=gaurav" in args
    assert i < args.index("testrunner") and args[-2:] == ["eax.testing.sonar", "ready"]
    assert args[:2] == ["-f", sonar.RUNNER_FILE]


def test_the_pictures_run_as_the_folders_user_on_linux(linux):
    from eaxcli import site_cli
    args = site_cli.shots_command(["--missing"])
    assert args[args.index("-u") + 1] == "1000:1000" and args.index("-u") < args.index("testrunner")
    assert args[-2:] == ["eax.testing.site_shots", "--missing"] and any(a.endswith(":/site-src") for a in args)


def test_nothing_changes_elsewhere(monkeypatch):
    from eaxcli import dev_cli, site_cli, sonar
    monkeypatch.setattr(dev_cli.sys, "platform", "win32")
    assert "-u" not in sonar.runner(["ready"]) and "-u" not in site_cli.shots_command([])
    monkeypatch.setattr(dev_cli.sys, "platform", "linux")
    monkeypatch.setattr(dev_cli.os, "getuid", lambda: 0, raising=False)
    monkeypatch.setattr(dev_cli.os, "getgid", lambda: 0, raising=False)
    assert "-u" not in sonar.runner(["ready"])                                  # root: as it was
