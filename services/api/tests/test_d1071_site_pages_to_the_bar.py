"""The website's concept, guide, integration and platform pages to the R15.4 bar (D1071; owner, 2 Dec 2026, 12:29:
"Lets improve quality of documentation all over its not the best"): each kind of page has its sections (a concept an
example; a guide the why, the steps, how to check, what can go wrong, an example and its tasks; an integration or
platform page a worked example and what can go wrong), no paragraph is repeated across pages, and the kinds of
project page names every project type there is."""
import json
import re
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SITE = REPO / "docs/site"
REQUIRED = {
    "concepts": [["An example"], ["Read next"]],
    "guides": [["Why do this"], ["The ways to do it"], ["Check it worked"], ["If something goes wrong", "If the primary is lost"],
               ["An example"], ["Each task, one page"]],
    "integrate": [["A worked example"], ["If something goes wrong"], ["Read next"]],
    "platform": [["A worked example"], ["If something goes wrong"], ["Read next"]],
}
REFERENCE_GUIDES = {"error-codes", "test-security-and-performance"}   # reference pages with sections of their own


def body(p: Path) -> str:
    """A page without its front matter."""
    text = p.read_text(encoding="utf-8").replace("\r", "")
    return text.split("---", 2)[2] if text.startswith("---") else text


def missing_sections(text: str, required) -> list[str]:
    """The required sections a page's text lacks (each requirement met by any of its names)."""
    heads = re.findall(r"(?m)^## (.+?)\s*$", text)
    return [names[0] for names in required if not any(n in heads for n in names)]


def test_every_page_has_its_sections():
    """Each concept, guide, integration and platform page has the sections its kind needs."""
    bad = []
    for folder, required in REQUIRED.items():
        for p in sorted((SITE / folder).glob("*.md")):
            if folder == "guides" and p.stem in REFERENCE_GUIDES:
                continue
            miss = missing_sections(body(p), required)
            if miss:
                bad.append(f"{folder}/{p.name}: {', '.join(miss)}")
    assert not bad, "pages missing sections:\n  " + "\n  ".join(bad)


def test_a_page_without_its_example_is_caught():
    """The check finds a page that lacks its example (so the test above can fail)."""
    assert missing_sections("## Why do this\n\nx\n\n## Read next\n", REQUIRED["concepts"]) == ["An example"]
    assert missing_sections("## An example\n\nx\n\n## Read next\n", REQUIRED["concepts"]) == []


def test_no_paragraph_is_repeated_across_pages():
    """A paragraph of 30 words or more appears on one page only: each page says its own thing."""
    seen = defaultdict(set)
    for folder in ("concepts", "guides", "integrate", "platform", "roles"):
        for p in (SITE / folder).glob("*.md"):
            for para in re.split(r"\n\s*\n", body(p)):
                t = " ".join(para.split())
                if len(t.split()) >= 30 and not t.startswith(("|", "```")):
                    seen[t].add(f"{folder}/{p.name}")
    repeats = [f"{sorted(v)}: {t[:70]}" for t, v in seen.items() if len(v) > 1]
    assert not repeats, "paragraphs repeated:\n  " + "\n  ".join(repeats)


def test_kinds_of_projects_names_every_project_type():
    """The kinds of project page has a row for each project template there is."""
    names = [t["name"] for t in json.loads((REPO / "services/api/eax/seed/project_templates.json").read_text(encoding="utf-8"))["templates"]]
    page = body(SITE / "concepts/kinds-of-projects.md")
    missing = [n for n in names if f"| {n} |" not in page]
    assert len(names) >= 19 and not missing, missing
