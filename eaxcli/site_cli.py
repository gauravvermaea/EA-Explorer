"""eax site: the website inside EA Explorer (Release 7.1, D776, D777).

    eax site build                       the website made again from docs/site, docs/guides and releases
    eax site links [--local] [--no-outside]
                                         every link of the published website and deploy page checked (or the website as
                                         built here); a report in work/tests/site-links-<time>.md (D1173)
    eax site check                       the same in memory: what is wrong, nothing written
    eax site shots [--only P,P] [--missing] [--wait-samples MINUTES]
                                         the How do I pages' pictures taken from this installation's own screens,
                                         then the website made again
    eax site pdfs [--only ID,ID] [--all] the printed guides (docs/manuals/manuals.json) as PDFs in documents/, and
                                         the tutorials' workbooks in EA-Explorer-Tutorials/workbooks (D1127);
                                         --tutorials prints the workbooks alone, no guide,
                                         with the pictures shots took (D783); then the website made again, with them.
                                         Only a guide whose content changed is printed, one version up (R15.1);
                                         --all prints every one again. Ends with the git commands, one guide each (D1064)

The pictures are taken in the test runner (Chromium is there), signed in as the first Super Admin; it opens pages, and the
tabs, links, cards and dialogs a page's do: line names, and never saves anything (D781). The PDFs are printed in the same
runner from the repository (tools/build_manuals.py). Neither is part of eax test.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

from .core import EAX, ROOT, Failure, compose, compose_out, say

USAGE = (f"Usage: {EAX} site build|check|shots|pdfs|links [--only PAGE,PAGE] [--missing] [--wait-samples MINUTES] [--all] "
         "[--tutorials]")


def _builder():
    """tools/build_website.py, loaded as a module (Python's own library only). The deploy repository has no website
    builder: from there, said in plain words (owner, 13 Dec 2026, 11:58: eax site build in EA-Explorer-Deploy)."""
    tool = Path(ROOT) / "tools" / "build_website.py"
    if not tool.is_file():
        raise Failure("The website is made from EA Explorer's code repository (EA-Enterpise), not here: this folder has "
                      "no tools/build_website.py. Run eax site build in the code repository's folder.")
    spec = importlib.util.spec_from_file_location("build_website", tool)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["build_website"] = mod   # a dataclass looks its module up here while it is made
    spec.loader.exec_module(mod)
    return mod


def remove_old_copies(root: Path) -> list[str]:
    """The How do I pages that became Guides (18 Nov 2026, D777): the old copy in docs/site/how-do-i is deleted when the
    Guide of the same name is there (the owner, 14:45: "delete old content"). Only those files; returns their names."""
    site = Path(root) / "docs" / "site"
    gone = []
    for guide in sorted((site / "guides").glob("*.md")):
        old = site / "how-do-i" / guide.name
        if old.is_file():
            old.unlink()
            gone.append(old.name)
    return gone


def shots_command(rest: list[str]) -> list[str]:
    """The compose arguments that take the pictures: the test runner with docs/site mounted, its own program."""
    # on Linux as this folder's user, who owns docs/site (D1358)
    from .dev_cli import as_host_user
    site = (Path(ROOT) / "docs" / "site").resolve().as_posix()
    return ["--profile", "test", "run", "--rm", "--no-deps", "-v", f"{site}:/site-src", *as_host_user(), "--entrypoint",
            "python", "testrunner", "-m", "eax.testing.site_shots", *rest]


def pdfs_command(rest: list[str]) -> list[str]:
    """The compose arguments that print the guides: the test runner with the repository mounted at /repo, the PDFs
    written to documents/ (D783, D785)."""
    repo = Path(ROOT).resolve().as_posix()
    return ["--profile", "test", "run", "--rm", "--no-deps", "-v", f"{repo}:/repo", "--entrypoint", "python",
            "testrunner", "/repo/tools/build_manuals.py", "--out", "/repo/documents", *rest]


def workbooks_command(tutorials: Path, rest: list[str]) -> list[str]:
    """The compose arguments that print the tutorials' workbooks (D1127): the tutorials repository mounted at /tutorials,
    the PDFs written to its workbooks/."""
    repo = Path(ROOT).resolve().as_posix()
    return ["--profile", "test", "run", "--rm", "--no-deps", "-v", f"{repo}:/repo", "-v", f"{tutorials.resolve().as_posix()}:/tutorials",
            "-e", "EAX_TUTORIALS=/tutorials", "--entrypoint", "python", "testrunner", "/repo/tools/build_manuals.py",
            "--tutorials", *[a for a in rest if a == "--all"]]


def push_commands(site_version: str) -> list[str]:
    """What to run once each printed guide has been looked at: one guide added, committed and pushed at a time (owner,
    2 Dec 2026, 12:13: "when we push things to git especially the pdf's I want to do them one at a time"; D1064)."""
    spec = importlib.util.spec_from_file_location("guide_versions", Path(ROOT) / "tools" / "guide_versions.py")
    gv = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gv)
    printed = json.loads(gv.PRINTED.read_text(encoding="utf-8")) if gv.PRINTED.is_file() else []
    if not printed:
        return ["No guide was printed: each one's content is as it was (nothing to push)."]
    return ([f"{len(printed)} guide(s) printed. Look at each in documents/, then push them one at a time:"]
            + ["  " + c for c in gv.git_commands(printed, site_version)])


def deploy_page() -> list[str]:
    """EA Explorer's own copy of the deploy page made again (tools/deploy_repo.py), with the videos and themes the
    website has (D1169); what changed."""
    tool = Path(ROOT) / "tools" / "deploy_repo.py"
    if not tool.is_file():
        return []
    spec = importlib.util.spec_from_file_location("deploy_repo", tool)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["deploy_repo"] = mod
    spec.loader.exec_module(mod)
    return mod.write_web()


def refresh_running() -> str:
    """The website just made, in this installation's running EA Explorer too, at /site/ (D1169; owner, 13 Dec 2026, 11:01:
    "I will do a site build publish it and expect it to be available on github.io and local site"): copied into the
    running web container, so no rebuild is needed (its next build has the same pages); and, once, the front door
    started again when it does not yet let the website show YouTube's player. Nothing when EA Explorer is not running."""
    try:
        running = compose_out(["ps", "-q", "web"])
    except Failure:                      # no installation here (no work/eaexplorer.env): the website alone was made
        return "No EA Explorer installation here: the website alone was made."
    if not running:
        return "EA Explorer is not running here: its /site/ shows the new pages from the next eax up."
    compose(["cp", "services/web/public/site/.", "web:/usr/share/nginx/html/site"], quiet=True)
    compose(["cp", "services/web/public/deploy/.", "web:/usr/share/nginx/html/deploy"], quiet=True)
    said = "The new pages are in this installation's EA Explorer too, at /site/ and /deploy/ (no rebuild needed)."
    if compose_out(["ps", "-q", "proxy"]) and not compose_out(
            ["exec", "-T", "proxy", "grep", "-l", "youtube-nocookie", "/etc/nginx/conf.d/default.conf"]):
        compose(["restart", "proxy"], quiet=True)
        said += " The front door was started again, once, so the videos play there too."
    return said


