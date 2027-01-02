"""eax test lifecycle (and in eax test full, after the release pack test): backups, restores, DR and upgrades end to end,
on an installation made as a site makes it, with eax commands only (D1198; owner, 15 Dec 2026, 09:46: "I am really
worried about backup restores dr and upgrade reliabilities. Can you add end to end scenario testings for each of these
using command line only as a part of tests. The upgrade test issues we found are scarey"; 09:50: "we dont have a concept
of rollback, if things break we will roll back from a DR pack. SO your testing for rollback should create a dr pack and
rollback to it").

Why: the backup, restore and DR tests ran on the development installation, built from the code. The full test of 15 Dec
2026 found what only an installation made from the deploy repository (its images pulled, nothing built) shows: its smoke
test could not run (D1197). Here every scenario runs on such an installation, beside this one (<this folder>-lifecycle,
its own Docker project eaexplorer-lifecycle), this installation stopped for the ports and started again at the end.

  L1  the newest published release (N) installed by the basic install, silent, with its smoke test; content of every
      kind made and every table and file counted (eax drill content, eax drill fingerprint)
  L2  before the upgrade, the way back made: eax dr-pack (the backup, the version, the env file and the code, each
      checked), and an infrastructure backup tagged lifecycle-before
  L3  upgraded to this code (its deploy files, its images, the API upgrading the database as it starts), its smoke test;
      the content reads back the same and the counts compared
  L4  rolled back from the DR pack (there is no other rollback, owner 09:50): this installation stopped, dr/eax-dr -Pack
      into a new folder beside it (its own Docker project): checked against the pack's fingerprint by eax-dr itself, the
      version there N, the content there as it was; then that copy removed and this code started again
  L5  a backup of the release before (lifecycle-before) restored on this code: it must restore (an older backup onto
      newer code is restored; only a newer one onto older code is refused; D1200); EA Explorer answers at this code's
      version, sign-in works and the content is there
  L6  a full backup and restore on this code: eax backup lifecycle-b1, more content made after it, eax restore
      lifecycle-b1 --what full --yes: the content before it is back, the content made after it is gone
  L7  model, project and application backups and restores, case by case: eax test backup-cases there (C0 to C15)
  L8  the DR drill there: dr/eax-drill --smoke-after --strict --then-back (a backup, a DR copy restored beside it, signed
      in to, compared and smoke-tested, the installation started again), with the time to recover
  L9  updates that cannot happen change nothing: eax update --to a version that is not published is refused, and no
      update is left failed or running (eax update --status); the content the same after it
  L10 everything it made removed (containers and volumes, the DR copies; the folders removed at the end, their
      logs kept in the report's folder, D1370); this installation started again, whatever happened

Each scenario is a result of its own: one that fails does not hide the others (a scenario that needs one before it is
skipped, saying so). The report: work/tests/lifecycle-<time>/report.md. Hours. Nothing it prints holds a password.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

from . import releases as R
from . import upgrade_test as UT
from .command_tests import launcher
from .core import ROOT, WORK, say, version
from .release_test import WARN, Test, _last, start_again, word

PROJECT = "eaexplorer-lifecycle"
BACK = "eaexplorer-lifecycle-back"           # the copy rolled back to from the DR pack (L4)
DR_COPY = "eaexplorer-dr"                    # the drill's DR copy (L8)
MARK = ".eax-lifecycle-test"
beside, dr_tool, json_line = UT.beside, UT.dr_tool, UT.json_line      # shared with the upgrade test (D1200)


def lifecycle_folder(root: Path = ROOT) -> Path:
    """Beside this installation, never inside it."""
    return root.parent / f"{root.name}-lifecycle"




def env_for(project: str = PROJECT) -> dict:
    """Every command in the test's installation: nobody asked, no browser, its own Docker project, never a clean
    rebuild's pull of everything (D1159)."""
    return {**{k: v for k, v in os.environ.items() if k != "EAX_BUILD_PULL"}, "EAX_NONINTERACTIVE": "1",
            "EAX_NO_BROWSER": "1", "COMPOSE_PROJECT_NAME": project}




