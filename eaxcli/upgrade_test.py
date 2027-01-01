"""eax test upgrade (and in eax test full, after the release test): the upgrade as a site does it, from the release
before to this release's candidate, with its data (Release 22, R22.12, D982).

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
  4. The upgrade there, as a site runs it: eax upgrade --from <before> --to <candidate> --channel rc, the DR check with the smoke test, the
     upgrade, the smoke test after; nobody asked (a failure is left as it is).
  5. Checked: the version there is the candidate; the content reads back the same (eax drill content-check); the
     fingerprints compared (a difference is a warning, as in the DR drill); the database at the newest migration, and
     what each release after the one upgraded from brought made, used and removed there (D1109; owner, 6 Dec 2026,
     10:17: "this is a good case for it with code, tests and DB updating": Release 17's operating models, made in the
     test's project after the upgrade from 16.5.0; the API's features command, FEATURES in eax/testing/backup_restore.py).
  6. (No longer here, D1260; owner, 21 Dec 2026, 08:28: "When we test upgrade why do we also test back is that needed? We
     test DR seperately".) The way back, a DR pack made before the upgrade and restored after (D1200: there is no other
     rollback; eax rollback is never used), is proved by eax test lifecycle (L2, L4) and the DR drill (L8).
  7. Everything it made removed (its containers and volumes, the DR check's copy's; its folder and the DR check's removed
     at the end, their logs kept in the report's folder, D1370); this installation started again.

It runs whatever release this installation is on (owner, 6 Dec 2026, 10:18: "Even when any other release is running
this upgrade can be tested"): the upgrade is between published releases in a folder and Docker project of its own;
this installation is only stopped for the ports and started again at the end. --from and --to choose another pair.

Since D1347 (owner, 29 Dec 2026, 09:42: "having 3 upgrade tests makes no sense they all do the same thing. Please just do
the one from last 3 to latest") the full test proves one upgrade: from the oldest of the last 3 releases, one release at a
time to the latest (Test 2 below), so each step is proved once. What follows is how it was, kept for the two paths' code.

From the last releases, by both paths (D1194; owner, 14 Dec 2026, 16:48: "in the full test test upgrades from last 3
releases"; "They need to be updated in each release"): since D1296 (owner, 27 Dec 2026, 10:35: "Always do this for last 3
releases only") the last 3 releases counting the one tested, so the two newest published releases before it, read every
time it runs, so each release tests its own. The newest of them goes one release up (the steps above). The older one
goes to this release twice, each time from a fresh install with its own content (nothing from older releases):
  Test 1, straight to the latest: installed, content made and counted, upgraded to this release (eax upgrade latest when
     that release's eax knows it, else one eax upgrade per release on the way: an older eax moves one at a time and runs
     its smoke test after each), the smoke test, the content and the counts checked once, at the end.
  Test 2, one release at a time: installed, content made and counted, then for each release on the way: the upgrade to
     it, its smoke test, the content and the counts checked; and what the releases brought checked at the end.
--from <version> tests from that release alone; --starts N takes N releases (default 2). Hours: each start is installed
twice, and each upgrade has its DR check and smoke test.

Before a release is published (D1195; owner, 14 Dec 2026, 17:08: "We can take the last 2 published releases and the latest
code from github not published. Before we begin testing we can checkin code into github. So last 2 releases and whatever
is on main branch"): when this code's version has no published release or candidate yet, the upgrade goes to this code
instead, from the two newest published releases. This code's images are built here once (named <image>:<its version>,
as Publish images would name them); the last step to it is the one the updater makes for a site from the deploy
repository (D973), done by the test: the deploy repository's files as this code makes them put in the folder, EAX_VERSION
moved to this version, everything started (the API upgrades the database as it starts), the version recorded, then the
smoke test. The newest release goes straight to this code; the one before goes by both paths (Test 1: through the
published release between with eax upgrade, then to this code, checked at the end; Test 2: checked after each). The
code tested is checked against GitHub's main (a difference is a warning: commit and push first). The way back from this
code is proved by eax test lifecycle (L2, L4: a DR pack made before, restored after).

On Windows, from a release before HOST_UPDATE_FROM, the upgrade is this code's updater (eaxcli/hostupdate.py
--bootstrap): before it, the DR check that release's eax upgrade would have made (dr/eax-drill --strict --smoke-after
--then-back, as eaxcli/upgrade.py drill_args), so no step is ever taken without it (D1200).

The report: work/tests/upgrade-test-<time>/report.md. Nothing it prints holds a password."""
from __future__ import annotations

import json
import os
import re
import shutil
import stat
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from . import releases as R
from .command_tests import launcher
from .core import ROOT, WORK, say, version
from .release_test import WARN, Test, _last, basic_command, start_again

PROJECT = "eaexplorer-upgrade-test"
MARK = ".eax-upgrade-test"
DEPLOY_REPO = "https://github.com/gauravvermaea/EA-Explorer-Deploy"
STARTS = 2                       # the releases upgraded from (D1194; 2, D1296: owner, 27 Dec 2026, 10:35: "This is too
                                 # long - UPGRADE PATH 4 of 5: 19.0.0 ===> 19.6.0"; "Always do this for last 3 releases
                                 # only", chosen as: the last 2 published releases plus the one tested)
STARTS_TO_CODE = 2               # before a release is published: the two newest, then this code (D1195)
CODE = "code"                    # the path's last stop when it is this code (D1195)
# also from the first release of these, straight to the latest only, through every release on the way (D1197; owner,
# 15 Dec 2026, 09:33: "In upgrade tests also for now add from 18 to latest"; 19 Dec 2026, 14:27: "The test we do from 18
# to latest make that 19 to latest", D1253): from 19.0.0, the first of Release 19; nothing more while it is a start already
ALSO_FROM: tuple[str, ...] = ()  # none since D1296 (was ("19",): 19.0.0 straight to the latest); also_from() kept
# the first release whose eax update runs the updater on a Windows computer itself (D1197): an installation of an older
# release on Windows is updated with this code's updater (eaxcli/hostupdate.py --bootstrap), as its release notes say
# 19.6.1 since D1321: 19.5.0's and 19.6.0's eax upgrade went through eaxpy, which never ran the update the helper
# prepared (the full test of 27 Dec 2026: "ok in 0 minutes", still 19.5.0); the release after 19.6.0 is the first that does
HOST_UPDATE_FROM = "19.6.1"
# the first release that can upgrade itself on a Linux computer (D1383; owner, 1 Jan 2027, 08:51: "Go for Option A"): the
# releases before it save their backup's copy of the config file so that only their own containers can read it, and their
# own DR check before an upgrade is refused ("Permission denied: .../config/eaexplorer.env", the server's full tests of 31
# Dec 2026 and 1 Jan 2027). Their code is released and cannot change: on Linux the upgrade and lifecycle tests start from
# this release; the older routes are tested on Windows, where Docker Desktop maps the owners
LINUX_FROM = "19.6.0"