def links(rest: list[str]) -> int:
    """eax site links [--local] [--no-outside]: every link of the website and the deploy page checked (D1173,
    tools/site_links.py); 1 when any is broken."""
    tool = Path(ROOT) / "tools" / "site_links.py"
    if not tool.is_file():
        raise Failure("The website's links are checked from EA Explorer's code repository (EA-Enterpise), not here.")
    spec = importlib.util.spec_from_file_location("site_links", tool)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["site_links"] = mod
    spec.loader.exec_module(mod)
    return mod.main(rest, say=say)


def main(rest: list[str]) -> int:
    """eax site build|check|shots|pdfs|links."""
    what = rest[0] if rest else ""
    if what == "links":
        return links(rest[1:])
    if what not in ("build", "check", "shots", "pdfs"):
        raise Failure(USAGE)
    if what == "pdfs":
        bad = [a for a in rest[1:] if a.startswith("--") and a not in ("--only", "--all", "--tutorials")]
        if bad:
            raise Failure(USAGE)
        only_tutorials = "--tutorials" in rest[1:]   # the tutorials' workbooks alone, no guide (owner, 8 Dec 2026, 20:38)
        tutorials = _builder().TUT.folder(Path(ROOT))
        if only_tutorials and tutorials is None:
            raise Failure("No EA-Explorer-Tutorials repository next to this one: nothing to print for --tutorials.")
        compose(["--profile", "test", "build", "testrunner"])
        if tutorials is not None:   # the tutorials' workbooks first (D1127), so the guides' git commands come last
            say("Printing the tutorials' workbooks in the test runner...")
            compose(workbooks_command(tutorials, rest[1:]))
            say(f"The workbooks are in {tutorials / 'workbooks'}. Push them from there, one at a time: "
                "git add -A -- workbooks/EA-Explorer-Tutorials-<path>*.pdf, then commit and push.")
        if only_tutorials:
            say("Making the website again, with the workbooks...")
            problems = _builder().build(write=True)
            for p in problems:
                say(f"  {p}", "red")
            return 1 if problems else 0
        say("Printing the guides in the test runner (Chromium): a few minutes...")
        compose(pdfs_command(rest[1:]))
        say("The guides are in documents/ (EA-Explorer-<nn>-<name>-v<version>.pdf). Making the website again, with them...")
        builder = _builder()
        problems = builder.build(write=True)
        for p in problems:
            say(f"  {p}", "red")
        for line in push_commands(builder.version()):
            say(line)
        if not problems:
            say(refresh_running())
        return 1 if problems else 0
    if what != "check":
        gone = remove_old_copies(ROOT)
        if gone:
            say(f"Deleted {len(gone)} old How do I page(s) that are now Guides: {', '.join(gone)}")
    shots_failed = False
    if what == "shots":
        bad = [a for a in rest[1:] if a.startswith("--") and a not in ("--only", "--missing", "--width", "--height", "--wait-samples")]
        if bad:
            raise Failure(USAGE)
        say("Building the website first (the list of screens), then the test runner if it changed...")
        _builder().build(write=True)
        compose(["--profile", "test", "build", "testrunner"])
        say("Taking the pictures as the first Super Admin: pages are only opened, nothing is changed.")
        # not every picture taken is the picture taker's own answer, said in its summary, not a broken docker compose
        # (R16.1): no diagnostics, the website made again with the pictures there are, and eax ends with 1
        if compose(shots_command(rest[1:]), no_throw=True) != 0:
            shots_failed = True
            say("Not every picture was taken: the summary above says why (work/tests/site-shots.log). "
                "The website is made again with the pictures there are.", "red")
    builder = _builder()
    if what != "check":     # the full test runs not yet on Releases › Test reports (D1301)
        from . import published_tests
        from .core import WORK
        for kept in published_tests.pick_up(WORK / "tests", Path(ROOT) / "releases" / "tests"):
            say(f"Test report added for the website: releases/tests/{kept.name}")
    problems = builder.build(write=what != "check")
    for p in problems:
        say(f"  {p}", "red")
    if problems or shots_failed:
        return 1
    if what == "check":
        say("The website: no problems.")
        return 0
    say("The website is made in services/web/public/site: commit and push it for github.io.")
    if deploy_page():
        say("The deploy page is made again in services/web/public/deploy; on github.io it changes with the deploy "
            "repository: python tools/deploy_repo.py --to ../EA-Explorer-Deploy, then commit and push there.")
    say(refresh_running())
    return 0
