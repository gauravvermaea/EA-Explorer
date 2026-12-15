"""D1196: release packs (owner, 14 Dec 2026, 21:09: "A release pack from a version / Ability to upgrade to that version
pack / Ability to install from that version pack / That should have all the images etc locally / It should be able to
make the said pack from internet"). eax release-pack make, check, load, install; eax upgrade --pack; eax update --pack
and the updater taking a release's files from a pack. Everything here runs with fakes: no Docker, no GitHub."""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from eaxcli import releasepack as P  # noqa: E402
from eaxcli import releases as R  # noqa: E402
from eaxcli import updater as U  # noqa: E402
from eaxcli import upgrade as UP  # noqa: E402
from eaxcli.core import Failure  # noqa: E402

PUBLISHED = [{"version": v, "tag": f"v{v}", "title": f"Release {v}", "notes": f"# {v}\nWhat is new.", "date": ""}
             for v in ("19.0.2", "19.0.1", "19.0.0", "18.0.1", "18.0.0")]


class FakeDocker:
    """git clone, docker pull, tag, inspect, save and load, writing what they would."""

    def __init__(self):
        self.ran, self.images = [], {}

    def __call__(self, argv):
        self.ran.append(argv)
        if argv[:2] == ["git", "clone"]:
            dest = Path(argv[-1])
            (dest / "services" / "api").mkdir(parents=True)
            (dest / "services" / "api" / "version.toml").write_text('version = "19.0.2"\n')
            (dest / "docker-compose.yml").write_text((ROOT / "docker-compose.yml").read_text(encoding="utf-8"))
            (dest / "eax").write_text("#!/bin/sh\n")
            (dest / ".git").mkdir()
            return 0, ""
        if argv[:2] == ["git", "-C"]:
            return 0, "abc123def456\n"
        if argv[:2] == ["docker", "pull"]:
            self.images[argv[-1]] = "sha256:" + argv[-1]
            return 0, ""
        if argv[:2] == ["docker", "tag"]:
            self.images[argv[3]] = self.images[argv[2]]
            return 0, ""
        if argv[:3] == ["docker", "image", "inspect"]:
            ref = argv[-1]
            return (0, self.images[ref] + "\n") if ref in self.images else (1, "")
        if argv[:2] == ["docker", "save"]:
            Path(argv[3]).write_bytes(b"image " + argv[4].encode())
            return 0, ""
        if argv[:2] == ["docker", "load"]:
            return 0, "Loaded"
        raise AssertionError(argv)


@pytest.fixture()
def pack(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "setting", lambda name, default="": default)
    monkeypatch.setattr(P, "say", lambda *a, **k: None)
    d = FakeDocker()
    made = P.make("19.0.2", tmp_path / "packs", run=d, published=PUBLISHED)
    return made, d


def test_a_pack_holds_the_files_every_image_and_a_checksum_for_each(pack):
    made, d = pack
    assert made.name == "eax-release-19.0.2"
    meta = json.loads((made / "PACK.json").read_text())
    assert meta["version"] == "19.0.2" and meta["tag"] == "v19.0.2" and meta["commit"] == "abc123def456"
    assert meta["published"][:2] == ["19.0.2", "19.0.1"] and "What is new" in meta["notes"]
    refs = [i["ref"] for i in meta["images"]]
    assert "eaexplorer/api:19.0.2" in refs and "eaexplorer/eax:19.0.2" in refs        # ours and eax's own image
    assert any(r.startswith("postgres:") for r in refs) and any("keycloak" in r for r in refs)
    assert not any("k6" in r or "sonar" in r or "testrunner" in r for r in refs)      # tests only with --with-tests
    assert ["docker", "pull", "--quiet", "ghcr.io/gauravvermaea/eaexplorer-api:19.0.2"] in d.ran
    for i in meta["images"]:
        assert (made / "images" / i["file"]).is_file() and i["id"].startswith("sha256:")
    assert (made / "files" / "docker-compose.yml").is_file() and not (made / "files" / ".git").exists()
    assert (made / "install.ps1").is_file() and (made / "install.sh").is_file() and (made / "README.md").is_file()
    assert P.check(made) == []


def test_a_damaged_or_missing_file_is_found(pack):
    made, _ = pack
    first = next((made / "images").iterdir())
    first.write_bytes(b"damaged")
    (made / "files" / "eax").unlink()
    problems = P.check(made)
    assert any("damaged" in p and first.name in p for p in problems) and any("missing: files/eax" in p for p in problems)


