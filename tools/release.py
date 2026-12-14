"""Versioned releases with notes (8.5, D513): makes the notes file of a release and prints the git commands that release
it. It never commits, tags or pushes: the owner runs git (docs/release-process.md).

  python tools/release.py notes 0.19.0            writes releases/0.19.0.md from the commits since the last release
                                                  (edit it before committing); -rc.N for a release candidate
  python tools/release.py commands 0.19.0         the git commands for a release (or 0.20.0-rc.1 for an RC)
  python tools/release.py check v0.19.0           CI on a tag: the tag, services/api/version.toml and the notes agree
  python tools/release.py freeze 15.0.0           freezes the release's database scripts in
                                                  services/api/migrations/released.json (D982): run it once, when the
                                                  release is accepted, before tagging; commit the file with the release
  python tools/release.py next 14.8.0             the one release an installation at 14.8.0 may upgrade to (D982)

Channels (D417): a release is tagged vX.Y.Z on the `release` branch; a release candidate vX.Y.Z-rc.N on `rc`; `main`
is Latest. Installations list the tags and read releases/<version>.md at the tag (eaxcli/releases.py).
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MIGRATIONS = ROOT / "services" / "api" / "migrations"
RELEASED = MIGRATIONS / "released.json"
TAG = re.compile(r"^v?(\d+\.\d+\.\d+)(?:-rc\.(\d+))?$")


def git(*args: str) -> str:
    """Runs git (empty on an error)."""
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def toml_version() -> str:
    """The version in services/api/version.toml."""
    m = re.search(r'^version\s*=\s*"([^"]+)"', (ROOT / "services" / "api" / "version.toml").read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else ""


def split(v: str) -> tuple[str, str]:
    """A version as its base and release candidate number."""
    m = TAG.match(v)
    if not m:
        raise SystemExit(f"{v} is not a version: 0.19.0 or 0.19.0-rc.1")
    return m.group(1), m.group(2) or ""


def last_tag() -> str:
    """The newest version tag."""
    tags = [t for t in git("tag", "--list", "v*", "--sort=-v:refname").splitlines() if TAG.match(t)]
    return tags[0] if tags else ""


def notes(v: str) -> Path:
    """A release's notes file (made from the template when missing)."""
    base, rc = split(v)
    name = f"{base}-rc.{rc}" if rc else base
    path = ROOT / "releases" / f"{name}.md"
    if path.exists():
        print(f"{path.relative_to(ROOT)} exists; edit it by hand.")
        return path
    since = last_tag()
    log = git("log", "--format=- %s", f"{since}..HEAD" if since else "-50")
    path.parent.mkdir(exist_ok=True)
    path.write_text(
        f"# EA Explorer {name}\n\n"
        f"{'Release candidate' if rc else 'Release'} of {date.today().isoformat()}"
        f"{f', since {since}' if since else ''}.\n\n"
        "## What is new\n\n(Write the two or three things people will notice. The changes below are the commits.)\n\n"
        "## Changes\n\n" + (log or "- (no commits found)") + "\n\n"
        "## Before you update\n\n- A full backup is taken first, and the update goes one release at a time.\n"
        "- Read any notes above about settings to check after the update.\n",
        encoding="utf-8", newline="\n")
    print(f"Wrote {path.relative_to(ROOT)}: edit it, then run: python tools/release.py commands {v}")
    return path


def commands(v: str) -> None:
    """Prints the git commands to tag and push a release."""
    base, rc = split(v)
    tag = f"v{base}-rc.{rc}" if rc else f"v{base}"
    branch = "rc" if rc else "release"
    note = f"releases/{base}-rc.{rc}.md" if rc else f"releases/{base}.md"
    if toml_version() != base:
        print(f"Note: services/api/version.toml says {toml_version()}, not {base}: change it first (in the same commit).")
    print(f"""# On main, with the notes written ({note}), README.md's status line saying {base}, releases/README.md's row
# (and docs/capabilities.md's title), and every test green; python tools/release.py check {tag} says consistent:
git checkout main
git pull
git add {note} services/api/version.toml README.md releases/README.md docs/capabilities.md
git commit -m "Release {tag[1:]}"
git push origin main

# Move the {branch} branch to this commit and tag it ({'release candidate' if rc else 'release'}):
git checkout {branch}
git merge --ff-only main
git tag -a {tag} -m "EA Explorer {tag[1:]}"
git push origin {branch} {tag}
git checkout main
# CI checks the tag and makes the GitHub release with the notes, and Publish images pushes {tag[1:]}'s images;
# installations see {tag} on the {'RC' if rc else 'Prod'} channel.

# The deploy repository at the same tag (D982: an installation made from it is upgraded from its files at that tag):
python tools/deploy_repo.py --to ../EA-Explorer-Deploy
cd ../EA-Explorer-Deploy
git pull
git add -A
git commit -m "EA Explorer {tag[1:]}"
git tag -a {tag} -m "EA Explorer {tag[1:]}"
git push origin main {tag}
cd -
{"# Then the upgrade test, from the release before to this candidate and back: eax test upgrade (also in eax test full)." if rc else "# The release is out: installations upgrade to it one release at a time (eax upgrade, the deploy page's Upgrade tile)."}""")


def front_page(base: str) -> list[str]:
    """What the GitHub home page (README.md) and docs/capabilities.md must say for a release (D956): the status line
    names the version and links its notes, and the releases table's row links them too."""
    out = []
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    if f"**Latest release: [{base}](releases/{base}.md)**" not in readme:     # was the status line (D1193)
        out.append(f"README.md's Latest release line does not link releases/{base}.md")
    if f"[{base}](releases/{base}.md)" not in readme:
        out.append(f"README.md's releases table has no row linking releases/{base}.md")
    caps = (ROOT / "docs" / "capabilities.md").read_text(encoding="utf-8").splitlines()[0]
    if f"(version {base})" not in caps:
        out.append(f"docs/capabilities.md's title does not say version {base}")
    return out


