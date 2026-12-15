"""eax upgrade: an installation moved up one release, the safe way (Release 22, D982).

The owner (29 Nov 2026, 07:24): "We will support upgrade only after 14.8 anything before that cant be upgraded. You can
only upgrade to next version, so if somene didnt do 3 versions they will have to apply it 3 times. Ask them version of
current install. If it fails ask. DR testing and then final application post upgrade both ask what kind of testing we
want". With his points of 28 Nov 2026: a DR first, the DR checked, then the upgrade.

  eax upgrade [latest] [--from <installed version>] [--to <next version>] [--dr-test smoke|full] [--test smoke|full]
              [--channel prod|rc] [--pack <release pack>] [--yes]

Simplest (D1194; owner, 14 Dec 2026, 16:44: "why cant it just upgrade to next version?"; 16:48: "eax upgrade
<<<<<<<<<, Upgrades to next version" and "eax upgrade latest <<<<<<< upgrades incrementally to latest"):
  eax upgrade          the next release: the installed version read here (--from only checks it, when given), both
                       tests smoke unless --dr-test or --test say full, one question: type YES (none with --yes)
  eax upgrade latest   every release after this one, one at a time, up to the newest published: the DR check once
                       first, then each release's upgrade in turn (each with its own backup and version check), then
                       the test after once, on the newest

In order, each step stopping the rest when it fails:
  1. the checks: --from is the version this installation reports (it stops when they differ); it is 14.8.0 or newer;
     the next release is published (--to, when given, must be it: one release at a time)
  2. the DR check: the restore drill (dr/eax-drill) with --strict: a full backup, this installation shut down, a DR copy
     built beside it from that backup and restored, the test asked for (--dr-test) run on the copy and passing, the copy
     stopped and kept, this installation started again. Nothing of this installation is changed by it.
  3. the upgrade: eax update to the next release (its own pinned backup, the maintenance page, the release's files and
     images, the database scripts run as the API starts, the check that the API and the database are at that version)
  4. the final check: the test asked for (--test) on the upgraded installation
When 3 fails it stops and asks: roll back (eax rollback: the backup taken before the update and the version before) or
leave it as it is to look at (the maintenance page stays on while a failed update waits). It never rolls back by itself;
with no one to ask (--yes, EAX_NONINTERACTIVE) it leaves it and says how to roll back. When 4 fails (the smoke or the
full test after the upgrade) the upgrade is NOT rolled back and nothing is asked (owner, 29 Nov 2026, 08:00: "if a smoke
test fails after upgrade or a full test fails after upgrade do not roll back the install"): the upgraded installation
stays, the test's findings are reported, and eax rollback is there if someone decides to go back.
From a release pack (D1196; owner, 14 Dec 2026, 21:09: "Ability to upgrade to that version pack"): eax upgrade --pack
<folder> takes the next release from a pack made by eax release-pack make, with no internet: the pack is checked (every
file against its checksum), it must be the next release after this one (from the list of published releases the pack
holds), its images are loaded into Docker and its files copied to work/packs/<version>; then the same DR check, upgrade
(eax update --pack work/packs/<version>) and final check. One pack is one release: latest is refused with it.
The tests are smoke when not given (smoke: about ten minutes; full: hours); they are no longer asked (D1194).

The report: work/tests/upgrade-<time>/report.md.
"""

from __future__ import annotations

import os
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from . import releases as R
from .core import ROOT, WORK, Failure, say, setting, version

TESTS = ("smoke", "full")
FULL_HERE = ["test", "full", "--no-dr", "--no-release", "--no-upgrade"]   # the DR check already ran; no copies in it


def installed_version(root: Path = ROOT) -> str:
    """The version this installation runs: what the last update installed, else its folder's version."""
    import json
    f = root / "work" / "updates" / "installed.json"
    try:
        v = json.loads(f.read_text(encoding="utf-8")).get("version", "")
        if v:
            return v
    except (OSError, ValueError):
        pass
    return version()


