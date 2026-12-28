"""The GitHub release pages made from the release notes (D1322; owner, 28 Dec 2026, 11:08: "the release notes for each
release are not the best please make a script to fix this").

The notes are written in the repository (releases/<version>.md, D513), but GitHub's release pages did not show them: CI's
"gh release create" found a release already made by hand and kept its text (a commit message, or only the words
"releases\\16.0.0.md"), with titles of three kinds ("Relase 14", "Release 17", "EA Explorer 16.0.0") and the wrong one
marked Latest; releases made after 17.0.1 had no page. Each page made here, for every release whose tag is on GitHub:
  the title     EA Explorer <version>
  the text      its notes file, its links made whole (../docs/x.md -> the file on GitHub), then the bugs fixed and the
                features of that release as logged in GitHub (D1302), each with its issue, and a link to them all
  marked        a pre-release for an -rc version; Latest: the newest release that is not a pre-release
A release with no tag on GitHub is listed and left: a tag is made only when a release is published (tools/release.py).
Assets, tags and dates are never changed. Open security work is never named (split(): only what is public already).

    python tools/release_pages.py              each page written to work/release-pages/<version>.md, what would change listed
    python tools/release_pages.py --post       ... and made on GitHub with your gh sign-in
    python tools/release_pages.py --only 19.6.0

What can be abused: text on a public page. It posts only to this repository's origin (or --repo), with your own gh
sign-in (no token read, kept or printed), only text already public in this repository and in its GitHub issues, every
value as an argument or a file, never through a shell."""

from __future__ import annotations

import json
import posixpath
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import github_log as G  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LIST_MAX = 120            # entries named per section; the rest through the link to them all
BODY_LIMIT = 120_000      # GitHub takes 125,000 characters
PAUSE = 2.0


def versions(root: Path = ROOT) -> list[str]:
    """Every release with notes, oldest first."""
    return [r["version"] for r in G.releases(root)]


def whole_links(text: str, repo: str, branch: str = "main") -> str:
    """Links relative to releases/ made whole, for a page that is not in the repository."""
    def fix(m: re.Match) -> str:
        label, target = m.group(1), m.group(2)
        if re.match(r"^(https?:|mailto:|#)", target):
            return m.group(0)
        path, _, anchor = target.partition("#")
        full = posixpath.normpath(posixpath.join("releases", path))
        if full.startswith(".."):
            return m.group(0)
        return f"[{label}](https://github.com/{repo}/blob/{branch}/{full}{'#' + anchor if anchor else ''})"
    return re.sub(r"\[([^\]]*)\]\(([^)\s]+)\)", fix, text)


def body(version: str, notes: str, entries: list, have: dict, repo: str) -> str:
    """A release page's text: the notes (their own first heading is the page's title), then what GitHub logged."""
    lines = notes.splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    text = whole_links("\n".join(lines).strip(), repo)
    mine = [e for e in entries if e.release == version and e.kind in ("bug", "feature") and e.done]
    bugs = [e for e in mine if e.kind == "bug"]
    feats = [e for e in mine if e.kind == "feature"]
    out = [text, "", "---", ""]
    if mine:
        q = f"https://github.com/{repo}/issues?q=milestone%3A%22{version}%22"
        out += [f"## Logged for {version}", "",
                f"{len(bugs)} bug(s) fixed and {len(feats)} feature(s) or change(s), each an issue on GitHub: "
                f"[all of them]({q}).", ""]
        for head, group in (("### Bugs fixed", bugs), ("### New and changed", feats)):
            if not group:
                continue
            out += [head, ""]
            for e in group[:LIST_MAX]:
                n = have.get(e.key, (0, ""))[0]
                out.append(f"- {e.title}" + (f" (#{n})" if n else ""))
            if len(group) > LIST_MAX:
                out.append(f"- and {len(group) - LIST_MAX} more: [all of them]({q})")
            out.append("")
    out.append(f"The notes in the repository: [releases/{version}.md](https://github.com/{repo}/blob/main/releases/{version}.md)")
    s = "\n".join(out).rstrip() + "\n"
    if len(s) > BODY_LIMIT:
        s = s[:BODY_LIMIT - 200].rsplit("\n", 1)[0] + f"\n\n(Shortened for GitHub: the whole notes are in releases/{version}.md.)\n"
    return s


