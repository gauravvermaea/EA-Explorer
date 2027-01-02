"""eax test release-pack (and in eax test full, after the upgrade test): release packs tested as a site with no internet
uses them (D1196; owner, 14 Dec 2026, 21:51: "All these pack creation upgrade from folder etc need to be tested too so
please make test cases for them too").

  1. Which: the newest published release (N), and this code (its version V).
  2. The pack of N made (with internet), as a site makes it: eax release-pack make N into the test's folder. Checked:
     whole (every file against its checksum), every image it lists is a file in it, the deploy files and both install
     scripts there; a file changed on purpose is found (then put back, the pack whole again).
  3. This installation stopped (the test's installation uses the same ports).
  4. Installed from the pack with nothing to download: N's own images of ours removed from Docker first (only when this
     installation is not on N), so they can only come from the pack; the pack's own install script (install.ps1 on
     Windows, install.sh on Linux) into an empty folder (<this folder>-pack-test, its own Docker project
     eaexplorer-pack-test); then EA Explorer answering at N there and its smoke test passing.
  5. Upgraded from a pack (when N knows packs: 19.5.0 or newer): a pack of this code made here (its deploy files as
     tools/deploy_repo.py makes them, its images built here, the published releases plus V), content made and counted
     there, eax upgrade --pack with the DR check and the smoke test, the version there V, the content read back the
     same and the counts compared. Before a release with packs is published this step is skipped, saying so. On Windows
     eax update runs the updater in its own window (D1197), so this step runs there too.
  6. Everything it made removed (its containers and volumes; the folder removed at the end, its logs
     kept in the report's folder, D1370; the packs kept only when it failed); this installation started again, whatever happened.

The report: work/tests/release-pack-test-<time>/report.md. Hours (a pack is several GB). Nothing it prints holds a
password.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
from datetime import UTC, datetime
from pathlib import Path

from . import releasepack as P
from . import releases as R
from .command_tests import launcher
from .core import ROOT, WORK, say, version
from .release_test import Test, _last, start_again
from .upgrade_test import (
    code_images,
    content,
    drop_volumes,
    files,
    installed_there,
    read_back,
    remove_tree,
    there_eax,
)

PROJECT = "eaexplorer-pack-test"
MARK = ".eax-pack-test"
FIRST_PACK = "19.5.0"                      # the first release whose eax and updater know packs (D1196)


def pack_folder(root: Path = ROOT) -> Path:
    """Where the test installs from a pack: beside this installation, never inside it."""
    return root.parent / f"{root.name}-pack-test"


def test_env() -> dict:
    """Every command in the test's installation: nobody asked, no browser, its own Docker project."""
    return {**os.environ, "EAX_NONINTERACTIVE": "1", "EAX_NO_BROWSER": "1", "COMPOSE_PROJECT_NAME": PROJECT}


def installer(pack: Path, to: Path, windows: bool | None = None) -> list[str]:
    """The pack's own install script, as a site with nothing of EA Explorer runs it (pure)."""
    windows = os.name == "nt" if windows is None else windows
    if windows:
        return ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(pack / "install.ps1"), "-To", str(to)]
    return ["bash", str(pack / "install.sh"), "--to", str(to), "laptop"]


def knows_packs(v: str) -> bool:
    """Whether a release's eax has release packs (FIRST_PACK or newer)."""
    return bool(R.parse(v)) and not R.newer(FIRST_PACK, v)


def files_beside() -> Path:
    """Where step 5 makes this code's deploy files: a folder beside this one, never inside it (D1399)."""
    return ROOT.parent / f"{ROOT.name}-pack-files"