def test_only_a_published_release_is_packed_and_latest_is_the_newest(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "setting", lambda name, default="": default)
    monkeypatch.setattr(P, "say", lambda *a, **k: None)
    with pytest.raises(Failure, match="not a published release"):
        P.make("19.0.9", tmp_path, run=FakeDocker(), published=PUBLISHED)
    assert P.make("latest", tmp_path, run=FakeDocker(), published=PUBLISHED).name == "eax-release-19.0.2"
    with pytest.raises(Failure, match="there already"):
        P.make("19.0.2", tmp_path, run=FakeDocker(), published=PUBLISHED)


def test_the_third_party_images_come_from_the_compose_files_defaults():
    text = ("    image: eaexplorer/api:${EAX_VERSION:-dev}\n    image: ${EAX_IMAGE_POSTGRES:-postgres:17-alpine}\n"
            "    image: ${EAX_IMAGE_K6:-grafana/k6:0.54.0}\n    image: nginx:1.30-alpine\n"
            "    image: ${EAX_IMAGE_POSTGRES:-postgres:17-alpine}\n")
    assert P.third_party(text) == ["postgres:17-alpine", "nginx:1.30-alpine"]
    assert "grafana/k6:0.54.0" in P.third_party(text, with_tests=True)
    assert P.safe("eaexplorer/api:19.0.2") == "eaexplorer_api_19.0.2.tar"


def test_loading_skips_the_images_already_there(pack, monkeypatch):
    made, d = pack
    meta = json.loads((made / "PACK.json").read_text())
    loads = []
    def run(argv):
        if argv[:2] == ["docker", "load"]:
            loads.append(argv[-1])
            return 0, ""
        return d(argv)
    assert P.load(made, run) == len(meta["images"]) and loads == []          # all already in Docker here
    d.images.clear()
    P.load(made, run)
    assert len(loads) == len(meta["images"])


def test_install_from_a_pack_copies_loads_and_starts_with_nothing_downloaded(pack, tmp_path, monkeypatch):
    made, d = pack
    ran = []
    def run(argv):
        assert argv[:2] != ["docker", "pull"] and argv[:2] != ["git", "clone"]     # no internet
        return d(argv)
    to = P.install(made, tmp_path / "EA-Explorer", "server", run=run, start=lambda argv: ran.append(argv) or 0)
    assert (to / "docker-compose.yml").is_file() and (to / "eax").is_file()
    assert [a[0] for a in ran] == ["init", "up", "url", "logins"] and ran[0] == ["init", "server"]
    with pytest.raises(Failure, match="not empty"):
        P.install(made, to, run=run, start=lambda argv: 0)


def test_the_install_scripts_check_first_and_never_download(pack):
    made, _ = pack
    sh, ps1 = (made / "install.sh").read_text(), (made / "install.ps1").read_text()
    for text in (sh, ps1):
        assert "SHA256SUMS" in text and "docker load" in text and "pull" not in text and "19.0.2" in text
        assert "init" in text and "up --wait-all" in text
    assert "cd \"$PACK\"" in sh and "Set-Location $Pack" in ps1 and "Set-Location $To" in ps1   # always a cd (owner)
    assert "2>$null" not in ps1 and "$home" not in ps1.lower().replace("$pack", "")
    assert "\r\n" in (made / "install.ps1").read_bytes().decode() and "\r\n" not in (made / "install.sh").read_bytes().decode()


def test_upgrade_from_a_pack_takes_only_the_next_release(pack, monkeypatch, tmp_path):
    made, d = pack
    monkeypatch.setattr(UP, "say", lambda *a, **k: None)
    monkeypatch.setattr(P, "load", lambda p, run=None: 0)
    root = tmp_path / "install"
    (root / "work").mkdir(parents=True)
    state, ran = {"v": "19.0.1"}, []

    def fake(argv):
        ran.append(argv)
        if argv[0] == "update":
            state["v"] = argv[argv.index("--to") + 1]
        return 0
    monkeypatch.setattr(UP, "installed_version", lambda root=None: state["v"])
    monkeypatch.setattr(UP.Upgrade, "report", lambda self, frm, to, code: code)
    u = UP.Upgrade(["--pack", str(made), "--yes"], run=fake, root=root)
    assert u.go() == 0 and state["v"] == "19.0.2"
    assert [a[0] for a in ran] == ["eax-drill", "update", "test"]
    assert ran[1] == ["update", "--pack", "work/packs/19.0.2", "--to", "19.0.2", "--yes"]
    assert (root / "work" / "packs" / "19.0.2" / "PACK.json").is_file()
    assert (root / "work" / "packs" / "19.0.2" / "files" / "docker-compose.yml").is_file()
    state["v"] = "19.0.0"                                                      # two behind: not this pack
    with pytest.raises(Failure, match="next release after 19.0.0 is 19.0.1"):
        UP.Upgrade(["--pack", str(made), "--yes"], run=fake, root=root).go()
    with pytest.raises(Failure, match="One release pack is one release"):
        UP.Upgrade(["latest", "--pack", str(made), "--yes"], run=fake, root=root).go()


