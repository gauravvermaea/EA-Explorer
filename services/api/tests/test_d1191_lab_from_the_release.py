"""D1191: the Lab opens from the release, not main (owner, 14 Dec 2026, 15:31: "Its basically working lets do release 19.
I want the lab to open form release 19 not main"), with the full link to its EA Explorer at the top (15:35: "You can add
the link i think thats easy in the read me or something on top"; "If possible just the full link is best"), in 19.0.1."""
from __future__ import annotations

import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]


def _src(rel: str) -> str:
    return (REPO / rel).read_text(encoding="utf-8")


def test_launch_the_lab_opens_the_lab_branch():
    m = re.search(r'^LAB_URL = \("([^"]+)"\s*"([^"]+)"\)', _src("tools/build_website.py"), re.M)
    lab_url = m.group(1) + m.group(2)
    assert lab_url.startswith("https://codespaces.new/gauravvermaea/EA-Explorer-Deploy/tree/lab?quickstart=1")
    assert "devcontainer_path=.devcontainer%2Flab%2Fdevcontainer.json" in lab_url
    assert "EA-Explorer-Deploy?" not in lab_url                            # never the default branch, main


def test_the_codespace_opens_the_full_link_first():
    dc = json.loads(_src("deploy/repo/.devcontainer/lab/devcontainer.json"))
    assert dc["customizations"]["codespaces"]["openFiles"][0] == "OPEN-EA-EXPLORER.md"
    assert dc["waitFor"] == "postCreateCommand"                              # the file is there when the editor opens
    assert "tree/lab" in dc["//"]
    start = _src("deploy/repo/lab/start.sh")
    prepare = start[start.index("\nprepare() {"):start.index("\n}", start.index("\nprepare() {"))]
    assert "link_file" in prepare
    body = start[start.index("\nlink_file() {"):start.index("\n}", start.index("\nlink_file() {"))]
    assert 'url="$(screens_url)"' in body and "> OPEN-EA-EXPLORER.md" in body and "[$url]($url)" in body
    assert re.search(r"^OPEN-EA-EXPLORER\.md\r?$", _src("deploy/repo/.gitignore"), re.M)   # never committed, git pull keeps working
    readme = _src("deploy/repo/lab/README.md")
    assert readme.index("OPEN-EA-EXPLORER.md") < readme.index("## While it starts")


def test_release_19_0_1_is_consistent():
    # 19.0.1 or a release after it (the full test of 15 Dec 2026 found this pinned to 19.0.1 after 19.0.2 was made)
    got = re.search(r'^version = "(\d+)\.(\d+)\.(\d+)', _src("services/api/version.toml"), re.M)
    assert got and tuple(int(x) for x in got.groups()) >= (19, 0, 1)
    sql = _src("services/api/migrations/sql/0146_release_19_0_1.sql")
    assert "('19.0.1', '0146_release_19_0_1'" in sql
    py = _src("services/api/migrations/versions/0146_release_19_0_1.py")
    assert 'down_revision = "0145_release_19_0_0"' in py
    assert "Launch the Lab now opens the deploy repository's `lab` branch" in " ".join(_src("releases/19.0.1.md").split())
