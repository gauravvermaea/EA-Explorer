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
A draft that is the only page of its tag is published (16.5.0); a draft that copies a published page of the same tag
("Release 18", "Release 17.0.2", made by hand before CI made the pages) is listed, and deleted by its own id only with
--delete-copies, which work/release-pages.ps1 asks for first.
Assets, tags and dates are never changed. Open security work is never named (split(): only what is public already).

    python tools/release_pages.py              each page written to work/release-pages/<version>.md, what would change listed
    python tools/release_pages.py --post       ... and made on GitHub with your gh sign-in
    python tools/release_pages.py --post --delete-copies   ... and the drafts that copy a published page deleted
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


def pages(repo: str, run=subprocess.run) -> list[dict]:
    """Every release page on GitHub, drafts too (only the owner sees those): id, tag, name, draft, pre-release; read
    through GitHub's API with your gh sign-in, as only it gives each page's id (one tag can have a draft and a page)."""
    out = G.gh(["api", f"repos/{repo}/releases?per_page=100", "--paginate",
                "--jq", ".[] | {id, tag: .tag_name, name, draft, prerelease}"], run=run)
    return [json.loads(line) for line in (out or "").splitlines() if line.strip().startswith("{")]


def plan(vs: list[str], tagged: set[str], existing: list[dict]) -> tuple[list[tuple], list[str], list[dict]]:
    """What to do: (version, how, page id or None, pre-release, latest) for each release with a tag, how being "edit"
    (its published page), "publish" (only a draft was there: it is written and published) or "create"; the versions
    with no tag; and the drafts that copy a published page of the same tag (owner, 28 Dec 2026, 12:38: "I did release
    18 manually as last after that your scripts were supposed to do it": "Release 18" and "Release 17.0.2", drafts kept
    above every published page)."""
    stable = [v for v in vs if f"v{v}" in tagged and "-" not in v]
    newest = max(stable, key=G.version_key) if stable else ""
    by_tag: dict[str, list[dict]] = {}
    for p in existing:
        by_tag.setdefault(p.get("tag") or "", []).append(p)
    todo, untagged, copies = [], [], []
    for v in vs:
        if f"v{v}" not in tagged:
            untagged.append(v)
            continue
        here = by_tag.get(f"v{v}", [])
        shown = [p for p in here if not p.get("draft")]
        drafts = sorted((p for p in here if p.get("draft")), key=lambda p: p["id"], reverse=True)
        if shown:
            todo.append((v, "edit", shown[0]["id"], "-" in v, v == newest))
            copies += drafts
        elif drafts:
            todo.append((v, "publish", drafts[0]["id"], "-" in v, v == newest))
            copies += drafts[1:]
        else:
            todo.append((v, "create", None, "-" in v, v == newest))
    return todo, untagged, copies


def apply(repo: str, v: str, how: str, page_id, pre: bool, latest: bool, notes_file: Path, run=subprocess.run) -> None:
    """One page written on GitHub by its id: its title, its text (the file), published, a pre-release or not, Latest or
    not; "create" makes a page for a tag that is there (only ever called for one: no tag is made)."""
    fields = ["-f", f"name=EA Explorer {v}", "-F", f"body=@{notes_file}", "-F", "draft=false",
              "-F", f"prerelease={'true' if pre else 'false'}", "-f", f"make_latest={'true' if latest else 'false'}"]
    if how == "create":
        G.gh(["api", "-X", "POST", f"repos/{repo}/releases", "-f", f"tag_name=v{v}", *fields], run=run)
    else:
        G.gh(["api", "-X", "PATCH", f"repos/{repo}/releases/{int(page_id)}", *fields], run=run)


def delete_copy(repo: str, page: dict, run=subprocess.run) -> None:
    """A draft that copies a published page deleted by its own id: the published page with the same tag, the tag and
    its downloads stay."""
    if not page.get("draft"):
        raise RuntimeError(f"{page.get('name')} is published: only a draft is deleted here")
    G.gh(["api", "-X", "DELETE", f"repos/{repo}/releases/{int(page['id'])}"], run=run)


def main(argv: list[str], run=subprocess.run, say=print, sleep=time.sleep, root: Path = ROOT) -> int:
    """python tools/release_pages.py [--post] [--delete-copies] [--only version] [--repo owner/name]: the pages written,
    then posted; with --delete-copies, the drafts that copy a published page deleted too."""
    post = "--post" in argv
    only = argv[argv.index("--only") + 1] if "--only" in argv else ""
    repo = argv[argv.index("--repo") + 1] if "--repo" in argv else G.origin_repo(root, run)
    vs = [v for v in versions(root) if not only or v == only]
    entries, _ = G.split(G.everything(root))
    have = G.posted(repo, run)
    existing = pages(repo, run)
    tagged = tags(run, root)
    todo, untagged, copies = plan(vs, tagged, existing)
    names = {p["id"]: p.get("name") or "" for p in existing}
    out = root / "work" / "release-pages"
    out.mkdir(parents=True, exist_ok=True)
    words = {"edit": "written again", "publish": "a draft till now: written and published", "create": "made"}
    for v, how, pid, pre, latest in todo:
        f = out / f"{v}.md"
        f.write_text(body(v, (root / "releases" / f"{v}.md").read_text(encoding="utf-8"), entries, have, repo),
                     encoding="utf-8", newline="\n")
        was = names.get(pid, "")
        say(f"  {v}: {words[how]}" + (f" (was \"{was}\")" if was else "")
            + (", pre-release" if pre else "") + (", Latest" if latest else ""))
    for v in untagged:
        say(f"  {v}: no tag v{v} on GitHub: no page (left)")
    for p in copies:
        say(f"  draft \"{p.get('name')}\" ({p.get('tag')}): a copy of its published page, to delete")
    say(f"{len(todo)} page(s) {'to make' if not post else 'made'} on {repo}; {len(untagged)} without a tag; "
        f"{len(copies)} draft copies. The texts: {out}")
    if not post:
        say("Nothing changed on GitHub: --post makes them (and --delete-copies deletes the draft copies).")
        return 0
    try:
        for v, how, pid, pre, latest in sorted(todo, key=lambda t: t[4]):     # Latest last, so it stays Latest
            apply(repo, v, how, pid, pre, latest, out / f"{v}.md", run)
            say(f"  posted {v}")
            sleep(PAUSE)
        if "--delete-copies" in argv:
            for p in copies:
                delete_copy(repo, p, run)
                say(f"  deleted the draft \"{p.get('name')}\" ({p.get('tag')})")
    except RuntimeError as e:      # GitHub refused or stopped answering: 1, and what to do (SonarQube S3516: not always 0)
        say(f"Stopped: {e} Run it again: each page is made whole again, nothing twice.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