def offered_versions(installed: str, channel: str = "prod") -> list[R.Version]:
    """The published releases newer than installed, on the channel, from GitHub Releases."""
    url = setting("EAX_UPDATE_GIT_URL", "") or R.DEFAULT_REPO
    try:
        rel = R.offered_releases(url, channel)
    except R.ReleaseError as exc:
        raise Failure(str(exc)) from exc
    return [R.Version(channel=channel, version=r["version"], ref=r["tag"], date=r.get("date", ""),
                      title=r.get("title", ""), notes=r.get("notes", ""))
            for r in rel if R.newer(r["version"], installed)]


def next_release(installed: str, channel: str = "prod", to: str = "", offered=None) -> R.Version:
    """The one release this installation may move to (D982), from the published GitHub Releases."""
    why = R.below_floor(installed)
    if why:
        raise Failure(why)
    offered = offered_versions(installed, channel) if offered is None else \
        [o for o in offered if R.newer(o.version, installed)]
    if not offered:
        raise Failure(f"Nothing to upgrade to: {installed} is the newest published release.")
    try:
        return R.plan(offered, to, installed=installed)
    except R.ReleaseError as exc:
        raise Failure(str(exc)) from exc


def path_to_latest(installed: str, channel: str = "prod", offered=None) -> list[R.Version]:
    """eax upgrade latest (D1194): every release from installed to the newest published, one at a time, in order."""
    offered = offered_versions(installed, channel) if offered is None else list(offered)
    path, at = [], installed
    while True:
        try:
            nxt = next_release(at, channel, "", offered)
        except Failure:
            break
        path.append(nxt)
        at = nxt.version
    if not path:
        raise Failure(f"Nothing to upgrade to: {installed} is the newest published release.")
    return path


def pack_offered(meta: dict) -> list[R.Version]:
    """The releases a release pack knew were published, as versions (pure; D1196): the pack's own with its notes."""
    return [R.Version(channel="prod", version=v, ref=f"v{v}", commit=meta.get("commit", "") if v == meta["version"] else "",
                      title=meta.get("title", v) if v == meta["version"] else v,
                      notes=meta.get("notes", "") if v == meta["version"] else "")
            for v in meta.get("published") or [] if R.parse(v) and not R.is_rc(v)]


def pack_into(pack: Path, root: Path, version: str) -> str:
    """The pack's PACK.json and files/ copied into work/packs/<version>, where the updater finds them; that path."""
    import shutil
    rel = f"work/packs/{version}"
    dest = root / rel
    shutil.rmtree(dest, ignore_errors=True)
    dest.mkdir(parents=True)
    shutil.copy2(pack / "PACK.json", dest / "PACK.json")
    shutil.copytree(pack / "files", dest / "files")
    return rel


def eax_line(args: list[str]) -> list[str]:
    """How an eax command or a DR tool is run from here, on this machine (as the Jenkins agent runs them)."""
    from . import jenkins as J
    return J.command_line(args)


def drill_args(root: Path, dr_test: str) -> list[str]:
    """The DR check (D982): the restore drill, strict, the test asked for on the DR copy, then back to the installation."""
    dr, temp = root.parent / f"{root.name}-upgrade-dr", root.parent / f"{root.name}-upgrade-temp"
    return ["eax-drill", "--install", str(root), "--dr", str(dr), "--temp", str(temp),
            "--full-after" if dr_test == "full" else "--smoke-after", "--strict", "--then-back"]


def final_args(test: str) -> list[str]:
    """The final check on the upgraded installation."""
    return [*FULL_HERE] if test == "full" else ["test", "smoke"]


