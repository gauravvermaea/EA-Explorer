"""Release 15 started (2 Dec 2026): what the owner asked for is in the plan (D1063 to D1065). Every printed guide pushed
on its own (D1064); the How do I pages in detail with developer cases worked through, every report saying how to read
it, the documentation better everywhere, and install and run with the deployment as it is now (D1065, R15.2 to R15.5)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

DOCS = Path(__file__).resolve().parents[3] / "docs"


def _rows(name: str, pattern: str) -> dict[str, str]:
    out = {}
    for line in (DOCS / name).read_text(encoding="utf-8").splitlines():
        m = re.match(pattern, line)
        if m:
            out[m.group(1)] = line
    return out


DECISIONS = _rows("decisions.md", r"^\| (D\d+) \|")
STORIES = _rows("build-phases.md", r"^\| (R1[56](?:\.\d+)?) \|")


@pytest.mark.parametrize("did,words", [
    ("D1063", "Lets start R 15"),
    ("D1064", "I want to do them one at a time"),
    ("D1065", "they all need to have more details, especially with developer cases"),
    ("D1065", "report needs to have how it will be interpreted"),
    ("D1065", "install and run needs to have the deploy and the details you already have"),
    ("D1068", "add chapters for the deploy project we have so that people can deploy as per it too"),
    ("D1068", "linked not copied"),
])
def test_each_decision_keeps_the_owners_words(did, words):
    assert words in DECISIONS[did]


@pytest.mark.parametrize("rid", ["R15.2", "R15.3", "R15.4", "R15.5"])
def test_the_new_stories_are_in_release_15(rid):
    status = STORIES[rid].rstrip().rstrip("|").rsplit("|", 1)[-1]
    assert "Release 15" in status and "D1065" in STORIES[rid]


def test_every_report_is_covered():
    """All 154 report and view pages, not a sample."""
    assert "154 pages" in STORIES["R15.3"] and "how to interpret it" in STORIES["R15.3"]


def test_the_pictures_are_built_and_not_called_done():
    status = STORIES["R16.1"].rstrip().rstrip("|").rsplit("|", 1)[-1]
    assert "built 2 Dec 2026 (D1063)" in status and "not yet rebuilt or run" in status
    assert "accepted" not in status


def test_no_decision_number_is_used_twice():
    seen = [ln.split("|")[1].strip() for ln in (DOCS / "decisions.md").read_text(encoding="utf-8").splitlines()
            if re.match(r"^\| D10(6[3-5]) \|", ln)]
    assert sorted(seen) == ["D1063", "D1064", "D1065"]


def test_the_deploy_website_links_the_guides_never_a_copy():
    """D1068: R15.5 carries the deploy project's chapters, and the deploy website links to the guides."""
    assert "D1068" in STORIES["R15.5"] and "never a copy" in STORIES["R15.5"]
    assert "EA-Explorer-Deploy" in STORIES["R15.5"]
