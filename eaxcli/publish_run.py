"""The full test's last step: its results published on the website, with the build it tested (D1325; owner, 28 Dec
2026, 11:55: "As a part of eax full test add a step to publish the results with build number, details etc. So that
everytime the test is run this is published").

build() is what the run tested, kept in its summary: git's commit count on the branch (the build number, one higher with
every commit), the commit, the branch, and whether the code had changes not committed. publish() then does what
work/publish-now.ps1 did by hand: eax site build (the run onto Releases › Test reports, its page with its build), then a
commit of only the test reports, a commit of only the website's files (a PDF on its own), each pushed. It never pushes
someone's own commits: when the branch was already ahead of GitHub before it began, it commits and says so, and pushes
nothing. EAX_FULL_PUBLISH=0 leaves it out (a test computer with no GitHub sign-in).

What can be abused: what goes to a public website. Only the run's public copy (published_tests.public: figures and step
names, never a log or a password) and the website made from the repository; only the paths named, with git's own sign-in
(no token read or kept), every value as an argument, never through a shell."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from .core import ROOT, say

REPORTS = "releases/tests"
SITE = ("services/web/public/site", "services/web/public/deploy")


def _git(root: Path, run, *args: str, seconds: int = 600):
    return run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=seconds)


def build(root: Path = ROOT, run=subprocess.run) -> dict | None:
    """{"number", "commit", "branch", "changes"} of the code here, or None without git."""
    try:
        commit = _git(root, run, "rev-parse", "HEAD", seconds=60)
        if commit.returncode != 0:
            return None
        count = _git(root, run, "rev-list", "--count", "HEAD", seconds=60)
        branch = _git(root, run, "rev-parse", "--abbrev-ref", "HEAD", seconds=60)
        dirty = _git(root, run, "status", "--porcelain", "--untracked-files=no", seconds=120)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return {"number": int(count.stdout.strip()) if count.returncode == 0 and count.stdout.strip().isdigit() else None,
            "commit": commit.stdout.strip(), "branch": branch.stdout.strip() if branch.returncode == 0 else "",
            "changes": bool(dirty.returncode == 0 and dirty.stdout.strip())}


def _changed(root: Path, run, paths: tuple[str, ...]) -> list[str]:
    p = _git(root, run, "status", "--porcelain", "--untracked-files=all", "--", *paths)
    return [line[3:].strip().strip('"') for line in p.stdout.splitlines() if len(line) > 3] if p.returncode == 0 else []


def _commit(root: Path, run, message: str, files: list[str]) -> bool:
    """Only these files committed (nothing staged before is taken along); False when there was nothing."""
    if not files:
        return False
    _git(root, run, "add", "-A", "--", *files)
    c = _git(root, run, "commit", "-q", "-m", message, "--", *files)
    return c.returncode == 0


def _push(root: Path, run) -> tuple[bool, str]:
    why = "git push failed"
    for _ in range(3):
        p = _git(root, run, "-c", "http.postBuffer=524288000", "push", "-q", seconds=900)
        if p.returncode == 0:
            return True, ""
        last = (p.stderr or p.stdout or "").strip().splitlines()
        why = last[-1] if last else why
    return False, why


def publish(summary: dict, kept: Path | None, root: Path = ROOT, run=subprocess.run, site=None) -> tuple[bool, str]:
    """(done, what happened) for the step "publish the results"."""
    if os.environ.get("EAX_FULL_PUBLISH", "1").strip() == "0":
        return True, "left out (EAX_FULL_PUBLISH=0)"
    if kept is None:
        return True, "nothing to publish: the run has no release number"
    if _git(root, run, "fetch", "-q").returncode != 0:
        return False, "GitHub could not be reached (git fetch): run .\\work\\publish-now.ps1 later"
    ahead = _git(root, run, "rev-list", "--count", "@{u}..HEAD", seconds=60)
    own = int(ahead.stdout.strip() or 0) if ahead.returncode == 0 and ahead.stdout.strip().isdigit() else 0
    if site is None:
        from . import site_cli
        site = site_cli.main
    if site(["build"]) != 0:
        return False, "eax site build found problems (above): nothing published"
    b = summary.get("build") or {}
    label = f"{summary.get('version', '')}" + (f", build {b['number']}" if b.get("number") else "") + (
        f" ({str(b['commit'])[:7]})" if b.get("commit") else "")
    run_name = kept.stem
    commits = 0
    if _commit(root, run, f"Test report {run_name}: {label} (D1325)", _changed(root, run, (REPORTS,))):
        commits += 1
    files = _changed(root, run, SITE)
    pdfs = [f for f in files if f.lower().endswith(".pdf")]
    if _commit(root, run, f"The website with test report {run_name} (D1325)", [f for f in files if f not in pdfs]):
        commits += 1
    for f in pdfs:                                                  # a big file on its own, pushed on its own
        if _commit(root, run, f"The website: {f}", [f]):
            commits += 1
            if not own:
                ok, why = _push(root, run)
                if not ok:
                    return False, f"committed, not pushed ({why}): git push later"
    if not commits:
        return True, f"already on the website: {run_name} ({label})"
    if own:
        return False, (f"committed ({commits}), not pushed: the branch already had {own} commit(s) of yours waiting; "
                       "git push sends them all")
    ok, why = _push(root, run)
    if not ok:
        return False, f"committed ({commits}), not pushed ({why}): git push later"
    say(f"Published: {run_name}, {label}, on Releases › Test reports (github.io shows it in a few minutes)")
    return True, f"{run_name}, {label}: on Releases › Test reports"
