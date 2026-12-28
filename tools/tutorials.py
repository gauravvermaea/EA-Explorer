"""The tutorials on the EA Explorer website (D1127): written in their own repository, shown on this one's website.

The owner, 8 Dec 2026, 20:11: "Build it on main website with content on tutorial website. This way when someone
downloads the repo everything doesnt come". The tutorials live in EA-Explorer-Tutorials
(https://github.com/gauravvermaea/EA-Explorer-Tutorials, CC BY 4.0), cloned next to this repository:

    catalogue.json             the paths and their tutorials, in order (15 paths, 88 tutorials, written in 10 phases)
    lessons/<slug>.md          a tutorial's lesson: it is ready when its file is there
    lessons/_finding-your-way.md   what every lesson starts with: how to find a screen, search, get help (owner, 8 Dec
                               2026, 20:19: "Put in start things like how to search how to get to a screen if u cant
                               find etc in each tutorial generic stuff"); lessons are steps to read, not pictures
                               ("where possible dont put images, put steps. I want people to read and figure out")
    files/<id>/                its starting and answer files (Excel and the like), downloaded from GitHub
    workbooks/                 each path's printed workbook (PDF)

tools/build_website.py adds the Tutorials section from it: tutorials/index.html (the paths), tutorials/<path>.html (a
path's tutorials in order; one not yet written is listed, not linked) and tutorials/<slug>.html (a lesson, with its
downloads from the tutorials repository at this release's tag, v<version>). The pages it made are kept in the site as
tutorials/pages.json, so a build where the tutorials repository is not next to this one (the test runner, a fresh clone)
makes the same pages again from them instead of losing the section. Python's own library only.
"""

from __future__ import annotations

import html
import json
import os
import posixpath
import re
import subprocess
from pathlib import Path

REPO_URL = "https://github.com/gauravvermaea/EA-Explorer-Tutorials"
FOLDER_NAME = "EA-Explorer-Tutorials"
SNAPSHOT = "tutorials/pages.json"      # the pages made, kept in the site
INDEX = "tutorials/index.html"
WIKI = re.compile(r"\[\[([a-z0-9-]+)(?:\|([^\]]+))?\]\]")
SLUG = re.compile(r"^[a-z]-\d{2}-[a-z0-9-]+$")
ID = re.compile(r"^[A-Z]-\d{2}$")
ADDED = re.compile(r"^\d{4}-\d{2}-\d{2}$")      # a tutorial's "added" date in catalogue.json: used when git has none
# the tutorials the Lab cannot run (Release 19, R19.8, D1171): the Lab is EA Explorer Lite in a codespace, one Super
# Admin and no sign-in, with backups, updates, rotation and the self-test greyed out. A tutorial's "lab" field in
# catalogue.json overrides this: true (it works in the Lab) or the reason it does not.
LAB_NOT = {
    "F-01": "the Lab is already installed for you: read it for when you install EA Explorer yourself",
    "F-02": "the Lab has no sign-in: you are its one Super Admin",
    "S-01": "it installs EA Explorer on your own server",
    "S-02": "it sizes your own installation",
    "S-03": "the Lab has no sign-in, so no other people or roles",
    "S-04": "backups, restores and the recovery drill are not in the Lab",
    "S-05": "updates and rollbacks are not in the Lab",
    "S-06": "the self-test is not in the Lab",
    "S-07": "backups are not in the Lab",
    "X-03": "syncing from another system is not in the Lab",
}
FIELDS = ("out", "title", "body_md", "section", "summary", "roles", "group", "source", "printable", "extra_html")


def folder(root: Path) -> Path | None:
    """The tutorials repository: EAX_TUTORIALS if set, else EA-Explorer-Tutorials next to this repository; None when
    it is not there (it has no catalogue.json)."""
    where = Path(os.environ["EAX_TUTORIALS"]) if os.environ.get("EAX_TUTORIALS") else root.parent / FOLDER_NAME
    return where if (where / "catalogue.json").is_file() else None


