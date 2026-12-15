"""eax update on Windows: the updater run on this computer, in this window (D1197).

The full test of 15 Dec 2026 found that no Windows installation could be updated: the operations helper starts the
updater in a container, and on Windows it refused (WINDOWS_REFUSED, R2.49: Compose in a container would give the
containers Linux paths for the Windows folders). Now, on Windows, the helper writes work/updates/host-run.json (which
update, the updater's arguments, the Compose project) and eax.ps1 runs it here once the helper's command has ended:

  eaxpy update-here            the update the helper prepared (eax.ps1 runs it after eax update, --retry or rollback)
  eaxpy update-here --bootstrap --to <version> [--channel prod|rc] [--root <installation>]
                               an installation made before this release (its helper still refuses on Windows): the
                               update asked for directly, run with this release's updater (eax test upgrade uses it for
                               the releases before 19.5.0; the release notes give it to those who update by hand)

The updater (eaxcli/updater.py) is copied into work/updates/<id>/runner first, as the helper does, because the update
replaces eaxcli/ while it runs. On this computer the helper and the API are not reachable by name, so the updater makes
its calls through docker compose exec (EAX_UPDATER_ON_HOST=1, updater.Env.exec_http).
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import uuid
from datetime import UTC, datetime
from pathlib import Path

HOST_RUN = "host-run.json"                 # as services/ops/updates.py writes it
GIT_URL = "https://github.com/gauravvermaea/EA-Explorer"   # EAX_UPDATE_GIT_URL's default (services/ops/updates.py)
VERSION = re.compile(r"^\d+\.\d+\.\d+(-rc\.\d+)?$")
HERE = Path(__file__).resolve().parent     # this eaxcli


def _setting(root: Path, name: str, default: str = "") -> str:
    f = root / "work" / "eaexplorer.env"
    if f.is_file():
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.startswith(f"{name}="):
                return line.split("=", 1)[1].strip().strip("'\"") or default
    return default


def project_of(root: Path) -> str:
    """The installation's Compose project: work/compose-project, as eax uses it; "" for Docker's own default."""
    f = root / "work" / "compose-project"
    return f.read_text(encoding="utf-8").split("\n")[0].strip() if f.is_file() else ""


def runner(root: Path, uid: str, source: Path) -> Path:
    """The updater copied into work/updates/<id>/runner (the update replaces eaxcli/ while it runs); its updater.py."""
    dest = root / "work" / "updates" / uid / "runner"
    dest.mkdir(parents=True, exist_ok=True)
    shutil.rmtree(dest / "eaxcli", ignore_errors=True)
    shutil.copytree(source, dest / "eaxcli", ignore=shutil.ignore_patterns("__pycache__"))
    return dest / "eaxcli" / "updater.py"


def run_updater(root: Path, uid: str, args: list[str], project: str, source: Path | None = None, run=subprocess.call) -> int:
    """The updater, here, in this window: its own log is printed as it goes (and kept in work/updates/<id>/update.log)."""
    script = runner(root, uid, source or root / "eaxcli")
    env = {**os.environ, "EAX_UPDATER_ON_HOST": "1", "PYTHONUNBUFFERED": "1"}
    if project:
        env["COMPOSE_PROJECT_NAME"] = project
    print(f"The updater runs on this computer (Windows, D1197): {' '.join(args)}. Its log: work/updates/{uid}/update.log.",
          flush=True)
    return run([sys.executable, str(script), *args], cwd=str(root), env=env)


def pending(root: Path, run=subprocess.call) -> int:
    """The update the operations helper prepared (work/updates/host-run.json), run and the file removed; 0 when there
    is none."""
    f = root / "work" / "updates" / HOST_RUN
    if not f.is_file():
        return 0
    try:
        got = json.loads(f.read_text(encoding="utf-8"))
    finally:
        f.unlink(missing_ok=True)            # once only, whatever happens
    uid, args = str(got.get("id") or ""), [str(a) for a in got.get("args") or []]
    if not re.fullmatch(r"[0-9A-Za-z-]+", uid) or not args or args[0] not in ("run", "retry", "rollback"):
        print(f"work/updates/{HOST_RUN} is not an update this command runs: nothing done.")
        return 1
    return run_updater(root, uid, args, str(got.get("project") or project_of(root)), run=run)


def request_for(root: Path, to: str, channel: str, by: str, pack: str = "") -> dict:
    """An update's request as the operations helper writes it (work/updates/<id>/request.json), for --bootstrap."""
    uid = datetime.now(UTC).strftime("%Y%m%dT%H%M%S") + "-" + uuid.uuid4().hex[:4]
    return {"id": uid, "by": by, "channel": channel, "to": to, "url": _setting(root, "EAX_UPDATE_GIT_URL", GIT_URL),
            "steps": [f"v{to}"], "notes": "", "asked": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            **({"pack": pack} if pack else {})}


def bootstrap(root: Path, to: str, channel: str = "prod", by: str = "eax update-here", run=subprocess.call) -> int:
    """An installation made before this release, updated to the next release with this release's updater (D1197)."""
    if not VERSION.match(to):
        print(f"--to {to}: a release's version, like 19.5.0.")
        return 2
    if not (root / "work" / "eaexplorer.env").is_file():
        print(f"{root} is not an EA Explorer installation (no work/eaexplorer.env).")
        return 2
    req = request_for(root, to, channel, by)
    folder = root / "work" / "updates" / req["id"]
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "request.json").write_text(json.dumps(req, indent=1), encoding="utf-8")
    return run_updater(root, req["id"], ["run", "--id", req["id"]], project_of(root), source=HERE, run=run)


def main(args: list[str], root: Path | None = None, run=subprocess.call) -> int:
    """eaxpy update-here [--bootstrap --to <version> [--channel prod|rc] [--root <folder>]]."""
    opt = lambda n: args[args.index(n) + 1] if n in args and args.index(n) + 1 < len(args) else ""  # noqa: E731
    where = Path(opt("--root")).resolve() if opt("--root") else (root or HERE.parent)
    if "--bootstrap" in args:
        return bootstrap(where, opt("--to"), opt("--channel") or "prod", run=run)
    return pending(where, run=run)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
