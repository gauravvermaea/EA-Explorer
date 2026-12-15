"""The front pages kept current (owner, 2 Dec 2026, 12:36: "can you please also update homepage md file and other md
files"; D1066). docs/index.md lists every document in docs/ and links nothing that is gone; README.md says Release 15
was tagged once, at the end (12:37: "we will tag in the end"), and is accepted as 15.0.0 (D1069); AGENTS.md carries
the rules of D1062 to D1066."""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
DOCS = REPO / "docs"
INDEX = (DOCS / "index.md").read_text(encoding="utf-8")
README = (REPO / "README.md").read_text(encoding="utf-8")
AGENTS = (REPO / "AGENTS.md").read_text(encoding="utf-8")


def test_the_index_lists_every_document():
    missing = [p.name for p in sorted(DOCS.glob("*.md")) if p.name != "index.md" and f"]({p.name})" not in INDEX]
    assert not missing, f"docs/index.md does not list: {missing}"


def test_the_index_links_nothing_that_is_gone():
    links = set(re.findall(r"\]\(([^)#\s]+\.md)\)", INDEX))
    gone = sorted(link for link in links if not (DOCS / link).resolve().is_file())
    assert not gone, f"docs/index.md links to files that are not there: {gone}"


RELEASES = (REPO / "releases" / "README.md").read_text(encoding="utf-8")   # the releases table moved here (D1074)


def _row(release: str) -> str:
    return next(ln for ln in RELEASES.splitlines() if ln.startswith(f"| {release} |"))


def test_the_releases_are_in_order_with_no_gaps():
    """Release 15 accepted as 15.0.0 (D1069) with its books (D1070); the releases numbered in the order they are built,
    with no gaps (owner, 2 Dec 2026, 19:28 and 19:34: "number them properly", "they dont jump release numbers"; D1075):
    16 EA Explorer Lite, 17 the videos, 18 the industry packs, 18.5 the full and final testing, 19 the final publish;
    backing up to GitHub dropped (D1076 to D1081)."""
    assert "accepted 2 Dec 2026" in _row("15") and "15.0.0.md" in _row("15")
    assert "Lite" in _row("16") and "accepted 3 Dec 2026" in _row("16") and "16.0.0.md" in _row("16")   # D1095
    assert "Testing everything" in _row("16.5") and "accepted 5 Dec 2026" in _row("16.5") and "16.5.0.md" in _row("16.5")   # D1101
    assert "videos" in _row("17") and "accepted 7 Dec 2026" in _row("17") and "17.0.0.md" in _row("17")   # D1117
    assert "industry pack" in _row("17.0.1") and "17.0.1.md" in _row("17.0.1") and "accepted 8 Dec 2026" in _row("17.0.1")  # D1122
    assert "documentation" in _row("17.0.2") and "17.0.2.md" in _row("17.0.2") and "D1124" in _row("17.0.2") and "accepted 8 Dec 2026" in _row("17.0.2")  # D1124, D1126
    assert "tutorials" in _row("17.1.0") and "17.1.0.md" in _row("17.1.0") and "D1127 to D1132" in _row("17.1.0") and "accepted 8 Dec 2026" in _row("17.1.0")  # D1130, D1132
    assert "Tutorials tab" in _row("17.1.1") and "17.1.1.md" in _row("17.1.1") and "D1133 to D1136" in _row("17.1.1") and "accepted 10 Dec 2026" in _row("17.1.1")  # D1135, D1141
    assert "screens" in _row("18") and "18.0.0.md" in _row("18") and "D1138 to D1150" in _row("18") and "accepted 12 Dec 2026" in _row("18")  # D1149, D1150
    assert "printed guides" in _row("18.0.1") and "18.0.1.md" in _row("18.0.1") and "D1165" in _row("18.0.1") and "accepted 13 Dec 2026" in _row("18.0.1")  # D1166
    # 18.5 (the testing: done in 17.0.1) and 19 (the final publish: every release is) removed (owner, 8 Dec 2026, 08:16:
    # "Remove 18, 19"; D1123); 18 is no longer the industry packs (from GitHub, no release) but the fixes after 17.1.1
    # (owner, 10 Dec 2026, 14:37: "can we call it release 18?"; D1150)
    # 19 came back as the Lab's release (D1171), each row its own 19.x.y.md (the full test of 15 Dec 2026)
    assert not any(ln.startswith("| 18.5 |") for ln in RELEASES.splitlines())
    assert all(re.match(r"^\| 19 \| \[19\.\d+\.\d+\]\(19\.\d+\.\d+\.md\)", ln) for ln in RELEASES.splitlines()
               if ln.startswith("| 19 |"))
    assert "industry pack" not in _row("18")
    whole = [ln.split("|")[1].strip() for ln in RELEASES.splitlines() if re.match(r"^\| \d", ln)]
    majors = [int(r.split(".")[0]) for r in whole]
    assert majors == sorted(majors), whole                                  # in order
    assert sorted(set(majors)) == list(range(1, max(majors) + 1)), whole    # no number skipped
    flat = " ".join(RELEASES.split())
    now = re.search(r'^version = "([^"]+)"', (REPO / "services" / "api" / "version.toml").read_text(encoding="utf-8"), re.M)
    assert f"Now: version {now.group(1)} (Release " in flat                # the version this code is (not pinned to one)
    assert ("Next: training by role with certificates, done with Marketing; "
            "industry packs are added from GitHub without a release") in flat
    assert "D1062" in flat


def test_the_readme_is_small_and_points_to_the_rest():
    """The home page is about what EA Explorer does, and small (owner, 2 Dec 2026, 18:22; D1074): no releases table,
    and it links the releases, the running guide and every document."""
    assert len(README.splitlines()) <= 130   # 120 and the GitHub banner, badges and who it is for on top (D1201)
    assert not [ln for ln in README.splitlines() if ln.startswith("| 1 | [1.0.0]")]
    for link in ("releases/README.md", "docs/running-on-a-laptop.md", "docs/index.md", "docs/capabilities.md"):
        assert f"({link})" in README, link


def test_agents_carries_the_new_rules():
    for words in ("D1062", "D1064", "D1065", "D1066", "Ended 2 Dec 2026: Release 15 started"):
        assert words in AGENTS, words


def test_no_tag_is_made_for_a_part_of_release_15():
    row = next(ln for ln in (DOCS / "decisions.md").read_text(encoding="utf-8").splitlines() if ln.startswith("| D1066 |"))
    assert "we will tag in the end" in row and "no version, tag or GitHub release is made for a part" in row
