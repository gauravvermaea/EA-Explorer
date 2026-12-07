"""eax test upgrade (and in eax test full, after the release test): the upgrade as a site does it, from the release
before to this release's candidate, with its data, and back (Release 22, R22.12, D982).

How the automated test works (owner, 29 Nov 2026, 07:34: "I am just note sure how we will do automated testing of
this"): it uses only what is published, as a site would: the release before (its deploy repository tag and images)
and this release's candidate (R22.16: tagged v<version>-rc.N, published as a GitHub pre-release with its images, and
the deploy repository tagged the same). Nothing is built here.

  1. Which upgrade: --from (default: the newest published release before this one) to --to (default: this version's
     newest published candidate, or the release itself once out). None published yet: skipped, saying what to publish.
  2. The release before installed beside this one (<this folder>-upgrade-test, its own Docker project
     eaexplorer-upgrade-test): the deploy repository cloned at its tag, this installation stopped (they share the
     ports), the basic install run silently there (its images pulled, its smoke test).
  3. Content made there and counted: a test project, models and content of every kind (eax drill content), and every
     table and file's fingerprint (eax drill fingerprint).
  4. The upgrade there, as a site runs it: eax upgrade --from <before> --to <candidate> --channel rc, the DR check with
     the smoke test, the upgrade, the smoke test after; nobody asked (a failure is left, then rolled back in step 6).
  5. Checked: the version there is the candidate; the content reads back the same (eax drill content-check); the
     fingerprints compared (a difference is a warning, as in the DR drill); the database at the newest migration, and
     what each release after the one upgraded from brought made, used and removed there (D1109; owner, 6 Dec 2026,
     10:17: "this is a good case for it with code, tests and DB updating": Release 17's operating models, made in the
     test's project after the upgrade from 16.5.0; the API's features command, FEATURES in eax/testing/backup_restore.py).
  6. The rollback: eax rollback there; the version back to the release before and the content the same.
  7. Everything it made removed (its containers and volumes, the DR copy's; the folder kept for reading, emptied next
     time); this installation started again.

It runs whatever release this installation is on (owner, 6 Dec 2026, 10:18: "Even when any other release is running
this upgrade can be tested"): the upgrade is between published releases in a folder and Docker project of its own;
this installation is only stopped for the ports and started again at the end. --from and --to choose another pair.

The report: work/tests/upgrade-test-<time>/report.md. Nothing it prints holds a password."""
from __future__ import annotations

import json
import os
import shutil
import stat
import sys
from datetime import UTC, datetime
from pathlib import Path

from . import releases as R
from .command_tests import launcher
from .core import ROOT, WORK, say, version
from .release_test import Test, _last, basic_command

PROJECT = "eaexplorer-upgrade-test"
MARK = ".eax-upgrade-test"
DEPLOY_REPO = "https://github.com/gauravvermaea/EA-Explorer-Deploy"


def upgrade_folder(root: Path = ROOT) -> Path:
    """Beside this installation, never inside it."""
    return root.parent / f"{root.name}-upgrade-test"


def pick(published: list[dict], ver: str, frm: str = "", to: str = "") -> tuple[str, str, str]:
    """The release before and the candidate (pure): (from, to, why skipped). published: GitHub Releases as
    releases.github_releases gives them."""
    finals = sorted({r["version"] for r in published if not R.is_rc(r["version"]) and R.parse(r["version"])}, key=R.parse)
    if not frm:
        before = [v for v in finals if R.parse(v) < R.parse(R.base(ver))]
        frm = before[-1] if before else ""
    if not frm:
        return "", "", f"no published release before {ver} to upgrade from"
    if R.below_floor(frm):
        return "", "", R.below_floor(frm)
    if not to:
        mine = [r["version"] for r in published if R.base(r["version"]) == R.base(ver)]
        to = max(mine, key=R.parse) if mine else ""
    if not to:
        return frm, "", (f"{ver} has no published candidate yet: tag v{R.base(ver)}-rc.1 (python tools/release.py commands "
                         f"{R.base(ver)}-rc.1), let Publish images finish, tag the deploy repository the same, then run "
                         "this again")
    return frm, to, ""