def newest_release(published: list[dict], ver: str, floor: str = "") -> str:
    """The newest published release before this code's version (pure); floor or newer (D1383: on Linux)."""
    starts = UT.starts_for(published, ver, 1, floor)
    return starts[0] if starts else ""




class Life:
    """The scenarios' shared state: which passed, so one that needs it knows."""

    def __init__(self, t: Test, n: str):
        self.t, self.n, self.f = t, n, t.folder
        self.ok: dict[str, bool] = {}
        self.eax = UT.there_eax(self.f)
        self.env = env_for()
        state, before, after = UT.files(self.f)
        self.state, self.before, self.after = state, before, after
        self.more = self.f / "work" / "lifecycle-more.json"     # the content made after a backup (L6)
        self.pack = beside(self.f, "drpack")

    def sh(self, what: str, args: list[str], seconds: int = 3600, cwd: Path | None = None, env: dict | None = None):
        """An eax command in the test's installation."""
        return self.t.sh(what, [*self.eax, *args], cwd=cwd or self.f, env=env or self.env, seconds=seconds)

    def needs(self, name: str, *before: str) -> bool:
        """Whether the scenarios this one needs passed; when not, it is skipped, saying which."""
        missing = [b for b in before if not self.ok.get(b)]
        if missing:
            self.t.rec(f"{name}: skipped", None, f"it needs {', '.join(missing)}, which did not pass")
            return False
        return True

    def result(self, key: str, start: int) -> bool:
        """A scenario passed when it recorded something and nothing it recorded failed."""
        got = self.t.results[start:]
        self.ok[key] = bool(got) and not any(r["ok"] is False for r in got)
        return self.ok[key]


# ---------------------------------------------------------------- the scenarios
def l1_install(life: Life) -> None:
    """L1: the newest release installed as a site installs it, its smoke test, content made and counted."""
    t, start = life.t, len(life.t.results)
    f = life.f
    if f.exists() and not (f / MARK).exists() and not UT.leftover(f):
        t.rec("L1 the release installed", False, f"{f} is there and not this test's: move it away")
        return
    if f.exists():
        t.sh("an earlier test's containers removed", ["docker", "compose", "-p", PROJECT, "down", "-v", "--remove-orphans"], seconds=900)
        UT.drop_volumes(t, PROJECT)              # D1250
        if not UT.remove_tree(f):
            t.rec("L1 the earlier test's folder removed", False, f"{f} could not be removed (a file in it still open?)")
            return
    code, out = t.sh("the deploy repository at the release", ["git", "clone", "-q", "--depth", "1", "--branch",
                                                             f"v{life.n}", R.deploy_source(UT.DEPLOY_REPO, f"v{life.n}"), str(f)],
                     seconds=900)
    if not t.rec(f"L1 the deploy repository cloned at v{life.n}", code == 0, _last(out)):
        life.result("L1", start)
        return
    (f / MARK).write_text("made by eax test lifecycle; emptied by the next one\n", encoding="utf-8")
    (f / "work").mkdir(exist_ok=True)
    (f / "work" / "compose-project").write_text(PROJECT + "\n", encoding="utf-8")
    if UT.install(t, life.n, life.env, "L1") and UT.content(t, life.env, "L1"):
        pass
    life.result("L1", start)


def l2_way_back(life: Life) -> None:
    """L2: the DR pack and a backup of the release before, made before the upgrade."""
    t, start = life.t, len(life.t.results)
    if not life.needs("L2 the way back made", "L1"):
        return
    if life.pack.exists() and not UT.remove_tree(life.pack):
        t.rec("L2 the earlier DR pack removed", False, f"{life.pack} could not be removed")
        life.result("L2", start)
        return
    code, out = life.sh("the DR pack", ["dr-pack", str(life.pack)], seconds=2 * 3600)
    t.rec(f"L2 eax dr-pack: the backup, version {life.n}, the env file and the code, each checked",
          code == 0 and (life.pack / "PACK.sha256").is_file(), _last(out))
    code, out = life.sh("a backup of the release before", ["backup", "lifecycle-before"], seconds=2 * 3600)
    t.rec("L2 eax backup lifecycle-before (on the release before)", code == 0, _last(out))
    life.result("L2", start)