class Upgrade:
    """One upgrade, step by step; run and ask are given by the tests."""

    def __init__(self, args: list[str], run=None, ask=None, root: Path = ROOT, offered=None):
        self.args, self.root, self.offered = args, root, offered
        self.run = run or (lambda argv: subprocess.run(eax_line(argv), cwd=root, check=False).returncode)
        self.unattended = "--yes" in args or bool(os.environ.get("EAX_NONINTERACTIVE"))
        self.ask = ask or (lambda q: "" if self.unattended else input(q).strip())
        self.steps: list[tuple[str, str, str, float]] = []        # title, ok|FAILED|left|skipped, detail, minutes
        self.began = time.time()

    def opt(self, name: str) -> str:
        """An option's value ("" when it is not given)."""
        a = self.args
        return a[a.index(name) + 1] if name in a and a.index(name) + 1 < len(a) else ""

    def which_test(self, option: str, what: str) -> str:
        """smoke or full: the option, else smoke (D1194: no longer asked; what: shown with the plan)."""
        got = self.opt(option).lower() or "smoke"
        if got not in TESTS:
            raise Failure(f"{option} is smoke or full, not {got}")
        return got

    def step(self, title: str, argv: list[str]) -> bool:
        """One step through eax (or a DR tool); its result kept for the report."""
        say(f"\n> {title}", "cyan")
        t0 = time.time()
        code = self.run(argv)
        ok = code == 0
        self.steps.append((title, "ok" if ok else "FAILED", "" if ok else f"ended with {code}", (time.time() - t0) / 60))
        return ok

    def decide(self, frm: str, what: str) -> int:
        """After the upgrade or its check failed (D982): ask, roll back or leave; never by itself. Always 1 (the upgrade
        failed), returned once (D1039, Sonar python:S3516)."""
        say(f"\n{what} failed.", "red")
        if self.unattended:
            say(f"Nobody to ask, so it is left as it is. To go back to {frm}: eax rollback (the backup taken before the "
                "update and the version before). To try the update again: eax update --retry.", "yellow")
            self.steps.append(("decision", "left", "no one to ask: left as it is", 0))
        elif self._choose(frm) == "LEAVE":
            say("Left as it is. Later: eax rollback to go back, eax update --retry to try the update again.", "yellow")
            self.steps.append(("decision", "left", "the person chose to leave it", 0))
        elif self.step(f"roll back to {frm}", ["rollback", "--yes"]):
            say(f"Rolled back to {frm}.", "yellow")
        return 1

    def _choose(self, frm: str) -> str:
        """ROLLBACK or LEAVE, asked until one is typed."""
        while True:
            a = self.ask(f"Roll back to {frm} (the backup taken before the update; work since then is lost), or leave it "
                         "as it is to look at? Type ROLLBACK or LEAVE: ").upper()
            if a in ("ROLLBACK", "LEAVE"):
                return a

    def go(self) -> int:
        """The whole upgrade: checks, DR check, the upgrade (or, with latest, each release's in turn), final check."""
        latest = "latest" in self.args                    # eax upgrade latest (D1194)
        frm = self.opt("--from")
        here = installed_version(self.root)
        if frm and frm.lstrip("v") != here:               # --from is only a check now (D1194)
            raise Failure(f"This installation reports {here or 'no version'}, not {frm}: nothing done. Check the "
                          f"version (eax status), or leave --from out.")
        channel = self.opt("--channel") or "prod"
        pack = Path(self.opt("--pack")).resolve() if self.opt("--pack") else None
        meta: dict = {}
        if pack:
            if latest:
                raise Failure("One release pack is one release: eax upgrade --pack <the next release's pack>, then again "
                              "with the pack of each release after it.")
            from . import releasepack as P
            meta = P.checked(pack)
            self.offered = pack_offered(meta)
            nxt = next_release(here, "prod", "", self.offered)
            if nxt.version != meta["version"]:
                raise Failure(f"This pack is of {meta['version']}; the next release after {here} is {nxt.version} (one "
                              f"release at a time, D982). Make that one's pack: eax release-pack make {nxt.version}.")
        if latest:
            why = R.below_floor(here)
            if why:
                raise Failure(why)
            path = path_to_latest(here, channel, self.offered)
        else:
            path = [next_release(here, channel, self.opt("--to"), self.offered)]
        last = path[-1]
        dr_test = self.which_test("--dr-test", "the DR check (on a copy, before anything changes)")
        test = self.which_test("--test", "the final check (the upgraded installation)")
        say(f"Upgrade {' -> '.join([here, *[p.version for p in path]])} (one release at a time, D982):", "cyan")
        say(f"  1. the DR check: a backup, a DR copy restored beside this installation, the {dr_test} test on it")
        for p in path:
            say(f"  2. the upgrade to {p.version}: its own backup, the maintenance page, the release, its database scripts")
        say(f"  3. the {test} test on the upgraded installation ({last.version})")
        say("  A failed step 2 stops and asks: roll back that upgrade or leave it to look at.")
        if len(path) == 1 and last.notes:
            say("\nRelease notes:\n" + "\n".join("  " + ln for ln in last.notes.splitlines()[:40]))
        if pack:
            say(f"  From the release pack in {pack} (nothing is downloaded).")
        if not self.unattended and self.ask("Type YES to go ahead: ") != "YES":
            say("Nothing done.")
            return 1
        packed = ""
        if pack:
            from . import releasepack as P
            say("\n> the release pack's images into Docker", "cyan")
            t0 = time.time()
            P.load(pack)
            P.tools_into(pack, self.root)
            packed = pack_into(pack, self.root, meta["version"])
            self.steps.append(("the release pack's images loaded and its files copied", "ok", packed, (time.time() - t0) / 60))
        if not self.step(f"the DR check ({dr_test} test on a DR copy)", drill_args(self.root, dr_test)):
            say("The DR check failed: nothing was upgraded. Its report is in work/tests/drill-<time>/.", "red")
            return self.report(here, last.version, 1)
        at = here
        for p in path:
            how = ["--pack", packed] if packed else ["--channel", p.channel or "prod"]
            if not self.step(f"the upgrade to {p.version}", ["update", *how, "--to", p.version, "--yes"]):
                return self.report(here, p.version, self.decide(at, f"The upgrade to {p.version}"))
            now_at = installed_version(self.root)
            if now_at != p.version:
                self.steps.append(("the version after the upgrade", "FAILED", f"{now_at or 'unknown'}, not {p.version}", 0))
                return self.report(here, p.version, self.decide(at, f"The upgrade to {p.version}"))
            at = p.version
        if not self.step(f"the final check ({test} test)", final_args(test)):
            # never rolled back for a test that fails after the upgrade (owner, 29 Nov 2026, 08:00)
            say(f"\nThe {test} test after the upgrade found faults. The upgrade to {last.version} stays (it is not rolled "
                f"back): look at the test's report in work/tests/. To go back if you decide to: eax rollback.", "yellow")
            self.steps.append(("decision", "kept", f"the {test} test failed after the upgrade: the upgrade stays", 0))
            return self.report(here, last.version, 1)
        more = "" if latest else " For the release after it: eax upgrade again, or eax upgrade latest for all of them."
        say(f"\nUpgraded to {last.version}.{more}", "green")
        return self.report(here, last.version, 0)

    def report(self, frm: str, to: str, code: int) -> int:
        """The report of this upgrade, each step and its minutes: work/tests/upgrade-<time>/report.md."""
        folder = WORK / "tests" / f"upgrade-{datetime.now(UTC).strftime('%Y%m%dT%H%M%SZ')}"
        try:
            folder.mkdir(parents=True, exist_ok=True)
            lines = [f"# eax upgrade {frm} -> {to}", "", f"Result: {'passed' if code == 0 else 'FAILED'}, "
                     f"{(time.time() - self.began) / 60:.0f} minutes.", "", "| Step | Result | Detail | Minutes |",
                     "|---|---|---|---|"]
            lines += [f"| {t} | {r} | {d} | {m:.0f} |" for t, r, d, m in self.steps]
            (folder / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
            say(f"The report: {folder / 'report.md'}")
        except OSError as exc:
            say(f"The report could not be written: {exc}", "yellow")
        return code


def main(args: list[str], run=None, ask=None) -> int:
    """eax upgrade."""
    return Upgrade(args, run, ask).go()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