def tags(run=subprocess.run, root: Path = ROOT) -> set[str]:
    """The tags on GitHub (git ls-remote origin): a page is made only for a release whose tag is there."""
    r = run(["git", "-C", str(root), "ls-remote", "--tags", "origin"], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git ls-remote: {(r.stderr or '').strip()[:300]}")
    return {line.split("refs/tags/", 1)[1].removesuffix("^{}") for line in r.stdout.splitlines() if "refs/tags/" in line}


def pages(repo: str, run=subprocess.run) -> dict[str, dict]:
    """The release pages on GitHub already, by tag: their name, and whether a pre-release or Latest."""
    out = G.gh(["release", "list", "--repo", repo, "--limit", "500", "--json", "tagName,name,isPrerelease,isLatest"], run=run)
    return {r["tagName"]: r for r in json.loads(out or "[]")}


def plan(vs: list[str], tagged: set[str], existing: dict) -> tuple[list[tuple[str, str, bool, bool]], list[str]]:
    """(version, "edit" or "create", pre-release, latest) for each release with a tag, and the versions with none."""
    stable = [v for v in vs if f"v{v}" in tagged and "-" not in v]
    newest = max(stable, key=G.version_key) if stable else ""
    todo, untagged = [], []
    for v in vs:
        if f"v{v}" not in tagged:
            untagged.append(v)
            continue
        todo.append((v, "edit" if f"v{v}" in existing else "create", "-" in v, v == newest))
    return todo, untagged


def apply(repo: str, v: str, how: str, pre: bool, latest: bool, notes_file: Path, run=subprocess.run) -> None:
    """One page written on GitHub: edited when it is there, else made for its tag (never a new tag)."""
    args = ["release", how, f"v{v}", "--repo", repo, "--title", f"EA Explorer {v}", "--notes-file", str(notes_file),
            f"--prerelease={'true' if pre else 'false'}", f"--latest={'true' if latest else 'false'}"]
    if how == "create":
        args.insert(3, "--verify-tag")                  # never makes a tag: only a page for one that is there
        args = [a for a in args if not a.startswith("--prerelease=")] + (["--prerelease"] if pre else [])
    G.gh(args, run=run)


def main(argv: list[str], run=subprocess.run, say=print, sleep=time.sleep, root: Path = ROOT) -> int:
    """python tools/release_pages.py [--post] [--only version] [--repo owner/name]: the pages written, then posted."""
    post = "--post" in argv
    only = argv[argv.index("--only") + 1] if "--only" in argv else ""
    repo = argv[argv.index("--repo") + 1] if "--repo" in argv else G.origin_repo(root, run)
    vs = [v for v in versions(root) if not only or v == only]
    entries, _ = G.split(G.everything(root))
    have = G.posted(repo, run)
    tagged, existing = tags(run, root), pages(repo, run)
    todo, untagged = plan(vs, tagged, existing)
    out = root / "work" / "release-pages"
    out.mkdir(parents=True, exist_ok=True)
    for v, how, pre, latest in todo:
        f = out / f"{v}.md"
        f.write_text(body(v, (root / "releases" / f"{v}.md").read_text(encoding="utf-8"), entries, have, repo),
                     encoding="utf-8", newline="\n")
        was = existing.get(f"v{v}", {}).get("name", "")
        say(f"  {v}: {'made' if how == 'create' else 'written again'}" + (f" (was \"{was}\")" if was else "")
            + (", pre-release" if pre else "") + (", Latest" if latest else ""))
    for v in untagged:
        say(f"  {v}: no tag v{v} on GitHub: no page (left)")
    say(f"{len(todo)} page(s) {'to make' if not post else 'made'} on {repo}; {len(untagged)} without a tag. "
        f"The texts: {out}")
    if not post:
        say("Nothing changed on GitHub: --post makes them.")
        return 0
    for v, how, pre, latest in sorted(todo, key=lambda t: t[3]):     # Latest last, so it stays Latest
        apply(repo, v, how, pre, latest, out / f"{v}.md", run)
        say(f"  posted {v}")
        sleep(PAUSE)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except RuntimeError as e:
        print(f"Stopped: {e} Run it again: each page is made whole again, nothing twice.", file=sys.stderr)
        sys.exit(1)