def l3_upgrade(life: Life) -> None:
    """L3: upgraded to this code; its smoke test, the content and the counts."""
    t, start = life.t, len(life.t.results)
    if not life.needs("L3 upgraded to this code", "L1"):
        return
    if UT.to_code(t, "L3", life.n, life.env):
        UT.checked(t, f"L3 at {UT.code_label()}", life.n, version(), life.env, False)
    life.result("L3", start)


def l4_back_from_the_dr_pack(life: Life) -> None:
    """L4: rolled back from the DR pack into a new folder; the version and the content as they were; then this code
    started again."""
    t, start = life.t, len(life.t.results)
    if not life.needs("L4 rolled back from the DR pack", "L2", "L3"):
        return
    back = beside(life.f, "back")
    if back.exists() and not UT.remove_tree(back):
        t.rec("L4 the earlier copy's folder removed", False, f"{back} could not be removed")
        life.result("L4", start)
        return
    code, out = life.sh("this code stopped (the copy uses the same ports)", ["stop"], seconds=900)
    t.rec("L4 the upgraded installation stopped (its data kept)", code == 0, _last(out))
    try:
        code, out = t.sh("rolled back from the DR pack", dr_tool(life.f, "eax-dr", ["--pack", str(life.pack), "--install",
                                                                                     str(back), "--project", BACK]),
                         cwd=life.f, env=env_for(BACK), seconds=3 * 3600)
        if t.rec("L4 dr/eax-dr from the DR pack into a new folder: built, restored, checked against the pack's fingerprint",
                 code == 0, _last(out)):
            there = UT.there_eax(back)
            v = UT.installed_there(back)
            code, out = t.sh("the version there", [*there, "drill", "info"], cwd=back, env=env_for(BACK), seconds=300)
            got = json_line(out).get("version") or v
            t.rec(f"L4 the copy rolled back to runs {life.n}", got == life.n, f"it runs {got or 'unknown'}")
            code, out = t.sh("its content", [*there, "drill", "content-check", str(life.state)], cwd=back,
                             env=env_for(BACK), seconds=1800)
            t.rec("L4 the content there is as it was before the upgrade", *UT.read_back(code, out, life.state))
            code, out = t.sh("a sign-in there", [*there, "drill", "signin"], cwd=back, env=env_for(BACK), seconds=600)
            t.rec("L4 sign-in works there", code == 0 and not json_line(out).get("error"), _last(out))
    finally:
        t.sh("the copy rolled back to removed", [*life.eax, "drill", "remove-copy", BACK], cwd=life.f, env=life.env, seconds=900)
        code, out = life.sh("this code started again", ["up", "--wait-all"], seconds=2 * 3600)
        t.rec("L4 the upgraded installation started again", code == 0, _last(out))
    life.result("L4", start)


def l5_old_backup(life: Life) -> None:
    """L5: the release before's backup restored on this code, and working (D1200: a refusal fails)."""
    t, start = life.t, len(life.t.results)
    if not life.needs("L5 a backup of the release before, on this code", "L2", "L3"):
        return
    code, out = life.sh("the release before's backup restored", ["restore", "lifecycle-before", "--what", "full", "--yes"],
                        seconds=2 * 3600)
    # an older backup onto newer code is restored (S10, docs/backup-restore; only a newer backup onto older code is
    # refused): a refusal here is a failure (D1200)
    t.rec("L5 eax restore lifecycle-before on this code: restored", code == 0, _last(out))
    if code != 0:                    # still: the installation must answer as it was
        life.sh("started (if the failure left it stopped)", ["up", "--wait-all"], seconds=2 * 3600)
    code, out = life.sh("its version", ["drill", "info"], seconds=300)
    got = json_line(out).get("version", "")
    t.rec(f"L5 EA Explorer answers at this code's version ({version()})", got == version(), f"it says {got or 'nothing'}")
    code, out = life.sh("a sign-in", ["drill", "signin"], seconds=600)
    t.rec("L5 sign-in works", code == 0 and not json_line(out).get("error"), _last(out))
    code, out = life.sh("the content", ["drill", "content-check", str(life.state)], seconds=1800)
    t.rec("L5 the content made on the release before is there", *UT.read_back(code, out, life.state))
    life.result("L5", start)


