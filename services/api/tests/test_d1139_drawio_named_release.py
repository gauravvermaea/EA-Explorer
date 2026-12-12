"""D1139 (owner, 9 Dec 2026: "I dont want to do a package upgrade, thats how things drift"; "if we do latest then it will
always get latest and that can have breaking changes ... for now keep showing this error until it is fixed in draw.io
properly"): draw.io is built on a named release of jgraph/drawio, never `latest` and with no package upgrade on top, and
its open finding (CVE-2026-136270) is accepted and reviewed every month (D1142) until a fixed release is pinned."""

from __future__ import annotations

import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
NAMED = re.compile(r"jgraph/drawio:(\d+\.\d+\.\d+)\b")


def _src(rel: str) -> str:
    return (REPO / rel).read_text(encoding="utf-8")


def test_draw_io_is_one_named_release_everywhere_never_latest():
    places = {"docker-compose.yml": _src("docker-compose.yml"), "deploy/drawio/Dockerfile": _src("deploy/drawio/Dockerfile"),
              "docs/images.md": _src("docs/images.md")}
    for kind in ("laptop", "lite", "server"):
        places[kind] = _src(f"deploy/templates/eaexplorer.{kind}.env")
    versions = set()
    for name, text in places.items():
        assert "jgraph/drawio:latest" not in text, name
        found = NAMED.findall(text)
        assert found, f"{name} names no draw.io release"
        versions.update(found)
    assert len(versions) == 1, versions                  # the same release in every place


def test_no_package_upgrade_on_top():
    docker = _src("deploy/drawio/Dockerfile")
    assert "apt-get" not in docker and "USER root" not in docker      # "thats how things drift"


def test_the_open_finding_is_accepted_and_reviewed_every_month():
    """Until 10 Dec 2026 it was left failing on purpose; then (owner, 10:00: "mark the external ones as accepted and we
    check on them every month"; D1142) accepted for draw.io's image only, to a date a few days after the monthly images
    check, so it fails again unless someone looks."""
    rows = [a for a in json.loads(_src("services/api/eax/testing/security_accepted.json"))["accepted"]
            if a["id"] == "CVE-2026-136270"]
    assert len(rows) == 1 and rows[0]["where"] == "drawio" and "every month" in rows[0]["reason"]
    assert "2027-01-01" < rows[0]["until"] <= "2027-01-10"
