"""D1350: the lifecycle test makes sure this code's images are still there before L6 to L9.

The full test of 29 Dec 2026: the DR copy at L8 ran the published 19.6.0 API under the name of this code's
(eaexplorer/api:19.6.0, which has no migration 0160) and never started after the restore; L9's update answered as the
published ops does."""

from __future__ import annotations

from eaxcli import lifecycle_test as L
from eaxcli.release_test import WARN


class T:
    def __init__(self, ls: str, code: int = 0):
        self.ls, self.code, self.calls, self.results = ls, code, [], []

    def sh(self, what, args, **kw):
        self.calls.append(args)
        return self.code, self.ls

    def rec(self, name, ok, detail=""):
        self.results.append((name, ok, detail))
        return ok


HEAD = "0160_r19_9_dr04_counted_once"


def test_still_there_is_quiet(monkeypatch):
    built = []
    monkeypatch.setattr(L.UT, "code_images", lambda t: built.append(1) or True)
    t = T("0159_r19_9_sync_batch_ids.py\n0160_r19_9_dr04_counted_once.py\n__pycache__\n")
    assert L.code_images_kept(t, "L8", "L7", HEAD) is True
    assert t.results == [] and built == []
    assert t.calls[0][:4] == ["docker", "run", "--rm", "--entrypoint"] and t.calls[0][-1] == "migrations/versions"
    assert t.calls[0][5] == f"eaexplorer/api:{L.version()}"


def test_replaced_is_a_warning_naming_the_step_and_built_again(monkeypatch):
    built = []
    monkeypatch.setattr(L.UT, "code_images", lambda t: built.append(1) or True)
    t = T("0158_x.py\n0159_r19_9_sync_batch_ids.py\n")
    assert L.code_images_kept(t, "L8", "L7", HEAD) is True
    name, ok, detail = t.results[0]
    assert name == "before L8: this code's images are the ones there" and ok == WARN
    assert f"has no {HEAD}" in detail and "after L7" in detail and built == [1]


def test_no_image_at_all_is_built_too(monkeypatch):
    built = []
    monkeypatch.setattr(L.UT, "code_images", lambda t: built.append(1) or False)
    t = T("Unable to find image", code=125)
    assert L.code_images_kept(t, "L6", "L5", HEAD) is False and built == [1]


def test_it_is_checked_before_l6_to_l9_only_and_names_the_step_before(monkeypatch):
    seen = []
    monkeypatch.setattr(L, "code_images_kept", lambda t, before, previous, head="": seen.append((before, previous)))
    monkeypatch.setattr(L.UT, "code_images", lambda t: True)

    def scenario(name):
        def s(life):
            return None
        s.__name__ = name
        return s
    names = ["l1_install", "l2_way_back", "l3_upgrade", "l4_x", "l5_x", "l6_x", "l7_x", "l8_drill", "l9_x"]

    class Tt(T):
        pass
    t = Tt("")
    monkeypatch.setattr(L, "launcher", lambda: ["eax"])
    monkeypatch.setattr(L, "start_again", lambda *a, **k: None)
    monkeypatch.setattr(L.UT, "drop_volumes", lambda *a, **k: None)
    monkeypatch.setattr(L, "Life", lambda t, n: type("Life", (), {"f": L.Path("/nonexistent-eax-life"), "eax": [],
                                                                    "env": {}, "t": t})())
    L.run(t, "19.5.0", tuple(scenario(n) for n in names))
    assert seen == [("L6", "L5"), ("L7", "L6"), ("L8", "L7"), ("L9", "L8")]
