"""The EA Explorer website: plain HTML built from the repository (Release 7, R7.1 and R7.7, D738, D776).

The owner, 18 Nov 2026, 12:54: "There needs to be a Website. The website needs to be a sub folder inside the application
and I should be just able to copy it seperately and publish it. The help guides need to be sub pages inside the website";
"They should be able to print them as pdf so build them printable".

    python tools/build_website.py            writes services/web/public/site/ (committed; the app serves it at /site/)
    python tools/build_website.py --check    builds it in memory and says what is wrong (a test runs this)

Sources (Markdown, a small front matter between --- lines: title, summary, roles; a How do I page also group and
screen, the screen its picture shows, screen2 for a second one, and do (do2) where the picture is of a tab or a dialog
on that screen rather than the screen as it opens: tab "Deliveries"; open "Make a key..." - D781):
  docs/site/index.md                 the home page
  docs/site/roles/*.md               what EA Explorer has for each kind of person
  docs/site/how-do-i/*.md            one simple task each, printable (roles: who it is for)
  docs/site/concepts/*.md            the ideas behind the work: the ADM, metamodels, kinds of project, quality...
  docs/site/reports/*.md             every standard report and dashboard (tools/build_report_pages.py writes them)
  docs/site/integrate, platform      the developers' and platform developers' sections
  docs/site/guides/*.md              a topic from start to end (making a model, restoring, merging...): how its tasks fit
                                     together, each task linked to its own How do I page; printable
  docs/site/*.md                     the other pages (videos, further reading)
  docs/guides/*.md                   Install and run: the setup guides (eaxcli/setup.py writes them)
  releases/*.md                      Releases: every release's notes
  docs/site/shots/<page>.png         a How do I page's picture (<page>-2.png the second), taken by `eax site shots`
                                     from the screen its front matter names; a page with none shows where it will go

Every How do I page is one task (the owner, 18 Nov 2026, 13:48: "a seperate how do I file per task with screenshots.
This will help in future pdf generations and making videos"; 14:02: "For each user case and each how do I seperate
task page"). docs/site/shots/screens.json lists each page's screens for `eax site shots` (written by this builder).

Any page links another by its name, as in a wiki: [[data-quality]] (the page's own title as the words) or
[[data-quality|why data quality matters]]; the name is a file in concepts, how-do-i or guides.

One copy, with no version in its addresses (the owner, 7 Dec 2026, 12:42: "can the websites remove version number on them
in the URL? ... It keeps changing links"; 12:43: "version number in the website is enough", "not in URL"; D1113): the
site is services/web/public/site/ itself, so a page's address never changes from one release to the next
(…/EA-Explorer/how-do-i/back-up-now.html); every page's footer says which release it describes. An older address with a
release in it (…/EA-Explorer/16.5.0/how-do-i/back-up-now.html, as published before) opens the same page without it
(404.html), and index.html#to=<page> still opens <page> (the application's links, D838). Until Release 17 each release
had a folder of its own (owner, 18 Nov 2026: "All documents to be inside a release sub folder"; only the newest kept
since R15.1).

The folder it writes is the whole site: plain HTML, CSS and JavaScript with relative links, nothing loaded from the
internet, search that works offline (search-index.js), a print layout on every page. Copy the folder anywhere (GitHub
Pages, a web server, a file share) and it works the same. No library is needed: Python's own.
"""

from __future__ import annotations

import html
import json
import posixpath
import re
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs" / "site"
SITE = ROOT / "services" / "web" / "public" / "site"   # the one copy, with no release in its addresses (D1113)
# where GitHub Pages publishes it (owner, 29 Nov 2026, 10:20: "I want both the websites and codebases indexable"): each
# page names its address there (rel=canonical), the newest copy is the one search engines are pointed at, and
# sitemap.xml lists its pages for Google Search Console
SITE_URL = "https://gauravvermaea.github.io/EA-Explorer/"
def asset_version(name: str) -> str:
    """"?v=<its checksum>" for a style sheet or script of docs/site/assets, "" for anything else: a browser that kept an
    older copy fetches the new one as soon as it changes (D1385; owner, 1 Jan 2027, 13:09: "The graphs are all in black
    color", drawn with the site.css of before)."""
    import hashlib
    f = SRC / "assets" / name
    if not name.endswith((".css", ".js")) or not f.is_file():
        return ""
    return "?v=" + hashlib.sha256(f.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:10]


# EA Explorer's mark (D1114): the tab's icon and the header's, from docs/site/assets (the same files as the application's)
ICONS = ("favicon.svg", "favicon-32.png", "favicon.ico", "apple-touch-icon.png")
DESCRIPTION = ("EA Explorer: a free, open-source enterprise architecture platform you run yourself: ArchiMate 4 and "
               "TOGAF 10 built in, models, projects, reports, documents and your own AI through MCP.")


def listed(folder: Path, pattern: str = "*.md") -> list[Path]:
    """The files in a folder, ordered by plain name, the same on every machine (D798).

    Sorting Path objects is case-blind on Windows and case-aware on Linux, so README.md
    came first in the test runner and after backups.md on the laptop."""
    return sorted(folder.glob(pattern), key=lambda f: f.name)


HERE = Path(__file__).resolve().parents[1]   # this copy of the code, whatever ROOT is set to


def version() -> str:
    """The release this copy of the site describes: services/api/version.toml under ROOT, or, when a build of a
    copied folder has none (the website tests build one), this copy of the code's own."""
    toml = ROOT / "services" / "api" / "version.toml"
    if not toml.is_file():
        toml = HERE / "services" / "api" / "version.toml"
    m = re.search(r'^version\s*=\s*"([^"]+)"', toml.read_text(encoding="utf-8"), re.MULTILINE) if toml.is_file() else None
    return m.group(1) if m else "dev"


OUT = SITE                                         # one copy, no version in its addresses (D1113)


