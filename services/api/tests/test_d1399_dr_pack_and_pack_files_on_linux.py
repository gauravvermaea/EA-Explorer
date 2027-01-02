"""D1399: the server's full test of 2 Jan 2027, the first that upgraded on Linux. (1) Lifecycle L2, 19.6.0's own eax
dr-pack: "Permission denied: .../config/eaexplorer.env" in its infrastructure backup: the helper (root) copied the
config file there private (0600) and root's, so the host's user could not read it. (2) The release pack test's step 5:
"The deploy repository is another folder, not this one or inside it": this code's deploy files were made inside the
pack, which is in work/tests."""

from __future__ import annotations

import inspect
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "services" / "ops"))

from eaxcli import lifecycle_test as L  # noqa: E402
from eaxcli import releasepack_test as RP  # noqa: E402


def test_the_backups_copy_of_the_config_file_is_its_owners():
    ops = (ROOT / "services" / "ops" / "ops.py").read_text(encoding="utf-8")
    body = ops[ops.index("def _write_code_and_config("):ops.index("def _parts(")]
    assert "owned_like(cfg)" in body and "owned_like(os.path.join(cfg, n))" in body
    assert body.index("shutil.copy2(os.path.join(WORK, n), os.path.join(cfg, n))") < \
        body.index("owned_like(os.path.join(cfg, n))")


def test_step_5_makes_the_deploy_files_beside_this_folder_then_moves_them_in():
    beside = RP.files_beside()
    assert beside.parent == RP.ROOT.parent and RP.ROOT not in beside.parents and beside != RP.ROOT
    src = inspect.getsource(RP.make_here)
    assert '"--to",\n' in src and "str(made)]" in src and 'shutil.move(str(made), str(pack / "files"))' in src


def test_on_linux_the_lifecycle_starts_from_the_first_release_that_makes_its_own_dr_pack(monkeypatch, tmp_path):
    assert L.LINUX_LIFECYCLE_FROM == "19.6.2"
    monkeypatch.setattr(L, "WORK", tmp_path)
    monkeypatch.setattr(L, "lifecycle_folder", lambda *a: tmp_path / "x-lifecycle")
    monkeypatch.setattr(L.R, "use_local", lambda *a: None)
    monkeypatch.setattr(L, "version", lambda: "19.6.2")
    ran = []
    monkeypatch.setattr(L, "run", lambda t, n: ran.append(n))
    published = [{"version": v} for v in ("19.5.0", "19.6.0", "19.6.1")]
    assert L.main([], published=published, linux=True) == 0 and ran == []          # 19.6.0 and 19.6.1: not on Linux
    report = next((tmp_path / "tests").glob("lifecycle-*/report.md")).read_text(encoding="utf-8")
    assert "19.6.2" in report and "own DR pack" in report