def load(where: Path) -> dict:
    """The tutorials' catalogue (catalogue.json) of a tutorials folder, or None when it is not there."""
    return json.loads((where / "catalogue.json").read_text(encoding="utf-8"))


def front_matter(text: str) -> tuple[dict, str]:
    """A lesson's front matter (title, summary, id) and the Markdown under it."""
    text = text.replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---", 4)
    if end < 0:
        return {}, text
    meta = {}
    for line in text[4:end].split("\n"):
        key, sep, value = line.partition(":")
        if sep and key.strip():
            meta[key.strip()] = value.strip()
    return meta, text[end + 4:].lstrip("\n")


def lesson(where: Path, t: dict) -> tuple[dict, str] | None:
    """One lesson's Markdown, its front matter taken off, or None when the lesson file is not there."""
    p = where / "lessons" / f"{t['slug']}.md"
    return front_matter(p.read_text(encoding="utf-8")) if p.is_file() else None


def check(cat: dict, where: Path, roles: set[str]) -> list[str]:
    """What is wrong with the catalogue and the lessons written so far."""
    problems: list[str] = []
    paths = {p["id"]: p for p in cat.get("paths", [])}
    if not paths:
        problems.append("tutorials: catalogue.json lists no path")
    for p in paths.values():
        for r in p.get("roles", []):
            if r not in roles:
                problems.append(f"tutorials: path {p['id']} names no role called {r}")
        if not any(t["path"] == p["id"] for t in cat.get("tutorials", [])):
            problems.append(f"tutorials: path {p['id']} has no tutorial")
    seen_id, seen_slug = set(), set()
    for t in cat.get("tutorials", []):
        tid = t.get("id", "")
        if not ID.match(tid) or tid in seen_id:
            problems.append(f"tutorials: {tid or '(no id)'}: an id is a letter and two digits, used once")
        if not SLUG.match(t.get("slug", "")) or t.get("slug") in seen_slug or not t["slug"].startswith(tid.lower()):
            problems.append(f"tutorials: {tid}: its slug starts with its id and is used once: {t.get('slug')}")
        seen_id.add(tid)
        seen_slug.add(t.get("slug"))
        if t.get("path") not in paths:
            problems.append(f"tutorials: {tid}: no path called {t.get('path')}")
        if not 1 <= int(t.get("phase", 0)) <= 10:
            problems.append(f"tutorials: {tid}: its phase is 1 to 10")
        if "added" in t and not ADDED.match(str(t["added"])):
            problems.append(f"tutorials: {tid}: its added date is YYYY-MM-DD: {t['added']}")
        got = lesson(where, t)
        if got is None:
            continue
        meta, _md = got
        if meta.get("id") != tid:
            problems.append(f"tutorials: lessons/{t['slug']}.md: its front matter says id: {meta.get('id')}, not {tid}")
        if not meta.get("summary"):
            problems.append(f"tutorials: lessons/{t['slug']}.md: no summary")
        for name in t.get("start", []) + t.get("answers", []):
            if not (where / "files" / tid / name).is_file():
                problems.append(f"tutorials: {tid}: files/{tid}/{name} is missing")
    known = {t["slug"] for t in cat.get("tutorials", [])}
    lessons = where / "lessons"
    for f in sorted(lessons.glob("*.md")) if lessons.is_dir() else []:
        if f.stem not in known and f.name != "README.md" and not f.name.startswith("_"):
            problems.append(f"tutorials: lessons/{f.name} is in no path of catalogue.json")
    return problems


# a screen a lesson names that is not EA Explorer's own (D1148): the lesson's words are that application's
ELSEWHERE = {"Users > Add user": "Keycloak's own administration console"}