def make_here(t: Test, out: Path, published: list[str]) -> Path | None:
    """A pack of this code (step 5): its deploy files, its images built here and saved, the published releases plus
    this version, checksums; the same layout as eax release-pack make."""
    v = version()
    pack = out / P.pack_name(v)
    remove_tree(pack)
    (pack / "images").mkdir(parents=True)
    # made beside this folder, then moved into the pack: deploy_repo.py writes only outside the code's own folder, and
    # the pack is in work/tests (the server's full test of 2 Jan 2027: "The deploy repository is another folder, not
    # this one or inside it", D1399)
    # deploy_repo.py writes into a clone of the deploy repository only (it checks for .git): an empty repository is
    # made there and its .git taken away before the files go into the pack (the server, 2 Jan 2027: "... is not a git
    # repository", D1400)
    made = files_beside()
    remove_tree(made)
    made.mkdir(parents=True)
    code, outp = t.sh("an empty repository for the deploy files", ["git", "init", "-q", str(made)], seconds=120)
    if code == 0:
        code, outp = t.sh("this code's deploy files", [sys.executable, str(ROOT / "tools" / "deploy_repo.py"), "--to",
                                                        str(made)], cwd=ROOT, seconds=900)
    if code == 0:
        remove_tree(made / ".git")
        shutil.move(str(made), str(pack / "files"))
    else:
        remove_tree(made)
    if not t.rec("5 a pack of this code: its deploy files", code == 0, _last(outp)):
        return None
    if not code_images(t):
        return None
    names = [n for n in P.OURS if t.sh(f"{n} here", ["docker", "image", "inspect", f"eaexplorer/{n}:{v}"], seconds=60)[0] == 0]
    others = P.third_party((pack / "files" / "docker-compose.yml").read_text(encoding="utf-8"))
    images = [{"ref": f"eaexplorer/{n}:{v}", "from": "built here", "ours": True} for n in names] + \
             [{"ref": r, "from": r, "ours": False} for r in others]
    for img in images:
        img["file"] = P.safe(img["ref"])
        _c, ident = t.sh(f"{img['ref']}'s id", ["docker", "image", "inspect", "--format", "{{.Id}}", img["ref"]], seconds=60)
        img["id"] = ident.strip()
        code, outp = t.sh(f"{img['ref']} saved", ["docker", "save", "-o", str(pack / "images" / img["file"]), img["ref"]],
                          seconds=3600)
        if not t.rec(f"5 a pack of this code: {img['ref']} saved", code == 0, _last(outp)):
            return None
    meta = {"pack": 1, "version": v, "tag": f"v{v}", "commit": "", "deploy": "this code", "registry": "built here",
            "made": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), "made_on": "test", "with_tests": False,
            "tools_windows": False, "images": images, "published": sorted({*published, v}, key=R.parse, reverse=True),
            "notes": "", "title": v}
    (pack / P.PACK_FILE).write_text(json.dumps(meta, indent=1), encoding="utf-8")
    P.write_sums(pack)
    t.rec(f"5 a pack of this code ({v}): {len(images)} images", P.check(pack) == [])
    return pack


def made_and_checked(t: Test, pack: Path, n: str) -> bool:
    """Step 2's checks on the pack just made."""
    problems = P.check(pack)
    if not t.rec(f"2 the pack of {n} is whole (every file against its checksum)", not problems, "; ".join(problems[:5])):
        return False
    meta = P.read_pack(pack)
    missing = [i["file"] for i in meta["images"] if not (pack / "images" / i["file"]).is_file()]
    t.rec(f"2 every image it lists is in it ({len(meta['images'])})", not missing and len(meta["images"]) > len(P.OURS),
          ", ".join(missing))
    t.rec("2 the deploy files and both install scripts are in it",
          all((pack / p).exists() for p in ("files/docker-compose.yml", "install.ps1", "install.sh", "README.md")))
    target = pack / "README.md"
    keep = target.read_bytes()
    target.write_bytes(keep + b"\nchanged on purpose by the test\n")
    found = any("README.md" in p for p in P.check(pack))
    target.write_bytes(keep)
    t.rec("2 a file changed on purpose is found, and the pack is whole again once put back", found and P.check(pack) == [])
    return True