def on_linux() -> bool:
    """Whether this computer is a Linux one (not Windows or macOS)."""
    return sys.platform.startswith("linux")


def linux_floor(linux: bool | None = None) -> str:
    """LINUX_FROM on a Linux computer, "" elsewhere (D1383)."""
    return LINUX_FROM if (on_linux() if linux is None else linux) else ""


def cannot_start(v: str, floor: str = "") -> str:
    """Why an upgrade cannot start from v (pure): below the update floor (D982), or below floor, this computer's own
    (D1383: LINUX_FROM on Linux); "" when it can."""
    why = R.below_floor(v)
    if why or not floor or not R.parse(v or "") or R.parse(R.base(v)) >= R.parse(floor):
        return why
    return (f"{v} cannot upgrade itself on Linux: its own DR check cannot read its backup's config file there (D1383); on "
            f"Linux the upgrades are tested from {floor}, the older ones on Windows")


def upgrade_folder(root: Path = ROOT) -> Path:
    """Beside this installation, never inside it."""
    return root.parent / f"{root.name}-upgrade-test"


def pick(published: list[dict], ver: str, frm: str = "", to: str = "", floor: str = "") -> tuple[str, str, str]:
    """The release before and the candidate (pure): (from, to, why skipped). published: GitHub Releases as
    releases.github_releases gives them."""
    finals = sorted({r["version"] for r in published if not R.is_rc(r["version"]) and R.parse(r["version"])}, key=R.parse)
    if not frm:
        before = [v for v in finals if R.parse(v) < R.parse(R.base(ver))]
        frm = before[-1] if before else ""
    if not frm:
        return "", "", f"no published release before {ver} to upgrade from"
    if cannot_start(frm, floor):
        return "", "", cannot_start(frm, floor)
    if not to:
        mine = [r["version"] for r in published if R.base(r["version"]) == R.base(ver)]
        to = max(mine, key=R.parse) if mine else ""
    if not to:
        return frm, "", (f"{ver} has no published candidate yet: tag v{R.base(ver)}-rc.1 (python tools/release.py commands "
                         f"{R.base(ver)}-rc.1), let Publish images finish, tag the deploy repository the same, then run "
                         "this again")
    return frm, to, ""


def starts_for(published: list[dict], ver: str, n: int = STARTS, floor: str = "") -> list[str]:
    """The n newest published releases before ver that can be upgraded (14.8.0 or newer; floor or newer, D1383), newest
    first (pure, D1194)."""
    finals = sorted({r["version"] for r in published if not R.is_rc(r["version"]) and R.parse(r["version"])}, key=R.parse)
    before = [x for x in finals if R.parse(x) < R.parse(R.base(ver)) and not cannot_start(x, floor)]
    return list(reversed(before))[:max(n, 0)]


def also_from(published: list[dict], ver: str, starts: list[str], majors: tuple[str, ...] = ALSO_FROM,
              floor: str = "") -> list[str]:
    """The first published release of each of majors (19: 19.0.0) that can be upgraded and is not a start already
    (pure, D1197, D1253: the first, so the whole of that release line is upgraded through to the latest)."""
    finals = sorted({r["version"] for r in published if not R.is_rc(r["version"]) and R.parse(r["version"])}, key=R.parse)
    out = []
    for m in majors:
        mine = [x for x in finals if x.split(".")[0] == m and R.parse(x) < R.parse(R.base(ver)) and not cannot_start(x, floor)]
        if mine and mine[0] not in starts and mine[0] not in out:
            out.append(mine[0])
    return out


def needs_bootstrap(cur: str, windows: bool | None = None) -> bool:
    """Whether the update from cur runs with this code's updater on the computer itself (pure, D1197): on Windows, from a
    release before HOST_UPDATE_FROM, whose operations helper refuses to run the updater there."""
    windows = os.name == "nt" if windows is None else windows
    return windows and bool(R.parse(cur)) and R.parse(cur) < R.parse(HOST_UPDATE_FROM)


def to_code_starts(published: list[dict], ver: str, n: int = STARTS_TO_CODE, floor: str = "") -> list[str]:
    """Before a release is published (D1195): the n newest published releases older than this code's version."""
    return starts_for(published, ver, n, floor)


def path_from(published: list[dict], frm: str, to: str) -> list[str]:
    """The releases a site on frm passes through to reach to, one at a time, to last (pure, D1194). to may be CODE
    (D1195): every published release after frm, then this code."""
    finals = sorted({r["version"] for r in published if not R.is_rc(r["version"]) and R.parse(r["version"])}, key=R.parse)
    if to == CODE:
        return [x for x in finals if R.newer(x, frm)] + [CODE]
    return [x for x in finals if R.newer(x, frm) and R.newer(to, x)] + [to]


def code_label() -> str:
    """This code, as the reports name it: main at its version and commit."""
    import subprocess
    try:
        sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True,
                             timeout=60, check=False).stdout.strip()[:8]
    except (OSError, subprocess.TimeoutExpired):
        sha = ""
    return f"main ({version()}{', ' + sha if sha else ''})"


