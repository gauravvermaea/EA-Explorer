"""D1334: the websites friendly to search engines (owner, 28 Dec 2026, 19:33: "make the pages SEO friendly"; "for both
marketing and documentation and the deployment website"). The documentation website: every page its own description
(its summary, else its first sentences, never only its title, at most about 160 characters), a large picture and a
Twitter card for link previews, and schema.org data (the home page as the software, every other page its breadcrumb).
The deploy page: the same cards and its own schema.org data. Structured data is a data block, never run, so the
front door's rule of no script in a page still holds. What can be abused: nothing; fixed text in static pages, the
page's own words escaped, and "</" escaped inside the structured data so a title cannot close its script."""
import importlib.util
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]


def _bw():
    spec = importlib.util.spec_from_file_location("build_website_seo", REPO / "tools/build_website.py")
    bw = importlib.util.module_from_spec(spec)
    sys.modules["build_website_seo"] = bw
    spec.loader.exec_module(bw)
    return bw


def test_a_page_with_no_summary_is_described_by_its_first_sentences_not_its_title():
    bw = _bw()
    p = bw.Page("how-do-i/x.html", "Add an entity", "", "how-do-i/index.html")
    p.body_md = "Add one with [[models|a model's]] form or [the grid](grid.html).\n\n## Steps\n- Open it"
    assert bw.describe(p) == "Add one with a model's form or the grid."
    long = bw.Page("a.html", "T", "", "a.html", summary="word " * 80)
    got = bw.describe(long)
    assert len(got) <= 160 and got.endswith("…") and not got.endswith(" …")


def test_structured_data_is_a_breadcrumb_and_cannot_be_broken_out_of():
    bw = _bw()
    page = bw.Page("how-do-i/x.html", "A </script><b>title", "", "how-do-i/index.html")
    tag = bw.structured_data(page)
    assert tag.startswith('<script type="application/ld+json">') and tag.count("</script>") == 1
    data = json.loads(tag[len('<script type="application/ld+json">'):-len("</script>")].replace("<\\/", "</"))
    assert [i["name"] for i in data["itemListElement"]] == ["EA Explorer", "How do I", "A </script><b>title"]
    home = json.loads(re.sub(r"</?script[^>]*>", "", bw.structured_data(bw.Page("index.html", "EA Explorer", "", "index.html"))))
    assert home["@type"] == "SoftwareApplication" and home["offers"]["price"] == "0"


def test_every_page_has_its_cards_for_link_previews():
    src = (REPO / "tools/build_website.py").read_text(encoding="utf-8")
    for tag in ('name="twitter:card" content="summary_large_image"', 'property="og:image" content="{SHARE_IMAGE}"',
                'name="description" content="{html.escape(describe(page))}"', "{structured_data(page)}"):
        assert tag in src, tag


def test_the_deploy_page_has_its_cards_and_structured_data():
    page = (REPO / "deploy/repo/index.html").read_text(encoding="utf-8")
    assert 'name="twitter:card" content="summary_large_image"' in page and 'property="og:image"' in page
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
    assert m and json.loads(m.group(1))["@type"] == "WebApplication"