def upgrade_from_pack(t: Test, n: str, here_pack: Path, env: dict) -> None:
    """Step 5 in the test's installation: content made and counted, eax upgrade --pack, checked."""
    f = t.folder
    eax = there_eax(f)
    state, before, after = files(f)
    if not content(t, env, "5"):
        return
    v = version()
    code, out = t.sh("the upgrade from the pack", [*eax, "upgrade", "--pack", str(here_pack), "--dr-test", "smoke",
                                                    "--test", "smoke", "--yes"], cwd=f, env=env, seconds=4 * 3600)
    upgraded = t.rec(f"5 eax upgrade --pack: {n} -> {v}, the DR check, the upgrade, the smoke test, nothing downloaded",
                     code == 0, _last(out))
    now = installed_there(f)
    t.rec(f"5 the version there is {v}", now == v, f"it is {now or 'unknown'}")
    if upgraded:
        code, out = t.sh("content read back", [*eax, "drill", "content-check", str(state)], cwd=f, env=env, seconds=1800)
        t.rec("5 the content reads back the same after the upgrade", *read_back(code, out, state))
        t.sh("counted after", [*eax, "drill", "fingerprint", str(after)], cwd=f, env=env, seconds=1800)
        code, out = t.sh("compared", [*eax, "drill", "compare", str(before), str(after)], cwd=f, env=env, seconds=600)
        t.rec("5 the counts compared with before (a difference is a warning)", True if code == 0 else None, _last(out))


def run(t: Test, n: str, published: list[str], packs: Path) -> None:
    """The release pack test's steps: the pack made, checked, installed with no internet, and upgraded to from the
    release before."""
    f = t.folder
    env = test_env()
    stopped = False
    try:
        # 2. the pack of N, made with internet and checked
        code, out = t.sh(f"the pack of {n} made", [*launcher(), "release-pack", "make", n, "--out", str(packs)],
                         seconds=3 * 3600)
        if not t.rec(f"2 eax release-pack make {n} (from GitHub and the registry)", code == 0, _last(out)):
            return
        pack = packs / P.pack_name(n)
        if not made_and_checked(t, pack, n):
            return
        # 3. this installation stopped
        code, out = t.sh("this installation stopped", [*launcher(), "stop"], seconds=900)
        stopped = True
        t.rec("3 this installation stopped (its data kept)", code == 0, _last(out))
        # 4. installed from the pack, nothing downloaded
        if f.exists():
            if not (f / MARK).exists() and any(f.iterdir()):
                t.rec("4 the test's folder", False, f"{f} is there and not this test's: move it away")
                return
            t.sh("an earlier test's containers removed", ["docker", "compose", "-p", PROJECT, "down", "-v",
                                                          "--remove-orphans"], seconds=900)
            drop_volumes(t, PROJECT)             # those compose did not make itself too (D1250)
            if not remove_tree(f):
                t.rec("4 the earlier test's folder removed", False, f"{f} could not be removed: delete it by hand")
                return
        if n != version():
            gone = [i["ref"] for i in P.read_pack(pack)["images"] if i["ours"] and
                    t.sh(f"{i['ref']} removed", ["docker", "image", "rm", i["ref"]], seconds=300)[0] == 0]
            t.rec(f"4 {n}'s own images removed from Docker first, so they can only come from the pack", True,
                  f"{len(gone)} removed")
        code, out = t.sh(f"installed from the pack of {n}", installer(pack, f), cwd=pack, env=env, seconds=2 * 3600)
        if not t.rec(f"4 {n} installed from the pack by its own install script, nothing downloaded", code == 0, _last(out)):
            return
        (f / MARK).write_text("made by eax test release-pack; emptied by the next one\n", encoding="utf-8")
        t.rec(f"4 the version there is {n}", installed_there(f) == n, f"it is {installed_there(f) or 'unknown'}")
        code, out = t.sh("the smoke test there", [*there_eax(f), "test", "smoke"], cwd=f, env=env, seconds=3600)
        t.rec(f"4 the smoke test on {n} installed from the pack", code == 0, _last(out))
        # 5. upgraded from a pack
        if not knows_packs(n):
            t.rec("5 upgrade from a pack", None, f"{n} does not know packs: the first release that does is {FIRST_PACK}; "
                  "this step runs once it is published (the unit tests cover it until then)")
        elif not R.newer(version(), n):
            t.rec("5 upgrade from a pack", None, f"this code ({version()}) is not newer than {n}: nothing to upgrade to")
        else:
            here_pack = make_here(t, packs, published)
            if here_pack:
                upgrade_from_pack(t, n, here_pack, env)
    finally:
        # 6. what it made removed; this installation started again
        t.sh("the test's containers removed", ["docker", "compose", "-p", PROJECT, "down", "-v", "--remove-orphans"],
             seconds=900)
        drop_volumes(t, PROJECT)
        if stopped:
            start_again(t, "6 this installation started again", launcher())