def l6_backup_and_restore(life: Life) -> None:
    """L6: a full backup and restore on this code: what came after the backup is gone, what was before is back."""
    t, start = life.t, len(life.t.results)
    if not life.needs("L6 a full backup and restore", "L3"):
        return
    code, out = life.sh("a full backup", ["backup", "lifecycle-b1"], seconds=2 * 3600)
    if not t.rec("L6 eax backup lifecycle-b1", code == 0, _last(out)):
        life.result("L6", start)
        return
    code, out = life.sh("more content after it", ["drill", "content", str(life.more)], seconds=1800)
    made = t.rec("L6 more content made after the backup", code == 0, _last(out))
    code, out = life.sh("the backup restored", ["restore", "lifecycle-b1", "--what", "full", "--yes"], seconds=2 * 3600)
    if t.rec("L6 eax restore lifecycle-b1 --what full --yes", code == 0, _last(out)):
        code, out = life.sh("the content before it", ["drill", "content-check", str(life.state)], seconds=1800)
        t.rec("L6 the content from before the backup is back", *UT.read_back(code, out, life.state))
        if made:
            code, out = life.sh("the content after it", ["drill", "content-check", str(life.more)], seconds=1800)
            t.rec("L6 the content made after the backup is gone", code != 0, "still there" if code == 0 else "gone")
    life.result("L6", start)


def l7_cases(life: Life) -> None:
    """L7: model, project and application backups and restores, case by case, there."""
    t, start = life.t, len(life.t.results)
    if not life.needs("L7 model, project and application backups", "L3"):
        return
    code, out = life.sh("the backup cases there", ["test", "backup-cases"], seconds=3 * 3600)
    t.rec("L7 eax test backup-cases (C0 to C15) on the installation made from the deploy repository", code == 0, _last(out))
    life.result("L7", start)


def l8_drill(life: Life) -> None:
    """L8: the DR drill there, smoke-tested, strict, then back."""
    t, start = life.t, len(life.t.results)
    if not life.needs("L8 the DR drill", "L3"):
        return
    dr, temp = beside(life.f, "dr"), beside(life.f, "dr-temp")
    for d in (dr, temp):
        if d.exists():
            UT.remove_tree(d)
    code, out = t.sh("the DR drill", dr_tool(life.f, "eax-drill", ["--install", str(life.f), "--dr", str(dr), "--temp",
                                                                    str(temp), "--smoke-after", "--strict", "--then-back"]),
                     cwd=life.f, env=life.env, seconds=4 * 3600)
    t.rec("L8 dr/eax-drill: a backup, a DR copy restored beside it, signed in to, compared and smoke-tested, then back",
          code == 0, _last(out))
    t.sh("the drill's DR copy removed", [*life.eax, "drill", "remove-copy", DR_COPY], cwd=life.f, env=life.env, seconds=900)
    life.result("L8", start)


