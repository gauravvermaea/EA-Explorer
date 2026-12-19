"""D1167, then D1245: the common commands.

D1167 (owner, 12 Dec 2026, 19:08) put a COMMON-COMMANDS.md at the top of this repository and of the deploy repository.
D1245 (owner, 19 Dec 2026, 07:36: "Put this as a pdf in the root folder as common commands, if there is something similar
remove it. It should be linked to core website and deploy website"; 07:37: "In deploy it should be one of the cards"):
one PDF, COMMON-COMMANDS.pdf, at the top of this repository, holding every eax command with examples and everything
COMMON-COMMANDS.md held (the DR copy, DNS, certificates, the hosts file). The two .md files are gone. The README links the
PDF; the deploy repository's README and the deploy page (a card) and every page of the website link it on GitHub.

What can be abused here: a link that sends people somewhere else. Each link is the one fixed address in this repository,
checked below; the deploy page opens it in a new tab with rel="noopener"; the PDF holds no one's own folders or names.
"""

from __future__ import annotations

import re
import zlib
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
PDF = REPO / "COMMON-COMMANDS.pdf"
URL = "https://github.com/gauravvermaea/EA-Explorer/blob/main/COMMON-COMMANDS.pdf"


def _pdf_text() -> str:
    """The PDF's text as well as can be read without a PDF library: its streams, inflated where they are compressed."""
    data = PDF.read_bytes()
    out = []
    for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        raw = m.group(1)
        try:
            out.append(zlib.decompress(raw).decode("latin-1"))
        except zlib.error:
            out.append(raw.decode("latin-1"))
    return "\n".join(out)


def test_the_pdf_is_at_the_top_and_the_markdown_is_gone():
    assert PDF.is_file() and PDF.read_bytes()[:5] == b"%PDF-", "COMMON-COMMANDS.pdf at the top of the repository"
    assert PDF.stat().st_size > 20_000                               # the whole sheet, not a stub
    assert not (REPO / "COMMON-COMMANDS.md").exists(), "remove the old COMMON-COMMANDS.md (git rm)"
    assert not (REPO / "deploy/repo/COMMON-COMMANDS.md").exists(), "remove deploy/repo/COMMON-COMMANDS.md (git rm)"


def test_the_pdf_holds_no_ones_own_folders():
    assert b"gaura" not in PDF.read_bytes().lower() and "gaura" not in _pdf_text().lower()


def test_the_readme_links_the_pdf_twice_and_never_the_old_file():
    text = (REPO / "README.md").read_text(encoding="utf-8")
    assert text.count("[COMMON-COMMANDS.pdf](COMMON-COMMANDS.pdf)") == 3        # the links table, Important commands, Learn more
    important = text[text.index("### Important commands"):text.index("## Learn it")]
    assert "[COMMON-COMMANDS.pdf](COMMON-COMMANDS.pdf)" in important           # owner, 19 Dec 2026, 09:28 (D1245)
    assert "COMMON-COMMANDS.md" not in text


def test_the_deploy_repository_links_it_on_github():
    """The deploy repository never holds a PDF (deploy_repo.NEVER), so its README and page point at the code repository."""
    text = (REPO / "deploy/repo/README.md").read_text(encoding="utf-8")
    assert URL in text and "COMMON-COMMANDS.md" not in text
    import sys
    sys.path.insert(0, str(REPO / "tools"))
    import deploy_repo as D
    assert D.NEVER.search("COMMON-COMMANDS.pdf")


def test_the_deploy_page_has_a_card_that_opens_it():
    page = (REPO / "deploy/repo/index.html").read_text(encoding="utf-8")
    card = re.search(r'\{ id: "cheatsheet", href: "([^"]+)", title: "([^"]+)"', page)
    assert card and card.group(1) == URL and card.group(2) == "Common commands (PDF)"
    assert 'target="_blank" rel="noopener"' in page and "t.href" in page            # a link, not a wizard
    tiles = page[page.index("const TILES = ["):page.index("];", page.index("const TILES = ["))]
    assert tiles.count("href:") == 1                                                # only that card leaves the page


def test_every_page_of_the_website_links_it():
    import sys
    sys.path.insert(0, str(REPO / "tools"))
    import build_website as W
    assert W.COMMANDS_PDF == URL
    src = (REPO / "tools/build_website.py").read_text(encoding="utf-8")
    assert '<a href="{COMMANDS_PDF}" target="_blank" rel="noopener">Common commands (PDF) ↗</a>' in src