def write_report(t: Test, n: str) -> bool:
    """report.json and report.md; whether it passed."""
    t.dir.mkdir(parents=True, exist_ok=True)
    passed = not [r for r in t.results if r["ok"] is False]
    rep = {"passed": passed, "release": n, "code": version(), "folder": str(t.folder),
           "minutes": round((t.clock() - t.started) / 60, 1), "results": t.results, "commands": t.commands}
    (t.dir / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    md = ["# eax test release-pack", "", f"{'PASSED' if passed else 'FAILED'} in {rep['minutes']} minutes: the pack of "
          f"{n} made, checked and installed from; an upgrade from a pack to {version()}.", "",
          "| Step | Result | Detail |", "|---|---|---|"]
    md += [f"| {r['name']} | {'pass' if r['ok'] is True else 'warn' if r['ok'] == 'warn' else 'skip' if r['ok'] is None else 'FAIL'} | "
           f"{str(r['detail']).replace('|', '/')[:300]} |" for r in t.results]
    md += ["", "## The commands run", "", "| What | Exit | Seconds |", "|---|---|---|"]
    md += [f"| {c['what']} | {c['exit']} | {c['seconds']} |" for c in t.commands]
    (t.dir / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return passed


def main(args: list[str], published=None) -> int:
    """eax test release-pack [--release <version>]: it asks nothing."""
    opt = lambda n: args[args.index(n) + 1] if n in args and args.index(n) + 1 < len(args) else ""  # noqa: E731
    rdir = WORK / "tests" / f"release-pack-test-{datetime.now(UTC).strftime('%Y%m%dT%H%M%SZ')}"
    t = Test(pack_folder(), rdir, True)
    try:
        R.use_local(ROOT)          # the releases from the local folders, never GitHub (D1275)
        rel = published if published is not None else R.github_releases(R.DEFAULT_REPO)
    except R.ReleaseError as exc:
        t.rec("1 the published releases read", False, str(exc))
        write_report(t, "")
        return 1
    finals = [r["version"] for r in rel if not R.is_rc(r["version"]) and R.parse(r["version"])]
    n = opt("--release") or max(finals, key=R.parse, default="")
    if n not in finals:
        t.rec("1 which release", False, f"{n or 'none'} is not a published release")
        write_report(t, n)
        return 1
    t.rec(f"1 which: the pack of {n}, then an upgrade from a pack to this code ({version()})", True)
    say(f"The release pack test (D1196): the pack of {n} made, checked, installed from with nothing downloaded, then "
        f"an upgrade from a pack to {version()}, in {t.folder}; this installation stopped and started again. Hours.", "cyan")
    packs = rdir / "packs"
    run(t, n, finals, packs)
    # its folder removed, its logs kept in the report's (D1370)
    from . import test_folders
    test_folders.tidy(t.folder, MARK, rdir)
    passed = write_report(t, n)
    if passed:
        shutil.rmtree(packs, ignore_errors=True)        # several GB: kept only when it failed, to look at
    say(f"The release pack test {'PASSED' if passed else 'FAILED'}. Report: {(rdir / 'report.md').relative_to(ROOT)}",
        "green" if passed else "red")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
