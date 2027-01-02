"""D1400: the server's full test of 2 Jan 2027 (99.9%): the five left, each put right where it was wrong."""

from __future__ import annotations

import inspect
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from eaxcli import releasepack_test as RP  # noqa: E402

from eax import keycloak_admin as kc  # noqa: E402
from eax import skills  # noqa: E402
from eax.testing import tutorials_lessons as TL  # noqa: E402
from eax.testing import tutorials_packs as TP  # noqa: E402


def test_one_ctrl_z_takes_back_one_edit():
    # M-07: after Ctrl+Z it shows 'changed, then undone': Enter commits the edit and the editor's blur commits it again;
    # that second step changed nothing, yet took the first Ctrl+Z
    grid = (ROOT / "services" / "web" / "src" / "Grid.jsx").read_text(encoding="utf-8")
    body = grid[grid.index("const setCells = useCallback"):grid.index("}, []);", grid.index("const setCells = useCallback"))]
    assert "it.cur[x.col] !== x.value" in body and "if (!before.length) return list;" in body
    assert body.index("if (!before.length) return list;") < body.index('undo.current.push({ kind: "cells", before })')


def test_m_08_names_the_process_type_archimate_4_has():
    from eax.seed import archimate4
    names = {t[1] for t in archimate4.ENTITY_TYPES}
    assert TL.SERVED == "Process" and "Process" in names and "Business Process" not in names
    src = inspect.getsource(TL.drawing_lesson)
    assert "Business Process" not in src and 'add_mapping(mid, TYPE, "Serving", SERVED)' in src


def test_i_03_waits_for_the_package_to_load():
    src = inspect.getsource(TP.upload_package)
    assert "_wait_capabilities(base, token, mid, CAPABILITIES)" in src


def test_step_5_makes_an_empty_repository_for_the_deploy_files():
    src = inspect.getsource(RP.make_here)
    assert '["git", "init", "-q", str(made)]' in src and 'remove_tree(made / ".git")' in src
    assert src.index('["git", "init"') < src.index('"deploy_repo.py"') < src.index('shutil.move(str(made)')


def test_a_busy_keycloak_is_asked_again(monkeypatch):
    calls = []

    def users(first=0, limit=100):
        calls.append(first)
        if len(calls) < 3:
            raise OSError("timed out")
        return [{"username": "a", "name": "A"}]
    monkeypatch.setattr(kc, "users", users)
    monkeypatch.setattr("time.sleep", lambda s: None)
    assert skills._users() == [{"username": "a", "name": "A", "enabled": True}] and len(calls) == 3


def test_a_keycloak_that_never_answers_is_said(monkeypatch):
    def users(first=0, limit=100):
        raise OSError("refused")
    monkeypatch.setattr(kc, "users", users)
    monkeypatch.setattr("time.sleep", lambda s: None)
    try:
        skills._users()
    except skills.EditError as exc:
        assert "not answering" in str(exc)
    else:
        raise AssertionError("no error")