def screen_paths(md: str) -> list[str]:
    """The screens a lesson sends the reader to (pure): every bold menu path, **A > B > C**, once, in order."""
    out: list[str] = []
    at = 0
    while (start := md.find("**", at)) >= 0:
        end = md.find("**", start + 2)
        if end < 0:
            break
        inner = md[start + 2:end]
        if " > " in inner and "\n" not in inner and inner not in out:
            out.append(inner)
        at = end + 2
    return out


def web_text(web_src: Path) -> str:
    """The screens' own code (services/web/src), where every menu, tab and button name is written."""
    return "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in sorted(web_src.rglob("*"))
                     if p.suffix in (".js", ".jsx", ".json") and p.is_file())


def named_in(word: str, text: str) -> bool:
    """Whether the screens' code names this exactly, as a label (pure): in quotes, or as a JSX text of its own."""
    return any(form in text for form in (f'"{word}"', f"'{word}'", f"`{word}`", f">{word}<"))


def screen_problems(where: Path, web_src: Path) -> list[str]:
    """Every menu path a lesson names, each of its parts a name the screens' code has (D1148: a lesson
    that names a screen the way it is not called sends the reader nowhere). A path to another application's screen is in ELSEWHERE."""
    text = web_text(web_src)
    problems: list[str] = []
    lessons = where / "lessons"
    for f in sorted(lessons.glob("*.md")) if lessons.is_dir() else []:
        for path in screen_paths(f.read_text(encoding="utf-8")):
            if path in ELSEWHERE:
                continue
            missing = [w for w in (x.strip() for x in path.split(" > ")) if not named_in(w, text)]
            if missing:
                problems.append(f"tutorials: lessons/{f.name}: **{path}**: no screen names {', '.join(missing)}")
    return problems


def lab_fit(t: dict) -> tuple[bool, str]:
    """(whether a tutorial works in the Lab, why not) (pure; R19.8, D1171): its catalogue "lab" field, else LAB_NOT."""
    v = t.get("lab")
    if v is True:
        return True, ""
    if isinstance(v, str) and v.strip():
        return False, v.strip()
    why = LAB_NOT.get(t["id"], "")
    return (not why), why


def lab_note(t: dict) -> str:
    """The line on a lesson's page saying whether it works in the Lab (pure)."""
    ok, why = lab_fit(t)
    if ok:
        return ('<p class="lab-fit ok"><strong>Works in the Lab.</strong> Try it in your browser with nothing to install: '
                '<a href="../lab.html">Launch the Lab</a>.</p>')
    return (f'<p class="lab-fit no"><strong>Needs the full EA Explorer:</strong> {html.escape(why)}. '
            'Install it from <a href="https://gauravvermaea.github.io/EA-Explorer-Deploy/">the deploy page</a>.</p>')


def workbook(where: Path, path_id: str) -> str | None:
    """A path's newest printed workbook in workbooks/ (EA-Explorer-Tutorials-<path>-v<n>.pdf), if printed."""
    found = sorted(where.glob(f"workbooks/EA-Explorer-Tutorials-{path_id}-v*.pdf"),
                   key=lambda f: int(re.search(r"-v(\d+)\.pdf$", f.name).group(1)) if re.search(r"-v(\d+)\.pdf$", f.name) else 0)
    return found[-1].name if found else None


def ref(where: Path, version: str) -> str:
    """Where the downloads point: always main (D1172; owner, 13 Dec 2026, 11:55: "Please ensure pdf and excel etc files
    are proper and not dependent on version"). It was the release's tag (D1130), so a lesson's links changed with
    every release; the tags are still made with each release, for anyone who wants that release's files."""
    return "main"


def _raw(at: str, rel: str) -> str:
    return f"{REPO_URL}/raw/{at}/{rel}"


