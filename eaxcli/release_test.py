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
  3. This installation stopped (its data kept: they share the ports).
  4. The basic install run there, silently, as a person's machine runs it: ea-explorer-basic.cmd /silent on Windows,
     ea-explorer-basic.sh --silent elsewhere: the settings, the images (found here, or pulled), the start and the
     smoke test with the release's own test runner. Then eax logins --admins there shows the admin accounts.
  5. Everything it made removed (its containers and volumes, its folder kept for reading, emptied next time); the
     image names this installation had before put back; this installation started again.

The report: work/tests/release-<time>/report.md. Nothing it prints holds a password."""
from __future__ import annotations

import json
import os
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


def release_folder(root: Path = ROOT) -> Path:
    """Beside this installation, never inside it (the deploy tool refuses a folder inside the code)."""
    return root.parent / f"{root.name}-release-test"


def basic_command(folder: Path, windows: bool | None = None) -> list[str]:
    """The basic install of this machine's kind, silent, into the folder (pure)."""
    windows = os.name == "nt" if windows is None else windows
    if windows:
        return ["cmd.exe", "/c", str(folder / "downloads" / "ea-explorer-basic.cmd"), "/silent", str(folder), "/test"]
    return ["bash", str(folder / "downloads" / "ea-explorer-basic.sh"), "--silent", str(folder), "--test"]   # the smoke test asked for (D1017)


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

    @staticmethod
    def _run(cmd: list[str], cwd: Path, env: dict | None, seconds: int) -> tuple[int, str]:
        try:
            p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8",
                               errors="replace", stdin=subprocess.DEVNULL, timeout=seconds, check=False)
            return p.returncode, (p.stdout or "") + (p.stderr or "")
        except subprocess.TimeoutExpired:
            return -1, f"it did not end within {seconds // 60} minutes"
        except FileNotFoundError as exc:
            return -2, f"{cmd[0]} is not here: {exc}"

    def sh(self, what: str, cmd: list[str], cwd: Path = ROOT, env: dict | None = None, seconds: int = 3600) -> tuple[int, str]:
        """One command, its exit code and output; kept for the report (its last lines only)."""
        say(f"  $ {' '.join(cmd)}", "cyan")
        t0 = self.clock()
        code, out = self.run_(cmd, cwd, env, seconds)
        self.commands.append({"what": what, "command": " ".join(cmd), "exit": code, "seconds": round(self.clock() - t0, 1),
                              "tail": "\n".join(out.strip().splitlines()[-12:])})
        return code, out

    def rec(self, name: str, ok: bool | None, detail: str = "") -> bool:
        """A result: said, and kept for the report (ok None: skipped)."""
        self.results.append({"name": name, "ok": ok, "detail": str(detail)[:1200]})
        mark = "ok  " if ok else "skip" if ok is None else "FAIL"
        say(f"  {mark} {name}{': ' + str(detail)[:240] if detail and not ok else ''}",
            "green" if ok else "yellow" if ok is None else "red")
        return bool(ok)


def _last(out: str) -> str:
    lines = [ln for ln in out.strip().splitlines() if ln.strip()]
    return lines[-1][-300:] if lines else "nothing printed"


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
        (f / "work").mkdir(exist_ok=True)
        (f / "work" / "compose-project").write_text(PROJECT + "\n", encoding="utf-8")
        # 3. this installation stopped
        code, out = t.sh("this installation stopped", [*launcher(), "stop"], seconds=900)
        stopped = True
        t.rec("3 this installation stopped (its data kept)", code == 0, _last(out))
        # 4. the basic install, silent
        env = {**os.environ, "EAX_NONINTERACTIVE": "1", "EAX_NO_BROWSER": "1", "COMPOSE_PROJECT_NAME": PROJECT}
        cmd = basic_command(f)
        code, out = t.sh("the basic install", cmd, cwd=f, env=env, seconds=2 * 3600)
        t.rec(f"4 the basic install ({Path(cmd[2] if cmd[0] == 'cmd.exe' else cmd[1]).name}, silent): installed, started, "
              "the smoke test passed", code == 0 and "READY: the smoke test passed" in out, _last(out))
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
            code, out = t.sh("this installation started again", [*launcher(), "up", "--wait-all"], seconds=3600)
            t.rec("5 this installation started again", code == 0, _last(out))


def report(t: Test) -> dict:
    """report.json and report.md; the summary returned."""
    t.dir.mkdir(parents=True, exist_ok=True)
    failed = [r for r in t.results if r["ok"] is False]
    rep = {"passed": not failed and any(r["ok"] for r in t.results), "minutes": round((t.clock() - t.started) / 60, 1),
           "published": t.published, "folder": str(t.folder), "results": t.results, "commands": t.commands}
    (t.dir / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    md = ["# eax test release", "",
          f"{'PASSED' if rep['passed'] else 'FAILED'} in {rep['minutes']} minutes "
          f"({'the published images' if t.published else 'the release images built here'}; the installation in {t.folder}).", "",
          "| Step | Result | Detail |", "|---|---|---|"]
    md += [f"| {r['name']} | {'pass' if r['ok'] else 'skip' if r['ok'] is None else 'FAIL'} | {str(r['detail']).replace('|', '/')[:300]} |"
           for r in t.results]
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
    rep = report(t)
    say(f"The release test {'PASSED' if rep['passed'] else 'FAILED'} in {rep['minutes']} minutes. Report: "
        f"{(rdir / 'report.md').relative_to(ROOT)}", "green" if rep["passed"] else "red")
    return 0 if rep["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