def test_the_offered_releases_come_from_the_pack_not_github():
    meta = {"version": "19.0.2", "commit": "c", "title": "T", "notes": "N", "published": ["19.0.2", "19.0.1", "19.0.1-rc.1"]}
    got = UP.pack_offered(meta)
    assert [x.version for x in got] == ["19.0.2", "19.0.1"] and got[0].notes == "N" and got[1].notes == ""


def _ops_updates(tmp_path, monkeypatch, root):
    monkeypatch.setenv("EAX_WORK_MOUNT", str(tmp_path / "work"))
    monkeypatch.setenv("EAX_REPO_MOUNT", str(root))
    spec = importlib.util.spec_from_file_location("ops_updates_pack", ROOT / "services" / "ops" / "updates.py")
    m = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(ROOT))
    spec.loader.exec_module(m)
    return m


def test_eax_update_with_a_pack_plans_from_the_pack_and_passes_it_on(tmp_path, monkeypatch, pack):
    made, _ = pack
    root = tmp_path / "inst"
    UP.pack_into(made, root, "19.0.2")
    (root / "services" / "api").mkdir(parents=True)
    (root / "services" / "api" / "version.toml").write_text('version = "19.0.1"\n')
    m = _ops_updates(tmp_path, monkeypatch, root)
    got = m.pack_versions("work/packs/19.0.2")
    assert [v["version"] for v in got["versions"]] == ["19.0.2"] and got["pack"] == "19.0.2"
    launched = []
    monkeypatch.setattr(m, "_launch", lambda ch, pick, by, run_id="", pack="": launched.append((pick.version, pack)) or {})
    m.start({"pack": "work/packs/19.0.2", "by": "t"})
    assert launched == [("19.0.2", "work/packs/19.0.2")]
    with pytest.raises(ValueError, match="work/packs/<version>"):
        m.pack_versions("../../etc")


def test_the_updater_takes_the_files_from_the_pack(tmp_path, pack):
    made, _ = pack
    root = tmp_path / "inst"
    (root / "work").mkdir(parents=True)
    (root / "work" / "eaexplorer.env").write_text("EAX_DEPLOYMENT=laptop\nEAX_IMAGES_FROM=registry\nEAX_VERSION=19.0.1\n")
    (root / "old-only.txt").write_text("gone after")
    UP.pack_into(made, root, "19.0.2")
    env = U.Env(root, "eaxtest")
    u = U.Updater(env)
    u.state = {"id": "u1", "pack": "work/packs/19.0.2"}
    (u.dir / "u1").mkdir(parents=True)
    sha = u.checkout("https://example.test/never-used", "v19.0.2")
    assert sha == "abc123def456" and (root / "docker-compose.yml").is_file()
    assert (root / "work" / "packs" / "19.0.2" / "PACK.json").is_file()            # work/ is kept
    with pytest.raises(U.UpdateError, match="of v19.0.2, not v19.0.3"):
        u.checkout("x", "v19.0.3")


def test_the_updater_refuses_a_pack_for_a_git_checkout(tmp_path, pack):
    made, _ = pack
    root = tmp_path / "inst"
    (root / ".git").mkdir(parents=True)
    UP.pack_into(made, root, "19.0.2")
    u = U.Updater(U.Env(root, "eaxtest"))
    u.state = {"id": "u1", "pack": "work/packs/19.0.2"}
    with pytest.raises(U.UpdateError, match="deploy repository"):
        u.checkout("x", "v19.0.2")


def test_the_next_release_rule_is_the_same_as_always():
    assert P.next_after("19.0.0", ["19.0.2", "19.0.1", "19.0.1-rc.1"]) == "19.0.1"
    assert P.next_after("19.0.2", ["19.0.2"]) == ""
    assert R.newer("19.0.2", "19.0.1")


def test_the_command_is_wired_and_documented():
    main = (ROOT / "eaxcli" / "main.py").read_text(encoding="utf-8")
    assert 'command == "release-pack"' in main and "releasepack.main(rest)" in main
    help_text = (ROOT / "eaxcli" / "help.txt").read_text(encoding="utf-8")
    assert "### release-pack make <version|latest>" in help_text and "upgrade --pack" in help_text
    assert "[--pack <folder>]" in help_text


@pytest.mark.skipif(not shutil.which("bash"), reason="bash is not installed")
def test_the_linux_install_script_parses(pack):
    made, _ = pack
    assert subprocess.run(["bash", "-n", str(made / "install.sh")], capture_output=True).returncode == 0
