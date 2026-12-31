"""D1379 (the server's full test, 31 Dec 2026: AS-111's first step, Check for packs, gave up after 60 seconds on a slow
line to GitHub; owner, 15:22: "fix it i will do a rerun"): every pack's pack.json is read at the same time, so the check
waits for the slowest file and not for all of them in turn; and the scenario's step waits as long as the call can take."""

from __future__ import annotations

import json
import threading
import time
from pathlib import Path

from eax import pack_sources as P

REPO = Path(__file__).resolve().parents[3]
SOURCE = {"id": "s1", "name": "Test packs", "repo": "acme/packs", "branch": "main", "folder": "industry-packs",
          "enabled": True}


class Answer:
    def __init__(self, body: bytes):
        self.body = body

    def read(self, n: int = -1) -> bytes:
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def manifest(folder: str) -> dict:
    return {"id": folder, "name": f"Pack {folder}", "version": "1.0.0",
            "files": [{"path": "files/read-me.md", "kind": P.KINDS[0], "size": 10, "sha256": "a" * 64}]}


def opener_for(folders: list[str], delay: float, seen: list):
    lock = threading.Lock()
    now = [0]

    def opener(url: str, timeout: int = 0):
        if url.endswith("index.json"):
            return Answer(json.dumps({"packs": [{"folder": f} for f in folders]}).encode())
        with lock:
            now[0] += 1
            seen.append(now[0])
        time.sleep(delay)
        with lock:
            now[0] -= 1
        return Answer(json.dumps(manifest(url.rsplit("/", 2)[-2])).encode())
    return opener


def test_the_packs_are_read_at_the_same_time_in_the_indexs_order():
    folders = [f"pack-{i}" for i in range(6)]
    seen: list = []
    t0 = time.time()
    out = P.read_source(SOURCE, opener_for(folders, 0.4, seen))
    took = time.time() - t0
    assert [p["folder"] for p in out] == folders and not any("error" in p for p in out)   # the index's order kept
    assert max(seen) > 1 and took < 0.4 * len(folders) * 0.6           # several read together, far quicker than in turn


def test_one_pack_that_cannot_be_read_is_said_and_the_others_kept():
    def opener(url: str, timeout: int = 0):
        if url.endswith("index.json"):
            return Answer(json.dumps({"packs": [{"folder": "good"}, {"folder": "bad"}]}).encode())
        if "/bad/" in url:
            raise OSError("timed out")
        return Answer(json.dumps(manifest("good")).encode())
    out = P.read_source(SOURCE, opener)
    assert out[0]["folder"] == "good" and "error" not in out[0]
    assert out[1]["folder"] == "bad" and "could not be reached" in out[1]["error"]


def test_the_scenario_waits_as_long_as_the_check_can_take():
    src = (REPO / "services/api/eax/testing/api_scenarios.py").read_text(encoding="utf-8")
    step = src[src.index('st("check EA Explorer\'s own repository for packs"'):][:260]
    assert "timeout=300" in step
    assert P.READERS >= 4