def _wiki(md: str, titles: dict[str, tuple[str, str]], misses: list[str], where: str) -> str:
    """[[name]] or [[name|words]] as a link to that page of the website (a How do I page, a concept, a guide...)."""
    def one(m: re.Match) -> str:
        hit = titles.get(m.group(1))
        if not hit:
            misses.append(f"tutorials: {where}: [[{m.group(1)}]] names no page of the website")
            return m.group(2) or m.group(1)
        folder_name, title = hit
        return f"[{m.group(2) or title}]({posixpath.relpath(f'{folder_name}/{m.group(1)}.html', 'tutorials')})"
    return WIKI.sub(one, md)


def _li_card(href: str, title: str, line: str, when: str = "") -> str:
    return (f'<li><a href="{html.escape(href)}"><strong>{html.escape(title)}</strong>'
            f'<span>{html.escape(line)}</span>{_when(when)}</a></li>')


def updated(where: Path, cat: dict, run=subprocess.run) -> dict[str, str]:
    """When each tutorial was last changed, YYYY-MM-DD (D1324; owner, 28 Dec 2026, 11:43: "can we have a date under each
    card showing when it was last updated"): the newest commit, in the tutorials repository, of its lesson or its files.
    Without git or a commit, the catalogue's "added" date, else none."""
    out: dict[str, str] = {t["id"]: str(t["added"]) for t in cat.get("tutorials", []) if ADDED.match(str(t.get("added", "")))}
    try:
        p = run(["git", "-C", str(where), "log", "--format=@%cs", "--name-only", "--", "lessons", "files"],
                capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return out
    if p.returncode != 0:
        return out
    by_slug = {t["slug"]: t["id"] for t in cat.get("tutorials", [])}
    ids = {t["id"] for t in cat.get("tutorials", [])}
    day, seen = "", {}
    for line in p.stdout.splitlines():                  # newest first: the first date a tutorial is met is its last change
        line = line.strip()
        if line.startswith("@"):
            day = line[1:]
            continue
        parts = line.split("/")
        tid = (by_slug.get(parts[1][:-3]) if len(parts) == 2 and parts[0] == "lessons" and parts[1].endswith(".md")
               else parts[1] if len(parts) >= 3 and parts[0] == "files" and parts[1] in ids else None)
        if tid and ADDED.match(day) and tid not in seen:
            seen[tid] = day
    out.update(seen)
    return out


def _day(iso: str) -> str:
    y, m, d = iso.split("-")
    return f"{int(d)} {('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec').split()[int(m) - 1]} {y}"


def _when(iso: str, words: str = "Last updated") -> str:
    return f'<small class="updated">{words} {_day(iso)}</small>' if iso else ""


def made_pages(where: Path, version: str, titles: dict[str, tuple[str, str]], roles: set[str]) -> tuple[list[dict], list[str]]:
    """The Tutorials section's pages (as the fields of tools/build_website.py's Page) and what is wrong."""
    cat = load(where)
    problems = check(cat, where, roles)
    at = ref(where, version)
    paths = cat["paths"]
    by_path = {p["id"]: [t for t in cat["tutorials"] if t["path"] == p["id"]] for p in paths}
    ready = {t["id"]: lesson(where, t) for t in cat["tutorials"]}
    ready = {k: v for k, v in ready.items() if v is not None}
    total, done = len(cat["tutorials"]), len(ready)
    in_lab = sum(lab_fit(t)[0] for t in cat["tutorials"])
    dates = updated(where, cat)
    common = where / "lessons" / "_finding-your-way.md"
    start = ""
    if common.is_file():   # its title as the section's heading, then its words (D1127)
        meta, words = front_matter(common.read_text(encoding="utf-8"))
        start = (f"## {meta['title']}\n\n" if meta.get("title") else "") + words.strip() + "\n\n"
    pages: list[dict] = []
    cards = "".join(_li_card(f"{p['id']}.html", f"{p['letter']}  {p['title']}",
                             f"{p['for']}. {sum(t['id'] in ready for t in by_path[p['id']])} of "
                             f"{len(by_path[p['id']])} tutorials ready.",
                             max((dates.get(t["id"], "") for t in by_path[p["id"]] if t["id"] in ready), default=""))
                    for p in paths)
    intro = (f"Learn EA Explorer by doing it, on the Protea Insurance sample data: {len(paths)} paths and {total} "
             f"tutorials, {done} of them ready. Each tutorial is a lesson to read and follow in EA Explorer, with its "
             "starting files to load from Excel and its answers to check your work against; each path has a printed "
             "workbook. Start with Foundation.\n\n"
             f"{in_lab} of the {total} tutorials work in [the Lab](../lab.html): EA Explorer in your browser, with nothing "
             "to install. The others need the full EA Explorer, and say so.\n\n"
             f"The lessons and their files are kept in their own repository, [EA-Explorer-Tutorials]({REPO_URL}) "
             "(free to reuse under CC BY 4.0), so the EA Explorer code does not carry them. The downloads are always "
             "the newest files there.")
    pages.append({"out": INDEX, "title": "Tutorials", "body_md": intro, "section": INDEX,
                  "summary": "Learn EA Explorer by doing it: paths for every role, each tutorial a lesson with its files.",
                  "roles": [], "group": "", "source": "", "printable": False,
                  "extra_html": f'<ul class="cards">{cards}</ul>'})
    for p in paths:
        items = []
        for t in by_path[p["id"]]:
            label = f"{t['id']}  {t['title']}"
            tag = "" if lab_fit(t)[0] else ' <em class="lab-tag">Not in the Lab</em>'
            if t["id"] in ready:
                items.append(f'<li><a href="{t["slug"]}.html"><strong>{html.escape(label)}</strong>{tag}'
                             f'<span>{html.escape(ready[t["id"]][0].get("summary", t["produces"]))}</span>'
                             f'{_when(dates.get(t["id"], ""), "Updated")}</a></li>')
            else:
                items.append(f'<li class="planned"><strong>{html.escape(label)}</strong>{tag}'
                             f'<span>{html.escape(t["produces"])}. Being written.</span></li>')
        book = workbook(where, p["id"])
        get = (f'<p class="downloads"><a class="go" href="{html.escape(_raw(at, "workbooks/" + book))}">'
               f'Download the workbook (PDF)</a></p>' if book else "")
        body = (f"**For:** {p['for']}. Work through the tutorials in order: each one starts where the one before it "
                "ends.")
        pages.append({"out": f"tutorials/{p['id']}.html", "title": p["title"], "body_md": body, "section": INDEX,
                      "summary": p["summary"], "roles": list(p.get("roles", [])), "group": "", "source": "",
                      "printable": False, "extra_html": get + f'<ol class="tutorial-list">{"".join(items)}</ol>'})
        written = [t for t in by_path[p["id"]] if t["id"] in ready]
        for i, t in enumerate(written):
            meta, md = ready[t["id"]]
            md = _wiki(start + md, titles, problems, f"lessons/{t['slug']}.md")
            files = [("Starting file", n) for n in t.get("start", [])] + [("Answers", n) for n in t.get("answers", [])]
            rows = "".join(f'<li>{kind}: <a href="{html.escape(_raw(at, f"files/{t["id"]}/{n}"))}">'
                           f'{html.escape(n)}</a></li>' for kind, n in files)
            # the folder only when the lesson has files: one with none has no folder there, and its link was a 404
            # (owner, 13 Dec 2026, 11:55, P-01: "there is no file. Can we fix these links"; D1172)
            box = ('<aside class="tutorial-files"><strong>Files for this tutorial</strong>'
                   + (f"<ul>{rows}</ul>" if rows else "<p>None: it starts from what you already have.</p>")
                   + (f'<p class="quiet small">From <a href="{REPO_URL}/tree/{at}/files/{t["id"]}">'
                      f'EA-Explorer-Tutorials, files/{t["id"]}</a>.</p>' if rows else "") + "</aside>")
            prev = written[i - 1] if i else None
            nxt = written[i + 1] if i + 1 < len(written) else None
            nav = ('<nav class="tutorial-nav">'
                   + (f'<a href="{prev["slug"]}.html">Before: {html.escape(prev["id"] + " " + prev["title"])}</a>' if prev else "")
                   + f'<a href="{p["id"]}.html">All of {html.escape(p["title"])}</a>'
                   + (f'<a href="{nxt["slug"]}.html">Next: {html.escape(nxt["id"] + " " + nxt["title"])}</a>' if nxt else "")
                   + "</nav>")
            pages.append({"out": f"tutorials/{t['slug']}.html", "title": f"{t['id']}  {meta.get('title', t['title'])}",
                          "body_md": md, "section": INDEX, "summary": meta.get("summary", ""),
                          "roles": list(p.get("roles", [])), "group": p["title"], "source": "", "printable": True,
                          "extra_html": lab_note(t) + box + nav})
    return pages, problems


def workbook_specs(where: Path) -> list[dict]:
    """Each path's printed workbook, as tools/build_manuals.py prints a guide: a cover, what it is for, Finding your way,
    then each written lesson in order (owner, 8 Dec 2026: "files ... pdf"; D1127). A path with no lesson yet has none."""
    cat = load(where)
    common = where / "lessons" / "_finding-your-way.md"
    specs = []
    for p in cat["paths"]:
        written = [t for t in cat["tutorials"] if t["path"] == p["id"] and (where / "lessons" / f"{t['slug']}.md").is_file()]
        if not written:
            continue
        chapters = ([{"title": "Finding your way", "sources": [f"page:{common.as_posix()}"]}] if common.is_file() else [])
        chapters += [{"title": f"{t['id']} {t['title']}", "sources": [f"page:{(where / 'lessons' / (t['slug'] + '.md')).as_posix()}"]}
                     for t in written]
        specs.append({"id": f"Tutorials-{p['id']}", "title": f"Tutorials: {p['title']}", "audience": p["for"],
                      "purpose": (f"{p['summary']} Each tutorial is a lesson to follow in EA Explorer on the Protea "
                                  "Insurance sample data; its starting files and answers are in the EA-Explorer-Tutorials "
                                  f"repository ({REPO_URL}), under files/."),
                      "chapters": chapters})
    return specs


def without_repository() -> list[dict]:
    """The section when neither the tutorials repository nor an earlier build of it is there: one page pointing to it."""
    return [{"out": INDEX, "title": "Tutorials", "section": INDEX, "roles": [], "group": "", "source": "",
             "printable": False, "extra_html": "",
             "summary": "Learn EA Explorer by doing it: paths for every role, each tutorial a lesson with its files.",
             "body_md": (f"The tutorials are kept in their own repository, [EA-Explorer-Tutorials]({REPO_URL}). "
                         "Clone it next to EA Explorer's own repository and build the website again to show them here.")}]


def pages(root: Path, site: Path, version: str, titles: dict[str, tuple[str, str]], roles: set[str]) -> tuple[list[dict], list[str]]:
    """The Tutorials section: from the tutorials repository when it is there, else from the pages the last build kept
    (tutorials/pages.json in the site), else one page pointing to the repository."""
    where = folder(root)
    if where is not None:
        return made_pages(where, version, titles, roles)
    kept = site / SNAPSHOT
    if kept.is_file():
        rows = json.loads(kept.read_text(encoding="utf-8"))
        return [{k: r[k] for k in FIELDS if k in r} for r in rows], []
    return without_repository(), []


def snapshot(rows: list[dict]) -> str:
    """tutorials/pages.json: the Tutorials pages as built, so a build without the tutorials repository makes them again."""
    return json.dumps([{k: r[k] for k in FIELDS if k in r} for r in rows], indent=1, ensure_ascii=False) + "\n"