def check(ref: str) -> int:
    """Checks a release is consistent (version, notes, migration, tag)."""
    base, rc = split(ref)
    problems = []
    if toml_version() != base:
        problems.append(f"services/api/version.toml says {toml_version()}, the tag {ref}")
    files = [ROOT / "releases" / f"{base}-rc.{rc}.md", ROOT / "releases" / f"{base}.md"] if rc else [ROOT / "releases" / f"{base}.md"]
    if not any(f.exists() for f in files):
        problems.append(f"no release notes: {', '.join(str(f.relative_to(ROOT)) for f in files)}")
    if not rc:
        problems += front_page(base)
        problems += changed_frozen(released(), migration_sums())
        if not any(r["version"] == base for r in released()["releases"]):
            problems.append(f"{base}'s database scripts are not frozen: python tools/release.py freeze {base}")
    for p in problems:
        print(f"release check: {p}")
    if not problems:
        print(f"release check: {ref} is consistent")
    return 1 if problems else 0


def migration_sums() -> dict[str, str]:
    """Every migration file (versions/*.py and sql/*.sql) and its SHA-256, line endings ignored, so a Windows
    checkout (CRLF) and a Linux one (LF) give the same sums (D982)."""
    out = {}
    for folder in ("versions", "sql"):
        for p in sorted((MIGRATIONS / folder).glob("*")):
            if p.suffix in (".py", ".sql") and re.match(r"^\d{4}_", p.name):
                out[f"{folder}/{p.name}"] = hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    return out


def chain_head() -> str:
    """The newest migration: the one no other migration follows."""
    revs, downs = set(), set()
    for p in (MIGRATIONS / "versions").glob("*.py"):
        t = p.read_text(encoding="utf-8")
        rev = re.search(r'^revision = "([^"]+)"', t, re.M)
        down = re.search(r'^down_revision = "([^"]+)"', t, re.M)
        if rev:
            revs.add(rev.group(1))
        if down:
            downs.add(down.group(1))
    heads = sorted(revs - downs)
    return heads[0] if len(heads) == 1 else ""


def released() -> dict:
    """services/api/migrations/released.json: the floor and each published release's frozen database scripts."""
    return json.loads(RELEASED.read_text(encoding="utf-8"))


def frozen_files(doc: dict) -> dict[str, str]:
    """Every frozen migration file of every release, with its sum."""
    out: dict[str, str] = {}
    for r in doc["releases"]:
        out.update(r["files"])
    return out


def changed_frozen(doc: dict, now: dict[str, str]) -> list[str]:
    """The frozen files that were changed or deleted since their release (must be none)."""
    return sorted(f"{name} {'is gone' if name not in now else 'was changed'}"
                  for name, s in frozen_files(doc).items() if now.get(name) != s)


def next_release(installed: str, doc: dict | None = None) -> str:
    """The one release an installation at `installed` may upgrade to: the release whose `from` is it (D982). Empty
    when there is none yet. Raises SystemExit when `installed` is below the floor or not a release."""
    doc = doc or released()
    versions = [r["version"] for r in doc["releases"]]
    if installed not in versions:
        raise SystemExit(f"{installed} is not a published release; upgrades start at {doc['floor']} "
                         f"(anything older needs a new installation)")
    return next((r["version"] for r in doc["releases"] if r.get("from") == installed), "")


def freeze(v: str) -> int:
    """Freezes this release's database scripts: records the migrations added since the release before, with their
    sums, as the step from that release to this one. Refuses when a frozen file changed, the version is not
    version.toml's, the newest migration does not record the version, or the release is already frozen."""
    base, rc = split(v)
    if rc:
        print("release freeze: a release candidate is not frozen; freeze the release itself")
        return 1
    doc, now = released(), migration_sums()
    problems = changed_frozen(doc, now)
    if toml_version() != base:
        problems.append(f"services/api/version.toml says {toml_version()}, not {base}")
    if any(r["version"] == base for r in doc["releases"]):
        problems.append(f"{base} is already frozen")
    head = chain_head()
    if not head.endswith("release_" + base.replace(".", "_")):
        problems.append(f"the newest migration is {head or '(more than one)'}: it must be this release's own, "
                        f"NNNN_release_{base.replace('.', '_')}, recording {base} (even when nothing else changes)")
    new = {k: s for k, s in now.items() if k not in frozen_files(doc)}
    for p in problems:
        print(f"release freeze: {p}")
    if problems:
        return 1
    prev = doc["releases"][-1]["version"]
    doc["releases"].append({"version": base, "from": prev, "head": head, "files": new})
    RELEASED.write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"release freeze: {base} frozen ({len(new)} new files), the upgrade step {prev} -> {base}; "
          f"commit {RELEASED.relative_to(ROOT)} with the release")
    return 0


def main(argv: list[str]) -> int:
    """python tools/release.py check|notes|commands|freeze|next <version>."""
    if len(argv) == 2 and argv[0] == "freeze":
        return freeze(argv[1])
    if len(argv) == 2 and argv[0] == "next":
        nxt = next_release(argv[1])
        print(nxt or f"no release after {argv[1]} yet")
        return 0
    if len(argv) == 2 and argv[0] == "notes":
        notes(argv[1])
        return 0
    if len(argv) == 2 and argv[0] == "commands":
        commands(argv[1])
        return 0
    if len(argv) == 2 and argv[0] == "check":
        return check(argv[1])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