def leftover(folder: Path) -> bool:
    """A folder an earlier test could not empty: no marker left, only the deploy repository's .git (Windows keeps git's
    read-only files when a plain delete is used: the upgrade test of 5 Dec 2026 found it so, D1105)."""
    try:
        names = {p.name for p in folder.iterdir()}
    except OSError:
        return False
    return names <= {".git"}


def remove_tree(folder: Path) -> bool:
    """The folder removed, read-only files too (git's objects on Windows: their read-only mark cleared, then removed
    again); whether it is gone. Never raises."""
    def again(func, path, _exc) -> None:
        try:
            os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
            os.chmod(os.path.dirname(path), stat.S_IRWXU)
            func(path)
        except OSError:
            pass
    if folder.exists():
        try:
            try:                         # eax runs on the laptop's own Python: onexc from 3.12, onerror before it
                shutil.rmtree(folder, onexc=again)
            except TypeError:
                shutil.rmtree(folder, onerror=again)
        except OSError:
            pass
    return not folder.exists()


def there_eax(folder: Path) -> list[str]:
    """eax in the test's installation (pure)."""
    return ["cmd.exe", "/c", str(folder / "eax.cmd")] if os.name == "nt" else ["bash", str(folder / "eax.sh")]


def set_setting(env_file: Path, name: str, value: str) -> None:
    """One setting written into a config file (added when missing)."""
    lines = env_file.read_text(encoding="utf-8").splitlines() if env_file.exists() else []
    lines = [ln for ln in lines if not ln.startswith(f"{name}=")] + [f"{name}={value}"]
    env_file.write_text("\n".join(lines) + "\n", encoding="utf-8")


def installed_there(folder: Path) -> str:
    """The version the test's installation runs (what its last update installed, else its folder's)."""
    try:
        v = json.loads((folder / "work" / "updates" / "installed.json").read_text(encoding="utf-8")).get("version", "")
        if v:
            return v
    except (OSError, ValueError):
        pass
    import re
    toml = folder / "services" / "api" / "version.toml"
    m = re.search(r'^version\s*=\s*"([^"]+)"', toml.read_text(encoding="utf-8"), re.M) if toml.exists() else None
    return m.group(1) if m else ""


def newest_migration(root: Path = ROOT) -> str:
    """The newest migration of this code (its revision), which the candidate's database should be at."""
    import re
    revs = []
    for p in (root / "services" / "api" / "migrations" / "versions").glob("[0-9][0-9][0-9][0-9]_*.py"):
        m = re.search(r'^revision = "([^"]+)"', p.read_text(encoding="utf-8"), re.MULTILINE)
        if m:
            revs.append(m.group(1))
    return max(revs) if revs else ""


def features_there(folder: Path, state_file: Path, frm: str, env: dict, run=None) -> dict:
    """The API's features command in the test's installation (its own Docker project): the state given on standard
    input (it holds the test accounts' tokens: never on a command line, never printed); its JSON answer."""
    import subprocess
    run = run or subprocess.run
    try:
        state = json.loads(state_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"error": f"no content state in {state_file.name}: the content was not made"}
    cmd = ["docker", "compose", "-p", PROJECT, "exec", "-T", "api", "python", "-m", "eax.testing.backup_restore", "features"]
    try:
        r = run(cmd, cwd=folder, env=env, input=json.dumps({**state, "from": frm}), stdout=subprocess.PIPE,
                text=True, encoding="utf-8", errors="replace", timeout=1800, check=False)
    except subprocess.TimeoutExpired:
        return {"error": "no answer after 30 minutes"}
    except FileNotFoundError:
        return {"error": "docker is not installed or not on the PATH"}
    for line in reversed((r.stdout or "").splitlines()):
        if line.strip().startswith("{"):
            try:
                return json.loads(line)
            except ValueError:
                break
    return {"error": f"no answer (exit {r.returncode}): an API older than the features command?"}


