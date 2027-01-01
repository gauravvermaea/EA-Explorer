"""D1169: the website plays the published videos in its own pages and has the application's themes (owner, 13 Dec 2026,
10:44 to 10:49: "link videos in its own embeded player so that people do not have to goto youtube"; "put all the
related videos with the books"; "download link for pdf's need to also have link to open players"; "Have the story
video on home page and 2 minute exporer on home page too"; "videos for roels etc, features etc ... embed them in the
right pages"; "the final site content should be static"; "give the site themes drowpdown like the platform")."""
from __future__ import annotations

import importlib.util
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

REPO = Path(__file__).resolve().parents[3]


def _load(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, REPO / file)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


W = _load("build_website_d1169", "tools/build_website.py")
S = W.SV


def _xlsx(path: Path, sheets: dict[str, list[list[str]]]) -> None:
    """A small workbook as Excel writes one: shared strings, a sheet file for each sheet."""
    strings: list[str] = []

    def sid(t: str) -> int:
        if t not in strings:
            strings.append(t)
        return strings.index(t)
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    rns = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
    with zipfile.ZipFile(path, "w") as z:
        books, rels = [], []
        for n, (name, rows) in enumerate(sheets.items(), 1):
            xml = []
            for r, row in enumerate(rows, 1):
                cells = "".join(f'<c r="{chr(65 + c)}{r}" t="s"><v>{sid(v)}</v></c>' for c, v in enumerate(row) if v)
                xml.append(f'<row r="{r}">{cells}</row>')
            z.writestr(f"xl/worksheets/sheet{n}.xml", f'<worksheet {ns}><sheetData>{"".join(xml)}</sheetData></worksheet>')
            books.append(f'<sheet name="{name}" sheetId="{n}" r:id="rId{n}"/>')
            rels.append(f'<Relationship Id="rId{n}" Target="worksheets/sheet{n}.xml" '
                        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet"/>')
        z.writestr("xl/workbook.xml", f'<workbook {ns} {rns}><sheets>{"".join(books)}</sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels",
                   f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{"".join(rels)}</Relationships>')
        sst = "".join(f"<si><t>{escape(s)}</t></si>" for s in strings)
        z.writestr("xl/sharedStrings.xml", f'<sst {ns}>{sst}</sst>')


SHEETS = {
    "Guide": [["Folder note"], [], ["#", "File name", "URL", "Title", "Description", "Guide(s)", "Note"],
              ["1", "0001 - Overview.mp4", "https://www.youtube.com/watch?v=Eqw8RxFJjWI", "Overview | EA Explorer guide", "", "01-overview"],
              ["2", "0024_Security.mp4", "https://youtu.be/ks4I0pnZHEU", "Security | EA Explorer guide", "", "24-security, 26-security-and-performance-testing"],
              ["3", "bible-1-3.mp4", "https://youtu.be/AAAAAAAAAAA", "Bible 1 to 3", "", "30-architects-bible-1-project, 31-architects-bible-2-model"],
              ["4", "bible-4.mp4", "https://youtu.be/BBBBBBBBBBB", "Bible 4", "", "33-architects-bible-4-worked-examples"],
              ["5", "not-yet.mp4", "", "Not published", "", "27-project-types"]],
    "How DO I": [["note"], [], ["#", "File name", "URL", "Title", "Description"],
                 ["s", "accept-a-delivery.mp4", "https://www.youtube.com/watch?v=1Cq2hZfWKFc", "How do I accept a delivery | EA Explorer"],
                 ["2", "accept-a-pairing.mp4", "", ""]],
    "EA Explorer at work": [["note"], [], ["#", "File name", "Title", "URL", "Description"],
                            ["1", "01-introduction.mp4", "EA Explorer in two minutes | EA Explorer", "https://youtu.be/LA_mnN-Repo"],
                            ["2", "02-a-day-at-protea-insurance.mp4", "A day at Protea Insurance", "https://youtu.be/lDXknCLnQe4"],
                            ["", "", "Northwind Insurance modernises claims", "https://www.youtube.com/watch?v=y3nf3lEmX08"]],
    "Overview Videos": [[], ["", "EA Explorer Runs the ADM", "https://www.youtube.com/watch?v=71H3ZmHYJQw&list=PLY05zrsGBV7A&index=3"]],
}


def test_the_workbook_is_read_with_pythons_own_library(tmp_path):
    f = tmp_path / "videos.xlsx"
    _xlsx(f, SHEETS)
    got = S.from_workbook(S.read_workbook(f))
    assert got["videos"] == {"accept-a-delivery": "https://www.youtube.com/watch?v=1Cq2hZfWKFc"}      # only published
    assert got["named"]["01-introduction"]["title"] == "EA Explorer in two minutes"                     # channel ending off
    assert got["named"]["the-story"]["id"] == "y3nf3lEmX08"
    assert got["named"]["EA Explorer Runs the ADM"]["url"] == "https://www.youtube.com/watch?v=71H3ZmHYJQw"   # list dropped
    assert [s["title"] for s in got["sections"]] == ["The Story", "Overview", "EA Explorer at work"]
    assert "27-project-types" not in got["guides"]                                                       # not published yet
    assert [v["id"] for v in got["guides"]["24-security"]] == [v["id"] for v in got["guides"]["26-security-and-performance-testing"]]


def test_the_architects_bible_shows_every_part_s_video_in_all_its_parts(tmp_path):
    """Owner, 10:46: "put all the related videos with the books. This can have both the videos in all 4 places"."""
    f = tmp_path / "videos.xlsx"
    _xlsx(f, SHEETS)
    g = S.from_workbook(S.read_workbook(f))["guides"]
    for part in ("30-architects-bible-1-project", "31-architects-bible-2-model", "33-architects-bible-4-worked-examples"):
        assert [v["id"] for v in g[part]] == ["AAAAAAAAAAA", "BBBBBBBBBBB"], part


def test_youtube_ids_from_every_kind_of_address():
    assert S.youtube_id("https://youtu.be/2duhLSXwums") == "2duhLSXwums"
    assert S.youtube_id("https://www.youtube.com/watch?v=gUqfAguGALg&list=PL&index=2&t=19s") == "gUqfAguGALg"
    assert S.youtube_id("https://www.youtube-nocookie.com/embed/Eqw8RxFJjWI?autoplay=1") == "Eqw8RxFJjWI"
    assert S.youtube_id("https://www.youtube.com/@ea-explorer-os") == "" and S.youtube_id("") == ""


def test_the_site_is_static_the_workbook_only_a_source(tmp_path, monkeypatch):
    """Owner, 10:49: "The final site content should be static": the workbook is read when the site is made, into
    docs/site/videos.json (committed); no page reads it, and a build without it makes the same site."""
    f, out = tmp_path / "videos.xlsx", tmp_path / "videos.json"
    _xlsx(f, SHEETS)
    out.write_text(json.dumps({"videos": {}, "playlists": {"P": "https://www.youtube.com/playlist?list=PL1"}}), encoding="utf-8")
    assert "published video(s) read" in S.refresh(f, out)
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["playlists"] == {"P": "https://www.youtube.com/playlist?list=PL1"} and "accept-a-delivery" in data["videos"]
    assert S.refresh(f, out) == ""                                     # nothing changed: the file is left alone
    assert S.refresh(tmp_path / "none.xlsx", out) == ""                # no workbook: the committed file is used
    bad = tmp_path / "bad.xlsx"
    bad.write_bytes(b"not a zip")
    assert "keeps the ones it had" in S.refresh(bad, out) and json.loads(out.read_text(encoding="utf-8")) == data
    for asset in ("site.js", "theme.js"):
        text = (REPO / "docs/site/assets" / asset).read_text(encoding="utf-8")
        assert ".xlsx" not in text and "videos.json" not in text


def _with(tmp_path, monkeypatch, sheets=SHEETS):
    f, out = tmp_path / "videos.xlsx", tmp_path / "videos.json"
    _xlsx(f, sheets)
    S.refresh(f, out)
    monkeypatch.setattr(W, "VIDEOS", out)


def test_a_player_fetches_nothing_until_it_is_pressed(tmp_path, monkeypatch):
    _with(tmp_path, monkeypatch)
    got = W._video_html(W.Page("how-do-i/accept-a-delivery.html", "Accept a delivery", "Body", "how-do-i/index.html"))
    assert 'class="video-player" data-video="1Cq2hZfWKFc"' in got and '<button type="button" class="play"' in got
    assert "<iframe" not in got and "youtube-nocookie" not in got and "<img" not in got      # nothing loaded before play
    assert 'href="https://www.youtube.com/watch?v=1Cq2hZfWKFc" target="_blank" rel="noopener">Watch the video on YouTube' in got
    js = (REPO / "docs/site/assets/site.js").read_text(encoding="utf-8")
    assert "https://www.youtube-nocookie.com/embed/" in js and "inApp" not in js          # played here, in the app too
    assert 'location.protocol === "file:"' in js and "showModal" in js


def test_the_front_door_lets_only_the_website_and_the_deploy_page_show_youtubes_player():
    """Owner, 10:58: "Both locally hosted and the one in github.io"; "Videos will always live on youtube and we embed
    them": /site/ inside EA Explorer may frame youtube-nocookie.com; the screens still frame nothing from outside."""
    conf = (REPO / "deploy/proxy/templates/default.conf.template").read_text(encoding="utf-8")
    site = conf.split("    location ~ ^/(site|deploy)/ {", 1)[1].split("\n    }\n", 1)[0]
    assert "frame-src 'self' blob: https://www.youtube-nocookie.com;" in site and "proxy_pass $upstream;" in site
    assert "frame-ancestors 'self'" in site and "script-src 'self' 'sha256-" in site and "X-Frame-Options SAMEORIGIN" in site
    screens = conf.split("    location ~ ^/(site|deploy)/ {", 1)[0].rsplit("    location / {", 1)[1]
    csp = [line for line in screens.splitlines() if "add_header ${EAX_CSP_HEADER}" in line]
    assert len(csp) == 1 and "frame-src 'self' blob:;" in csp[0] and "youtube" not in csp[0]
    assert conf.count("youtube-nocookie.com") == 1


def test_the_home_page_the_roles_and_the_concepts_play_their_videos(tmp_path, monkeypatch):
    _with(tmp_path, monkeypatch)
    places = S.places()
    assert places["index.html"] == ["01-introduction", "the-story", "the-demo", "the-lab"]   # 10:46: the film and the Story; the Lab's (15 Dec); the 30-minute demo after Northwind (28 Dec, D1332)
    for page in ("features.html", "roles/index.html", "concepts/the-adm.html", *(f"roles/{c}.html" for c, _n, _l in W.ROLES)):
        assert places.get(page), page
    home = W._video_html(W.Page("index.html", "EA Explorer", "", "index.html"))
    assert home.count('class="video-player"') == 4 and "y3nf3lEmX08" in home and "LA_mnN-Repo" in home
    assert home.index("y3nf3lEmX08") < home.index("N18JiQhTgUY") < home.index("lZHBs1GXwKI")   # the demo after Northwind (D1332)
    assert "lZHBs1GXwKI" in home                                              # the Lab's video (owner, 15 Dec 2026, 09:18)
    # concepts/models.html shows the Architect's Bible, Part 2 (D1187: the guide videos of 14 Dec 2026 placed): every part
    # of the book plays the whole set
    models = W._video_html(W.Page("concepts/models.html", "Models", "", "concepts/index.html"))
    assert "Bible 1 to 3" in models and "Bible 4" in models


def test_every_place_names_a_video_of_the_workbook_or_a_printed_guide():
    """Owner, 11:12: videos on the concepts, guides, reports, integrate, platform and install pages too; a page names a
    video, or guide:<id> for a printed guide's (shown once that guide's video is out)."""
    data = json.loads((REPO / "docs/site/video-places.json").read_text(encoding="utf-8"))
    named = set(json.loads((REPO / "docs/site/videos.json").read_text(encoding="utf-8")).get("named", {}))
    named.add(W.LAB_VIDEO_KEY)                       # the Lab's video, kept in the builder (owner, 15 Dec 2026, 09:18)
    named.add(W.DEMO_VIDEO_KEY)                      # the 30-minute demo, kept in the builder too (28 Dec 2026, D1332)
    ids = {g["id"] for g in json.loads((REPO / "docs/manuals/manuals.json").read_text(encoding="utf-8"))["manuals"]}
    for page, names in data["pages"].items():
        assert (page.endswith(".html") or page.endswith("/*")) and names, page
        for n in names:
            ok = n[6:] in ids if n.startswith("guide:") else n in named
            assert ok, f"{page}: {n} is not a published video nor a printed guide (a typo, or not out yet)"
    for page in ("concepts/index.html", "guides/index.html", "reports/index.html", "integrate/index.html",
                 "platform/index.html", "install/index.html", "install/upgrades.html"):
        assert page in data["pages"], page


def test_a_page_shows_a_printed_guides_videos_once(tmp_path, monkeypatch):
    _with(tmp_path, monkeypatch)
    places = tmp_path / "places.json"
    places.write_text(json.dumps({"pages": {"install/index.html": ["guide:24-security", "guide:26-security-and-performance-testing",
                                                                    "guide:27-project-types", "the-story"]}}), encoding="utf-8")
    monkeypatch.setattr(S, "PLACES", places)
    monkeypatch.setattr(S, "places", lambda path=places: json.loads(path.read_text(encoding="utf-8"))["pages"])
    got = W._video_html(W.Page("install/index.html", "Install and run", "", "install/index.html"))
    assert got.count('data-video="ks4I0pnZHEU"') == 1 and "y3nf3lEmX08" in got     # the same video once; not out: none


def test_the_printed_guides_and_the_questions_have_watch_buttons(tmp_path, monkeypatch):
    """Owner, 10:46: "download link for pdf's need to also have link to open players"."""
    _with(tmp_path, monkeypatch)
    page = W.printed_guides_page()
    assert '<button type="button" class="watch" data-video="Eqw8RxFJjWI"' in page.extra_html
    assert "Watch video 1 of 2" not in page.extra_html or page.extra_html.count('class="watch"') >= 2
    one = W._watch_buttons([{"title": "A", "url": "https://youtu.be/AAAAAAAAAAA"}])
    two_same = W._watch_buttons([{"title": "A", "url": "https://youtu.be/AAAAAAAAAAA"},
                                 {"title": "A", "url": "https://youtu.be/BBBBBBBBBBB"}])
    assert "▶ Watch the video<" in one and "Watch video 1 of 2" in two_same and "Watch video 2 of 2" in two_same
    q = W._question(W.Page("how-do-i/accept-a-delivery.html", "Accept a delivery", "## Steps\n\n1. Open it\n",
                           "how-do-i/index.html", "s"), "faq.html", [], "https://www.youtube.com/watch?v=1Cq2hZfWKFc")
    assert 'class="watch" data-video="1Cq2hZfWKFc"' in q
    assert '<a href="https://www.youtube.com/watch?v=1Cq2hZfWKFc" target="_blank" rel="noopener">Watch the video' in q


def test_the_videos_page_has_five_sections_that_stay_easy_to_use(tmp_path, monkeypatch):
    """Owner, 11:08: "as the videos will increase this will be unmabnageble": 1. the two-minute film and the Story,
    2. Overview and 3. EA Explorer at work four to a row, 4. Guides and 5. How do I taking you to their pages."""
    _with(tmp_path, monkeypatch)
    pages = [W.Page("how-do-i/accept-a-delivery.html", "Accept a delivery", "", "how-do-i/index.html")]
    got = W._video_html(W.Page("videos.html", "Videos", "", "videos.html"), pages)
    heads = re.findall(r'<h2 id="([^"]+)">', got)
    assert heads == ["start-here", "overview", "ea-explorer-at-work", "guides", "how-do-i"]
    start = got.split('id="overview"')[0]
    assert start.count('class="video-player"') == 3 and "N18JiQhTgUY" in start and "LA_mnN-Repo" in start and "y3nf3lEmX08" in start
    assert "lZHBs1GXwKI" not in start and "lZHBs1GXwKI" in got.split('id="overview"')[1].split('id="ea-explorer-at-work"')[0]
    # three in one line, the Lab's video first in Overview (owner, 28 Dec 2026, 18:37: "Same for vidoes tab too")
    work = got.split('id="ea-explorer-at-work"')[1].split('id="guides"')[0]
    assert 'class="video-grid four"' in work and "LA_mnN-Repo" not in work                  # the two-minute film once
    assert got.count('<details class="videos fold">') == 2 and "<summary><h2" in got          # 11:12, 11:20: closed at first
    assert 'class="video-grid four"' in got.split('id="overview"')[1].split('id="ea-explorer-at-work"')[0]
    after = got.split('id="guides"')[1]
    assert 'class="video-player"' not in after                                                # links, not players
    assert 'href="printed-guides/index.html"' in after and 'href="how-do-i/index.html"' in after
    assert 'href="how-do-i/accept-a-delivery.html"' not in after and "video-links" not in after   # 17:37: no list
    assert "grid-template-columns: repeat(4," in (REPO / "docs/site/assets/site.css").read_text(encoding="utf-8")


def test_the_themes_are_the_applications_own():
    """Owner, 10:49: "give the site themes drowpdown like the platform"."""
    branding = (REPO / "services/api/eax/branding.py").read_text(encoding="utf-8")
    for slug, name in W.THEME_NAMES.items():
        assert (W.THEMES_DIR / f"{slug}.css").is_file(), slug
        assert f'"{slug}": "{name}"' in branding or (name == slug.capitalize() and f'"{slug}"' in branding), slug
    assert {p.stem for p in W.THEMES_DIR.glob("*.css")} == set(W.THEME_NAMES)
    css = W.themes_css()
    assert css.count("html[data-theme=") >= len(W.THEME_NAMES)
    assert 'html[data-theme="dark"] {' in css and "color-scheme: dark" in css.split('html[data-theme="dark"] {', 1)[1].split("}")[0]
    pick = W._theme_pick()
    assert '<option value="">Your computer\'s</option>' in pick and pick.count("<option") == len(W.THEME_NAMES) + 1
    head = W.render(W.Page("index.html", "EA Explorer", "", "index.html"), [], {})
    # each with its checksum when it is one of docs/site/assets, so a browser never keeps an old copy (D1385)
    assert re.search(r'<link rel="stylesheet" href="assets/themes\.css(\?v=\w+)?">', head)
    assert re.search(r'<script src="assets/theme\.js(\?v=\w+)?"></script>', head)
    assert head.index("assets/theme.js") < head.index("<body")                     # chosen before the page is drawn
    js = (REPO / "docs/site/assets/theme.js").read_text(encoding="utf-8")
    assert "localStorage" in js and "try" in js and re.search(r"\^\[a-z0-9-\]\{1,40\}\$", js)


def _site_cli(monkeypatch, running: bool, proxy_has_it: bool):
    sys.path.insert(0, str(REPO))
    from eaxcli import site_cli
    calls = []

    def out(args):
        if args[:2] == ["ps", "-q"]:
            return ["abc123"] if running else []
        if args[:1] == ["exec"]:
            return ["/etc/nginx/conf.d/default.conf"] if proxy_has_it else []
        return []
    monkeypatch.setattr(site_cli, "compose_out", out)
    monkeypatch.setattr(site_cli, "compose", lambda args, **k: calls.append(args) or 0)
    return site_cli, calls


def test_a_site_build_reaches_the_running_ea_explorer_too(monkeypatch):
    """Owner, 11:01: "I will do a site build publish it and expect it to be available on github.io and local site":
    the pages are copied into the running web container (no rebuild), and the front door started again only once."""
    cli, calls = _site_cli(monkeypatch, running=True, proxy_has_it=False)
    said = cli.refresh_running()
    assert calls[0] == ["cp", "services/web/public/site/.", "web:/usr/share/nginx/html/site"]
    assert calls[1] == ["cp", "services/web/public/deploy/.", "web:/usr/share/nginx/html/deploy"]
    assert ["restart", "proxy"] in calls and "no rebuild needed" in said
    cli, calls = _site_cli(monkeypatch, running=True, proxy_has_it=True)
    cli.refresh_running()
    assert ["restart", "proxy"] not in calls and len(calls) == 2               # once only: it has the change already
    cli, calls = _site_cli(monkeypatch, running=False, proxy_has_it=False)
    assert "not running" in cli.refresh_running() and calls == []
    src = (REPO / "eaxcli/site_cli.py").read_text(encoding="utf-8")
    assert src.count("say(refresh_running())") == 2                             # after build, and after pdfs
    assert "if deploy_page():" in src                                           # the deploy page made again too

    def no_install(args):
        raise cli.Failure("No work/eaexplorer.env yet")
    monkeypatch.setattr(cli, "compose_out", no_install)
    assert "No EA Explorer installation here" in cli.refresh_running()        # a build on GitHub or a bare clone


def test_the_deploy_page_has_the_themes_and_its_videos():
    """Owner, 11:02: "I hope this will have them on all the sites both for core and deploy sites"."""
    D = _load("deploy_repo_d1169", "tools/deploy_repo.py")
    page = (REPO / "deploy/repo/index.html").read_text(encoding="utf-8")
    for mark in ("/*{{THEMES_CSS}}*/", "/*{{THEMES}}*/[]", "/*{{VIDEOS}}*/[]", 'id="theme-pick"', 'id="watch"', '"eax-site-theme"',
                 "https://www.youtube-nocookie.com/embed/"):
        assert mark in page, mark
    filled = D.fill_page(page, "1.2.3")
    assert "{{THEMES" not in filled and "{{VIDEOS}}" not in filled
    assert filled.count("html[data-theme=") >= len(W.THEME_NAMES) and "--muted:" in filled
    assert D.fill_page("plain {{VERSION}}", "1.2.3") == "plain 1.2.3"            # a page without them: as before
    vids = json.loads(D.deploy_videos_json())
    assert all(re.fullmatch(r"[A-Za-z0-9_-]{11}", v["id"]) and v["title"] for v in vids)
    assert [x[1] for x in D.DEPLOY_VIDEOS][-2:] == ["15-eax-commands", "16-jenkins"]   # the command line's and Jenkins' (D1192)
    copy = D.web_copy("1.2.3", "[]")
    js = copy["services/web/public/deploy/deploy.js"].decode("utf-8")
    assert "const THEMES = [[" in js and "<script>" not in copy["services/web/public/deploy/index.html"].decode("utf-8")


def test_concept_and_guide_pages_list_their_how_do_i_tasks():
    """Owner, 11:20: "these pages should cross reference the How Do I"; "Guides where needed should link to How do i"."""
    pages = [W.Page("concepts/backups-and-recovery.html", "Backups and recovery", "Read [[back-up-now]].", "concepts/index.html",
                    group="Backups and recovery"),
             W.Page("how-do-i/back-up-now.html", "Back up now", "", "how-do-i/index.html", group="Backups and recovery"),
             W.Page("how-do-i/check-a-backup-restores.html", "Check a backup restores", "", "how-do-i/index.html", "s",
                    group="Backups and recovery"),
             W.Page("how-do-i/tag-a-model.html", "Tag a model", "", "how-do-i/index.html", group="Versions and merging")]
    got = W._related_tasks(pages[0], pages)
    assert 'href="../how-do-i/check-a-backup-restores.html">Check a backup restores</a>' in got
    assert "back-up-now.html" not in got and "tag-a-model" not in got                 # linked already; another topic
    assert 'href="../how-do-i/index.html">Every How do I task' in got
    assert W._related_tasks(W.Page("concepts/index.html", "Concepts", "", "concepts/index.html", group="x"), pages) == ""
    assert W._related_tasks(W.Page("roles/user.html", "Architects", "", "roles/index.html", group="Backups and recovery"), pages) == ""


def test_questions_and_how_do_i_point_to_each_other():
    src = (REPO / "tools/build_website.py").read_text(encoding="utf-8")
    assert '<a href="how-do-i/index.html">see them as tiles by role on' in src and '<a href="../faq.html">Questions</a>' in src


def test_three_or_four_videos_sit_in_one_line_and_a_folder_shares_its_videos(tmp_path, monkeypatch):
    """Owner, 11:20: "Integrate page can have 3 videos in one line ... Platform can have 4 videos in one line"."""
    v = [{"title": f"V{n}", "url": f"https://youtu.be/{chr(65 + n) * 11}"} for n in range(5)]
    assert 'class="video-grid three"' in W._grid(v[:3]) and 'class="video-grid four"' in W._grid(v[:4])
    assert 'class="video-grid four"' in W._grid(v) and 'class="video-grid"' in W._grid(v[:2])
    _with(tmp_path, monkeypatch)
    places = tmp_path / "places.json"
    places.write_text(json.dumps({"pages": {"integrate/*": ["the-story"], "integrate/rest-api.html": ["01-introduction"]}}),
                      encoding="utf-8")
    monkeypatch.setattr(S, "places", lambda path=places: json.loads(path.read_text(encoding="utf-8"))["pages"])
    got = W._place_videos("integrate/rest-api.html")
    assert [x["id"] for x in got] == ["LA_mnN-Repo", "y3nf3lEmX08"]                   # its own first, then the folder's
    assert W._place_videos("integrate/index.html") == []                                # the index page: only its own