def l9_impossible_update(life: Life) -> None:
    """L9: an update to a version that is not published is refused; nothing is left failed or running."""
    t, start = life.t, len(life.t.results)
    if not life.needs("L9 an update that cannot happen", "L3"):
        return
    code, out = life.sh("an update to a version that is not there", ["update", "--channel", "prod", "--to", "99.0.0", "--yes"],
                        seconds=1800)
    t.rec("L9 eax update --to 99.0.0 is refused", code != 0, _last(out))
    code, out = life.sh("the update status", ["update", "--status"], seconds=600)
    stuck = any(w in out for w in (": running (", ": failed (", ": rolling-back ("))
    t.rec("L9 no update is left failed or running", code == 0 and not stuck, _last(out))
    code, out = life.sh("the content", ["drill", "content-check", str(life.state)], seconds=1800)
    t.rec("L9 the content the same after it", *UT.read_back(code, out, life.state))
    life.result("L9", start)


SCENARIOS = (l1_install, l2_way_back, l3_upgrade, l4_back_from_the_dr_pack, l5_old_backup, l6_backup_and_restore,
             l7_cases, l8_drill, l9_impossible_update)


KEPT = ("l6", "l7", "l8", "l9")     # this code's images checked still to be there before each of these (D1350)


def code_images_kept(t: Test, before: str, previous: str, head: str = "") -> bool:
    """Before a scenario that needs this code (D1350): eaexplorer/api:<this version> still has this code's newest
    migration. The full test of 29 Dec 2026: at L8 the DR copy's API was the published 19.6.0 under that name (it has
    no 0160, D1321) and never started after the restore ("Can't locate revision 0160_r19_9_dr04_counted_once"); and at
    L9 eax update --to 99.0.0 answered as the published ops does, from before D1318. Something between L3 and L8 put
    the published images over this code's under the same names. When so: a warning naming the step it happened after,
    and this code's images built again (the build cache makes it quick), so the scenario tests this code. Whether it
    was there (or built again)."""
    head = head or UT.newest_migration()
    if not head:
        return True
    img = f"eaexplorer/api:{version()}"
    code, out = t.sh(f"this code's images still there before {before}", ["docker", "run", "--rm", "--entrypoint", "ls",
                                                                          img, "migrations/versions"], seconds=600)
    if code == 0 and f"{head}.py" in out.split():
        return True
    t.rec(f"before {before}: this code's images are the ones there", WARN,
          f"{img} has no {head}: the published images were put over this code's after {previous}; built again")
    return UT.code_images(t)


def run(t: Test, n: str, scenarios=SCENARIOS) -> Life:
    """Every scenario, this installation stopped once and started again whatever happens (L10)."""
    life = Life(t, n)
    stopped = False
    try:
        if not UT.code_images(t):
            return life
        code, out = t.sh("this installation stopped", [*launcher(), "stop"], seconds=900)
        stopped = True
        t.rec("this installation stopped (its data kept)", code == 0, _last(out))
        last = ""
        for s in scenarios:
            key = s.__name__[:2]
            if key in KEPT and last:
                code_images_kept(t, key.upper(), last.upper())
            s(life)
            last = key
    finally:
        if life.f.exists():
            t.sh("the drill's DR copy removed", [*life.eax, "drill", "remove-copy", DR_COPY], cwd=life.f, env=life.env, seconds=900)
        t.sh("its containers and volumes removed", ["docker", "compose", "-p", PROJECT, "down", "-v", "--remove-orphans"], seconds=900)
        UT.drop_volumes(t, PROJECT)              # those compose did not make itself too (D1250)
        t.sh("the copy's containers and volumes removed", ["docker", "compose", "-p", BACK, "down", "-v", "--remove-orphans"], seconds=900)
        UT.drop_volumes(t, BACK)
        if stopped:
            start_again(t, "L10 this installation started again", launcher())
    return life