def check_features(t: Test, got: dict, frm: str, to: str, head: str) -> None:
    """Step 5's last checks recorded: the migration, then what the releases after frm brought."""
    mig = got.get("migration") or ""
    if head and mig:
        same = mig == head
        t.rec(f"5 the database at the newest migration ({head})", True if same else ("warn" if R.base(to) != R.base(version()) else False),
              f"it is at {mig}" + ("" if same else (" (the candidate is not this code: a warning)" if R.base(to) != R.base(version()) else "")))
    else:
        t.rec("5 the database at the newest migration", False, got.get("error") or "no migration read")
    checked = got.get("checked") or []
    if got.get("error") or checked:
        t.rec(f"5 what the releases after {frm} brought works there: {'; '.join(checked) or 'nothing checked'}",
              not got.get("error"), got.get("error") or f"{sum(1 for m in got.get('made') or [] if m.get('ok'))} steps")
    else:
        t.rec(f"5 nothing new to check from {frm} to {to}", None, "no release in between brought a check (FEATURES)")


def run(t: Test, frm: str, to: str) -> None:
    """Steps 2 to 7 (see the module); this installation is started again whatever happens."""
    f = t.folder
    stopped = False
    env = {**os.environ, "EAX_NONINTERACTIVE": "1", "EAX_NO_BROWSER": "1", "COMPOSE_PROJECT_NAME": PROJECT}
    eax = there_eax(f)
    state, before, after = f / "work" / "upgrade-test-state.json", f / "work" / "before.json", f / "work" / "after.json"
    try:
        # 2. the release before, installed beside this one
        if f.exists() and not (f / MARK).exists() and not leftover(f):
            t.rec("2 the release before installed", False, f"{f} is there and not this test's: move it away")
            return
        if f.exists():
            t.sh("an earlier test's containers removed", ["docker", "compose", "-p", PROJECT, "down", "-v", "--remove-orphans"], seconds=900)
            if not remove_tree(f):
                t.rec("2 the earlier test's folder removed", False,
                      f"{f} could not be removed (a file in it still open?): close what uses it, or delete it by hand")
                return
        code, out = t.sh("the deploy repository at the release before",
                         ["git", "clone", "-q", "--depth", "1", "--branch", f"v{frm}", DEPLOY_REPO, str(f)], seconds=900)
        if not t.rec(f"2 the deploy repository cloned at v{frm}", code == 0, _last(out)):
            return
        (f / MARK).write_text("made by eax test upgrade; emptied by the next one\n", encoding="utf-8")
        (f / "work").mkdir(exist_ok=True)
        (f / "work" / "compose-project").write_text(PROJECT + "\n", encoding="utf-8")
        code, out = t.sh("this installation stopped", [*launcher(), "stop"], seconds=900)
        stopped = True
        t.rec("2 this installation stopped (its data kept)", code == 0, _last(out))
        code, out = t.sh("the basic install of the release before", basic_command(f), cwd=f, env=env, seconds=2 * 3600)
        if not t.rec(f"2 {frm} installed by the basic install (silent), its smoke test passed",
                     code == 0 and "READY: the smoke test passed" in out, _last(out)):
            return
        set_setting(f / "work" / "eaexplorer.env", "EAX_UPDATE_RC", "on")          # the candidate is a pre-release
        # 3. content made and counted
        code, out = t.sh("content made", [*eax, "drill", "content", str(state)], cwd=f, env=env, seconds=1800)
        if not t.rec("3 content of every kind made there", code == 0, _last(out)):
            return
        code, out = t.sh("counted before", [*eax, "drill", "fingerprint", str(before)], cwd=f, env=env, seconds=1800)
        t.rec("3 every table and file counted", code == 0, _last(out))
        # 4. the upgrade, as a site runs it
        code, out = t.sh("the upgrade", [*eax, "upgrade", "--from", frm, "--to", to, "--channel", "rc",
                                         "--dr-test", "smoke", "--test", "smoke", "--yes"], cwd=f, env=env, seconds=4 * 3600)
        upgraded = t.rec(f"4 eax upgrade {frm} -> {to}: the DR check, the upgrade, the smoke test after", code == 0, _last(out))
        # 5. checked
        now = installed_there(f)
        t.rec(f"5 the version there is {to}", now == to, f"it is {now or 'unknown'}")
        if upgraded:
            code, out = t.sh("content read back", [*eax, "drill", "content-check", str(state)], cwd=f, env=env, seconds=1800)
            t.rec("5 the content reads back the same after the upgrade", code == 0, _last(out))
            t.sh("counted after", [*eax, "drill", "fingerprint", str(after)], cwd=f, env=env, seconds=1800)
            code, out = t.sh("compared", [*eax, "drill", "compare", str(before), str(after)], cwd=f, env=env, seconds=600)
            t.rec("5 the counts compared with before (a difference is a warning)", True if code == 0 else None, _last(out))
            check_features(t, features_there(f, state, frm, env), frm, to, newest_migration())
        # 6. the rollback
        code, out = t.sh("the rollback", [*eax, "rollback", "--yes"], cwd=f, env=env, seconds=3 * 3600)
        t.rec(f"6 eax rollback: back to {frm}", code == 0 and installed_there(f) == frm,
              f"{_last(out)}; the version there: {installed_there(f) or 'unknown'}")
        code, out = t.sh("content after the rollback", [*eax, "drill", "content-check", str(state)], cwd=f, env=env, seconds=1800)
        t.rec("6 the content reads back the same after the rollback", code == 0, _last(out))
    finally:
        # 7. what it made removed; this installation started again
        if f.exists():
            t.sh("the DR copy removed", [*eax, "drill", "remove-copy", "eaexplorer-dr"], cwd=f, env=env, seconds=900)
        t.sh("its containers and volumes removed", ["docker", "compose", "-p", PROJECT, "down", "-v", "--remove-orphans"], seconds=900)
        if stopped:
            code, out = t.sh("this installation started again", [*launcher(), "up", "--wait-all"], seconds=3600)
            t.rec("7 this installation started again", code == 0, _last(out))


