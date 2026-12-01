"""eax upgrade: an installation moved up one release, the safe way (Release 22, D982).

The owner (29 Nov 2026, 07:24): "We will support upgrade only after 14.8 anything before that cant be upgraded. You can
only upgrade to next version, so if somene didnt do 3 versions they will have to apply it 3 times. Ask them version of
current install. If it fails ask. DR testing and then final application post upgrade both ask what kind of testing we
want". With his points of 28 Nov 2026: a DR first, the DR checked, then the upgrade.

  eax upgrade --from <installed version> [--to <next version>] [--dr-test smoke|full] [--test smoke|full]
              [--channel prod|rc] [--yes]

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
Asked when not given: which test for the DR check, and which for the final check (smoke: about ten minutes; full: hours).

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


def next_release(installed: str, channel: str = "prod", to: str = "", offered=None) -> R.Version:
    """The one release this installation may move to (D982), from the published GitHub Releases."""
    why = R.below_floor(installed)
    if why:
        raise Failure(why)
    url = setting("EAX_UPDATE_GIT_URL", "") or R.DEFAULT_REPO
    if offered is None:
        try:
            rel = R.offered_releases(url, channel)
        except R.ReleaseError as exc:
            raise Failure(str(exc)) from exc
        offered = [R.Version(channel=channel, version=r["version"], ref=r["tag"], date=r.get("date", ""),
                             title=r.get("title", ""), notes=r.get("notes", ""))
                   for r in rel if R.newer(r["version"], installed)]
    if not offered:
        raise Failure(f"Nothing to upgrade to: {installed} is the newest published release.")
    try:
        return R.plan(offered, to, installed=installed)
    except R.ReleaseError as exc:
        raise Failure(str(exc)) from exc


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
        """smoke or full: the option, else asked (smoke when no one is there to ask)."""
        got = self.opt(option).lower()
        if got and got not in TESTS:
            raise Failure(f"{option} is smoke or full, not {got}")
        while not got:
            a = self.ask(f"Which test for {what}? smoke (about ten minutes) or full (hours) [smoke]: ").lower() or "smoke"
            got = a if a in TESTS else ""
            if not got:
                say("  Type smoke or full.")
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
        """The whole upgrade: checks, DR check, upgrade, final check."""
        frm = self.opt("--from")
        here = installed_version(self.root)
        if not frm:
            frm = self.ask(f"Which version is this installation now? [{here}]: ") or here
        if frm.lstrip("v") != here:
            raise Failure(f"This installation reports {here or 'no version'}, not {frm}: nothing done. Check the "
                          f"version (eax status) and give it with --from.")
        nxt = next_release(here, self.opt("--channel") or "prod", self.opt("--to"), self.offered)
        dr_test = self.which_test("--dr-test", "the DR check (on a copy, before anything changes)")
        test = self.which_test("--test", "the final check (the upgraded installation)")
        say(f"Upgrade {here} -> {nxt.version} (one release at a time, D982):", "cyan")
        say(f"  1. the DR check: a backup, a DR copy restored beside this installation, the {dr_test} test on it")
        say(f"  2. the upgrade to {nxt.version}: its own backup, the maintenance page, the release, its database scripts")
        say(f"  3. the {test} test on the upgraded installation")
        say("  A failed step 2 or 3 stops and asks: roll back or leave it to look at.")
        if nxt.notes:
            say("\nRelease notes:\n" + "\n".join("  " + ln for ln in nxt.notes.splitlines()[:40]))
        if not self.unattended and self.ask("Type YES to go ahead: ") != "YES":
            say("Nothing done.")
            return 1
        if not self.step(f"the DR check ({dr_test} test on a DR copy)", drill_args(self.root, dr_test)):
            say("The DR check failed: nothing was upgraded. Its report is in work/tests/drill-<time>/.", "red")
            return self.report(here, nxt.version, 1)
        if not self.step(f"the upgrade to {nxt.version}", ["update", "--channel", nxt.channel or "prod",
                                                           "--to", nxt.version, "--yes"]):
            return self.report(here, nxt.version, self.decide(here, f"The upgrade to {nxt.version}"))
        now_at = installed_version(self.root)
        if now_at != nxt.version:
            self.steps.append(("the version after the upgrade", "FAILED", f"{now_at or 'unknown'}, not {nxt.version}", 0))
            return self.report(here, nxt.version, self.decide(here, f"The upgrade to {nxt.version}"))
        if not self.step(f"the final check ({test} test)", final_args(test)):
            # never rolled back for a test that fails after the upgrade (owner, 29 Nov 2026, 08:00)
            say(f"\nThe {test} test after the upgrade found faults. The upgrade to {nxt.version} stays (it is not rolled "
                f"back): look at the test's report in work/tests/. To go back to {here} if you decide to: eax rollback.",
                "yellow")
            self.steps.append(("decision", "kept", f"the {test} test failed after the upgrade: the upgrade stays", 0))
            return self.report(here, nxt.version, 1)
        say(f"\nUpgraded to {nxt.version}. For the release after it, run eax upgrade again (one release at a time).", "green")
        return self.report(here, nxt.version, 0)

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
