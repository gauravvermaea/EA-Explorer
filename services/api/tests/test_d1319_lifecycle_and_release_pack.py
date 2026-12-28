"""D1319 and D1320: the lifecycle test and the release pack test of the full test of 27 Dec 2026.

The owner, 28 Dec 2026, 08:09: "more stuff has failed"; 08:10: "I am worried about that our upgrade and related tests
are not working".
D1319, the lifecycle test: after 19.5.0 -> this code, its smoke test found GET /api/v1/documentation and
/api/v1/admin/tests answering 500: "IndexError: 3" in shipped_docs.root(). The test built this code's images with
docker compose build, which read the documentation from the repository, then started them with a site's files, which
leave those mounts out because a published image holds them. Now the test builds this code's images as the published
workflow does (deploy/release/docker-bake.hcl), and root() never crashes: no folder, no documents.
D1320, the release pack test: installing 19.6.0 from its pack stopped at eax init's question ("EOFError: EOF when
reading a line"): the tests start each command with DEVNULL, which Windows passes as a keyboard. Now a pipe closed at
once (no one there: the default taken), and eax init takes its default when its question reaches the end of the input.
What can be abused: nothing; test code, and a default where a crash was.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from eaxcli import main as M  # noqa: E402
from eaxcli import release_test as RT  # noqa: E402
from eaxcli import upgrade_test as UT  # noqa: E402


# ---------------------------------------------------------------- D1319
def test_this_codes_images_are_built_as_the_published_ones():
    assert UT.build_args() == RT.bake_command()
    assert UT.build_args()[:5] == ["docker", "buildx", "bake", "-f", "deploy/release/docker-bake.hcl"]
    assert "testrunner" in UT.build_args() and "api" in UT.build_args() and "library" in UT.build_args()


class _T:
    def __init__(self):
        self.ran, self.recs = [], []

    def sh(self, what, cmd, cwd=None, env=None, seconds=0):
        self.ran.append((what, cmd, env))
        return (0, "arm64\n") if cmd[:2] == ["docker", "version"] else (0, "built")

    def rec(self, name, ok, detail=""):
        self.recs.append((name, ok))
        return ok


def test_built_for_this_processor_under_this_version(monkeypatch):
    t = _T()
    assert UT.code_images(t)
    what, cmd, env = t.ran[-1]
    assert what == "this code's images built" and cmd == RT.bake_command()
    assert env["VERSION"] == UT.version() and env["PLATFORMS"] == "linux/arm64" and env["HUB"] == "eaexplorer/"
    assert t.recs[-1] == (f"this code's images built ({UT.version()})", True)


def test_the_published_api_image_holds_the_documentation():
    text = (ROOT / "deploy" / "release" / "api.Dockerfile").read_text(encoding="utf-8")
    assert "COPY docs /data/docs/docs" in text and "COPY releases /data/docs/releases" in text


def test_no_documentation_folder_is_an_empty_list_not_a_crash(monkeypatch):
    from eax import shipped_docs as D
    monkeypatch.delenv("EAX_SHIPPED_DOCS", raising=False)
    real_is_dir = Path.is_dir
    monkeypatch.setattr(Path, "is_dir", lambda self: False if str(self) == "/data/docs" else real_is_dir(self))
    monkeypatch.setattr(D, "__file__", "/app/eax/shipped_docs.py")          # an image without the repository
    assert D.root() == Path("/data/docs")


def test_in_the_repository_it_is_still_the_repository(monkeypatch):
    from eax import shipped_docs as D
    monkeypatch.delenv("EAX_SHIPPED_DOCS", raising=False)
    real_is_dir = Path.is_dir
    monkeypatch.setattr(Path, "is_dir", lambda self: False if str(self) == "/data/docs" else real_is_dir(self))
    assert D.root() == ROOT


# ---------------------------------------------------------------- D1320
def test_init_takes_its_default_when_no_one_answers(monkeypatch):
    monkeypatch.setattr(M, "say", lambda *a, **k: None)
    import eaxcli.persist as P
    monkeypatch.setattr(P, "read_json", lambda *a, **k: ({}, None))

    def eof(prompt):
        raise EOFError
    assert M.auth_mode([], "laptop", ask=eof, tty=True) == ("password", "the default")
    assert M.auth_mode([], "server", ask=eof, tty=True) == ("certificate", "the default")
    assert M.auth_mode([], "laptop", ask=lambda p: "1", tty=True) == ("certificate", "asked")


def test_the_tests_commands_see_no_keyboard():
    code, out = RT.Test._run([sys.executable, "-c", "import sys; print(sys.stdin.isatty()); print(repr(sys.stdin.read()))"],
                             Path.cwd(), None, 60)
    assert code == 0 and out.split() == ["False", "''"]


def test_a_command_that_asks_gets_the_end_of_the_input_not_a_hang():
    code, out = RT.Test._run([sys.executable, "-c", "try:\n input('Choose: ')\nexcept EOFError:\n print('default')"],
                             Path.cwd(), None, 60)
    assert code == 0 and out.strip().endswith("default")


# ---------------------------------------------------------------- D1321
def _dispatch_update(monkeypatch, pending_code):
    ran = []
    monkeypatch.setattr(M, "assert_docker", lambda: None)
    monkeypatch.setattr(M.stack, "backup_helpers", lambda: ran.append("helpers"))
    monkeypatch.setattr(M.stack, "interactive", lambda target, args: ran.append(("ops", *target[3:], *args)))
    from eaxcli import hostupdate as H
    monkeypatch.setattr(H, "pending", lambda root, run=None: ran.append("host update") or pending_code)
    return ran


def test_eaxpy_update_runs_the_update_the_helper_prepared(monkeypatch):
    ran = _dispatch_update(monkeypatch, 0)
    M.dispatch("update", ["--to", "19.6.0", "--yes"], False)
    assert ran == ["helpers", ("ops", "update", "--to", "19.6.0", "--yes"), "host update"]


def test_a_failed_windows_update_is_a_failure_not_ok_in_0_minutes(monkeypatch):
    import pytest
    _dispatch_update(monkeypatch, 3)
    with pytest.raises(M.Failure, match="exit 3"):
        M.dispatch("rollback", ["--yes"], False)


def test_no_prepared_update_nothing_more(tmp_path):
    from eaxcli import hostupdate as H
    assert H.pending(tmp_path, run=lambda *a, **k: 9) == 0           # Linux, or the helper ran it itself


def test_eax_ps1_does_not_run_it_twice():
    # eax.ps1 runs it only when work/updates/host-run.json is still there; pending() removes it first (once only)
    src = (ROOT / "eax.ps1").read_text(encoding="utf-8")
    assert 'Test-Path (Join-Path $PSScriptRoot "work/updates/host-run.json")' in src
    assert "f.unlink(missing_ok=True)" in (ROOT / "eaxcli" / "hostupdate.py").read_text(encoding="utf-8")


def test_the_published_19_5_and_19_6_are_upgraded_with_this_codes_updater_on_windows():
    assert UT.needs_bootstrap("19.5.0", windows=True) and UT.needs_bootstrap("19.6.0", windows=True)
    assert not UT.needs_bootstrap("19.6.1", windows=True) and not UT.needs_bootstrap("19.6.0", windows=False)