def _guide_versions():
    """tools/guide_versions.py: each guide's own version (R15.1, D830)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("guide_versions", Path(__file__).with_name("guide_versions.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["guide_versions"] = mod
    spec.loader.exec_module(mod)
    return mod


GV = _guide_versions()


def _tutorials():
    """tools/tutorials.py: the Tutorials section, from the EA-Explorer-Tutorials repository (D1127)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("tutorials", Path(__file__).with_name("tutorials.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["tutorials"] = mod
    spec.loader.exec_module(mod)
    return mod


TUT = _tutorials()


def _site_videos():
    """tools/site_videos.py: the published videos, from the owner's workbook, and the pages that show them (D1169)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("site_videos", Path(__file__).with_name("site_videos.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["site_videos"] = mod
    spec.loader.exec_module(mod)
    return mod


SV = _site_videos()

def _site_themes():
    """tools/site_themes.py: the application's themes, for this site and the deploy page (D1169)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("site_themes", Path(__file__).with_name("site_themes.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["site_themes"] = mod
    spec.loader.exec_module(mod)
    return mod


ST = _site_themes()
THEMES_DIR, THEME_NAMES = ST.THEMES_DIR, ST.THEME_NAMES


def themes_css() -> str:
    """assets/themes.css: the application's themes on html[data-theme=<slug>] (D1169); nothing chosen, the computer's
    light or dark (site.css)."""
    return ("/* The website's themes: the application's own (services/api/eax/branding_themes, tools/site_themes.py, D1169).\n"
            "   Chosen in the top bar; nothing chosen, the computer's light or dark (site.css). */\n" + ST.themes_css())


# the Lab (Release 19, D1171; owner, 13 Dec 2026, 11:36: "on the homepage ... and deploy one there should be a button on
# top right under theme etc Launch lab. WHen lab is launched there should be a disclamer that they need to check on
# github and account etc"): every page's top bar links the Lab's page (lab.html), which says what it needs and opens it
# from the deploy repository's lab branch, which the release script moves to each release's tag, never from main (D1191;
# owner, 14 Dec 2026, 15:31: "lets do release 19. I want the lab to open form release 19 not main")
LAB_URL = ("https://codespaces.new/gauravvermaea/EA-Explorer-Deploy/tree/lab?quickstart=1"
           "&devcontainer_path=.devcontainer%2Flab%2Fdevcontainer.json")


# What a visitor sees when they open the Lab, in order (owner, 13 Dec 2026, 19:01: "can u also add it in the description
# when they launch codespace with screen shots?", D1180): docs/site/shots/lab-*.png, each shown when it is there
LAB_SHOTS = (
    ("lab-0-create.png", "GitHub asks you to create the codespace: Create codespace."),
    ("lab-1-editor.png", "The codespace opens in an editor in your browser. You do not need it: EA Explorer starts by "
                         "itself. At the bottom, the Ports tab lists EA Explorer (port 8000), Reports (8001) and "
                         "Documents (8002)."),
    ("lab-2-ports.png", "If no tab opens by itself: the Ports tab, port 8000 (EA Explorer), and the globe icon or the "
                        "address beside it."),
    ("lab-3-ready.png", "EA Explorer is ready: you are its Super Admin, with no sign-in, and the status at the top right "
                        "says All up."),
)


# The Lab's own video (owner, 15 Dec 2026, 09:18: "the youtube video is published https://youtu.be/lZHBs1GXwKI for labs
# Please immediately publish it"): opening the Lab in a real codespace, step by step; at the top of the Lab page and on the
# home page (docs/site/video-places.json), and in Start here on the Videos page. Kept here, not only in the owner's
# workbook, so a videos.json made again from it never drops it.
LAB_VIDEO = {"title": "Open the Lab: EA Explorer in your browser", "url": "https://www.youtube.com/watch?v=lZHBs1GXwKI",
             "id": "lZHBs1GXwKI"}
LAB_VIDEO_KEY = "the-lab"

# The 30-minute demo (owner, 28 Dec 2026, 17:38: "The 30 min demo is uploaded to here - https://youtu.be/N18JiQhTgUY ...
# Please make changes on all the websites"; D1332; 18:35: "The demo was supposed to be after northwind"): in Start here on the
# Videos page and on the home page after the two-minute film and The Story (Northwind), before the Lab; on
# the features page and the tutorials' first page (docs/site/video-places.json). Kept here like the Lab's, so a
# videos.json made again from the owner's workbook never drops it.
DEMO_VIDEO = {"title": "EA Explorer: the 30-minute demo", "url": "https://www.youtube.com/watch?v=N18JiQhTgUY",
              "id": "N18JiQhTgUY"}
DEMO_VIDEO_KEY = "the-demo"


def lab_shots() -> str:
    """The pictures of opening the Lab, those that are there (pure but for the folder)."""
    # numbered cards, each picture beside its words (owner, 14 Dec 2026, 17:42); no link to the picture itself: the
    # site's link check counts only pages as places to go
    figs = [f'<figure class="shot lab-shot"><img src="shots/{n}" alt="{html.escape(c)}" loading="lazy">'
            f"<figcaption>{html.escape(c)}</figcaption></figure>" for n, c in LAB_SHOTS if (SHOTS / n).is_file()]
    return ('<h2 id="what-you-see">What you will see</h2><div class="lab-shots">' + "".join(figs) + "</div>") if figs else ""


def lab_page() -> Page:
    """lab.html: what the Lab is and needs, then the way in (D1171): a notice first, as the owner asked."""
    notice = (
        '<div class="lab-notice"><strong>Before you open the Lab</strong><ul>'
        "<li>You need a <strong>GitHub account</strong> (a free one is enough). The Lab opens in a GitHub Codespace on "
        "<strong>your own account</strong>: GitHub may ask you to sign in, and to confirm creating the codespace.</li>"
        "<li>It uses your account's <strong>free monthly Codespaces allowance</strong>: 120 core hours (30 hours on the "
        "Lab's 4-core machine) and 15 GB-months of storage. GitHub pauses it when that runs out; nothing is charged "
        "unless you have added a payment method to your GitHub account. Check your allowance and settings on GitHub.</li>"
        "<li>The first start takes several minutes; EA Explorer opens in its own tab as soon as its screens answer, "
        "and the sample data comes in behind it (below: what happens).</li>"
        "<li>It is <strong>your private copy</strong>, to try EA Explorer on the Protea Insurance sample data: "
        "<strong>do not put real data in it</strong>.</li>"
        "<li><strong>Delete the codespace when you are done</strong> (github.com/codespaces): a stopped codespace keeps "
        "using your free storage.</li>"
        "<li>Backups, updates, certificate and password rotation, the self-test, Jenkins and SonarQube are not in the Lab: "
        "they are shown greyed, <em>Not available in the Lab</em>. Everything else works as in the full EA Explorer.</li>"
        "</ul>"
        f'<a class="lab-go" href="{LAB_URL}" target="_blank" rel="noopener">I understand: open the Lab on GitHub ↗</a>'
        "</div>")
    md = ("The Lab is EA Explorer to try in your browser, with nothing to install: your own copy, with the Protea "
          "Insurance sample data, the screens, Reports and Documents, and no sign-in (you have full admin rights). Use it "
          "with the [tutorials](tutorials/index.html) and the [videos](videos.html).\n\n"
          "## What happens when you open it\n\n"
          "1. **GitHub asks you to create the codespace**: sign in if it asks, then **Create codespace**. It is made on "
          "your own account.\n"
          "2. **An editor opens** (Visual Studio Code, in your browser). You do not need it: leave it open, and ignore it if "
          "it says *Reconnecting*. EA Explorer starts by itself in the background.\n"
          "3. **EA Explorer opens in a new tab** as soon as its screens answer: several minutes the first time, a "
          "minute or two after that. Reports, Documents and the sample data come in while you look around (amber in "
          "the status at the top right until they are up). If you open it yourself before then, the tab "
          "says *Starting*: it checks every 15 seconds and turns into EA Explorer by itself when it is ready.\n"
          "4. **If no tab opens** (a pop-up blocker, say): in the editor, the **Ports** tab at the bottom, "
          "**EA Explorer (open this)**, the globe icon. Or keep this address: it is your codespace's name, from "
          "[github.com/codespaces](https://github.com/codespaces), followed by `-8000.app.github.dev`.\n"
          "5. **Coming back later**: [github.com/codespaces](https://github.com/codespaces), your codespace, **Open in "
          "browser**: EA Explorer starts again by itself, with what you did kept.\n"
          "6. **When you are done**: github.com/codespaces, the **...** menu, **Delete**.\n\n"
          "To install EA Explorer for real, on a laptop, a server or in the cloud, use "
          f"[the deploy page]({DEPLOY}).")
    return Page("lab.html", "Launch the Lab", md, "lab.html", "EA Explorer to try in your browser: your own copy in a "
                "GitHub Codespace, with the sample data, nothing installed.", printable=False,
                extra_html=notice + lab_shots())


def _lab_button(page) -> str:
    return f'<a class="launch-lab" href="{_rel(page.out, "lab.html")}">Launch the Lab</a>'


def _deploy_button() -> str:
    """The deploy page from every page's top bar, beside Launch the Lab (D1192; owner, 14 Dec 2026, 15:43: "Can the main
    website have a deploy page as well?", answered "Deploy button in top bar"); a button like the Lab's, with its own
    words (15:59: "can it not be a button next to lab with some space and call it Deploy in your own enviornment")."""
    return f'<a class="launch-deploy" href="{DEPLOY}" target="_blank" rel="noopener">Deploy in your own environment</a>'


MANAGED = "https://www.linkedin.com/in/gaurav-verma-2b8b141b/"


def _managed_button() -> str:
    """Managed installation and services from every page's top bar, beside the Lab and Deploy (D1202; owner, 15 Dec
    2026, 14:20: "can it be a bit more in face so people can see it quickly. Also post these on ... main website")."""
    return f'<a class="launch-managed" href="{MANAGED}" target="_blank" rel="noopener">Managed service and hosting</a>'


def _theme_pick() -> str:
    return ('<label class="theme-pick"><span>Theme</span><select aria-label="The website\'s theme">'
            '<option value="">Your computer\'s</option>'
            + "".join(f'<option value="{s}">{html.escape(n)}</option>' for s, n in THEME_NAMES.items()
                      if (THEMES_DIR / f"{s}.css").is_file()) + "</select></label>")
TUTORIAL_PROBLEMS: list[str] = []
WIKI = re.compile(r"\[\[([a-z0-9-]+)(?:\|([^\]]+))?\]\]")
WIKI_MISSES: list[str] = []
SHOTS = SRC / "shots"
DOCUMENTS = ROOT / "documents"          # the printed guides, made by eax site pdfs (D783, D785, D790)
MANUALS = ROOT / "docs" / "manuals" / "manuals.json"
YOUTUBE = "https://www.youtube.com/@ea-explorer-os"
# Every video also as a file, for machines that cannot reach YouTube (a DMS, an intranet), linked on the Videos page only
# (owner, 14 Dec 2026, 17:27, 17:31: "Lets just have them linked to Videos page on our website for someone to download")
VIDEO_FILES = "https://github.com/gauravvermaea/EA-Explorer-Videos"
# the same videos on their own website, to watch in a browser without YouTube (owner, 19 Dec 2026, 06:59: "videos have
# uploaded to git, please put the githubio website also on code github table and core website"; D1244): on the Videos
# page and in every page's footer
VIDEO_SITE = "https://gauravvermaea.github.io/EA-Explorer-Videos/"
# every eax command on one sheet, a PDF at the top of the code repository (owner, 19 Dec 2026, 07:36: "Put this as a pdf in
# the root folder as common commands ... It should be linked to core website and deploy website"; D1245): every footer
COMMANDS_PDF = "https://github.com/gauravvermaea/EA-Explorer/blob/main/COMMON-COMMANDS.pdf"
VIDEOS = ROOT / "docs" / "site" / "videos.json"   # a How do I page's video, once it is out: {"tag-a-model": "https://..."}
GITHUB = "https://github.com/gauravvermaea/EA-Explorer"
DEPLOY = "https://gauravvermaea.github.io/EA-Explorer-Deploy/"   # the deploy page (D977): writes the install script
DEPLOY_PAGES = ("index.html", "install/index.html")   # the deploy page called out on these (owner, 29 Nov 2026; D987)


def deploy_box(page) -> str:
    """The deploy page, called out at the top of the home page and the install page of every release's copy (owner, 29
    Nov 2026, 08:03: "all pages in future need to point to the deploy website page, both on home page and on install
    page"); every other page has it in its footer."""
    if page.out not in DEPLOY_PAGES:
        return ""
    return ('<div class="deploy-box"><strong>Install or upgrade EA Explorer: the deploy page</strong>'
            'The deploy page shows the newest release, lets you pick one (14.8.0 or newer) and writes the script for your '
            'case: this computer with no questions, a server, an upgrade to the next release, backups and DR. '
            f'<a class="go" href="{DEPLOY}" target="_blank" rel="noopener">Open the deploy page ↗</a></div>')

ROLES = [   # (code, the name people know it by, one line)
    ("system-admin", "System Admin", "Run the installation: people, security, backups, updates, health"),
    ("model-admin", "Model Admin", "Look after models and their metamodels: people, quality, versions, merges"),
    ("project-admin", "Project Admin", "Run architecture projects: templates, phases, deliverables, sign-off"),
    ("project-manager", "Project Manager", "Run a project's plan, tasks, people and sign-off, without its model content"),
    ("user", "Practising architects", "Find, change, draw, report and commit the architecture"),
    ("industry-modeller", "Industry model makers", "Build reference models and metamodels for an industry"),
    ("developer", "Developers", "Bring data in and take it out: the API, feeds, formats, scripts, AI"),
    ("executive", "Executives", "See where the architecture and its projects stand, and approve what needs you"),
    ("platform-developer", "Platform developers", "Change EA Explorer itself: run it locally, debug, test, release"),
]
# the sections of pages that explain rather than instruct (the owner, 18 Nov 2026, 16:36 and 16:51), each a folder of
# docs/site: (folder, its name in the site's top bar, what its index page says)
READING = [
    ("concepts", "Concepts", ("The ideas behind the work: what enterprise architecture is for, the ADM, metamodels and "
                              "models, the kinds of project and what each is for, and how EA Explorer maps to TOGAF.")),
    ("reports", "Reports", ("Every standard report and dashboard: what it shows, who it is for, how to use it and how "
                            "to read it, and where it sits in TOGAF. Open them on any model's Reports tab.")),
    ("integrate", "Integrate", ("For developers connecting other systems: connectors, the published formats, deliveries, "
                                "push sources, OData in and out, reports, webhooks, the API and MCP.")),
    ("platform", "Platform", ("For developers working on EA Explorer itself: the code, running it locally, debugging, "
                              "testing, making a change and releasing it.")),
]
ROLE_NAME = {c: n for c, n, _ in ROLES}
# the How do I topics, in the order a person meets them (the owner, 18 Nov 2026, 13:01: "Group them by some common")
GROUP_ORDER = ["Start here", "The practice", "Getting around", "Working with content", "Views and reports", "Projects", "Models", "Metamodels",
               "Data quality", "Versions and merging", "Industry models", "Bringing data in", "Taking data out",
               "Access for systems", "People and access", "Security", "Backups and recovery", "Running it",
               "Surveys and maturity", "AI", "Connectors", "Reading and reporting", "Running locally", "The code"]
SECTIONS = [("index.html", "Home"), ("features.html", "Features"), ("roles/index.html", "Your role"), ("concepts/index.html", "Concepts"),
            ("how-do-i/index.html", "How do I"), ("faq.html", "Questions"), ("guides/index.html", "Walkthroughs"),
            ("tutorials/index.html", "Tutorials"),
            ("printed-guides/index.html", "Printed guides"), ("reports/index.html", "Reports"),
            ("integrate/index.html", "Integrate"),
            ("platform/index.html", "Platform"),
            ("install/index.html", "Install and run"), ("releases/index.html", "Releases"), ("videos.html", "Videos"),
            ("further-reading.html", "Further reading")]


# ---------------------------------------------------------------- Markdown, the part the pages use
def _inline(text: str, link) -> str:
    """Inline Markdown: code, images, links, bold, italic; everything else escaped."""
    out, i = [], 0
    for m in re.finditer(r"`([^`]+)`", text):
        out.append(_inline_plain(text[i:m.start()], link))
        out.append(f"<code>{html.escape(m.group(1))}</code>")
        i = m.end()
    out.append(_inline_plain(text[i:], link))
    return "".join(out)


def _inline_plain(text: str, link) -> str:
    t = html.escape(text, quote=False)
    t = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", lambda m: f'<img src="{link(m.group(2))}" alt="{m.group(1)}">', t)
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: _a(m.group(1), link(html.unescape(m.group(2)))), t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*([^*\s][^*]*)\*(?![\w*])", r"<em>\1</em>", t)
    return t


def _a(label: str, href: str) -> str:
    outside = href.startswith(("http://", "https://", "mailto:"))
    extra = ' target="_blank" rel="noopener"' if outside else ""
    return f'<a href="{html.escape(href)}"{extra}>{label}{" <span class=\"out\" aria-label=\"opens elsewhere\">↗</span>" if outside else ""}</a>'


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", text).lower()).strip("-") or "section"


def markdown(text: str, link=lambda u: u) -> tuple[str, list[tuple[int, str, str]]]:
    """HTML of the Markdown, and its headings (level, id, text) for the page's contents."""
    lines = text.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    heads: list[tuple[int, str, str]] = []
    i = 0
    para: list[str] = []
    used: set[str] = set()

    def flush():
        if para:
            out.append(f"<p>{_inline(' '.join(s.strip() for s in para), link)}</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            flush()
            j = i + 1
            code = []
            while j < len(lines) and not lines[j].startswith("```"):
                code.append(lines[j])
                j += 1
            out.append(f'<pre class="code"><code>{html.escape(chr(10).join(code))}</code></pre>')
            i = j + 1
            continue
        h = re.match(r"^(#{1,4})\s+(\S.*|)$", line)
        if h:
            flush()
            level, words = len(h.group(1)), h.group(2).strip()
            hid = _slug(words)
            n = 2
            while hid in used:
                hid = f"{_slug(words)}-{n}"
                n += 1
            used.add(hid)
            heads.append((level, hid, re.sub(r"`", "", words)))
            out.append(f'<h{level} id="{hid}">{_inline(words, link)}</h{level}>')
            i += 1
            continue
        if re.match(r"^\s*(---|\*\*\*)\s*$", line):
            flush()
            out.append("<hr>")
            i += 1
            continue
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|?\s*:?-{3,}", lines[i + 1]):
            flush()
            cells = lambda s: [c.strip() for c in s.strip().strip("|").split("|")]
            head = cells(line)
            rows = []
            j = i + 2
            while j < len(lines) and lines[j].startswith("|"):
                rows.append(cells(lines[j]))
                j += 1
            out.append('<div class="table"><table><thead><tr>' + "".join(f"<th>{_inline(c, link)}</th>" for c in head)
                       + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{_inline(c, link)}</td>" for c in r) + "</tr>"
                                                          for r in rows) + "</tbody></table></div>")
            i = j
            continue
        if line.startswith(">"):
            flush()
            quote = []
            while i < len(lines) and lines[i].startswith(">"):
                quote.append(lines[i][1:].strip())
                i += 1
            kind = "note"
            if quote and re.match(r"^\*\*(Tip|Note|Careful|Before you start)\b", quote[0]):
                kind = quote[0][2:].split("*")[0].split()[0].lower()
            out.append(f'<blockquote class="{kind}"><p>{_inline(" ".join(quote), link)}</p></blockquote>')
            continue
        lm = re.match(r"^(\s*)([-*]|\d+\.)\s+(\S.*|)$", line)
        if lm:
            flush()
            html_list, i = _list(lines, i, link)
            out.append(html_list)
            continue
        if not line.strip():
            flush()
            i += 1
            continue
        para.append(line)
        i += 1
    flush()
    return "\n".join(out), heads


def _list(lines: list[str], i: int, link) -> tuple[str, int]:
    """A list from line i, with lists inside it by indent; (its HTML, the next line)."""
    first = re.match(r"^(\s*)([-*]|\d+\.)\s+", lines[i])
    indent, ordered = len(first.group(1)), first.group(2)[0].isdigit()
    items: list[str] = []
    while i < len(lines):
        m = re.match(r"^(\s*)([-*]|\d+\.)\s+(\S.*|)$", lines[i])
        if not m or len(m.group(1)) < indent:
            if lines[i].startswith(" " * (indent + 2)) and lines[i].strip() and items:   # an item carried on
                items[-1] += " " + _inline(lines[i].strip(), link)
                i += 1
                continue
            break
        if len(m.group(1)) > indent:
            inner, i = _list(lines, i, link)
            items[-1] += inner
            continue
        items.append(_inline(m.group(3), link))
        i += 1
    tag = "ol" if ordered else "ul"
    return f"<{tag}>" + "".join(f"<li>{x}</li>" for x in items) + f"</{tag}>", i


def front_matter(text: str) -> tuple[dict, str]:
    """(the --- block's fields, the rest); roles split on commas."""
    meta: dict = {}
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end > 0:
            for line in text[4:end].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
            text = text[end + 4:].lstrip("\n")
    if "roles" in meta:
        meta["roles"] = [r.strip() for r in meta["roles"].split(",") if r.strip()]
    return meta, text


# ---------------------------------------------------------------- the pages
@dataclass
class Page:
    """One page of the site: where it goes, its words, and where it came from."""
    out: str                      # its path in the site, e.g. how-do-i/add-a-user.html
    title: str
    body_md: str
    section: str                  # the SECTIONS page it sits under
    summary: str = ""
    roles: list[str] = field(default_factory=list)
    group: str = ""               # a How do I page's topic: its tiles are grouped by it
    source: str = ""              # where it came from, for messages
    printable: bool = True
    extra_html: str = ""          # lists made by the builder (the role's tasks, a section's index)
    screens: list[str] = field(default_factory=list)   # a How do I page's screens: its pictures, in order
    does: list[str] = field(default_factory=list)      # what to open on each screen first (D781), "" for nothing
    edition: dict = field(default_factory=dict)        # a Guide page's own version, date and EA Explorer version (R15.1)


def _title_of(md: str, fallback: str) -> tuple[str, str]:
    m = re.match(r"^#\s+(.+)\n?", md)
    return (m.group(1).strip(), md[m.end():]) if m else (fallback, md)


def _version_key(name: str) -> tuple:
    return tuple(int(x) if x.isdigit() else -1 for x in re.split(r"[.\-]", name))


def collect() -> list[Page]:
    """Every page of the site, from docs/site, docs/guides and releases."""
    pages: list[Page] = []

    named = {f.stem: f for d in ("concepts", "reports", "integrate", "platform", "how-do-i", "guides") for f in listed(SRC / d)}
    WIKI_MISSES.clear()

    def wiki(m: re.Match, here: Path) -> str:
        target = named.get(m.group(1))
        if not target:
            WIKI_MISSES.append(f"{here.relative_to(ROOT)}: [[{m.group(1)}]] names no page")
            return m.group(0)
        words = m.group(2) or front_matter(target.read_text(encoding="utf-8"))[0].get("title", target.stem)
        return f"[{words}]({posixpath.relpath(target.as_posix(), here.parent.as_posix())})"

    def read(p: Path) -> tuple[dict, str]:
        meta, md = front_matter(p.read_text(encoding="utf-8"))
        return meta, WIKI.sub(lambda m: wiki(m, p), md)
    # home, and the other pages at the top
    for p in listed(SRC):
        meta, md = read(p)
        title, md = _title_of(md, p.stem)
        name = "index.html" if p.stem == "index" else f"{p.stem}.html"
        pages.append(Page(name, meta.get("title", title), md, name, meta.get("summary", ""), source=str(p.relative_to(ROOT))))
    # the roles
    for code, name, line in ROLES:
        p = SRC / "roles" / f"{code}.md"
        if p.exists():
            meta, md = read(p)
            title, md = _title_of(md, name)
            pages.append(Page(f"roles/{code}.html", meta.get("title", title), md, "roles/index.html",
                              meta.get("summary", line), [code], source=str(p.relative_to(ROOT))))
    pages.append(Page("roles/index.html", "Your role", "Choose what you do with EA Explorer: each page says what the "
                      "platform has for you, how it is put together, and the tasks you will do.", "roles/index.html",
                      printable=False))
    # How do I
    guides = {g.stem for g in (SRC / "guides").glob("*.md")}
    for p in listed(SRC / "how-do-i"):
        if p.stem in guides:   # an older copy of a page that became a Guide (D777): the Guide is the page
            print(f"  left out {p.relative_to(ROOT)}: it is now docs/site/guides/{p.name} (delete the old copy)")
            continue
        meta, md = read(p)
        title, md = _title_of(md, p.stem)
        pages.append(Page(f"how-do-i/{p.stem}.html", meta.get("title", title), md, "how-do-i/index.html",
                          meta.get("summary", ""), meta.get("roles", []), meta.get("group", "Other"), str(p.relative_to(ROOT)),
                          screens=[meta[k] for k in ("screen", "screen2") if meta.get(k)],
                          does=[meta.get(d, "") for k, d in (("screen", "do"), ("screen2", "do2")) if meta.get(k)]))
    pages.append(features_page())
    pages.append(lab_page())
    pages.append(Page("faq.html", "Questions: how do I...?", "Every question with its quick steps, the guide to read and "
                      "its video. Choose your role, or type to find a question.", "faq.html", printable=False))
    pages.append(Page("how-do-i/index.html", "How do I", "One task on each page, step by step, ready to print or save as "
                      "PDF. Choose your role, or type to find a task.", "how-do-i/index.html", printable=False))
    # Concepts, Integrate, Platform: the ideas behind the work and the developers' sections (the owner, 16:36: "pages
    # around phelosphy of project ADM, meta model..."; 16:51: "a whole section for developers... another section for
    # platform developers")
    for folder, name, intro in READING:
        for p in listed(SRC / folder):
            meta, md = read(p)
            title, md = _title_of(md, p.stem)
            pages.append(Page(f"{folder}/{p.stem}.html", meta.get("title", title), md, f"{folder}/index.html",
                              meta.get("summary", ""), meta.get("roles", []), meta.get("group", "Other"), str(p.relative_to(ROOT))))
        pages.append(Page(f"{folder}/index.html", name, intro, f"{folder}/index.html", printable=False))
    # Guides: a topic from start to end, its tasks linked to their How do I pages (owner, 18 Nov 2026, 14:12: "Each is
    # simple one task only", "and then other pages as discussed")
    recorded = GV.load()["site-guides"]
    for p in listed(SRC / "guides"):
        meta, md = read(p)
        title, md = _title_of(md, p.stem)
        # its own version (R15.1): one up when its words changed since it was last built
        edition, _changed = GV.page_entry(recorded.get(p.stem), p.read_text(encoding="utf-8"), version())
        pages.append(Page(f"guides/{p.stem}.html", meta.get("title", title), md, "guides/index.html",
                          meta.get("summary", ""), meta.get("roles", []), meta.get("group", "Other"), str(p.relative_to(ROOT)),
                          edition=edition))
    # called Walkthroughs, so it is not taken for the Printed guides (owner, 14 Dec 2026, 18:16: "Guides and Printed
    # guides sound similar, can we change name of Guides on website"); the addresses stay guides/
    pages.append(Page("guides/index.html", "Walkthroughs", "A topic from start to end: how its tasks fit together, each task "
                      "with its own How do I page.", "guides/index.html", printable=False))
    # Install and run: the setup guides
    for p in listed(ROOT / "docs" / "guides"):
        md = p.read_text(encoding="utf-8")
        title, md = _title_of(md, p.stem)
        out = "install/index.html" if p.stem == "README" else f"install/{p.stem}.html"
        pages.append(Page(out, "Install and run" if p.stem == "README" else title, md, "install/index.html",
                          roles=["system-admin"], source=str(p.relative_to(ROOT))))
    # Releases
    notes = sorted((p for p in (ROOT / "releases").glob("*.md") if re.match(r"^\d", p.stem)), key=lambda p: _version_key(p.stem),
                   reverse=True)
    runs = test_runs()
    for p in notes:
        md = p.read_text(encoding="utf-8")
        title, md = _title_of(md, p.stem)
        mine = [r for r in runs if r.get("version") == p.stem]
        pages.append(Page(f"releases/{p.stem}.html", title, md, "releases/index.html", source=str(p.relative_to(ROOT)),
                          extra_html=(f'<h2 id="test-reports">Test reports for {html.escape(p.stem)}</h2>'
                                      + runs_table(mine, "tests/")) if mine else ""))
    pages.append(printed_guides_page())
    pages += release_pages(notes, test_runs())
    pages += tutorial_pages()
    return pages


# Releases and their test reports (D1301; owner, 27 Dec 2026, 14:38): the newest five of each on Releases, in two tabs,
# the rest on archive pages of their own; a page a test run, from releases/tests/<run>.json (eaxcli/published_tests.py
# writes them at the end of eax test full: what the summary page prints, nothing else)
KEEP = 5
RUN_NAME = re.compile(r"^\d{8}T\d{6}Z$")


def test_runs() -> list[dict]:
    """The published test runs, newest first; a file that is not one is left out."""
    out = []
    for f in listed(ROOT / "releases" / "tests", "*.json"):
        if not RUN_NAME.match(f.stem):
            continue
        try:
            r = json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if isinstance(r, dict) and r.get("run") == f.stem:
            out.append(r)
    return sorted(out, key=lambda r: r["run"], reverse=True)


def _when(r: dict) -> str:
    t = str(r.get("started_at") or "")
    return f"{t[:10]} {t[11:16]} UTC" if len(t) >= 16 else html.escape(r.get("run") or "")


# the verdict (owner, 14:50: "we cant go around callling things failed, if we publish them ... If we fall below 95% we will
# fail it unless smoke test fails"): nothing published says failed
VERDICTS = {"passed": ("Passed", "good"), "below": ("Below 95% passed", "warn"), "smoke": ("Smoke test not passed", "warn")}


def _verdict(r: dict) -> tuple[str, str]:
    words, kind = VERDICTS.get(str(r.get("verdict") or ""), ("Not judged", "none"))
    if r.get("verdict") == "below" and r.get("pass_bar"):
        words = f"Below {float(r['pass_bar']):g}% passed"
    return words, kind


def _result(r: dict) -> str:
    words, kind = _verdict(r)
    return f'<span class="run-{"ok" if kind == "good" else "short"}">{html.escape(words)}</span>'


def _rate_text(rate) -> str:
    """The share of the tests passed, two decimals so 99.95% is not shown as 100.0%."""
    return "-" if rate is None else f"{float(rate):.2f}%"


def _gb(mb) -> str:
    return "-" if mb is None else f"{float(mb) / 1000:.1f} GB"


def _n(v) -> str:
    return "-" if v is None else (f"{v:,}" if isinstance(v, int) else f"{v:.1f}" if isinstance(v, float) else html.escape(str(v)))


# the trends above the test runs (owner, 1 Jan 2027, 11:36: "a graph showing trends (in line graph / bar graph users
# choice)", D1385): the tests, memory and CPU, the coverage, by release and time, and the newest run as a pie. Drawn here as
# SVG (no script library); each chart as lines and as bars, the reader's choice kept by site.js. Nothing says failed
# (D1301): "not passed".
TREND_RUNS = 20
# each series' colour, also written on the SVG itself (the owner, 1 Jan 2027, 13:09: "The graphs are all in black
# color": a browser that kept the old site.css drew every line and bar black), the pie's passed, not passed and skipped
SERIES_COLOURS = ("#2563eb", "#16a34a", "#dc7a0a", "#8b5cf6", "#0891b2", "#db2777", "#64748b")
PIE_COLOURS = ("#16a34a", "#dc7a0a", "#94a3b8")


def _c(j: int) -> str:
    return SERIES_COLOURS[(j - 1) % len(SERIES_COLOURS)]
CHART_W, CHART_H, PAD_L, PAD_R, PAD_T, PAD_B = 720, 260, 56, 56, 16, 54


def _label(r: dict) -> tuple[str, str]:
    """A run's x-axis label: its release, and its date and time (UTC)."""
    t = str(r.get("started_at") or "")
    return str(r.get("version") or ""), (f"{t[8:10]}/{t[5:7]} {t[11:16]}" if len(t) >= 16 else "")


def _nice(top: float) -> float:
    """A round top for an axis (pure)."""
    if top <= 0:
        return 1.0
    step = 10 ** (len(str(int(top))) - 1)
    for m in (1, 2, 2.5, 5, 10):
        if top <= m * step:
            return m * step
    return 10 * step


def _axis_text(v: float, unit: str) -> str:
    if unit == "%":
        return f"{v:g}%"
    if unit == "GB":
        return f"{v:g} GB"
    return f"{int(v):,}" if v >= 1 else f"{v:g}"


def svg_chart(labels: list[tuple[str, str]], series: list[tuple[str, list]], unit: str, kind: str,
              right: tuple[str, list] | None = None, title: str = "") -> str:
    """One chart as SVG (pure): labels (release, time) along the bottom; series [(name, values)] on the left axis in
    unit, as lines or bars (kind); right: one more series on a 0 to 100% axis at the right, always a line. A value
    missing (None) is left out. Each series has its class (s1, s2...) for site.css's colours."""
    esc = html.escape
    n = len(labels)
    vals = [v for _nm, xs in series for v in xs if isinstance(v, (int, float))]
    top = _nice(max(vals) if vals else 1)
    w_in, h_in = CHART_W - PAD_L - PAD_R, CHART_H - PAD_T - PAD_B
    slot = w_in / max(n, 1)
    x = lambda i: PAD_L + slot * (i + 0.5)  # noqa: E731
    y = lambda v, t=top: PAD_T + h_in - (v / t) * h_in  # noqa: E731
    out = [f'<svg class="trend" viewBox="0 0 {CHART_W} {CHART_H}" role="img" aria-label="{esc(title)}">']
    for k in range(5):
        v = top * k / 4
        out.append(f'<line class="grid" x1="{PAD_L}" x2="{CHART_W - PAD_R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#dde3ec"/>'
                   f'<text class="tick" x="{PAD_L - 6}" y="{y(v) + 4:.1f}" text-anchor="end" font-size="14" fill="currentColor">'
                   f'{esc(_axis_text(v, unit))}</text>')
        if right:
            out.append(f'<text class="tick" x="{CHART_W - PAD_R + 6}" y="{y(25 * k, 100) + 4:.1f}" font-size="14" '
                       f'fill="currentColor">{25 * k}%</text>')
    for i, (rel, when) in enumerate(labels):
        out.append(f'<text class="tick" x="{x(i):.1f}" y="{CHART_H - PAD_B + 16}" text-anchor="middle" font-size="14" '
                   f'fill="currentColor">{esc(rel)}</text>'
                   f'<text class="tick quiet" x="{x(i):.1f}" y="{CHART_H - PAD_B + 30}" text-anchor="middle" font-size="14" '
                   f'fill="currentColor" opacity=".65">{esc(when)}</text>')
    nser = max(len(series), 1)
    bar = slot * 0.8 / nser
    for j, (name, xs) in enumerate(series, start=1):
        pts = [(i, v) for i, v in enumerate(xs) if isinstance(v, (int, float))]
        if kind == "bar":
            for i, v in pts:
                left = x(i) - slot * 0.4 + (j - 1) * bar
                out.append(f'<rect class="s{j}" fill="{_c(j)}" x="{left:.1f}" y="{y(v):.1f}" width="{max(bar - 1, 1):.1f}" '
                           f'height="{PAD_T + h_in - y(v):.1f}"><title>{esc(name)}: {esc(_axis_text(v, unit))}</title></rect>')
        else:
            if len(pts) > 1:
                out.append(f'<polyline class="s{j}" fill="none" stroke="{_c(j)}" stroke-width="2" points="'
                           + " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in pts) + '"/>')
            out += [f'<circle class="s{j}" fill="{_c(j)}" cx="{x(i):.1f}" cy="{y(v):.1f}" r="3"><title>{esc(name)}: '
                    f'{esc(_axis_text(v, unit))}</title></circle>' for i, v in pts]
    if right:
        name, xs = right
        k = len(series) + 1
        pts = [(i, v) for i, v in enumerate(xs) if isinstance(v, (int, float))]
        if len(pts) > 1:
            out.append(f'<polyline class="s{k} right" fill="none" stroke="{_c(k)}" stroke-width="2" stroke-dasharray="5 3" points="'
                       + " ".join(f"{x(i):.1f},{y(v, 100):.1f}" for i, v in pts) + '"/>')
        out += [f'<circle class="s{k}" fill="{_c(k)}" cx="{x(i):.1f}" cy="{y(v, 100):.1f}" r="3"><title>{esc(name)}: {v:g}%</title></circle>'
                for i, v in pts]
    out.append("</svg>")
    return "".join(out)


def _legend(names: list[str], cls: str = "s") -> str:
    colour = (lambda j: PIE_COLOURS[(j - 1) % len(PIE_COLOURS)]) if cls == "p" else _c
    return ('<p class="legend">' + "".join(f'<span><i class="{cls}{j}" style="background:{colour(j)}"></i>{html.escape(nm)}</span>'
                                           for j, nm in enumerate(names, start=1)) + "</p>")


def svg_pie(parts: list[tuple[str, int]], title: str = "") -> str:
    """A pie of parts [(name, count)] (pure): each slice its class (p1 passed, p2 not passed, p3 skipped), its count and
    share in its title."""
    import math
    total = sum(c for _n, c in parts if c > 0)
    cx = cy = 110
    rad = 100
    out = [f'<svg class="pie" viewBox="0 0 220 220" role="img" aria-label="{html.escape(title)}">']
    if not total:
        return out[0] + "</svg>"
    a = -math.pi / 2
    for j, (name, c) in enumerate(parts, start=1):
        if c <= 0:
            continue
        tip = f"<title>{html.escape(name)}: {c:,} ({c * 100 / total:.2f}%)</title>"
        if c == total:
            out.append(f'<circle class="p{j}" fill="{PIE_COLOURS[(j - 1) % 3]}" cx="{cx}" cy="{cy}" r="{rad}">{tip}</circle>')
            break
        b = a + 2 * math.pi * c / total
        big = 1 if b - a > math.pi else 0
        x1, y1, x2, y2 = cx + rad * math.cos(a), cy + rad * math.sin(a), cx + rad * math.cos(b), cy + rad * math.sin(b)
        out.append(f'<path class="p{j}" fill="{PIE_COLOURS[(j - 1) % 3]}" d="M{cx},{cy} L{x1:.1f},{y1:.1f} A{rad},{rad} 0 {big} 1 {x2:.1f},{y2:.1f} Z">{tip}</path>')
        a = b
    out.append("</svg>")
    return "".join(out)


def _fig(r: dict, *keys):
    v = r
    for k in keys:
        v = v.get(k) if isinstance(v, dict) else None
    return v if isinstance(v, (int, float)) else None


def _in_gb(mb):
    return round(mb / 1024, 2) if isinstance(mb, (int, float)) else None


def trend_charts(runs: list[dict]) -> str:
    """The four charts above the list of runs (D1385): runs newest first, the newest TREND_RUNS drawn oldest to newest."""
    rs = list(reversed(runs[:TREND_RUNS]))
    if not rs:
        return ""
    labels = [_label(r) for r in rs]
    tot = [((r.get("tests") or {}).get("total") or ["", 0, 0, 0, 0]) for r in rs]
    tests = [("tests run", [int(t[2] or 0) + int(t[3] or 0) for t in tot]), ("passed", [int(t[2] or 0) for t in tot]),
             ("not passed", [int(t[3] or 0) for t in tot]), ("skipped", [int(t[4] or 0) for t in tot])]
    rate = ("% passed", [r.get("pass_rate") if isinstance(r.get("pass_rate"), (int, float)) else None for r in rs])
    w = [((r.get("resources") or {}).get("whole") or {}) for r in rs]
    memory = [(nm, [_in_gb(x.get(k)) for x in w]) for nm, k in (
        ("all containers, peak", "peak_memory_mb"), ("all containers, average", "average_memory_mb"),
        ("the tests, peak", "test_peak_mb"), ("the tests, average", "test_average_mb"),
        ("EA Explorer, peak", "app_peak_mb"), ("EA Explorer, average", "app_average_mb"))]
    cpu = [(nm, [x.get(k) if isinstance(x.get(k), (int, float)) else None for x in w]) for nm, k in (
        ("all containers, peak", "peak_cpu"), ("all containers, average", "average_cpu"),
        ("the tests, peak", "test_peak_cpu"), ("the tests, average", "test_average_cpu"),
        ("EA Explorer, peak", "app_peak_cpu"), ("EA Explorer, average", "app_average_cpu"))]
    cov = [("the API", [_fig(r, "coverage", "figures", "api") for r in rs]),
           ("the background jobs", [_fig(r, "coverage", "figures", "jobs") for r in rs]),
           ("all our code", [_fig(r, "coverage", "figures", "percent") for r in rs]),
           ("the screens", [_fig(r, "coverage", "screen_figures", "percent") for r in rs])]

    def both(series, unit, title, right=None):
        names = [nm for nm, _x in series] + ([right[0] + " (right)"] if right else [])
        return (f'<figure class="chart"><figcaption>{html.escape(title)}</figcaption>'
                + f'<div class="as-line">{svg_chart(labels, series, unit, "line", right, title)}</div>'
                + f'<div class="as-bar">{svg_chart(labels, series, unit, "bar", right, title)}</div>'
                + _legend(names) + "</figure>")
    last = tot[-1]
    pie = [("passed", int(last[2] or 0)), ("not passed", int(last[3] or 0)), ("skipped", int(last[4] or 0))]
    pie_html = ('<figure class="chart pie-chart"><figcaption>The newest run: '
                + html.escape(" ".join(labels[-1])) + "</figcaption>" + svg_pie(pie, "The newest run")
                + _legend([f"{nm}: {c:,}" for nm, c in pie], "p") + "</figure>")
    return ('<section class="trends" data-chart-kind="line"><h3>Trends</h3>'
            '<p class="chart-switch" role="group" aria-label="Chart kind"><button type="button" data-kind="line" '
            'aria-pressed="true">Lines</button><button type="button" data-kind="bar" aria-pressed="false">Bars</button></p>'
            + '<div class="trend-grid">'                # two by two, the pie below them (owner, 1 Jan 2027, 13:35)
            + both(tests, "", "The tests: run, passed, not passed and skipped; % passed on the right", rate)
            + both(memory, "GB", "Memory: all containers, the tests and EA Explorer, peak and average")
            + both(cpu, "%", "CPU: all containers, the tests and EA Explorer, peak and average (a share of every CPU)")
            + both(cov, "%", "Code coverage: the API, the background jobs, all our code and the screens")
            + "</div>" + pie_html + "</section>")


def runs_table(runs: list[dict], prefix: str) -> str:
    """A row a run: when, version, result, tests, share passed, coverage, API typical time, peak memory, minutes; each opening its own page."""
    if not runs:
        return '<p class="quiet">No test report yet: each full test run is published here, under the release it ran against (D1323).</p>'
    rows = []
    for r in runs:
        t = (r.get("tests") or {}).get("total") or ["", 0, 0, 0, 0]
        cov = ((r.get("coverage") or {}).get("total") or [None] * 5)[3]
        whole = (r.get("resources") or {}).get("whole") or {}
        b = r.get("build") or {}
        api = (r.get("api_times") or {}).get("median_ms")
        rate = r.get("pass_rate")
        rows.append(f'<tr><td><a href="{prefix}{html.escape(r["run"])}.html">{_when(r)}</a></td><td>{html.escape(str(r.get("version") or ""))}</td>'
                    f'<td>{html.escape(_build(b))}</td>'
                    f'<td>{_result(r)}</td><td>{_n(t[1])}</td><td>{_rate_text(rate)}</td><td>{_n(int(t[3] or 0))}</td>'
                    f'<td>{"-" if cov is None else f"{cov:.1f}%"}</td><td>{"-" if api is None else f"{api} ms"}</td>'
                    f'<td>{_pa(whole, "app_peak_mb", "app_average_mb")}</td><td>{_pa(whole, "test_peak_mb", "test_average_mb")}</td>'
                    f'<td>{_n(r.get("minutes"))}</td></tr>')
    return ('<div class="table"><table class="test-runs"><thead><tr><th>Run</th><th>Version</th><th>Build</th><th>Result</th><th>Tests</th>'
            '<th>Passed</th><th>Not passed</th><th>Code coverage</th><th>API typical</th><th>EA Explorer memory, peak / average</th>'
            '<th>Test containers\' memory, peak / average</th>'
            '<th>Minutes</th></tr></thead><tbody>' + "".join(rows)
            + "</tbody></table></div>")


def _pa(w: dict, peak: str, average: str) -> str:
    """ "6.1 / 5.0 GB": a peak and an average (D1325); "-" for a figure a run did not keep."""
    p, a = w.get(peak), w.get(average)
    if p is None and a is None:
        return "-"
    return f"{_gb(p).removesuffix(' GB') if p is not None else '-'} / {_gb(a)}"


def _totals(tot: list) -> dict:
    """The published total row [label, tests, passed, not passed, skipped] as the headline's figures."""
    tests, passed, failed, skipped = (int(x or 0) for x in (list(tot) + [0] * 5)[1:5])
    counted = passed + failed
    return {"tests": tests, "passed": passed, "failed": failed, "skipped": skipped,
            "percent": round(passed * 100 / counted, 2) if counted else None}


def _build(b: dict) -> str:
    """A run's build (D1325): "4812 (a1b2c3d)", with "and changes not committed" when the code had them; "-" for a run
    before builds were recorded."""
    if not b or not b.get("commit"):
        return "-"
    return (f"{b['number']} ({b['commit'][:7]})" if b.get("number") else b["commit"][:7]) + (
        ", and changes not committed" if b.get("changes") else "")


def _release_list(notes: list[Path], prefix: str = "") -> str:
    return '<ul class="cards-list">' + "".join(
        f'<li><a href="{prefix}{p.stem}.html">{html.escape(_title_of(p.read_text(encoding="utf-8"), p.stem)[0])}</a></li>'
        for p in notes) + "</ul>"


def _fullreport():
    """eaxcli/fullreport.py (Python's own library only): the summary page's look, its rings and its table of steps, so a
    published run looks like the summary page the full test writes (owner, 27 Dec 2026, 14:46: "Keep the look and feel
    for each report like the cards we currently have")."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("fullreport_site", Path(__file__).resolve().parents[1] / "eaxcli" / "fullreport.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _cells(pairs) -> str:
    return "<table>" + "".join(f"<tr><th>{html.escape(str(k))}</th><td>{html.escape(str(v))}</td></tr>" for k, v in pairs) + "</table>"


def _pill(words: str, kind: str) -> str:
    return f'<span class="pill {kind}">{html.escape(words)}</span>'


def _share(passed: int, total: int, bar: float) -> tuple[str, str]:
    """A share passed as a pill: green at or over the bar, amber under it."""
    if not total:
        return "-", "none"
    share = passed * 100 / total
    return f"{share:.1f}%", ("good" if share >= bar else "warn")


PASSED_CSS = (".criteria{margin:10px 0;padding:10px 14px;border:2px solid #2563eb;border-radius:8px;background:#eef4ff;font-size:15px}"
              ".passed-card{border-left:6px solid #1a7f37}.passed-card .headline{font-size:18px;font-weight:600;margin:0 0 8px}"
              ".ticks{list-style:none;padding:0;margin:6px 0 0;columns:2 280px}.ticks li{padding:2px 0 2px 24px;position:relative;"
              "break-inside:avoid}.ticks li::before{content:'✓';position:absolute;left:4px;color:#1a7f37;font-weight:700}"
              ".ticks.most li::before{content:'●';color:#b7791f;font-size:11px;top:5px}")


def pass_criteria(bar: float = 95.0) -> str:
    """The pass criteria in words (owner, 15:32: "clearly call out our test case pass crtieria %")."""
    return (f"A full test passes when at least {bar:g}% of the tests counted pass and every smoke check passes. "
            "A skipped test is not counted; a warning counts as passed.")


def _passed_card(r: dict, bar: float, rate_text: str) -> str:
    """The card first on the page (owner, 15:17: "clearly highlight what passed in some summary"): the tests passed, then
    every step that passed in full, then those that passed most of their tests, with their shares."""
    esc = html.escape
    t = (r.get("tests") or {}).get("total") or ["Total", 0, 0, 0, 0]
    full, most = [], []
    steps = [x for x in r.get("steps") or [] if not x.get("skipped")]
    for x in steps:
        po = x.get("passed_of")
        name = str(x.get("title") or "") + (f" (within the {x['within']})" if x.get("within") else "")
        if po and po[1]:
            (full if po[0] == po[1] else most).append(
                f"{name}: {po[0]:,} of {po[1]:,}" + ("" if po[0] == po[1] else f" ({_share(po[0], po[1], bar)[0]})"))
        elif x.get("ok"):
            full.append(f"{name}: done")
    sq = r.get("sonar")
    if sq and sq.get("ok"):
        full.append(f"SonarQube: clear, {sq.get('to_fix', 0)} to fix")
    top = [x for x in steps if not x.get("within")]
    whole = sum(1 for x in top if (x.get("passed_of") and x["passed_of"][0] == x["passed_of"][1] and x["passed_of"][1])
                or (not x.get("passed_of") and x.get("ok")))
    head = (f'<p class="headline">{int(t[2]):,} of {int(t[2]) + int(t[3]):,} tests passed ({esc(rate_text)}) · '
            f'{int(t[3]):,} not passed · '
            f'{whole} of {len(top)} steps passed in full</p>')
    return ('<section class="card wide passed-card"><h2>What passed</h2>' + head
            + ('<ul class="ticks">' + "".join(f"<li>{esc(x)}</li>" for x in full) + "</ul>" if full else "")
            + ('<h3>Passed most of their tests</h3><ul class="ticks most">' + "".join(f"<li>{esc(x)}</li>" for x in most) + "</ul>"
               if most else "")
            + "</section>")


def run_html(r: dict, notes: set[str]) -> str:
    """One test run as its own page, in the summary page's look (owner, 14:46): its styles and rings, a table of the
    steps, where it stands, then a card each for the tests by kind, memory and CPU, the code coverage, the screens,
    SonarQube and every step. Nothing says failed (owner, 14:50): a share passed, against the 95% bar. Every word from
    the run is escaped."""
    F = _fullreport()
    esc = html.escape
    version = str(r.get("version") or "")
    bar = float(r.get("pass_bar") or 95)
    steps_rows = []
    for x in r.get("steps") or []:
        po = x.get("passed_of")
        title = str(x.get("title") or "") + (f" (within the {x['within']})" if x.get("within") else "")
        when = [x.get("start") or "", x.get("end") or "", F.took(x["minutes"]) if x.get("minutes") is not None else ""]
        if x.get("skipped"):
            cells = [title, "skipped", "", "", ""]
        elif po and po[1]:     # the number not passed shown (owner, 1 Jan 2027, 07:22, D1382)
            cells = [title, f"{po[0]:,}", f"{po[1] - po[0]:,}", f"{po[1]:,}", _share(po[0], po[1], bar)[0]]
        else:
            cells = [title, "done" if x.get("ok") else "to look at", "", "", ""]
        steps_rows.append("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in [*cells, *when]) + "</tr>")
    t = r.get("tests") or {}
    tot = t.get("total") or ["Total", 0, 0, 0, 0]
    rate_text = _rate_text(r.get("pass_rate"))
    steps = ("<tr><th>Step</th><th>Passed</th><th>Not passed</th><th>Total</th><th>% passed</th><th>Start</th><th>End</th>"
             "<th>Time</th></tr>"
             + "".join(steps_rows)
             + '<tr class="total"><td><b>Total</b></td>' + f"<td><b>{int(tot[2]):,}</b></td><td><b>{int(tot[3]):,}</b></td>"
             + f"<td><b>{int(tot[2]) + int(tot[3]):,}</b></td>"
             + f"<td><b>{esc(rate_text)}</b></td>"
             + f"<td><b>{esc(r.get('began_local') or '')}</b></td><td><b>{esc(r.get('ended_local') or '')}</b></td>"
             + f"<td><b>{esc(F.took(r['minutes']) if r.get('minutes') is not None else '')}</b></td></tr>")
    c = r.get("coverage") or {}
    fig, scr = c.get("figures") or {}, c.get("screen_figures") or {}
    goal = float(fig.get("goal") or F.BAR)
    api = fig.get("api")
    shown = api if api is not None else fig.get("percent")
    words, kind = _verdict(r)
    where = [f"{rate_text} of the tests passed, bar {bar:g}%" if r.get("pass_rate") is not None else "no tests counted"]
    if api is not None:
        where.append(f"the API {api}% of {fig.get('api_lines', 0):,} lines covered, goal {goal:g}%")
    if scr.get("percent") is not None:
        where.append(f"the screens {scr['percent']}% ({scr.get('covered')} of {scr.get('screens')}), bar {float(scr.get('bar') or F.BAR):g}%")
    trows = [*(t.get("rows") or []), *([t["total"]] if t.get("total") else [])]
    tests = ("<table><tr><th>Test type</th><th>Tests</th><th>Passed</th><th>Not passed</th><th>Skipped</th><th>% passed</th></tr>"
             + "".join(f"<tr><td>{esc(str(x[0]))}</td><td>{int(x[1]):,}</td><td>{int(x[2]):,}</td><td>{int(x[3]):,}</td>"
                       f"<td>{int(x[4]):,}</td>"
                       f"<td>{esc(_share(int(x[2]), int(x[2]) + int(x[3]), bar)[0])}</td></tr>" for x in trows) + "</table>") if trows else ""
    cards = [_passed_card(r, bar, rate_text)]
    if tests:
        cards.append(f'<section class="card wide"><h2>The tests by kind {_pill(words, kind)}</h2>{tests}<p class="quiet">The bar: '
                     f'{bar:g}% of the tests counted pass, and every smoke check. A warning counts as passed; a skipped test is not '
                     'counted.</p></section>')
    res = r.get("resources") or {}
    w = res.get("whole") or {}
    if w:
        cards.append('<section class="card wide"><h2>Memory and CPU</h2>'
                     + f'<p>All containers\' peak at {esc(w.get("peak_memory_at") or "-")}'
                     + (f' (during {esc(w["peak_memory_step"])})' if w.get("peak_memory_step") else "")
                     + f'; CPU\'s peak at {esc(w.get("peak_cpu_at") or "-")}' + (f', of {w["cpus"]} CPUs' if w.get("cpus") else "") + '.</p>'
                     + F.memory_table(w, res.get("steps") or [])
                     + '<p class="quiet">EA Explorer: its own containers. The test containers: the test runner, SonarQube and '
                       "the tests' own copies of EA Explorer. All: every container on the test computer. Each peak is its own "
                       "moment.</p></section>")
    at = r.get("api_times") or {}
    if at:
        methods = [(k, f"{v.get('median_ms', 0)} ms typical ({v.get('checks', 0)} checks)") for k, v in (at.get("by_method") or {}).items()]
        slow = "".join(f'<tr><td>{esc(str(x.get("endpoint") or ""))}</td><td>{int(x.get("ms") or 0):,} ms</td></tr>'
                       for x in at.get("slowest") or [])
        cards.append('<section class="card wide"><h2>API response times</h2>'
                     f'<p class="big">{at.get("median_ms", 0)} ms typical · {at.get("mean_ms", 0)} ms average · 95% under '
                     f'{int(at.get("p95_ms") or 0):,} ms · slowest {int(at.get("max_ms") or 0):,} ms</p>'
                     + _cells([("calls timed", f"{int(at.get('calls') or 0):,} in {int(at.get('checks') or 0):,} checks, "
                                               f"{at.get('endpoints', 0)} endpoints"),
                               ("refused before the work (no token, no role)", f"{at.get('refused_median_ms', 0)} ms typical"),
                               *methods])
                     + (f'<h3>The ten slowest endpoints (average per call)</h3><table>{slow}</table>' if slow else "")
                     + '<p class="quiet">Measured while the full test runs, one call at a time, on the test computer: a guide, '
                       'not a load test.</p></section>')
    if shown is not None:
        pairs = [*([("the API (eax/api), the goal's measure", f"{api}% ({fig.get('api_run', 0):,} of {fig.get('api_lines', 0):,} lines)")]
                   if api is not None else []),
                 *([("the background jobs", f"{fig['jobs']}% ({fig.get('jobs_run', 0):,} of {fig.get('jobs_lines', 0):,} lines)")]
                   if fig.get("jobs") is not None else []),
                 ("all the server's code", f"{fig.get('percent')}%" if fig.get("percent") is not None else "-"),
                 ("lines", f"{fig.get('run', 0):,} of {fig.get('lines', 0):,} run" if fig.get("lines") else "-"),
                 ("goal", f"{goal:.0f}%")]
        cards.append(f'<section class="card"><h2>Code coverage</h2><div class="ring">{F.ring(shown, goal, label="the API" if api is not None else "our code")}</div>'
                     f'{_cells(pairs)}</section>')
    if scr.get("percent") is not None:
        sbar = float(scr.get("bar") or F.BAR)
        covered = f"{scr.get('covered', 0)} of {scr.get('screens', 0)}"
        cards.append(f'<section class="card"><h2>Screens covered by journeys</h2><div class="ring">{F.ring(scr["percent"], sbar, label="the screens")}</div>'
                     + _cells([("screens covered", covered), ("bar", f"{sbar:.0f}%")]) + "</section>")
    sq = r.get("sonar")
    if sq:
        cards.append(f'<section class="card"><h2>SonarQube {_pill("clear", "good") if sq.get("ok") else _pill("to look at", "warn")}</h2>'
                     + _cells([("to fix", sq.get("to_fix", 0)), ("issues", sq.get("issues", 0)), ("security hotspots", sq.get("hotspots", 0)),
                               ("accepted in writing", sq.get("accepted", 0))]) + "</section>")
    for x in r.get("steps") or []:
        if x.get("within"):
            continue
        po = x.get("passed_of")
        if x.get("skipped"):
            pill = _pill("skipped", "none")
        elif po and po[1]:
            pill = _pill(*_share(po[0], po[1], bar))
        else:
            pill = _pill("done", "good") if x.get("ok") else _pill("to look at", "warn")
        cards.append(f'<section class="card"><h2>{esc(x.get("title") or "")} {pill}</h2>'
                     + _cells([("passed", f"{po[0]:,} of {po[1]:,}" if po and po[1] else "-"),
                               ("not passed", f"{po[1] - po[0]:,}" if po and po[1] else "-"),
                               ("time", F.took(x["minutes"]) if x.get("minutes") is not None else "-")]) + "</section>")
    notes_link = f' · <a href="../{esc(version)}.html">the release notes</a>' if version in notes else ""
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>EA Explorer {esc(version)} full test {_when(r)}</title>'
            f'<meta name="viewport" content="width=device-width, initial-scale=1"><link rel="canonical" href="{SITE_URL}releases/tests/{esc(r["run"])}.html">'
            f'<style>{F.CSS}{PASSED_CSS}</style></head><body>'
            f'<p class="quiet"><a href="../index.html#tests">Releases › Test reports</a>{notes_link} · <a href="archive.html">older test runs</a></p>'
            f'<h1>EA Explorer full test {_pill(words, kind)}</h1>'
            + F.headline({"version": version, "build": r.get("build"), "totals": _totals(tot)}, failed_word="not passed") + RUN_PRINT
            + f'<p class="criteria"><b>Pass criteria: {bar:g}% of the tests, and every smoke check.</b> {esc(pass_criteria(bar))}</p>'
            f'<p class="quiet">Version {esc(version)} · build {esc(_build(r.get("build") or {}))}'
            + (f' on {esc(r["build"]["branch"])}' if (r.get("build") or {}).get("branch") else "")
            + f' · began {esc(str(r.get("started_at") or ""))} · ended {esc(str(r.get("finished_at") or ""))}</p>'
            f'<table class="steps">{steps}</table>'
            f'<p class="where"><b>Where it stands:</b> {esc("; ".join(where))}.</p>'
            + '<div class="grid">' + "".join(cards) + "</div>"
            '<p class="quiet">The full test\'s summary page as published: the figures. The detailed reports and logs stay with the '
            "test run.</p>" + RUN_FOOT + "</body></html>")


# a test run's page is a page of the site like any other (D1330 Fix: the dev check of 28 Dec 2026 found them without the
# search index and the YouTube link): the site's footer and scripts, and a Print button site.js answers (an onclick in the
# page is refused by the front door's Content-Security-Policy when the site is served inside EA Explorer)
RUN_PRINT = ('<p class="print"><button type="button" class="print">Print or save as PDF</button> '
             '<span class="quiet">(or Ctrl+P; choose "Save as PDF" as the printer)</span></p>')
RUN_FOOT = (f'<footer class="foot"><span>EA Explorer: free and open source (AGPL-3.0).</span> '
            f'<a href="{YOUTUBE}" target="_blank" rel="noopener">Videos on YouTube ↗</a> '
            f'<a href="{VIDEO_SITE}" target="_blank" rel="noopener">Videos without YouTube ↗</a></footer>'
            '<script src="../../assets/search-index.js"></script><script src="../../assets/site.js"></script>')


def release_pages(notes: list[Path], runs: list[dict]) -> list[Page]:
    """Releases (two tabs: the newest five releases and the newest five test runs), the two archive pages, a page a run."""
    tabs = ('<div class="role-tabs page-tabs" role="tablist">'
            '<button type="button" role="tab" data-tab="releases" aria-selected="true">Releases</button>'
            '<button type="button" role="tab" data-tab="tests">Test reports</button></div>')
    older_notes, older_runs = notes[KEEP:], runs[KEEP:]
    rel = ('<div class="tab-pane" data-pane="releases"><h2 id="releases">Releases</h2>' + _release_list(notes[:KEEP])
           + (f'<p><a href="archive.html">Older releases ({len(older_notes)})</a></p>' if older_notes else "") + "</div>")
    tst = ('<div class="tab-pane" data-pane="tests"><h2 id="tests">Test reports</h2>'
           f'<p class="criteria"><strong>Pass criteria: 95% of the tests, and every smoke check.</strong> {html.escape(pass_criteria())}</p>'
           '<p class="quiet">Each release\'s full test, as its summary page prints it: the steps, the tests by kind and the code '
           'coverage. Newest first.</p>'
           + trend_charts(runs) + runs_table(runs[:KEEP], "tests/")
           + (f'<p><a href="tests/archive.html">Older test runs ({len(older_runs)})</a></p>' if older_runs else "") + "</div>")
    out = [Page("releases/index.html", "Releases", "What came in each release, newest first, and each release's test report. "
                "EA Explorer tells every installation about a new release on System Admin › Updates.", "releases/index.html",
                printable=False, extra_html=f'<div class="tabbed">{tabs}{rel}{tst}</div>'),
           Page("releases/archive.html", "Older releases", "The releases before the newest five, newest first.", "releases/index.html",
                printable=False, extra_html=(_release_list(older_notes) if older_notes else '<p class="quiet">Nothing older yet.</p>')
                + '<p><a href="index.html">The newest releases</a></p>'),
           Page("releases/tests/archive.html", "Older test runs", "The test runs before the newest five, newest first.",
                "releases/index.html", printable=False,
                extra_html=(runs_table(older_runs, "") if older_runs else '<p class="quiet">Nothing older yet.</p>')
                + '<p><a href="../index.html#tests">The newest test runs</a></p>')]
    return out


def tutorial_pages() -> list[Page]:
    """The Tutorials section (D1127; owner, 8 Dec 2026, 20:11: "Build it on main website with content on tutorial
    website"): its lessons are in the EA-Explorer-Tutorials repository next to this one (tools/tutorials.py); without
    it, the pages the last build kept (tutorials/pages.json) are made again."""
    titles = {}
    for d in ("concepts", "how-do-i", "guides", "reports", "integrate", "platform", "roles"):
        for p in listed(SRC / d):
            titles[p.stem] = (d, front_matter(p.read_text(encoding="utf-8"))[0].get("title", p.stem.replace("-", " ")))
    rows, problems = TUT.pages(ROOT, SITE, version(), titles, set(ROLE_NAME))
    TUTORIAL_PROBLEMS[:] = problems
    return [Page(**r) for r in rows]


CAPABILITIES = ROOT / "docs" / "capabilities.md"
# a note for builders in brackets: "(D863)", "(R16.3; owner, ...)", "(phase 13.0.4)". Found as two simple patterns, a
# bracket with no bracket inside, then a marker in it, not one pattern with a look-ahead (SonarQube python:S8786)
MARKER = re.compile(r"\b(?:D\d{2,4}|R\d+(?:\.\d+)*|[Pp]hases? \d+|owner|MOD-\d+|RPT-\d+|AI-\d+)\b")


def without_notes(md: str) -> str:
    """The text with every bracket that holds a note for builders (a decision, a release, a phase, the owner) taken out."""
    # read bracket by bracket, not by a pattern that backtracks over long runs of spaces (SonarQube python:S8786,
    # D1143): a bracket with no bracket inside, and the spaces just before it, go when a marker is in it
    out, i = [], 0
    while (j := md.find("(", i)) >= 0:
        close = md.find(")", j + 1)
        if close < 0:
            break
        inner = md[j + 1:close]
        if "(" in inner:                    # not a bracket with no bracket inside: the next "(" may be
            out.append(md[i:j + 1])
            i = j + 1
            continue
        k = j
        while k > i and md[k - 1].isspace():
            k -= 1
        out.append(md[i:k] if MARKER.search(inner) else md[i:close + 1])
        i = close + 1
    out.append(md[i:])
    return "".join(out)


def features_page() -> Page:
    """Every feature of EA Explorer, on one page (R16.3; owner, 22 Nov 2026, 12:25: "have a story to list all features in
    the application in the webstie"; D863): made from docs/capabilities.md, the one list of what EA Explorer does, area
    by area, so it stays in step with it. The release history at its top and the notes for builders are left out, and
    its links to the repository's own documents become words."""
    md = CAPABILITIES.read_text(encoding="utf-8").replace("\r\n", "\n") if CAPABILITIES.is_file() else ""
    start = md.find("## The main screens")
    md = md[start:] if start >= 0 else md
    md = re.sub(r"\[([^\]]+)\]\((?!https?://)[^)]*\)", r"\1", md)   # its links to the repository's own documents
    md = without_notes(md)
    md = re.sub(r"^Built\s*\(\s*\):\s*$", "", md, flags=re.M)
    return Page("features.html", "Features", md, "features.html",
                "Everything EA Explorer does, area by area: the main screens, the metamodel and standards, diagrams, "
                "reports, AI, governance, projects, documents, integration and operations.", source="docs/capabilities.md")


def printed_guides() -> list[dict]:
    """The printed guides (docs/manuals/manuals.json) with their PDF in documents/ where it has been made: id, title,
    audience, purpose, file, bytes (0 when not made yet)."""
    if not MANUALS.is_file():
        return []
    out = []
    data = GV.load()
    for g in json.loads(MANUALS.read_text(encoding="utf-8"))["manuals"]:
        # its file as it is now: EA-Explorer-<id>-v<n>.pdf, or the one from before versions (R15.1)
        name = GV.current_file(g["id"], data, DOCUMENTS)
        f = DOCUMENTS / (name or GV.file_name(g["id"], 1))
        e = data["guides"].get(g["id"])
        current = bool(e and name == GV.file_name(g["id"], e["version"]))
        out.append({"id": g["id"], "title": g["title"], "audience": g["audience"], "purpose": g["purpose"],
                    "file": f.name, "bytes": f.stat().st_size if f.is_file() else 0,
                    "version": e["version"] if current else None, "date": e["date"] if current else ""})
    return out


def printed_guides_page() -> Page:
    """Printed guides (the owner, 18 Nov 2026, 21:00: "I want them to be in documentation of website as links to
    download", D785): each guide, who it is for and what it is for, and its PDF to download."""
    rows = []
    for g in printed_guides():
        size = f"{g['bytes'] / 1048576:.1f} MB" if g["bytes"] else ""
        if g.get("version"):
            size = f"Version {g['version']}, {html.escape(g['date'])} · {size}"
        link = (f'<a class="download" href="../manuals/{html.escape(g["file"])}" download>Download the PDF</a> '
                f'<span class="quiet small">{size}</span>' if g["bytes"] else
                '<span class="quiet small">Not printed yet: <code>eax site pdfs</code></span>')
        rows.append(f'<li><strong>{html.escape(g["id"].split("-")[0])}. {html.escape(g["title"])}</strong>'
                    f'<span class="who">For {html.escape(g["audience"])}</span><span>{html.escape(g["purpose"])}</span>{link}'
                    f'{_watch_buttons(guide_videos().get(g["id"], []))}</li>')
    return Page("printed-guides/index.html", "Printed guides",
                f"The {len(printed_guides())} guides to print and keep, each with a cover, what it is for and a table of contents, made from "
                "the same pages as this website, with a picture of every screen.", "printed-guides/index.html",
                printable=False, extra_html='<ul class="cards-list printed">' + "".join(rows) + "</ul>")


# ---------------------------------------------------------------- links, layout, the index pages
# Search engines and link previews (owner, 28 Dec 2026, 19:33: "make the pages SEO friendly"; D1334): each page's own
# description (its summary, else its first sentences, never only its title), a large picture for link previews, and
# structured data (the page's place in the site as a breadcrumb; the home page as the software it describes).
SHARE_IMAGE = "https://raw.githubusercontent.com/gauravvermaea/EA-Explorer/main/docs/images/github-banner.png"
SECTION_NAME = {"how-do-i": "How do I", "guides": "Guides", "concepts": "Concepts", "roles": "Roles", "install": "Install",
                "integrate": "Integrate", "platform": "Platform", "reports": "Reports", "printed-guides": "Printed guides",
                "tutorials": "Tutorials", "releases": "Releases"}


def describe(page: Page, limit: int = 158) -> str:
    """The page's description for search results (pure): its summary, else its first plain sentences, cut at a word."""
    text = page.summary
    if not text or text.strip() == page.title.strip():
        body = re.sub(r"```.*?```", " ", page.body_md, flags=re.S)
        paras = [p for p in re.split(r"\n\s*\n", body) if p.strip() and not p.lstrip().startswith(("#", "|", "-", "*", ">", "<", "!", "1."))]
        text = paras[0] if paras else page.title
        text = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", text)       # [[target|words]]
        text = re.sub(r"\[\[([^\]]+)\]\]", lambda m: m.group(1).replace("-", " "), text)
        text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)              # [words](address)
        text = re.sub(r"[`*_]", "", text)
    text = re.sub(r"\s+", " ", text).strip() or page.title
    if len(text) > limit:
        text = text[:limit].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return text


def structured_data(page: Page) -> str:
    """schema.org data for the page (pure): the home page as the software, any other its breadcrumb."""
    if page.out == "index.html":
        data = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "EA Explorer",
                "applicationCategory": "BusinessApplication", "operatingSystem": "Windows, Linux, macOS (Docker)",
                "url": SITE_URL, "license": "https://www.gnu.org/licenses/agpl-3.0.html",
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                "sameAs": ["https://github.com/gauravvermaea/EA-Explorer", YOUTUBE]}
    else:
        items = [("EA Explorer", SITE_URL)]
        top = page.out.split("/", 1)[0]
        if "/" in page.out and top in SECTION_NAME and not page.out.endswith(f"{top}/index.html"):
            items.append((SECTION_NAME[top], f"{SITE_URL}{top}/index.html"))
        items.append((page.title, f"{SITE_URL}{page.out}"))
        data = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": n, "name": name, "item": url} for n, (name, url) in enumerate(items, 1)]}
    return ('<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
            + "</script>")


def _rel(frm: str, to: str) -> str:
    """The relative address of `to` from page `frm` (both site paths)."""
    up = "../" * frm.count("/")
    return up + to


def _linker(page: Page, sources: dict[str, str]):
    """Rewrites a source's link to the page it became: x.md to x.html, ../releases/5.7.0.md to releases/5.7.0.html."""
    src_dir = (ROOT / page.source).parent if page.source else SRC

    def link(u: str) -> str:
        if u.startswith(("http://", "https://", "mailto:", "#")):
            return u
        path, _, frag = u.partition("#")
        target = (src_dir / path).resolve()
        hit = sources.get(str(target))
        if hit:
            return _rel(page.out, hit) + (f"#{frag}" if frag else "")
        if path.endswith(".html"):                       # already the site's own address, from this page
            return u
        if target.is_file() and ROOT in target.parents:  # a file of the repository not on the site: on GitHub
            return f"{GITHUB}/blob/main/{target.relative_to(ROOT).as_posix()}" + (f"#{frag}" if frag else "")
        return u                                         # left as it is; --check names it
    return link


def _nav(page: Page) -> str:
    return "".join(f'<a href="{_rel(page.out, href)}"{" class=\"here\"" if page.section == href else ""}>{name}</a>'
                   for href, name in SECTIONS)


def _tasks_of(pages: list[Page], role: str) -> list[Page]:
    return [p for p in pages if p.out.startswith("how-do-i/") and p.out != "how-do-i/index.html" and role in p.roles]


def _tiles(tasks: list[Page], frm: str) -> str:
    """The tasks as tiles, grouped by topic (the owner, 18 Nov 2026, 13:01: "tiles in tabs for roles"; "Group them by
    some common"); each tile carries its words for the filter."""
    groups: dict[str, list[Page]] = {}
    for t in sorted(tasks, key=lambda t: t.title):
        groups.setdefault(t.group or "Other", []).append(t)
    out = []
    for g in sorted(groups, key=lambda g: (GROUP_ORDER.index(g) if g in GROUP_ORDER else len(GROUP_ORDER), g)):
        out.append(f'<section class="group"><h3>{html.escape(g)}</h3><ul class="tiles">' + "".join(
            f'<li data-words="{html.escape((t.title + " " + t.summary + " " + g).lower())}"><a href="{_rel(frm, t.out)}">'
            f'<strong>{html.escape(t.title)}</strong><span>{html.escape(t.summary)}</span></a></li>' for t in groups[g])
            + "</ul></section>")
    return "".join(out)


def _role_tasks(pages: list[Page], role: str, frm: str) -> str:
    tasks = _tasks_of(pages, role)
    reading = tuple(f"{f}/" for f in ("guides", *(r[0] for r in READING)))
    guides = [p for p in pages if p.out.startswith(reading) and not p.out.endswith("/index.html") and role in p.roles]
    out = ('<h2 id="your-guides">Read first: concepts and guides for you</h2>' + _tiles(guides, frm)) if guides else ""
    return out + ('<h2 id="your-tasks">How do I: your tasks</h2>' + _tiles(tasks, frm) if tasks else "")


# ---------------------------------------------------------------- Questions (the FAQ)
# owner, 21 Nov 2026, 20:51: "build a FAQ / How do I page ... Have some sort of by role tabs + search ... in questions
# 1. Give quick steps on the question in How do I 2. Point to the document 3. Point to the video (comming)"; "Also add
# them to website" (D838)
def _guides_of_tasks(pages: list[Page]) -> dict[str, list[dict]]:
    """Each How do I page's printed guides (docs/manuals/manuals.json: a chapter names a page, or the How do I pages of a
    topic and role), as {its address: [guide]}."""
    if not MANUALS.is_file():
        return {}
    tasks = [p for p in pages if p.out.startswith("how-do-i/") and p.out != "how-do-i/index.html"]
    by: dict[str, list[dict]] = {}
    files = {g["id"]: g for g in printed_guides()}
    for g in json.loads(MANUALS.read_text(encoding="utf-8"))["manuals"]:
        for ch in g.get("chapters", []):
            for src in ch.get("sources", []):
                hits = []
                if src.startswith("howdoi:"):
                    q = dict(kv.split("=", 1) for kv in src[7:].split(";") if "=" in kv)
                    if "pages" in q:                       # a list of pages by name: howdoi:pages=a,b,c
                        names = {f"how-do-i/{n.strip()}.html" for n in q["pages"].split(",")}
                        hits = [t for t in tasks if t.out in names]
                    else:                                  # the pages of a topic, for a role: howdoi:group=X;role=Y
                        hits = [t for t in tasks if t.group == q.get("group") and ("role" not in q or q["role"] in t.roles)]
                elif "how-do-i/" in src:
                    stem = src.split("how-do-i/", 1)[1].split(".md", 1)[0]
                    hits = [t for t in tasks if t.out == f"how-do-i/{stem}.html"]
                for t in hits:
                    if all(x["id"] != g["id"] for x in by.get(t.out, [])):
                        by.setdefault(t.out, []).append({**files.get(g["id"], {"id": g["id"], "title": g["title"],
                                                                               "file": "", "bytes": 0}), "chapter": ch["title"]})
    return by


def videos() -> dict[str, str]:
    """The How do I videos that are out (docs/site/videos.json): {page name: its address}; the rest are coming."""
    try:
        got = json.loads(VIDEOS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {k: v for k, v in (got.get("videos") or {}).items() if isinstance(v, str) and v.startswith("https://")}


def _quick_steps(page: Page) -> str:
    """The page's steps, as its How do I page has them (or what it is for, where it has no steps)."""
    m = re.search(r"^## Steps\s*\n(.*?)(?=(?:^## )|\Z)", page.body_md, re.M | re.S)
    md = m.group(1).strip() if m else ""
    if not re.search(r"^\s*\d+\.\s", md, re.M):
        return f'<p>{html.escape(page.summary)}</p>'
    body, _heads = markdown(md, lambda u: u)
    return re.sub(r'<a href="[^"]*">(.*?)</a>', r"\1", body)          # the steps only: their links are on the page


def _question(t: Page, frm: str, guides: list[dict], video: str) -> str:
    q = t.title[0].lower() + t.title[1:]
    words = " ".join([t.title, t.summary, t.group, re.sub(r"[`*#>|\[\]()_]", " ", t.body_md)[:600]]).lower()
    docs = [f'<a href="{_rel(frm, t.out)}">How do I: {html.escape(t.title)}</a> (with pictures, to print)']
    gvids = guide_videos()
    for g in guides:
        name = f'{g["id"].split("-")[0]}. {html.escape(g["title"])}'
        docs.append((f'<a href="{_rel(frm, "manuals/" + g["file"])}" download>{name} (PDF)</a>' if g.get("bytes") else
                     f'<a href="{_rel(frm, "printed-guides/index.html")}">{name}</a>')
                    + f' <span class="quiet small">chapter {html.escape(g["chapter"])}</span>'
                    + (" " + _watch_buttons(gvids.get(g["id"], [])) if gvids.get(g["id"]) else ""))
    # its own video once it is linked, else the channel (owner, 7 Dec 2026, 12:36: "I want this to be final as is and
    # point to the channels"; D1112)
    vid = ((_watch_buttons([{"title": t.title, "url": video}]) + " " if SV.youtube_id(video) else "")
           + f'<a href="{html.escape(video)}" target="_blank" rel="noopener">Watch the video ↗</a>' if video else
           f'<a href="{YOUTUBE}" target="_blank" rel="noopener">Watch the videos on YouTube ↗</a>')
    return (f'<li data-roles="{html.escape(" ".join(t.roles))}" data-words="{html.escape(re.sub(r"\s+", " ", words))}">'
            f'<details><summary>How do I {html.escape(q)}?</summary>'
            f'<div class="answer"><h4>Quick steps</h4>{_quick_steps(t)}<h4>Read more</h4><ul>'
            + "".join(f"<li>{d}</li>" for d in docs) + f'</ul><h4>Video</h4><p>{vid}</p></div></details></li>')


def _faq_html(page: Page, pages: list[Page]) -> str:
    """Every How do I page as a question, once, by topic: the role tabs and the filter show only those that match (each
    question carries its roles and words); each opens to its quick steps, the page and printed guides to read, and its
    video (or coming soon)."""
    every = [p for p in pages if p.out.startswith("how-do-i/") and p.out != "how-do-i/index.html"]
    guides, vids = _guides_of_tasks(pages), videos()
    by: dict[str, list[Page]] = {}
    for t in sorted(every, key=lambda t: t.title):
        by.setdefault(t.group or "Other", []).append(t)
    body = "".join(
        f'<section class="group"><h3>{html.escape(g)}</h3><ul class="faq">'
        + "".join(_question(t, page.out, guides.get(t.out, []), vids.get(t.out[9:-5], "")) for t in by[g]) + "</ul></section>"
        for g in sorted(by, key=lambda g: (GROUP_ORDER.index(g) if g in GROUP_ORDER else len(GROUP_ORDER), g)))
    tabs = [("all", "Every question")] + [(c, n) for c, n, _l in ROLES if _tasks_of(pages, c)]
    bar = ('<div class="howto-tools"><input type="search" class="filter" placeholder="Type to find a question" '
           'aria-label="Find a question"><p class="filter-none quiet" hidden>No question matches.</p></div>'
           '<div class="role-tabs" role="tablist">' + "".join(
               f'<button type="button" role="tab" data-tab="{c}"{" aria-selected=\"true\"" if c == "all" else ""}>{n}</button>'
               for c, n in tabs) + "</div>")
    cross = ('<p class="cross">Every question is a How do I page: <a href="how-do-i/index.html">see them as tiles by role on '
             'How do I</a>, each with its steps, pictures and video.</p>')
    return f'<div class="faq-page">{cross}{bar}<p class="faq-count quiet small"></p>{body}</div>'


def _index_html(page: Page, pages: list[Page]) -> str:
    if page.out == "faq.html":
        return _faq_html(page, pages)
    if page.out == "roles/index.html":
        return '<ul class="cards">' + "".join(
            f'<li><a href="{code}.html"><strong>{name}</strong><span>{line}</span></a></li>' for code, name, line in ROLES) + "</ul>"
    if page.out == "how-do-i/index.html":
        every = [p for p in pages if p.out.startswith("how-do-i/") and p.out != page.out]
        tabs = [("all", "Every task", every)] + [(c, n, _tasks_of(pages, c)) for c, n, _l in ROLES]
        bar = ('<div class="howto-tools"><input type="search" class="filter" placeholder="Type to find a task" '
               'aria-label="Find a task"><p class="filter-none quiet" hidden>No task matches.</p></div>'
               '<div class="role-tabs" role="tablist">' + "".join(
                   f'<button type="button" role="tab" data-tab="{c}"{" aria-selected=\"true\"" if c == "all" else ""}>{n}</button>'
                   for c, n, _t in tabs) + "</div>")
        panes = "".join(f'<div class="role-pane" data-pane="{c}"><h2 id="{c}">{n}</h2>{_tiles(t, page.out)}</div>'
                        for c, n, t in tabs)
        cross = ('<p class="cross">The same tasks as questions, each opening to its quick steps, the guide to read and its '
                 'video: <a href="../faq.html">Questions</a>.</p>')
        return f'<div class="howto">{cross}{bar}{panes}</div>'
    for folder, _name, _intro in READING:
        if page.out == f"{folder}/index.html":
            return _tiles([p for p in pages if p.out.startswith(f"{folder}/") and p.out != page.out], page.out)
    if page.out == "guides/index.html":
        return _tiles([p for p in pages if p.out.startswith("guides/") and p.out != page.out], page.out)

    return ""


def shot_name(slug: str, n: int) -> str:
    """The picture of a How do I page's nth screen (0 the first): <page>.png, <page>-2.png."""
    return f"{slug}.png" if n == 0 else f"{slug}-{n + 1}.png"


def _figures(page: Page) -> str:
    """The page's pictures, after its summary; where one has not been taken yet, a box saying which screen it shows."""
    if not page.screens:
        return ""
    slug = page.out.rsplit("/", 1)[-1].removesuffix(".html")
    out = []
    for n, screen in enumerate(page.screens):
        name = shot_name(slug, n)
        where = html.escape(screen)
        if (SHOTS / name).is_file():
            out.append(f'<figure class="shot"><img src="../shots/{name}" alt="The screen: {html.escape(page.title)}" '
                       f'loading="lazy"><figcaption>The screen: <code>{where}</code></figcaption></figure>')
        else:
            out.append(f'<figure class="shot missing"><div>Picture to come: <code>{where}</code></div>'
                       f'<figcaption>Taken by <code>eax site shots</code> on an installation with the demo data.</figcaption></figure>')
    return "".join(out)


def screens_list(pages: list[Page]) -> str:
    """docs/site/shots/screens.json: every How do I page's screens and the picture each makes, for eax site shots."""
    rows = []
    for p in pages:
        slug = p.out.rsplit("/", 1)[-1].removesuffix(".html")
        for n, screen in enumerate(p.screens):
            row = {"page": slug, "title": p.title, "screen": screen, "file": shot_name(slug, n)}
            if n < len(p.does) and p.does[n]:
                row["do"] = p.does[n]
            rows.append(row)
    return json.dumps(rows, indent=1, ensure_ascii=False) + "\n"


def playlists() -> dict[str, str]:
    """The YouTube playlists (docs/site/videos.json, written by videos/publish-videos.ps1, D1103): {title: address}."""
    try:
        got = json.loads(VIDEOS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {k: v for k, v in (got.get("playlists") or {}).items() if isinstance(v, str) and v.startswith("https://")}


# ---------------------------------------------------------------- the videos, played in the page (D1169)
# The videos live on YouTube and are embedded (owner, 13 Dec 2026, 10:58). A player is a box with a play button: nothing
# is fetched from YouTube until it is pressed; pressed, assets/site.js puts YouTube's privacy-enhanced player
# (youtube-nocookie.com) in its place, on GitHub Pages and inside EA Explorer alike (the front door lets /site/ show that
# player). The pages are static HTML: the addresses are written into them when the site is made.
def _published() -> dict:
    data = SV.load(VIDEOS)
    named = data.get("named") if isinstance(data.get("named"), dict) else {}
    got = {k: v for k, v in named.items() if isinstance(v, dict) and SV.youtube_id(v.get("url", ""))}
    # the Lab's video always there by its own name (owner, 15 Dec 2026), the workbook's entry when it has one
    got[LAB_VIDEO_KEY] = next((v for v in got.values() if v.get("id") == LAB_VIDEO["id"]), dict(LAB_VIDEO))
    got[DEMO_VIDEO_KEY] = next((v for v in got.values() if v.get("id") == DEMO_VIDEO["id"]), dict(DEMO_VIDEO))
    return got


def guide_videos() -> dict[str, list[dict]]:
    """Each printed guide's videos: {guide id: [{title, url, id}]} (one book in parts shows them all, D1169)."""
    data = SV.load(VIDEOS).get("guides") or {}
    return {g: [v for v in vs if isinstance(v, dict) and SV.youtube_id(v.get("url", ""))] for g, vs in data.items()
            if isinstance(vs, list)}


def _player(v: dict, link_words: str = "Watch on YouTube ↗") -> str:
    vid, title, url = SV.youtube_id(v.get("url", "")), v.get("title", ""), v.get("url", "")
    return (f'<figure class="video-player" data-video="{html.escape(vid)}" data-title="{html.escape(title)}">'
            f'<button type="button" class="play" aria-label="Play the video: {html.escape(title)}">'
            f'<span class="icon" aria-hidden="true">▶</span><span class="t">{html.escape(title)}</span></button>'
            f'<figcaption><a href="{html.escape(url)}" target="_blank" rel="noopener">{link_words}</a></figcaption></figure>')


def _watch_buttons(vs: list[dict]) -> str:
    """Buttons that play a video in a window over the page (the printed guides, the Questions): "Watch the video" for
    one; for more, each by its title, or "Watch video 1 of 2" where they share one."""
    same = len({v.get("title", "") for v in vs}) < len(vs)

    def words(n: int, v: dict) -> str:
        if len(vs) == 1:
            return "Watch the video"
        return f"Watch video {n} of {len(vs)}" if same else f'Watch: {html.escape(v.get("title", ""))}'
    return "".join(
        f'<button type="button" class="watch" data-video="{html.escape(SV.youtube_id(v["url"]))}" '
        f'data-title="{html.escape(v.get("title", ""))}" data-url="{html.escape(v["url"])}">▶ {words(n, v)}</button>'
        for n, v in enumerate(vs, 1))


def _grid(vs: list[dict], heading: str = "", hid: str = "") -> str:
    """Videos side by side: three or four in one line when a page has that many (owner, 13 Dec 2026, 11:20)."""
    if not vs:
        return ""
    head = f'<h2 id="{hid}">{html.escape(heading)}</h2>' if heading else ""
    cols = {3: " three", 4: " four"}.get(len(vs), " four" if len(vs) > 4 else "")
    return (f'<section class="videos">{head}<div class="video-grid{cols}">' + "".join(_player(v) for v in vs)
            + "</div></section>")


def _grid4(vs: list[dict], heading: str, hid: str, about: str) -> str:
    """A section of four videos to a row (D1169; owner, 13 Dec 2026, 11:08: "4 in each row"), that opens and closes
    (11:12: "ability to expand and collapse"): closed at first (11:20), its count beside its name."""
    if not vs:
        return ""
    return (f'<details class="videos fold"><summary><h2 id="{hid}">{html.escape(heading)} '
            f'<span class="quiet small">{len(vs)} video{"" if len(vs) == 1 else "s"}</span></h2></summary>'
            f'<p class="quiet">{html.escape(about)}</p>'
            '<div class="video-grid four">' + "".join(_player(v) for v in vs) + "</div></details>")


def _videos_page(pages: list[Page]) -> str:
    """The Videos page in five sections, so it stays easy to use as the videos grow (D1169; owner, 13 Dec 2026, 11:08):
    1. the two-minute film and The Story; 2. Overview and 3. EA Explorer at work, four to a row; 4. Guides and 5. How do
    I, each a way to its own page (the printed guides with their Watch buttons, the How do I pages with their videos)."""
    data, named = SV.load(VIDEOS), _published()
    no_youtube = (f'<p class="note video-files"><strong>Can\'t reach YouTube?</strong> Watch every video in your browser on '
                  f'the videos website: <a href="{VIDEO_SITE}" target="_blank" rel="noopener">{VIDEO_SITE[8:].rstrip("/")} ↗</a>. '
                  f'Every video is also a file you can '
                  f'download, with its subtitles and transcript, to watch offline or put on your intranet or document '
                  f'management system: <a href="{VIDEO_FILES}" target="_blank" rel="noopener">{VIDEO_FILES[8:]} ↗</a> '
                  f'(Code › Download ZIP; CC BY 4.0).</p>')
    secs = {sec.get("title", ""): [k for k in sec.get("videos", []) if k in named] for sec in data.get("sections") or []}
    # Start here: three in one line, the demo after Northwind (owner, 28 Dec 2026, 18:35 and 18:37: "3 vidoes in one line";
    # "Same for vidoes tab too"); the Lab's video first in Overview
    first = [k for k in ("01-introduction", "the-story", DEMO_VIDEO_KEY) if k in named]
    out = [no_youtube] + ([_grid([named[k] for k in first], "Start here", "start-here")] if first else [])
    lab = [named[LAB_VIDEO_KEY]] if LAB_VIDEO_KEY in named else []
    out.append(_grid4(lab + [named[k] for k in secs.get("Overview", [])], "Overview", "overview",
                      "EA Explorer in a few minutes: what it is and what it does."))
    out.append(_grid4([named[k] for k in secs.get("EA Explorer at work", []) if k not in first], "EA Explorer at work",
                      "ea-explorer-at-work", "Short stories of people at work in EA Explorer, one for each role."))
    guides = {v["url"] for vs in guide_videos().values() for v in vs}
    hv = videos()
    many = lambda n: f"{n} video" + ("" if n == 1 else "s")  # noqa: E731
    links = [("printed-guides/index.html", "Printed guides", "guides",
              f"{many(len(guides))} walking through the printed guides: each plays beside its guide's PDF."),
             ("how-do-i/index.html", "How do I", "how-do-i",
              f"{many(len(hv))} so far, one task each: each plays on its own How do I page.")]
    # each a link to its own page only, never a list of every video (owner, 14 Dec 2026, 17:37: "this will soon become
    # 280+ videos we dont need listing here ... Just the main how do I is enough")
    for href, title, hid, words in links:
        out.append(f'<section class="videos"><h2 id="{hid}">{title}</h2><p><a class="go" href="{href}">{html.escape(words)} '
                   f'Open {title} →</a></p></section>')
    return "".join(out)


def _related_tasks(page: Page, pages: list[Page]) -> str:
    """A concept or guide page's How do I tasks (owner, 13 Dec 2026, 11:20: "these pages should cross reference the How Do
    I"; "Guides where needed should link to How do i"): the How do I pages of its topic (its group:), those its words do
    not link already, as a list at its end."""
    if not page.out.startswith(("concepts/", "guides/")) or page.out.endswith("/index.html") or not page.group:
        return ""
    linked = set(re.findall(r"\[\[([a-z0-9-]+)", page.body_md))
    tasks = sorted((p for p in pages if p.out.startswith("how-do-i/") and p.out != "how-do-i/index.html"
                    and p.group == page.group and p.out[9:-5] not in linked), key=lambda p: p.title)
    if not tasks:
        return ""
    return ('<section class="related-tasks"><h2 id="how-do-i">How do I: the tasks on this</h2><ul>' + "".join(
        f'<li><a href="{_rel(page.out, p.out)}">{html.escape(p.title)}</a>'
        + (f' <span class="quiet small">{html.escape(p.summary)}</span>' if p.summary else "") + "</li>" for p in tasks)
        + f'</ul><p class="small"><a href="{_rel(page.out, "how-do-i/index.html")}">Every How do I task →</a></p></section>')


def _video_html(page: Page, pages: list[Page] | None = None) -> str:
    """The videos of a page (D1103, D1169): a How do I page's own, played here once it is on YouTube; the Videos page's
    every one; any other page's from docs/site/video-places.json."""
    if page.out.startswith("how-do-i/") and page.out != "how-do-i/index.html":
        url = videos().get(page.out[9:-5], "")
        if not url:
            return ""
        link = (f'<p class="video"><a href="{html.escape(url)}" target="_blank" rel="noopener">Watch the video on '
                f'YouTube ↗</a></p>')
        return (_grid([{"title": page.title, "url": url}]) if SV.youtube_id(url) else "") + link
    if page.out == "videos.html":
        lists = playlists()
        return _videos_page(pages or []) + (('<h2 id="playlists">The playlists</h2><ul class="cards-list">' + "".join(
            f'<li><a href="{html.escape(u)}" target="_blank" rel="noopener">{html.escape(t)} ↗</a></li>'
            for t, u in sorted(lists.items())) + "</ul>") if lists else "")
    return _grid(_place_videos(page.out), "Watch", "watch")


def _place_videos(out: str) -> list[dict]:
    """A page's videos from docs/site/video-places.json: by name, or guide:<id> for a printed guide's (D1169); each once."""
    named, guides, got, seen = _published(), guide_videos(), [], set()
    places = SV.places()
    folder = out.rsplit("/", 1)[0] + "/*" if "/" in out and not out.endswith("/index.html") else ""
    for k in places.get(out, []) + places.get(folder, []):
        for v in (guides.get(k[6:], []) if k.startswith("guide:") else [named[k]] if k in named else []):
            if v["url"] not in seen:
                seen.add(v["url"])
                got.append(v)
    return got


def render(page: Page, pages: list[Page], sources: dict[str, str]) -> str:
    """One page as HTML: the top bar, the page, the lists the builder makes, the footer."""
    body, heads = markdown(page.body_md, _linker(page, sources))
    extra = page.extra_html or _index_html(page, pages)
    if page.out.startswith("roles/") and page.out != "roles/index.html":
        extra += _role_tasks(pages, page.roles[0], page.out)
    contents = [h for h in heads if h[0] == 2]
    toc = ('<nav class="toc" aria-label="On this page"><strong>On this page</strong><ul>'
           + "".join(f'<li><a href="#{hid}">{html.escape(words)}</a></li>' for _l, hid, words in contents) + "</ul></nav>"
           ) if len(contents) > 2 else ""
    who = (f'<p class="who">For: {", ".join(html.escape(ROLE_NAME.get(r, r)) for r in page.roles)}</p>'
           if page.roles and page.out.startswith(("how-do-i/", "guides/", *(f"{r[0]}/" for r in READING))) else "")
    tools = ('<p class="page-tools"><button type="button" class="print">Print or save as PDF</button></p>'
             if page.printable else "")
    edition = (f'<p class="edition quiet small">{html.escape(GV.stamp(page.edition))}</p>' if page.edition else "")
    asset = lambda name: _rel(page.out, f"assets/{name}") + asset_version(name)  # noqa: E731
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(page.title)} · EA Explorer</title>
<meta name="description" content="{html.escape(describe(page))}">
<link rel="canonical" href="{SITE_URL}{page.out}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="EA Explorer">
<meta property="og:title" content="{html.escape(page.title)} · EA Explorer">
<meta property="og:description" content="{html.escape(describe(page))}">
<meta property="og:url" content="{SITE_URL}{page.out}">
<meta property="og:image" content="{SHARE_IMAGE}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(page.title)} · EA Explorer">
<meta name="twitter:description" content="{html.escape(describe(page))}">
<meta name="twitter:image" content="{SHARE_IMAGE}">
{structured_data(page)}
<link rel="stylesheet" href="{asset('site.css')}">
<link rel="stylesheet" href="{asset('themes.css')}">
<script src="{asset('theme.js')}"></script>
<script src="{asset('analytics.js')}" defer></script>
<link rel="icon" href="{asset('favicon.svg')}" type="image/svg+xml">
<link rel="icon" href="{asset('favicon-32.png')}" type="image/png" sizes="32x32">
<link rel="alternate icon" href="{asset('favicon.ico')}" sizes="any">
<link rel="apple-touch-icon" href="{asset('apple-touch-icon.png')}">
</head>
<body data-root="{_rel(page.out, '')}">
<a class="skip" href="#main">Skip to the page</a>
<header class="top">
  <a class="brand" href="{_rel(page.out, 'index.html')}"><img src="{asset('favicon.svg')}" alt="">EA Explorer</a>
  <nav class="sections" aria-label="The site">{_nav(page)}</nav>
  <div class="top-right"><form class="search" role="search" action="{_rel(page.out, 'search.html')}">
    <input type="search" name="q" placeholder="Search the site" aria-label="Search the site">
  </form>{_theme_pick()}<div class="top-buttons">{_lab_button(page)}{_deploy_button()}{_managed_button()}</div></div>
</header>
<main id="main" class="page">
  <article>
    <h1>{html.escape(page.title)}</h1>
    {edition}{who}{tools}
    {f'<p class="summary">{html.escape(page.summary)}</p>' if page.summary and not page.body_md.strip().startswith(page.summary[:30]) else ''}
    {_video_html(page, pages)}
    {_figures(page)}
    {toc}
    {deploy_box(page)}
    {body}
    {extra}
    {_related_tasks(page, pages)}
  </article>
</main>
<footer class="foot">
  <span>EA Explorer: free and open source (AGPL-3.0).</span>
  <span class="site-build" data-version="{html.escape(version())}">Version {html.escape(version())}</span>
  <a href="{YOUTUBE}" target="_blank" rel="noopener">Videos on YouTube ↗</a>
  <a href="{VIDEO_SITE}" target="_blank" rel="noopener">Videos without YouTube ↗</a>
  <a href="{DEPLOY}" target="_blank" rel="noopener">Install it: the deploy page ↗</a>
  <a href="{COMMANDS_PDF}" target="_blank" rel="noopener">Common commands (PDF) ↗</a>
  <a href="{GITHUB}" target="_blank" rel="noopener">The code on GitHub ↗</a>
  <span class="printed-from">Printed from the EA Explorer website: {html.escape(page.out)}</span>
</footer>
<script src="{asset('search-index.js')}"></script>
<script src="{asset('site.js')}"></script>
</body>
</html>
"""


def search_page() -> str:
    """The search page: the results are filled in by assets/site.js from assets/search-index.js."""
    page = Page("search.html", "Search", "", "", printable=False)
    out = render(page, [], {})
    return out.replace("<article>", '<article><div id="results" aria-live="polite"><p class="quiet">Type in the search box above.</p></div>', 1)


def search_index(pages: list[Page]) -> str:
    """Every page's title, address, summary and words, for the search that works offline."""
    rows = []
    for p in pages:
        words = re.sub(r"[`*#>|\[\]()_]", " ", p.body_md)
        rows.append({"t": p.title, "u": p.out, "s": p.summary, "w": re.sub(r"\s+", " ", words).strip()[:6000]})
    return "window.EAX_SEARCH = " + json.dumps(rows, ensure_ascii=False, separators=(",", ":")) + ";\n"


# ---------------------------------------------------------------- one copy, the same addresses in every release
# index.html#to=<page> opens that page (the application's links, D838): done by assets/site.js, never a script in the page
# (inside EA Explorer the front door's Content-Security-Policy runs scripts from files only, D1114)


def moved_page() -> str:
    """site/404.html: an address from before Release 17 with a release in it (…/16.5.0/how-do-i/x.html, as published in
    video descriptions and posts) opens the same page without it; anything else goes to the home page. GitHub Pages
    shows this page for an address it does not have (D1113)."""
    return r"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>EA Explorer: the website</title>
<meta name="robots" content="noindex">
<link rel="icon" href="{HOME}assets/favicon.svg" type="image/svg+xml">
<script>/* …/<release>/<page> (before Release 17, D1113) is now …/<page>: the same page, its address without the release */
(function () {
  var p = window.location.pathname, m = /^(.*?\/)(?:\d+\.\d+\.\d+(?:-rc\.\d+)?|dev)\/(.*)$/.exec(p);
  if (m && m[2].indexOf("..") < 0) { window.location.replace(m[1] + (m[2] || "index.html") + window.location.hash); }
  else { window.location.replace("{HOME}"); }
})();</script>
</head>
<body>
<main class="page"><article>
<h1>EA Explorer: the website</h1>
<p>This page has moved. <a href="{HOME}">Open the EA Explorer website</a>.</p>
</article></main>
</body>
</html>
""".replace("{HOME}", SITE_URL)


def sitemap(pages: list[Page]) -> str:
    """site/sitemap.xml (pure): every page, for Google Search Console (submit SITE_URL + sitemap.xml)."""
    rows = [f"  <url><loc>{html.escape(SITE_URL + p.out)}</loc></url>" for p in sorted(pages, key=lambda p: p.out)]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(rows) + "\n</urlset>\n")


# ---------------------------------------------------------------- build and check
def build(write: bool = True, made: dict | None = None) -> list[str]:
    """Builds the site; returns what is wrong (a link to nowhere, a page with no title, a role with no page). `made`, when
    given, receives every file's text by its path in the site (a test compares them with the folder)."""
    if write and VIDEOS == SV.VIDEOS:   # the published videos, from the owner's workbook when it is there (D1169)
        said = SV.refresh()
        if said:
            print(f"  {said}")
    if write:       # the error guide, from the one list of error codes (Release 7.9, D787)
        import importlib.util
        spec = importlib.util.spec_from_file_location("error_guide", Path(__file__).with_name("error_guide.py"))
        guide = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(guide)
        guide.PAGE.write_text(guide.page(), encoding="utf-8", newline="\n")
    pages = collect()
    sources: dict[str, str] = {}
    for p in pages:
        if p.source:
            sources[str((ROOT / p.source).resolve())] = p.out
    problems = []
    runs = test_runs()          # a page a published test run, in the summary page's look (D1301)
    outs = ({p.out for p in pages} | {"search.html"} | {f"manuals/{g['file']}" for g in printed_guides() if g["bytes"]}
            | {f"releases/tests/{r['run']}.html" for r in runs})
    files: dict[str, str] = {}
    notes = {p.out[len("releases/"):-len(".html")] for p in pages if re.fullmatch(r"releases/\d[^/]*\.html", p.out)}
    for r in runs:
        files[f"releases/tests/{r['run']}.html"] = run_html(r, notes)
    for p in pages:
        if not p.title.strip():
            problems.append(f"{p.source or p.out}: no title")
        page_html = render(p, pages, sources)
        files[p.out] = page_html
        for href in re.findall(r'href="([^"]+)"', page_html):
            if href.startswith(("http://", "https://", "mailto:", "#")) or href.endswith(".css"):
                continue
            target = posixpath.normpath(posixpath.join(posixpath.dirname(p.out), href.split("#")[0]))
            if target.startswith("..") or (target not in outs and not target.startswith("assets/")):
                problems.append(f"{p.source or p.out}: a link to nowhere: {href}")
    problems += WIKI_MISSES
    problems += TUTORIAL_PROBLEMS
    for code, _name, _line in ROLES:
        if f"roles/{code}.html" not in outs:
            problems.append(f"no page for {code} (docs/site/roles/{code}.md)")
        if not any(code in p.roles for p in pages if p.out.startswith("how-do-i/")):
            problems.append(f"no How do I page for {code}")
    for p in pages:
        for r in p.roles:
            if r not in ROLE_NAME:
                problems.append(f"{p.source}: no role called {r}")
        if p.out.startswith("how-do-i/") and p.out != "how-do-i/index.html":
            if not p.screens:
                problems.append(f"{p.source}: no screen (the screen its picture shows)")
            for s in p.screens:
                if not re.fullmatch(r"(#/|/)[A-Za-z0-9_\-/{}?=&%.]*", s):
                    problems.append(f"{p.source}: a screen is an address in EA Explorer (#/... or /...): {s}")
    pictures: dict[str, bytes] = {f"shots/{s.name}": s.read_bytes() for s in listed(SHOTS, "*.png")} if SHOTS.is_dir() else {}
    guides = printed_guides()
    printed: dict[str, bytes] = {f"manuals/{g['file']}": (DOCUMENTS / g["file"]).read_bytes() for g in guides if g["bytes"]}
    files["manuals/manuals.json"] = json.dumps({"version": version(), "guides": [g for g in guides if g["bytes"]]}, indent=1)
    files["search.html"] = search_page()
    files[TUT.SNAPSHOT] = TUT.snapshot([vars(p) for p in pages if p.out.startswith("tutorials/")])
    files["assets/search-index.js"] = search_index(pages)
    files["assets/themes.css"] = themes_css()
    for name in ("site.css", "site.js", "theme.js", "analytics.js"):
        files[f"assets/{name}"] = (SRC / "assets" / name).read_text(encoding="utf-8")
    icons: dict[str, bytes] = {f"assets/{n}": (SRC / "assets" / n).read_bytes() for n in ICONS}
    if made is not None:
        made.update(icons)
        made.update(files)
        made.update(pictures)
        made.update(printed)   # the PDFs are part of the site too (D799)
    if write:
        if SITE.is_dir():   # the last build, and the release folders from before Release 17 (D1113), all made again
            shutil.rmtree(SITE)
        (OUT / "assets").mkdir(parents=True)
        for name, text in files.items():
            (OUT / name).parent.mkdir(parents=True, exist_ok=True)
            (OUT / name).write_text(text, encoding="utf-8")
        for name in ("site.css", "site.js", "theme.js", "analytics.js"):
            shutil.copyfile(SRC / "assets" / name, OUT / "assets" / name)
        (OUT / "assets" / "search-index.js").write_text(search_index(pages), encoding="utf-8")
        for name, data in icons.items():   # EA Explorer's mark: the tab's icon and the header's (D1114)
            (OUT / name).write_bytes(data)
        for name, data in pictures.items():
            (OUT / name).parent.mkdir(parents=True, exist_ok=True)
            (OUT / name).write_bytes(data)
        for name, data in printed.items():   # the printed guides, from documents/ (D785)
            (OUT / name).parent.mkdir(parents=True, exist_ok=True)
            (OUT / name).write_bytes(data)
        SHOTS.mkdir(parents=True, exist_ok=True)
        (SHOTS / "screens.json").write_text(screens_list(pages), encoding="utf-8")
        (OUT / "README.txt").write_text(
            "The EA Explorer website, made by tools/build_website.py from docs/site, docs/guides and releases.\n"
            "Do not edit these files: change the Markdown and build again.\n"
            "To publish it anywhere (GitHub Pages, a web server, a file share), copy this whole folder.\n"
            f"It describes EA Explorer {version()} (every page's footer says so); its addresses carry no release (D1113).\n"
            "Inside EA Explorer it is at /site/.\n", encoding="utf-8")
        (SITE / "404.html").write_text(moved_page(), encoding="utf-8")
        (SITE / "sitemap.xml").write_text(sitemap(pages), encoding="utf-8")
        for proof in listed(SRC, "google*.html"):   # Google Search Console's own file proving the site is yours
            shutil.copyfile(proof, SITE / proof.name)
        data = GV.load()   # each Guide page's version, kept for the next build (R15.1)
        data["site-guides"] = {p.out[len("guides/"):-len(".html")]: p.edition for p in pages if p.edition}
        GV.save(data)
    return problems


def main(argv: list[str]) -> int:
    """python tools/build_website.py [--check]."""
    problems = build(write="--check" not in argv)
    for p in problems:
        print(f"  {p}")
    print("The website: " + (f"{len(problems)} problem(s)" if problems else f"built in {OUT.relative_to(ROOT)}"
                             if "--check" not in argv else "no problems"))
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
