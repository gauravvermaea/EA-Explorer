"""eax test release (and in eax test full, after the DR drill): the release as other people get it, tested the way the
DR drill tests a recovery (owner, 28 Nov 2026, 22:22: "can we not as a part of our full test suite also test the docker
images? I mean just the way we do dr testin?"; 22:23: "can the windows route not be automated, can the cmd not have a
silent mode?"; D980).

  1. The release images built here as GitHub Actions builds them (deploy/release/docker-bake.hcl, this machine's
     processor only), named as an installation from the deploy repository knows them (eaexplorer/<image>:<version>).
     --published builds nothing: the images are pulled from the registry (after Publish images, to test what people
     download).
  2. The deploy repository made by tools/deploy_repo.py into a folder beside this one (<this folder>-release-test),
     with a Docker project of its own (eaexplorer-release-test): it never shares a database with this installation.
     Then the deploy repository's own files checked (D1200): every one of our images its compose file never builds nor
     pulls by itself (pull_policy: never) is one its basic install pulls when the smoke test is asked for. The images
     built here are all present, so the install alone would not show a missing one (the full test of 15 Dec 2026: the
     test runner was not pulled, and only a site saw it); eax test release --published proves the pull itself.
  3. This installation stopped (its data kept: they share the ports).
  4. The basic install run there, silently, as a person's machine runs it: ea-explorer-basic.cmd /silent on Windows,
     ea-explorer-basic.sh --silent elsewhere: the settings, the images (found here, or pulled), the start and the
     smoke test with the release's own test runner. Then eax logins --admins there shows the admin accounts.
  5. Everything it made removed (its containers and volumes, its folder removed at the end, its logs kept
     in the report's folder, D1370); the
     image names this installation had before put back; this installation started again.

The report: work/tests/release-<time>/report.md. Nothing it prints holds a password."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from .command_tests import launcher
from .core import ROOT, WORK, say, version

PROJECT = "eaexplorer-release-test"                # its own Docker project (never this installation's)
MARK = ".eax-release-test"                          # the folder is ours: emptied only when this is in it
IMAGES = ["api", "web", "backup", "library", "views", "ops", "drawio", "superset", "jenkins", "testrunner", "eax"]


def _own_group() -> dict:
    """Popen's options that start the command as the head of a group of its own, so kill_tree reaches its children."""
    if os.name == "nt":
        return {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
    return {"start_new_session": True}


def kill_tree(pid: int) -> None:
    """The process and everything it started stopped (taskkill /T on Windows, the process group elsewhere)."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, check=False)
        return
    import signal
    try:
        os.killpg(os.getpgid(pid), signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def release_folder(root: Path = ROOT) -> Path:
    """Beside this installation, never inside it (the deploy tool refuses a folder inside the code)."""
    return root.parent / f"{root.name}-release-test"


def basic_command(folder: Path, windows: bool | None = None) -> list[str]:
    """The basic install of this machine's kind, silent, into the folder (pure)."""
    windows = os.name == "nt" if windows is None else windows
    if windows:
        return ["cmd.exe", "/c", str(folder / "downloads" / "ea-explorer-basic.cmd"), "/silent", str(folder), "/test"]
    return ["bash", str(folder / "downloads" / "ea-explorer-basic.sh"), "--silent", str(folder), "--test"]   # the smoke test asked for (D1017)


def never_pulled_by_compose(compose: str) -> set[str]:
    """Our images the deploy repository's compose file neither builds nor pulls (pure): eax images pull must."""
    return set(re.findall(r"image:\s*eaexplorer/(\w+):[^\n]*\n\s*pull_policy:\s*never", compose))


def pulled_by_install(images_py: str, installer: str) -> set[str]:
    """The images the basic install pulls when the smoke test is asked for (pure): eax images pull's list, and the
    test runner when that install's pull with the smoke test asks for it (--with-tests)."""
    m = re.search(r"^OURS\s*=\s*\[([^\]]*)\]", images_py, re.MULTILINE)
    names = set(re.findall(r'"(\w+)"', m.group(1))) if m else set()
    smoke = re.search(r"if \(\$RunSmoke\) \{ \"([^\"]*)\"", installer)        # the Windows install
    pull = smoke.group(1) if smoke else next((ln for ln in installer.splitlines() if "images pull" in ln
                                              and not ln.lstrip().startswith("#")), "")
    return names | ({"testrunner"} if "--with-tests" in pull else set())


def install_misses(f: Path, windows: bool | None = None) -> list[str]:
    """Our images the installation's smoke test needs that its basic install would not pull (D1200), read from the
    deploy repository made in f."""
    windows = os.name == "nt" if windows is None else windows
    installer = f / "downloads" / ("ea-explorer-basic.cmd" if windows else "ea-explorer-basic.sh")
    texts = [(f / "docker-compose.yml"), (f / "eaxcli" / "images.py"), installer]
    if not all(p.is_file() for p in texts):
        return [f"{p.relative_to(f)} is not there" for p in texts if not p.is_file()]
    compose, images_py, inst = (p.read_text(encoding="utf-8") for p in texts)
    return sorted(never_pulled_by_compose(compose) - pulled_by_install(images_py, inst))


def bake_command(names: list[str] = IMAGES) -> list[str]:
    """The images built as the published workflow builds them, for one processor, loaded into Docker here (pure)."""
    return ["docker", "buildx", "bake", "-f", "deploy/release/docker-bake.hcl", "--load", *names]


def bake_env(ver: str, arch: str) -> dict[str, str]:
    """The bake's variables: this version, the names eax images pull uses, no registry, this machine's processor."""
    return {**os.environ, "VERSION": ver, "MINOR": "", "LATEST": "false", "HUB": "eaexplorer/", "GHCR": "",
            "PLATFORMS": f"linux/{arch}"}


class Test:
    """The steps, their results and the report; every command through run (injectable, so it can be tested)."""

    def __init__(self, folder: Path, report_dir: Path, published: bool, run=None, clock=time.time):
        self.folder, self.dir, self.published, self.clock = folder, report_dir, published, clock
        self.run_ = run or self._run
        self.results: list[dict] = []
        self.commands: list[dict] = []
        self.started = clock()
        self.timed_out = False                         # the last command ran out of its time (D1040)

    @staticmethod
    def _run(cmd: list[str], cwd: Path, env: dict | None, seconds: int) -> tuple[int, str]:
        """The command, its exit code and output. At the time limit it is stopped with everything it started (D1039: the
        full test of 1 Dec 2026 waited on the basic install's docker compose, which cmd.exe had started: killing cmd.exe
        alone left its children holding the output, so the wait never ended)."""
        try:
            # a pipe closed at once, not DEVNULL: on Windows NUL passes as a keyboard (isatty), so a command asked and
            # stopped on "EOF when reading a line" (the release pack's eax init, the full test of 27 Dec 2026; D1320);
            # a closed pipe tells every command that no one is there, and it takes its default
            p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 stdin=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", **_own_group())
        except FileNotFoundError as exc:
            return -2, f"{cmd[0]} is not here: {exc}"
        try:
            out, _ = p.communicate(input="", timeout=seconds)
            return p.returncode, out or ""
        except subprocess.TimeoutExpired:
            kill_tree(p.pid)
            try:
                out, _ = p.communicate(timeout=60)
            except subprocess.TimeoutExpired:      # something it started still holds the output: give up on it
                out = ""
                if p.stdout:
                    p.stdout.close()
            return -1, (out or "") + f"\nit did not end within {seconds // 60} minutes: it and everything it started were stopped"

    def sh(self, what: str, cmd: list[str], cwd: Path = ROOT, env: dict | None = None, seconds: int = 3600) -> tuple[int, str]:
        """One command, its exit code and output; kept for the report (its last lines only)."""
        say(f"  $ {' '.join(cmd)}", "cyan")
        t0 = self.clock()
        code, out = self.run_(cmd, cwd, env, seconds)
        if code == 0 and said_error(out):           # an older eax that exits 0 whatever it said (D1349)
            code = 1
        self.timed_out = code == -1
        self.commands.append({"what": what, "command": " ".join(cmd), "exit": code, "seconds": round(self.clock() - t0, 1),
                              "tail": "\n".join(out.strip().splitlines()[-12:])})
        return code, out

    def rec(self, name: str, ok: bool | None | str, detail: str = "") -> bool:
        """A result: said, and kept for the report (ok None: skipped; "warn": a warning). A step that failed because its
        command ran out of time is a warning, not a failure (owner, 1 Dec 2026, 13:01: "time related failures should be
        warnings", D1040). True only for a pass: a step after a warning that needs this one does not run."""
        if ok is False and self.timed_out:
            ok, detail = WARN, f"{detail} (ran out of time: a warning, not a failure)".strip()
        self.timed_out = False
        self.results.append({"name": name, "ok": ok, "detail": str(detail)[:1200]})
        say(f"  {mark(ok)} {name}{': ' + str(detail)[:240] if detail and ok is not True else ''}",
            "green" if ok is True else "yellow" if ok in (None, WARN) else "red")
        return ok is True


WARN = "warn"                                       # a result that is a warning, not a failure (D1040)


def mark(ok) -> str:
    """The word for a result on screen and in a report: ok, skip, warn or FAIL (pure)."""
    return "ok  " if ok is True else "warn" if ok == WARN else "skip" if ok is None else "FAIL"


def word(ok) -> str:
    """The word for a result in a report's table: pass, warn, skip or FAIL (pure)."""
    return "pass" if ok is True else "warn" if ok == WARN else "skip" if ok is None else "FAIL"


def said_error(out: str) -> bool:
    """Whether a command's last JSON line says it failed ({"error": ...}) (pure, D1349). eax before D1349 exited 0 after
    eax drill content-check found a difference, and the releases already published keep that; the DR scripts already
    read the answer the same way (dr-common: "a step's own answer saying it failed counts too")."""
    for ln in reversed((out or "").splitlines()):
        t = ln.strip()
        if t.startswith("{") and t.endswith("}"):
            try:
                got = json.loads(t)
            except ValueError:
                continue
            return isinstance(got, dict) and bool(got.get("error"))
    return False


def _last(out: str) -> str:
    lines = [ln for ln in out.strip().splitlines() if ln.strip()]
    return lines[-1][-300:] if lines else "nothing printed"


KEEP_STOPPED = "EAX_KEEP_STOPPED"     # set by the full test across the release, upgrade, pack and lifecycle tests (D1234)


def start_again(t: Test, label: str, eax: list[str] | None = None) -> None:
    """This installation started again after a test that stopped it; inside the full test (EAX_KEEP_STOPPED=1) left
    stopped, since the next of these tests stops it again: the full test starts it once after the last (D1234; owner,
    18 Dec 2026, 19:07: "Fix 1 and 2")."""
    if os.environ.get(KEEP_STOPPED) == "1":
        t.rec(f"{label}: left stopped for the next test; the full test starts it once after its last", None,
              "not started here (D1234)")
        return
    code, out = t.sh("this installation started again", [*(eax or launcher()), "up", "--wait-all"], seconds=3600)
    t.rec(label, code == 0, _last(out))


def run(t: Test, ver: str) -> None:
    """Every step (see the module); this installation is started again whatever happens."""
    before: dict[str, str] = {}
    stopped = False
    try:
        # 1. the images
        code, arch = t.sh("this machine's processor", ["docker", "version", "--format", "{{.Server.Arch}}"])
        arch = arch.strip().splitlines()[-1] if code == 0 and arch.strip() else "amd64"
        for n in IMAGES:                                   # what these names held before: put back at the end
            c, out = t.sh("an image name before", ["docker", "image", "inspect", "--format", "{{.Id}}", f"eaexplorer/{n}:{ver}"], seconds=60)
            if c == 0 and out.strip():
                before[n] = out.strip().splitlines()[-1]
        if t.published:
            t.rec("1 the release images (pulled from the registry, not built)", None, "--published")
        else:
            code, out = t.sh("the release images", bake_command(), env=bake_env(ver, arch), seconds=3 * 3600)
            if not t.rec(f"1 the release images built as the published workflow builds them (linux/{arch})", code == 0, _last(out)):
                return
        # 2. the deploy repository
        f = t.folder
        if f.exists() and not (f / MARK).exists():
            t.rec("2 the deploy repository made", False, f"{f} is there and not this test's: move it away")
            return
        if f.exists():
            shutil.rmtree(f, ignore_errors=True)
        f.mkdir(parents=True)
        (f / MARK).write_text("made by eax test release; emptied by the next one\n", encoding="utf-8")
        t.sh("git for the deploy tool", ["git", "init", "-q", str(f)], seconds=120)
        code, out = t.sh("the deploy repository", [sys.executable, str(ROOT / "tools" / "deploy_repo.py"), "--to", str(f)], seconds=600)
        if not t.rec("2 the deploy repository made by tools/deploy_repo.py", code == 0 and (f / "downloads").is_dir(), _last(out)):
            return
        missing = install_misses(f)
        t.rec("2 every image the installation's smoke test needs is one its basic install pulls (D1200)", not missing,
              "" if not missing else "not pulled: " + ", ".join(missing))
        (f / "work").mkdir(exist_ok=True)
        (f / "work" / "compose-project").write_text(PROJECT + "\n", encoding="utf-8")
        # 3. this installation stopped
        code, out = t.sh("this installation stopped", [*launcher(), "stop"], seconds=900)
        stopped = True
        t.rec("3 this installation stopped (its data kept)", code == 0, _last(out))
        # 4. the basic install, silent
        # the install uses the images just built (eax images pull --missing): never a clean rebuild's pull of everything,
        # which this window may still carry from a clean restart (D1159)
        env = {k: v for k, v in os.environ.items() if k != "EAX_BUILD_PULL"} | {
            "EAX_NONINTERACTIVE": "1", "EAX_NO_BROWSER": "1", "COMPOSE_PROJECT_NAME": PROJECT}
        cmd = basic_command(f)
        code, out = t.sh("the basic install", cmd, cwd=f, env=env, seconds=90 * 60)   # well under an hour as a rule (D1039)
        installed = t.rec(f"4 the basic install ({Path(cmd[2] if cmd[0] == 'cmd.exe' else cmd[1]).name}, silent): installed, "
                          "started, the smoke test passed", code == 0 and "READY: the smoke test passed" in out, _last(out))
        if not installed:
            t.rec("4 eax logins --admins there names the admin accounts", None, "not run: the basic install did not finish")
            return
        there = ["cmd.exe", "/c", str(f / "eax.cmd")] if os.name == "nt" else ["bash", str(f / "eax.sh")]
        code, out = t.sh("the admin accounts", [*there, "logins", "--admins"], cwd=f, env=env, seconds=300)
        named = all(w in out for w in ("Keycloak", "Break-glass"))
        t.rec("4 eax logins --admins there names the admin accounts", code == 0 and named, "" if named else _last(out))
    finally:
        # 5. what it made removed, the names put back, this installation started again
        t.sh("its containers and volumes removed", ["docker", "compose", "-p", PROJECT, "down", "-v", "--remove-orphans"], seconds=900)
        if not t.published:
            for n, image_id in before.items():
                t.sh("an image name put back", ["docker", "tag", image_id, f"eaexplorer/{n}:{ver}"], seconds=60)
        if stopped:
            start_again(t, "5 this installation started again", launcher())


def report(t: Test) -> dict:
    """report.json and report.md; the summary returned."""
    t.dir.mkdir(parents=True, exist_ok=True)
    failed = [r for r in t.results if r["ok"] is False]
    warned = [r for r in t.results if r["ok"] == WARN]
    rep = {"passed": not failed and any(r["ok"] is True for r in t.results), "warnings": len(warned),
           "minutes": round((t.clock() - t.started) / 60, 1),
           "published": t.published, "folder": str(t.folder), "results": t.results, "commands": t.commands}
    (t.dir / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    md = ["# eax test release", "",
          f"{'PASSED' if rep['passed'] else 'FAILED'}{f' with {len(warned)} warning(s)' if warned else ''} in {rep['minutes']} minutes "
          f"({'the published images' if t.published else 'the release images built here'}; the installation in {t.folder}).", "",
          "| Step | Result | Detail |", "|---|---|---|"]
    md += [f"| {r['name']} | {word(r['ok'])} | {str(r['detail']).replace('|', '/')[:300]} |" for r in t.results]
    md += ["", "## The commands run", "", "| What | Exit | Seconds |", "|---|---|---|"]
    md += [f"| {c['what']} | {c['exit']} | {c['seconds']} |" for c in t.commands]
    (t.dir / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return rep


def main(args: list[str]) -> int:
    """eax test release [--published]: it asks nothing."""
    published = "--published" in args
    rdir = WORK / "tests" / f"release-{datetime.now(UTC).strftime('%Y%m%dT%H%M%SZ')}"
    folder = release_folder()
    say(f"The release test: {'the published images' if published else 'the release images built here'}, the deploy "
        f"repository made in {folder}, this installation stopped, the basic install run there silently with its smoke test, "
        "then everything it made removed and this installation started again. About 30 to 60 minutes.", "cyan")
    t = Test(folder, rdir, published)
    run(t, version())
    from . import test_folders
    test_folders.tidy(t.folder, MARK, rdir)    # its folder removed, its logs kept in the report's (D1370)
    rep = report(t)
    say(f"The release test {'PASSED' if rep['passed'] else 'FAILED'} in {rep['minutes']} minutes. Report: "
        f"{(rdir / 'report.md').relative_to(ROOT)}", "green" if rep["passed"] else "red")
    return 0 if rep["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