def write_report(t: Test, frm: str, to: str, skipped: str) -> bool:
    """report.json and report.md; whether it passed (a skip is not a failure)."""
    t.dir.mkdir(parents=True, exist_ok=True)
    failed = [r for r in t.results if r["ok"] is False]
    passed = not failed
    rep = {"passed": passed, "skipped": skipped, "from": frm, "to": to, "folder": str(t.folder),
           "minutes": round((t.clock() - t.started) / 60, 1), "results": t.results, "commands": t.commands}
    (t.dir / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    md = ["# eax test upgrade", "",
          (f"SKIPPED: {skipped}." if skipped else
           f"{'PASSED' if passed else 'FAILED'} in {rep['minutes']} minutes: {frm} -> {to} and back, in {t.folder}."), "",
          "| Step | Result | Detail |", "|---|---|---|"]
    md += [f"| {r['name']} | {'pass' if r['ok'] is True else 'warn' if r['ok'] == 'warn' else 'skip' if r['ok'] is None else 'FAIL'} | "
           f"{str(r['detail']).replace('|', '/')[:300]} |" for r in t.results]
    md += ["", "## The commands run", "", "| What | Exit | Seconds |", "|---|---|---|"]
    md += [f"| {c['what']} | {c['exit']} | {c['seconds']} |" for c in t.commands]
    (t.dir / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return passed


def main(args: list[str], published=None) -> int:
    """eax test upgrade [--from <version>] [--to <version>]: it asks nothing."""
    opt = lambda n: args[args.index(n) + 1] if n in args and args.index(n) + 1 < len(args) else ""  # noqa: E731
    rdir = WORK / "tests" / f"upgrade-test-{datetime.now(UTC).strftime('%Y%m%dT%H%M%SZ')}"
    t = Test(upgrade_folder(), rdir, True)
    try:
        rel = published if published is not None else R.github_releases(R.DEFAULT_REPO)
    except R.ReleaseError as exc:
        t.rec("1 the published releases read", False, str(exc))
        write_report(t, "", "", "")
        return 1
    frm, to, skipped = pick(rel, version(), opt("--from"), opt("--to"))
    if skipped:
        t.rec("1 which upgrade", None, skipped)
        write_report(t, frm, to, skipped)
        say(f"The upgrade test is skipped: {skipped}.", "yellow")
        return 0
    t.rec(f"1 which upgrade: {frm} -> {to}", True)
    say(f"The upgrade test: {frm} installed in {t.folder} from the deploy repository, content made, upgraded to {to} the "
        "way a site does it (DR check, upgrade, smoke test), checked, rolled back and checked, then removed and this "
        "installation started again. About one to two hours.", "cyan")
    run(t, frm, to)
    passed = write_report(t, frm, to, "")
    say(f"The upgrade test {'PASSED' if passed else 'FAILED'}. Report: {(rdir / 'report.md').relative_to(ROOT)}",
        "green" if passed else "red")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