def write_report(t: Test, n: str, life: Life | None, skipped: str = "") -> bool:
    """report.json and report.md; whether it passed (a skip is not a failure)."""
    t.dir.mkdir(parents=True, exist_ok=True)
    passed = not [r for r in t.results if r["ok"] is False]
    minutes = round((t.clock() - t.started) / 60, 1)
    scen = life.ok if life else {}
    rep = {"passed": passed, "skipped": skipped, "release": n, "code": version(), "folder": str(t.folder), "minutes": minutes,
           "scenarios": scen, "results": t.results, "commands": t.commands}
    (t.dir / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    md = ["# eax test lifecycle", "",
          (f"SKIPPED: {skipped}." if skipped else
           f"{'PASSED' if passed else 'FAILED'} in {minutes} minutes: {n} installed as a site installs it, then this code "
           f"({version()}), in {t.folder}."), ""]
    if scen:
        md += ["| Scenario | Result |", "|---|---|", *[f"| {k} | {'passed' if v else 'FAILED'} |" for k, v in scen.items()], ""]
    md += ["| Step | Result | Detail |", "|---|---|---|"]
    md += [f"| {r['name']} | {word(r['ok'])} | {str(r['detail']).replace('|', '/')[:300]} |" for r in t.results]
    md += ["", "## The commands run", "", "| What | Exit | Seconds |", "|---|---|---|"]
    md += [f"| {c['what']} | {c['exit']} | {c['seconds']} |" for c in t.commands]
    (t.dir / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return passed


# the first release whose own DR pack can be made on Linux (D1399): the lifecycle test's L2 is the release's own eax
# dr-pack, and until 19.6.2 its backup kept the config file's copy root's and private (the server's full test of 2 Jan
# 2027: 19.6.0, "Permission denied: .../config/eaexplorer.env"). Released code cannot change: on Linux the lifecycle
# starts from this release (the upgrade test, which never makes the old release's DR pack, from UT.LINUX_FROM)
LINUX_LIFECYCLE_FROM = "19.6.2"


def main(args: list[str], published=None, linux: bool | None = None) -> int:
    """eax test lifecycle [--from <version>]: it asks nothing. On Linux from LINUX_LIFECYCLE_FROM only (D1383, D1399)."""
    floor = LINUX_LIFECYCLE_FROM if UT.linux_floor(linux) else ""
    opt = lambda n: args[args.index(n) + 1] if n in args and args.index(n) + 1 < len(args) else ""  # noqa: E731
    rdir = WORK / "tests" / f"lifecycle-{datetime.now(UTC).strftime('%Y%m%dT%H%M%SZ')}"
    t = Test(lifecycle_folder(), rdir, True)
    try:
        R.use_local(ROOT)          # the releases from the local folders, never GitHub (D1275)
        rel = published if published is not None else R.github_releases(R.DEFAULT_REPO)
    except R.ReleaseError as exc:
        t.rec("which release", False, str(exc))
        write_report(t, "", None)
        return 1
    n = opt("--from") or newest_release(rel, version(), floor)
    why = UT.cannot_start(n, floor) if n and floor else ""
    if not n or why:
        why = why or (f"no published release from {floor} to start from on Linux: the releases before it cannot make "
                      "their own DR pack here (D1383, D1399); they are tested on Windows" if floor and newest_release(rel, version())
                      else f"no published release before {version()} to start from")
        write_report(t, n if why and n else "", None, why)
        say(f"The lifecycle test is skipped: {why}.", "yellow")
        return 0
    say(f"The lifecycle test (D1198): {n} installed as a site installs it beside this one ({t.folder}), its DR pack, then "
        f"this code ({version()}), rolled back from the DR pack, the old backup on the new code, a full backup and "
        "restore, the backup cases, the DR drill and an update that cannot happen; eax commands only. Hours.", "cyan")
    life = run(t, n)
    # its folders removed, their logs kept in the report's (D1370): its own, the DR pack's, the drill's and the copy's
    from . import test_folders
    test_folders.tidy(t.folder, MARK, rdir, dr=[beside(t.folder, w) for w in ("drpack", "dr", "dr-temp", "back")])
    passed = write_report(t, n, life)
    for k, v in life.ok.items():
        say(f"  {'passed' if v else 'FAILED'}  {k}", "green" if v else "red")
    say(f"The lifecycle test {'PASSED' if passed else 'FAILED'}. Report: {(rdir / 'report.md').relative_to(ROOT)}",
        "green" if passed else "red")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