def code_on_github(t: Test) -> None:
    """The code tested is what is on GitHub's main, committed (D1195; owner: "Before we begin testing we can checkin code
    into github"): a difference is a warning. When the tests read the local repositories (D1275; owner, 26 Dec 2026:
    "we wont get code from github but from the local repo"), GitHub is not asked: only that it is all committed."""
    if R.local_folders():
        _c, dirty = t.sh("this code's changes", ["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT, seconds=60)
        t.rec("the code tested is committed (read from the local repository, not GitHub)", "warn" if dirty.strip() else True,
              "changes not committed: commit, then test again" if dirty.strip() else "all committed")
        return
    code, out = t.sh("GitHub's main", ["git", "ls-remote", "https://github.com/gauravvermaea/EA-Explorer", "refs/heads/main"],
                     cwd=ROOT, seconds=120)
    remote = (out.split() or [""])[0] if code == 0 else ""
    _c, head = t.sh("this code's commit", ["git", "rev-parse", "HEAD"], cwd=ROOT, seconds=60)
    _c, dirty = t.sh("this code's changes", ["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT, seconds=60)
    same = bool(remote) and remote == head.strip() and not dirty.strip()
    t.rec("the code tested is GitHub's main, committed", True if same else "warn",
          "the same" if same else f"GitHub's main {remote[:12] or 'not read'}, here {head.strip()[:12]}"
          f"{', with changes not committed' if dirty.strip() else ''}: commit and push, then test again")


def build_args() -> list[str]:
    """This code's images built as the published workflow builds them (deploy/release/docker-bake.hcl, the test runner
    among them), not with docker compose build (D1319): a site's files (tools/deploy_repo.py) leave out the mounts of
    what a published image holds (the documentation, the help, the release notes, the templates, the packs), so the
    images a compose build makes, which read those from the repository, had none: the lifecycle test's smoke test on
    this code found GET /documentation and /admin/tests answering 500 (the full test of 27 Dec 2026). A compose build
    also put those images over the release test's under the same names."""
    from .release_test import bake_command
    return bake_command()


def code_images(t: Test) -> bool:
    """This code's images built here once, named <image>:<its version> as Publish images would name them (D1195), as
    the published workflow builds them, for this machine's processor (D1319)."""
    from .release_test import bake_env
    code, arch = t.sh("this machine's processor", ["docker", "version", "--format", "{{.Server.Arch}}"])
    arch = arch.strip().splitlines()[-1] if code == 0 and arch.strip() else "amd64"
    code, out = t.sh("this code's images built", build_args(), cwd=ROOT, env=bake_env(version(), arch),
                     seconds=3 * 3600)
    return bool(t.rec(f"this code's images built ({version()})", code == 0, _last(out)))


def to_code(t: Test, label: str, cur: str, env: dict) -> bool:
    """The last step, to this code, as the updater makes it for a site from the deploy repository (D973, D1195): the
    deploy repository's files as this code makes them, EAX_VERSION moved to its version, everything started (the API
    upgrades the database as it starts), the version recorded as the updater records it, then the smoke test."""
    f = t.folder
    code, out = t.sh("this code's deploy files put in", ["python", str(ROOT / "tools" / "deploy_repo.py"), "--to", str(f)],
                     cwd=ROOT, seconds=900)
    if not t.rec(f"{label}: {cur} -> {code_label()}: this code's files put in", code == 0, _last(out)):
        return False
    set_setting(f / "work" / "eaexplorer.env", "EAX_VERSION", version())
    code, out = t.sh("started on this code", [*there_eax(f), "up", "--wait-all"], cwd=f, env=env, seconds=2 * 3600)
    if not t.rec(f"{label}: {cur} -> {code_label()}: started, the database upgraded as the API starts", code == 0, _last(out)):
        return False
    (f / "work" / "updates").mkdir(parents=True, exist_ok=True)
    (f / "work" / "updates" / "installed.json").write_text(json.dumps({"version": version(), "channel": "code"}),
                                                           encoding="utf-8")
    code, out = t.sh("the smoke test there", [*there_eax(f), "test", "smoke"], cwd=f, env=env, seconds=3600)
    t.rec(f"{label}: the smoke test on {code_label()}", code == 0, _last(out))
    return True          # upgraded and started: the checks after still run when only the smoke test failed (D1249)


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


def beside(f: Path, what: str) -> Path:
    """A folder beside the test's installation (the DR check's folders)."""
    return f.parent / f"{f.name}-{what}"


def dr_tool(f: Path, tool: str, args: list[str], windows: bool | None = None) -> list[str]:
    """A DR tool of the test's installation (dr/eax-dr, dr/eax-drill), as a person runs it there (pure): -Pack on
    Windows, --pack elsewhere."""
    windows = os.name == "nt" if windows is None else windows
    if windows:
        ps = [("-" + "".join(w.capitalize() for w in a[2:].split("-"))) if a.startswith("--") else a for a in args]
        return ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(f / "dr" / f"{tool}.ps1"), *ps]
    return ["bash", str(f / "dr" / f"{tool}.sh"), *args]


def json_line(out: str) -> dict:
    """The last JSON line a command printed (eax drill answers one), {} when there is none (pure)."""
    for line in reversed((out or "").splitlines()):
        if line.strip().startswith("{"):
            try:
                return json.loads(line)
            except ValueError:
                break
    return {}


def drill_args(f: Path) -> list[str]:
    """The DR check eax upgrade makes before a step (pure; the same folders and options as eaxcli/upgrade.py
    drill_args): strict, the smoke test on the DR copy, then back to the installation."""
    return ["--install", str(f), "--dr", str(beside(f, "upgrade-dr")), "--temp", str(beside(f, "upgrade-temp")),
            "--smoke-after", "--strict", "--then-back"]


def dr_check(t: Test, cur: str, env: dict) -> tuple[int, str]:
    """The DR check before an upgrade this code's updater makes for an older release (D1200)."""
    f = t.folder
    for d in (beside(f, "upgrade-dr"), beside(f, "upgrade-temp")):
        if d.exists():
            remove_tree(d)
    return t.sh(f"the DR check on {cur} (dr/eax-drill: strict, smoke-tested on a DR copy, then back)",
                dr_tool(f, "eax-drill", drill_args(f)), cwd=f, env=env, seconds=4 * 3600)


def drop_volumes(t: Test, project: str) -> list[str]:
    """Every volume of the test's compose project removed, those compose did not make itself too (D1250; the full test of
    19 Dec 2026: "docker compose down -v" left eaexplorer-upgrade-test_eax-docs and _eax-superset-home, "already exists but
    was not created by Docker Compose", so the next release installed there found Documents' old files with a new,
    empty database: Mayan never made its administrator, "Mayan has no administrator 'admin' yet: it is still setting
    itself up", and every older release's own smoke test failed on Documents). Only names that start with
    "<project>_": never this installation's own volumes or another project's. Returns what it removed."""
    code, out = t.sh(f"{project}'s volumes listed", ["docker", "volume", "ls", "-q", "--filter", f"name={project}_"],
                     seconds=120)
    names = [n.strip() for n in (out or "").splitlines() if n.strip().startswith(project + "_")] if code == 0 else []
    if names:
        t.sh(f"{project}'s volumes left by docker compose removed", ["docker", "volume", "rm", "-f", *names], seconds=600)
    return names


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


def check_features(t: Test, got: dict, frm: str, to: str, head: str, this_code: bool = False) -> None:
    """Step 5's last checks recorded: the migration, then what the releases after frm brought. Strict only when the
    candidate is this code: a published release cannot hold migrations written after it (the full test of 27 Dec 2026
    failed the published 19.6.0 for not being at 0160, written that day; D1321)."""
    mig = got.get("migration") or ""
    if head and mig:
        same = mig == head
        t.rec(f"5 the database at the newest migration ({head})", True if same else (False if this_code else "warn"),
              f"it is at {mig}" + ("" if same or this_code else " (the candidate is a published release, not this code: "
                                   "a warning)"))
    else:
        t.rec("5 the database at the newest migration", False, got.get("error") or "no migration read")
    checked = got.get("checked") or []
    if got.get("error") or checked:
        t.rec(f"5 what the releases after {frm} brought works there: {'; '.join(checked) or 'nothing checked'}",
              not got.get("error"), got.get("error") or f"{sum(1 for m in got.get('made') or [] if m.get('ok'))} steps")
    else:
        t.rec(f"5 nothing new to check from {frm} to {to}", None, "no release in between brought a check (FEATURES)")


def test_env() -> dict:
    """The environment of every command in the test's installation: nobody asked, no browser, its own Docker project."""
    return {**os.environ, "EAX_NONINTERACTIVE": "1", "EAX_NO_BROWSER": "1", "COMPOSE_PROJECT_NAME": PROJECT}


def files(f: Path) -> tuple[Path, Path, Path]:
    """The content's state, the counts before and after."""
    return f / "work" / "upgrade-test-state.json", f / "work" / "before.json", f / "work" / "after.json"


def fresh(t: Test, frm: str, label: str = "2") -> bool:
    """The test's folder emptied (only if it is its own) and the deploy repository cloned there at v<frm>."""
    f = t.folder
    if f.exists() and not (f / MARK).exists() and not leftover(f):
        t.rec(f"{label} the release before installed", False, f"{f} is there and not this test's: move it away")
        return False
    if f.exists():
        t.sh("an earlier test's containers removed", ["docker", "compose", "-p", PROJECT, "down", "-v", "--remove-orphans"], seconds=900)
        drop_volumes(t, PROJECT)
        if not remove_tree(f):
            t.rec(f"{label} the earlier test's folder removed", False,
                  f"{f} could not be removed (a file in it still open?): close what uses it, or delete it by hand")
            return False
    code, out = t.sh("the deploy repository at the release before",
                     ["git", "clone", "-q", "--depth", "1", "--branch", f"v{frm}", R.deploy_source(DEPLOY_REPO, f"v{frm}"), str(f)],
                     seconds=900)
    if not t.rec(f"{label} the deploy repository cloned at v{frm}", code == 0, _last(out)):
        return False
    (f / MARK).write_text("made by eax test upgrade; emptied by the next one\n", encoding="utf-8")
    (f / "work").mkdir(exist_ok=True)
    (f / "work" / "compose-project").write_text(PROJECT + "\n", encoding="utf-8")
    return True


# a pull that met a network that had gone (the full test of 29 Dec 2026, 09:39: "TLS handshake timeout" from ghcr.io while
# the laptop's internet was down; owner, 09:40: "Looks like my net went down"; D1346): tried again after these waits, about
# 15 minutes in all, before it counts as failed. Anything else (a tag that is not there, no space) fails at once.
PULL_WAITS = (30, 60, 120, 240, 450)
SLEEP = time.sleep
_NETWORK = ("tls handshake timeout", "i/o timeout", "connection reset", "connection refused", "no such host",
            "temporary failure in name resolution", "network is unreachable", "client.timeout exceeded", "eof",
            "dial tcp", "context deadline exceeded", "server misbehaving")


def read_back(code: int, out: str, state: Path | str) -> tuple[bool | str, str]:
    """A content-check's result for the report (D1349): passed; a warning when an older release's check found only that
    the test project's documents grew (drill.grew_warning: its snapshot was taken before the templates were all
    copied); else failed. The check there may be a published release's, which says it in its JSON line only."""
    from . import drill as D
    if code == 0:
        return True, _last(out)
    err = ""
    for ln in reversed((out or "").splitlines()):
        t = ln.strip()
        if t.startswith("{") and t.endswith("}"):
            try:
                err = str(json.loads(t).get("error") or "")
            except (ValueError, AttributeError):
                continue
            break
    try:
        st = json.loads(Path(state).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        st = {}
    diffs = err[len("differs: "):].split("; ") if err.startswith("differs: ") else []
    grew = D.grew_warning(st, diffs) if diffs else ""
    if grew:
        return WARN, grew
    return False, _last(out)


def network_hiccup(said: str) -> bool:
    """Whether a docker command failed because the network did not answer, not because of what it asked for (pure)."""
    s = (said or "").lower()
    return any(w in s for w in _NETWORK)


def pull_runner(t: Test, ver: str) -> tuple[int, str]:
    """The test runner of a published release pulled and named eaexplorer/testrunner:<ver>, when it is not here (D1197;
    the full test of 15 Dec 2026: the releases before 19.5.0 install without it, so their smoke test stopped at once,
    "the test runner image ... is not there")."""
    from . import images as I
    local = f"eaexplorer/testrunner:{ver}"
    code, _out = t.sh(f"the test runner of {ver} here", ["docker", "image", "inspect", local], seconds=120)
    if code == 0:
        return 0, "there"
    remote = f"{I.registry()}testrunner:{ver}"
    for wait in (*PULL_WAITS, None):                # the network gone for a while is waited out, not a failure (D1346)
        code, out = t.sh(f"the test runner of {ver} pulled", ["docker", "pull", "--quiet", remote], seconds=1800)
        if code == 0 or wait is None or not network_hiccup(out):
            break
        say(f"   the network did not answer ({_last(out)[:120]}): trying again in {wait} s")
        SLEEP(wait)
    if code != 0:
        return code, out
    return t.sh(f"the test runner of {ver} named", ["docker", "tag", remote, local], seconds=120)


def runner_for(t: Test, ver: str, label: str) -> bool:
    """The release's test runner there before its smoke test (D1197)."""
    code, out = pull_runner(t, ver)
    return bool(t.rec(f"{label} the test runner of {ver} there (pulled when missing)", code == 0, _last(out)))


def install(t: Test, frm: str, env: dict, label: str = "2") -> bool:
    """The basic install of frm in the test's folder, silent, its smoke test passing; release candidates offered there."""
    f = t.folder
    if not runner_for(t, frm, label):
        return False
    code, out = t.sh("the basic install of the release before", basic_command(f), cwd=f, env=env, seconds=2 * 3600)
    name = f"{label} {frm} installed by the basic install (silent), its smoke test passed"
    if "READY, but the smoke test failed" in out:
        # installed and started, only its own smoke test failed: a warning, and the path goes on (D1249; owner, 19 Dec
        # 2026, 10:10: "if upgrade tests fail due to smoke test failing the next upgrade should still be done"); its
        # reports kept now, before anything after changes them (D1248)
        where = keep_reports(t, f"{label} {frm} install")
        t.rec(name, WARN, f"installed and started, but {frm}'s own smoke test failed: a warning, the path goes on"
                          + (f"; its reports: {where.name}" if where else ""))
    elif not t.rec(name, code == 0 and "READY: the smoke test passed" in out, _last(out)):
        return False
    set_setting(f / "work" / "eaexplorer.env", "EAX_UPDATE_RC", "on")          # the candidate is a pre-release
    return True


def content(t: Test, env: dict, label: str = "3") -> bool:
    """Content of every kind made there, and every table and file counted (the fingerprints)."""
    f = t.folder
    eax, (state, before, _) = there_eax(f), files(f)
    code, out = t.sh("content made", [*eax, "drill", "content", str(state)], cwd=f, env=env, seconds=1800)
    if not t.rec(f"{label} content of every kind made there", code == 0, _last(out)):
        return False
    code, out = t.sh("counted before", [*eax, "drill", "fingerprint", str(before)], cwd=f, env=env, seconds=1800)
    t.rec(f"{label} every table and file counted", code == 0, _last(out))
    return True


def checked(t: Test, label: str, frm: str, expect: str, env: dict, features: bool, this_code: bool = False) -> None:
    """After an upgrade: the version there, the content read back, the counts compared with before (a difference is a
    warning), and (features) the database's migration and what the releases after frm brought (D1109)."""
    f = t.folder
    eax, (state, before, after) = there_eax(f), files(f)
    now = installed_there(f)
    t.rec(f"{label}: the version there is {expect}", now == expect, f"it is {now or 'unknown'}")
    code, out = t.sh("content read back", [*eax, "drill", "content-check", str(state)], cwd=f, env=env, seconds=1800)
    t.rec(f"{label}: the content reads back the same", *read_back(code, out, state))
    t.sh("counted after", [*eax, "drill", "fingerprint", str(after)], cwd=f, env=env, seconds=1800)
    code, out = t.sh("compared", [*eax, "drill", "compare", str(before), str(after)], cwd=f, env=env, seconds=600)
    t.rec(f"{label}: the counts compared with before (a difference is a warning)", True if code == 0 else None, _last(out))
    if features:
        check_features(t, features_there(f, state, frm, env), frm, expect, newest_migration(), this_code)


def step_up(t: Test, cur: str, nxt: str, env: dict) -> tuple[int, str]:
    """One release up there, as a site runs it (every eax since 14.8.0 knows these options): the DR check with the smoke
    test, the upgrade, the smoke test after; nobody asked. On Windows from a release before HOST_UPDATE_FROM (D1197):
    the DR check that release's eax upgrade would make (D1200), this code's updater on the computer itself
    (eaxcli/hostupdate.py --bootstrap), then the smoke test."""
    f = t.folder
    hop(t, cur, nxt)
    code, out = pull_runner(t, nxt) if R.parse(nxt) else (0, "")
    if code != 0:
        return code, f"the test runner of {nxt} could not be pulled: {_last(out)}"
    if needs_bootstrap(cur):
        code, out = dr_check(t, cur, env)
        if code != 0:
            # the DR check is a smoke test on a copy: when it fails the upgrade still goes on, a warning (D1249)
            where = keep_reports(t, f"{cur} DR check")
            t.rec(f"the DR check on {cur} before {cur} -> {nxt}", WARN,
                  f"failed: a warning, the upgrade goes on (D1249): {_last(out)}" + (f"; its reports: {where.name}" if where else ""))
        code, out = t.sh(f"the upgrade {cur} -> {nxt} (this code's updater, on Windows)",
                         [sys.executable, str(ROOT / "eaxcli" / "hostupdate.py"), "--bootstrap", "--root", str(f),
                          "--to", nxt, "--channel", "rc"], cwd=f, env=env, seconds=4 * 3600)
        if code != 0:
            return code, out
        return t.sh(f"the smoke test on {nxt}", [*there_eax(f), "test", "smoke"], cwd=f, env=env, seconds=3600)
    return t.sh(f"the upgrade {cur} -> {nxt}", [*there_eax(f), "upgrade", "--from", cur, "--to", nxt, "--channel", "rc",
                                               "--dr-test", "smoke", "--test", "smoke", "--yes"], cwd=f, env=env, seconds=4 * 3600)


def went_up(t: Test, name: str, code: int, out: str, nxt: str) -> bool:
    """One step up recorded. Passed: true. Failed but the installation is on nxt (the upgrade went in; what failed was
    its smoke test after): a warning, its reports kept, and true, so the path goes on (D1249; owner, 19 Dec 2026, 10:10:
    "if upgrade tests fail due to smoke test failing the next upgrade should still be done, the 19.01 path that failed
    should have continued"). Not on nxt: a failure, false (nothing more can be upgraded from there)."""
    if code == 0:
        return t.rec(name, True, _last(out))
    now = installed_there(t.folder)
    if nxt and now == nxt:
        where = keep_reports(t, name)
        t.rec(name, WARN, f"upgraded to {nxt}, but a test after it failed: a warning, the path goes on: {_last(out)}"
                          + (f"; its reports: {where.name}" if where else ""))
        return True
    return t.rec(name, False, _last(out))


def knows_latest(t: Test, env: dict) -> bool:
    """Whether the eax installed there has eax upgrade latest (D1194; the releases before it do not)."""
    f = t.folder
    code, out = t.sh("does its eax know upgrade latest", [*there_eax(f), "help", "upgrade"], cwd=f, env=env, seconds=300)
    return code == 0 and "upgrade latest" in out


# what an installation there wrote about itself, kept when one of its steps failed (D1248)
KEPT = (("work", "tests"), ("work", "updates"), ("logs",))


def keep_reports(t: Test, name: str) -> Path | None:
    """The installation's own reports (work/tests, work/updates, logs) copied into this test's report folder, under
    there-<name>, before the folder is emptied (D1248; the full test of 19 Dec 2026, 09:52: "19.0.1 installed by the
    basic install (silent): READY, but the smoke test failed: its report is in ...work/tests", and the next install
    had emptied that folder before anyone could read it). Never the settings (work/eaexplorer.env holds passwords),
    never more than KEEP_MB. Returns where they went, or None when there was nothing to keep."""
    f = t.folder
    if not f.exists() or not getattr(t, "dir", None):
        return None
    to = Path(t.dir) / ("there-" + re.sub(r"-{2,}", "-", re.sub(r"[^A-Za-z0-9._-]+", "-", name)).strip("-")[:80])
    budget = KEEP_MB * 1024 * 1024
    kept = 0
    for parts in KEPT:
        src = f.joinpath(*parts)
        if not src.is_dir():
            continue
        for p in sorted(src.rglob("*")):
            if not p.is_file() or p.name.endswith(".env"):
                continue
            size = p.stat().st_size
            if kept + size > budget:
                continue
            dest = to.joinpath(*parts, p.relative_to(src))
            try:
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, dest)
                kept += size
            except OSError:
                continue
    return to if kept else None


KEEP_MB = 200


def failed_since(t: Test, start: int) -> bool:
    """Whether a step recorded since start failed (not a warning or a skip)."""
    return any((r.get("ok") if isinstance(r, dict) else r[1] if len(r) > 1 else None) is False for r in t.results[start:])


def clear(t: Test, env: dict, start: int | None = None, name: str = "") -> None:
    """The DR copy and the test's containers and volumes removed (the folder is emptied by the next install). With start:
    when a step recorded since then failed, the installation's own reports are kept first (keep_reports, D1248)."""
    f = t.folder
    if start is not None and failed_since(t, start):
        where = keep_reports(t, name or "upgrade")
        say(f"  the installation's own reports kept in {where}" if where else "  the installation there wrote no reports")
    if f.exists():
        t.sh("the DR copy removed", [*there_eax(f), "drill", "remove-copy", "eaexplorer-dr"], cwd=f, env=env, seconds=900)
    t.sh("its containers and volumes removed", ["docker", "compose", "-p", PROJECT, "down", "-v", "--remove-orphans"], seconds=900)
    drop_volumes(t, PROJECT)


def straight(t: Test, frm: str, to: str, path: list[str]) -> None:
    """Test 1 (D1194): frm installed, content made, upgraded to the latest, the smoke test, the content checked once."""
    env, f = test_env(), t.folder
    tag = f"{frm} straight to {code_label() if to == CODE else to}"
    start = len(t.results)
    try:
        if not (fresh(t, frm, tag) and install(t, frm, env, tag) and content(t, env, tag)):
            return
        if path[-1] == CODE:                              # before a release is published (D1195)
            cur = frm
            for nxt in path:
                if nxt == CODE:
                    if not to_code(t, tag, cur, env):
                        return
                    break
                code, out = step_up(t, cur, nxt, env)
                if not went_up(t, f"{tag}: on the way, {cur} -> {nxt}", code, out, nxt):
                    return
                cur = installed_there(f) or nxt
            checked(t, f"{tag}: at {code_label()}", frm, version(), env, True, this_code=True)
            return
        if not needs_bootstrap(frm) and knows_latest(t, env):
            say(f"  ---- {frm} ===> {path[-1]} with eax upgrade latest (it goes {' => '.join([frm, *path])} by itself) ----",
                "cyan")
            code, out = t.sh("eax upgrade latest", [*there_eax(f), "upgrade", "latest", "--channel", "rc", "--dr-test", "smoke",
                                                    "--test", "smoke", "--yes"], cwd=f, env=env, seconds=len(path) * 4 * 3600)
            if not went_up(t, f"{tag}: eax upgrade latest ({' -> '.join([frm, *path])}), the smoke test after", code, out, path[-1]):
                return
        else:
            cur = frm
            for nxt in path:
                code, out = step_up(t, cur, nxt, env)
                if not went_up(t, f"{tag}: on the way, {cur} -> {nxt} (its eax moves one release at a time, with its smoke test)",
                               code, out, nxt):
                    return
                cur = installed_there(f) or nxt
        checked(t, f"{tag}: at {to}", frm, to, env, True)
    finally:
        clear(t, env, start, tag)


def one_at_a_time(t: Test, frm: str, to: str, path: list[str]) -> None:
    """Test 2 (D1194): frm installed, content made, then each release on the way: the upgrade, its smoke test, the content
    and the counts checked; what the releases brought checked at the latest."""
    env = test_env()
    tag = f"{frm} one release at a time to {code_label() if to == CODE else to}"
    start = len(t.results)
    try:
        if not (fresh(t, frm, tag) and install(t, frm, env, tag) and content(t, env, tag)):
            return
        cur = frm
        for nxt in path:
            if nxt == CODE:                               # before a release is published (D1195)
                if not to_code(t, tag, cur, env):
                    return
                checked(t, f"{tag}: at {code_label()}", frm, version(), env, True, this_code=True)
                return
            code, out = step_up(t, cur, nxt, env)
            if not went_up(t, f"{tag}: {cur} -> {nxt}, the smoke test after", code, out, nxt):
                return
            checked(t, f"{tag}: at {nxt}", frm, nxt, env, nxt == path[-1])
            cur = nxt
    finally:
        clear(t, env, start, tag)


def arrow(route: list[str]) -> str:
    """A path as people read it (owner, 21 Dec 2026, 08:25: "19.0.0 ===> 19.0.5 with steps 19.0.1 => 19.0.2 and so on"):
    19.0.0 ===> 19.5.0, and its steps 19.0.0 => 19.0.1 => 19.5.0 when it has more than one."""
    head = f"{route[0]} ===> {route[-1]}"
    return head if len(route) <= 2 else f"{head}   steps: {' => '.join(route)}"


def plan(t: Test, paths: list[tuple[str, str, list[str]]]) -> None:
    """Every path this run will test, said before the first starts, numbered as the banners are (D1259)."""
    t.path_total, t.path_no = len(paths), 0
    say("")
    say(f"The upgrade paths this run tests ({len(paths)}):", "cyan")
    for i, (_frm, how, route) in enumerate(paths, 1):
        say(f"  {i}. {arrow(route)}   ({how})", "cyan")


def banner(t: Test, frm: str, how: str, route: list[str]) -> None:
    """The start of one path, so the log says plainly which upgrade is under test (D1259)."""
    of = f" of {t.path_total}" if getattr(t, "path_total", 0) else ""
    say("")
    say("=" * 100, "cyan")
    say(f"  UPGRADE PATH {t.path_no}{of}: {arrow(route)}   ({how})", "cyan")
    say("=" * 100, "cyan")


def hop(t: Test, cur: str, nxt: str) -> None:
    """One release up within a path: its own heading, with which step of the path it is when known (D1259)."""
    route = getattr(t, "route", [])
    if cur in route and nxt in route and route.index(nxt) == route.index(cur) + 1:
        n, total = route.index(nxt), len(route) - 1
        say(f"  ---- step {n} of {total}: {cur} ===> {nxt} ----", "cyan")
    else:
        say(f"  ---- {cur} ===> {nxt} ----", "cyan")


def proved(t: Test, frm: str, how: str, route: list[str], fn, *args) -> None:
    """One upgrade path run and its result kept for the reports (D1194; owner, 14 Dec 2026, 17:04: "Ensure both the
    command line and the website tests show that last 3 release upgrades were tested"): passed when it recorded something
    and nothing it recorded failed."""
    t.path_no = getattr(t, "path_no", 0) + 1
    banner(t, frm, how, route)
    t.route = route
    start = len(t.results)
    fn(*args)
    got = t.results[start:]
    t.upgrades.append({"from": frm, "how": how, "route": " -> ".join(route), "no": t.path_no, "path": arrow(route),
                       "passed": bool(got) and not any(r["ok"] is False for r in got),
                       "warnings": sum(1 for r in got if r["ok"] == WARN)})          # a smoke test that failed (D1249)


def one_path(published: list[dict], starts: list[str], to: str) -> list[tuple]:
    """The one upgrade the full test proves (D1347; owner, 29 Dec 2026, 09:42: "having 3 upgrade tests makes no sense they
    all do the same thing. Please just do the one from last 3 to latest"): from the oldest of the last 3 releases (the two
    newest published before this one), one release at a time to the latest, its smoke test, content and counts checked
    after each step, so every step of the last 3 releases is proved once. Before, three: the newest one release up, and
    the older one straight to the latest and one at a time, which went over the same steps again.
    [(from, how, route, the function, its arguments without t)] (pure)."""
    if not starts:
        return []
    frm = starts[-1]
    path = path_from(published, frm, to)
    return [(frm, "one release at a time", [frm, *path], one_at_a_time, (frm, to, path))]


def run_all(t: Test, starts: list[str], to: str, published: list[dict], also: list[str] | None = None) -> None:
    """The one upgrade (one_path, D1347): the oldest of the last 3 releases, one release at a time to the latest; this
    installation stopped once for it (it shares its ports) and started again whatever happens."""
    stopped = False
    t.upgrades = []
    try:
        code, out = t.sh("this installation stopped", [*launcher(), "stop"], seconds=900)
        stopped = True
        if not t.rec("this installation stopped (its data kept)", code == 0, _last(out)):
            return              # still running: every install here would only meet "Another EA Explorer is running" (D1296)
        todo = [(frm, how, route, fn, (t, *a)) for frm, how, route, fn, a in one_path(published, starts, to)]
        for frm in also or []:                            # for now, from 18 too (D1197)
            path = path_from(published, frm, to)
            todo.append((frm, "straight to the latest", [frm, *path], straight, (t, frm, to, path)))
        plan(t, [(frm, how, route) for frm, how, route, _fn, _a in todo])
        for frm, how, route, fn, a in todo:
            proved(t, frm, how, route, fn, *a)
    finally:
        if stopped:
            start_again(t, "7 this installation started again", launcher())


def run_all_to_code(t: Test, starts: list[str], published: list[dict], also: list[str] | None = None) -> None:
    """Before a release is published (D1195): this code's images built once; this installation stopped once; the oldest
    of the last 3 releases one release at a time to this code (one_path, D1347); started again whatever happens."""
    stopped = False
    t.upgrades = []
    code_on_github(t)
    if not code_images(t):
        return
    try:
        code, out = t.sh("this installation stopped", [*launcher(), "stop"], seconds=900)
        stopped = True
        if not t.rec("this installation stopped (its data kept)", code == 0, _last(out)):
            return              # still running: every install here would only meet "Another EA Explorer is running" (D1296)
        here = code_label()
        todo = [(frm, how, [*route[:-1], here], fn, (t, *a)) for frm, how, route, fn, a in one_path(published, starts, CODE)]
        for frm in also or []:                            # for now, from 18 too (D1197): straight to this code only
            path = path_from(published, frm, CODE)
            todo.append((frm, "straight to the latest", [frm, *path[:-1], here], straight, (t, frm, CODE, path)))
        plan(t, [(frm, how, route) for frm, how, route, _fn, _a in todo])
        for frm, how, route, fn, a in todo:
            proved(t, frm, how, route, fn, *a)
    finally:
        if stopped:
            start_again(t, "7 this installation started again", launcher())


def run(t: Test, frm: str, to: str, own_ports: bool = True) -> None:
    """Steps 2 to 7 (see the module); this installation is started again whatever happens (own_ports: it stops and
    starts this installation itself; run_all does that once for every start)."""
    f = t.folder
    stopped = False
    env = test_env()
    eax = there_eax(f)
    state, before, after = files(f)
    start = len(t.results)
    try:
        # 2. the release before, installed beside this one
        if not fresh(t, frm):
            return
        if own_ports:
            code, out = t.sh("this installation stopped", [*launcher(), "stop"], seconds=900)
            stopped = True
            if not t.rec("2 this installation stopped (its data kept)", code == 0, _last(out)):
                return          # still running: the install would only meet "Another EA Explorer is running" (D1296)
        if not install(t, frm, env):
            return
        # 3. content made and counted
        if not content(t, env):
            return
        # 4. the upgrade, as a site runs it (the DR check before it is the site's own, so it stays). No DR pack made and
        # no way back from it here: eax test lifecycle proves that (L2, L4), so the upgrade test does not again (D1260)
        code, out = step_up(t, frm, to, env)
        upgraded = went_up(t, f"4 eax upgrade {frm} -> {to}: the DR check, the upgrade, the smoke test after", code, out, to)
        # 5. checked
        now = installed_there(f)
        t.rec(f"5 the version there is {to}", now == to, f"it is {now or 'unknown'}")
        if upgraded:
            code, out = t.sh("content read back", [*eax, "drill", "content-check", str(state)], cwd=f, env=env, seconds=1800)
            t.rec("5 the content reads back the same after the upgrade", *read_back(code, out, state))
            t.sh("counted after", [*eax, "drill", "fingerprint", str(after)], cwd=f, env=env, seconds=1800)
            code, out = t.sh("compared", [*eax, "drill", "compare", str(before), str(after)], cwd=f, env=env, seconds=600)
            t.rec("5 the counts compared with before (a difference is a warning)", True if code == 0 else None, _last(out))
            check_features(t, features_there(f, state, frm, env), frm, to, newest_migration())
    finally:
        # 7. what it made removed (its own reports kept first when a step failed); this installation started again
        clear(t, env, start, f"{frm} to {to}")
        if stopped:
            start_again(t, "7 this installation started again", launcher())


def write_report(t: Test, frm: str, to: str, skipped: str) -> bool:
    """report.json and report.md; whether it passed (a skip is not a failure)."""
    t.dir.mkdir(parents=True, exist_ok=True)
    failed = [r for r in t.results if r["ok"] is False]
    passed = not failed
    ups = getattr(t, "upgrades", [])
    rep = {"passed": passed, "skipped": skipped, "from": frm, "to": to, "folder": str(t.folder),
           "minutes": round((t.clock() - t.started) / 60, 1), "upgrades": ups, "results": t.results, "commands": t.commands}
    (t.dir / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    md = ["# eax test upgrade", "",
          (f"SKIPPED: {skipped}." if skipped else
           f"{'PASSED' if passed else 'FAILED'} in {rep['minutes']} minutes: from {frm} to {to}, in {t.folder}."), "",
          *([f"## The upgrades proved: to {to}, from {', '.join(dict.fromkeys(u['from'] for u in ups))}", "",
             "| From | How | Route | Result |", "|---|---|---|---|",
             *[f"| {u['from']} | {u['how']} | {u['route']} | {'passed' if u['passed'] else 'FAILED'}"
               f"{' (' + str(u['warnings']) + ' warning' + ('s' if u['warnings'] != 1 else '') + ')' if u.get('warnings') else ''} |"
               for u in ups], ""]
            if ups else []),
          "| Step | Result | Detail |", "|---|---|---|"]
    md += [f"| {r['name']} | {'pass' if r['ok'] is True else 'warn' if r['ok'] == 'warn' else 'skip' if r['ok'] is None else 'FAIL'} | "
           f"{str(r['detail']).replace('|', '/')[:300]} |" for r in t.results]
    kept = sorted(p.name for p in t.dir.glob("there-*") if p.is_dir())
    if kept:                                       # an installation's own reports, kept when its step failed (D1248)
        md += ["", "## The installations' own reports, kept where a step failed", "",
               *[f"- [{k}]({k}/): its work/tests, work/updates and logs" for k in kept]]
    md += ["", "## The commands run", "", "| What | Exit | Seconds |", "|---|---|---|"]
    md += [f"| {c['what']} | {c['exit']} | {c['seconds']} |" for c in t.commands]
    (t.dir / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return passed


def tidy(t: Test) -> str:
    """Its folder and the DR check's removed when it ends, their logs kept in the report's (D1370)."""
    from . import test_folders
    f = t.folder
    return test_folders.tidy(f, MARK, t.dir, dr=[beside(f, "upgrade-dr"), beside(f, "upgrade-temp")])


def main(args: list[str], published=None, linux: bool | None = None) -> int:
    """eax test upgrade [--from <version>] [--to <version>] [--starts N]: it asks nothing. --from without --to: from that
    published release all the way up to this code, main (D1195). On Linux from LINUX_FROM only (D1383; linux: this
    computer's when None)."""
    floor = linux_floor(linux)
    opt = lambda n: args[args.index(n) + 1] if n in args and args.index(n) + 1 < len(args) else ""  # noqa: E731
    rdir = WORK / "tests" / f"upgrade-test-{datetime.now(UTC).strftime('%Y%m%dT%H%M%SZ')}"
    t = Test(upgrade_folder(), rdir, True)
    try:
        R.use_local(ROOT)          # the releases from the local folders, never GitHub (D1275)
        rel = published if published is not None else R.github_releases(R.DEFAULT_REPO)
    except R.ReleaseError as exc:
        t.rec("1 the published releases read", False, str(exc))
        write_report(t, "", "", "")
        return 1
    frm, to, skipped = pick(rel, version(), opt("--from"), opt("--to"), floor)
    newest = max((r["version"] for r in rel if not R.is_rc(r["version"]) and R.parse(r["version"])), key=R.parse, default="")
    chosen = opt("--from")
    if chosen and not opt("--to"):
        # from a release you choose all the way up to this code, main (D1195; owner, 14 Dec 2026, 17:16: "allow upgrades
        # testing to be done from a given source version all the way upto latets"; "latest being main")
        published_finals = {r["version"] for r in rel if not R.is_rc(r["version"])}
        why = cannot_start(chosen, floor) or ("" if chosen in published_finals else f"{chosen} is not a published release")
        if why:
            t.rec("1 which upgrades", False, why)
            write_report(t, chosen, "", "")
            say(f"The upgrade test cannot start: {why}.", "red")
            return 1
        skipped = "to this code"
    if skipped and not opt("--to") and newest and (chosen or R.newer(version(), newest)):
        # before this version is published: from the two newest releases to this code (D1195)
        n = int(opt("--starts")) if opt("--starts").isdigit() else STARTS_TO_CODE
        starts = [chosen] if chosen else to_code_starts(rel, version(), n, floor)
        also = [] if chosen else also_from(rel, version(), starts, floor=floor)
        if not starts + also:           # on Linux, no published release from LINUX_FROM yet (D1383)
            why = (f"no published release from {floor} to upgrade from on Linux: the releases before it cannot upgrade "
                   "themselves here (D1383); they are tested on Windows")
            t.rec("1 which upgrade", None, why)
            write_report(t, "", code_label(), why)
            say(f"The upgrade test is skipped: {why}.", "yellow")
            return 0
        here = code_label()
        t.rec(f"1 which upgrades: from {', '.join(starts + also)} to {here}", True)
        say(f"The upgrade test, to {here} from {', '.join(starts)} (D1195): this code's images built, "
            + "; ".join(f"{s} straight to it" if len(path_from(rel, s, CODE)) == 1 else
                        f"{s} through {' -> '.join(path_from(rel, s, CODE)[:-1])} to it, straight and one release at a time"
                        for s in starts)
            + "".join(f"; {a} straight to it ({' -> '.join(path_from(rel, a, CODE)[:-1])})" for a in also)
            + f". Each from a fresh install in {t.folder}; then removed and this installation started again. Hours.", "cyan")
        run_all_to_code(t, starts, rel, *([also] if also else []))
        tidy(t)
        passed = write_report(t, ", ".join(starts + also), here, "")
        say_upgrades(t, here)
        say(f"The upgrade test {'PASSED' if passed else 'FAILED'}. Report: {(rdir / 'report.md').relative_to(ROOT)}",
            "green" if passed else "red")
        return 0 if passed else 1
    if skipped:
        t.rec("1 which upgrade", None, skipped)
        write_report(t, frm, to, skipped)
        say(f"The upgrade test is skipped: {skipped}.", "yellow")
        return 0
    n = int(opt("--starts")) if opt("--starts").isdigit() else STARTS
    starts = [frm] if opt("--from") else (starts_for(rel, version(), n, floor) or [frm])
    also = [] if opt("--from") else also_from(rel, version(), starts, floor=floor)
    t.rec(f"1 which upgrades: from {', '.join(starts + also)} to {to}", True)
    say(f"The upgrade test, to {to} from {', '.join(starts)} (D1194): {starts[0]} one release up; "
        + ("; ".join(f"{s} straight to {to}, then one release at a time ({' -> '.join([s, *path_from(rel, s, to)])})"
                     for s in starts[1:]) or "no older release")
        + f". Each from a fresh install in {t.folder}, with content made and checked; then removed and this installation "
        "started again. Hours.", "cyan")
    run_all(t, starts, to, rel, *([also] if also else []))
    tidy(t)
    frm = ", ".join(starts + also)
    passed = write_report(t, frm, to, "")
    say_upgrades(t, to)
    say(f"The upgrade test {'PASSED' if passed else 'FAILED'}. Report: {(rdir / 'report.md').relative_to(ROOT)}",
        "green" if passed else "red")
    return 0 if passed else 1


def say_upgrades(t: Test, to: str) -> None:
    """Which releases were upgraded to which, each path and its result (D1195; owner, 14 Dec 2026, 17:14: "should
    clearly tell which releases to which release this was done")."""
    ups = getattr(t, "upgrades", [])
    if not ups:
        return
    say(f"The upgrades proved: to {to}, from {', '.join(dict.fromkeys(u['from'] for u in ups))}", "cyan")
    for u in ups:
        say(f"  {u.get('no', '')}. {'passed' if u['passed'] else 'FAILED':6}  {u.get('path') or u['route']}   ({u['how']})",
            "green" if u["passed"] else "red")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
