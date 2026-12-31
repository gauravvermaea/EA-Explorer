"""D1369: the room made before the release, upgrade, release pack and lifecycle tests frees disk too: Docker's build
cache and the images no tag names (the server's full test, 30 Dec 2026: each install stopped at "only 25 GB free" (then
23, then 19): "EA Explorer needs about 30 GB"). Never a tagged image, a container or a volume."""

from __future__ import annotations

from eaxcli import docker_room as D


def test_the_build_cache_and_untagged_images_are_removed_and_said():
    ran = []

    def run(cmd, seconds=120):
        ran.append(cmd)
        return 0, "Total reclaimed space: 14.2GB" if cmd[1] == "builder" else "Total reclaimed space: 3.1 GB"
    said = D.disk_room(run)
    assert ran == [["docker", "builder", "prune", "--force"], ["docker", "image", "prune", "--force"]]
    assert said == "disk: the build cache: 14.2GB given back, images no tag names: 3.1GB given back"


def test_never_a_tagged_image_a_container_or_a_volume():
    for _what, cmd in D.PRUNE:
        assert "--all" not in cmd and "-a" not in cmd and "volume" not in cmd and "container" not in cmd
        assert "system" not in cmd


def test_a_refusal_is_said_and_the_room_still_made(monkeypatch):
    monkeypatch.setenv(D.RESTART, "off")                               # no Docker restarted here
    said = D.disk_room(lambda cmd, seconds=120: (1, "Error response from daemon: a prune operation is already running"))
    assert "not removed (Error response from daemon: a prune operation is already running)" in said
    calls = []
    ok, how = D.make_room(say=calls.append, shutdown=lambda: {}, run=lambda cmd, seconds=120: (0, ""))
    assert "disk: the build cache: 0B given back" in how
