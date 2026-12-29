"""eax release-pack (owner, 14 Dec 2026, 21:09: "A release pack from a version / Ability to upgrade to that version pack /
Ability to install from that version pack / That should have all the images etc locally / It should be able to make the
said pack from internet"; D1196): one folder that holds a release whole, so a machine with no internet can install it or
upgrade to it.

  eax release-pack make <version|latest> [--out <folder>] [--with-tests]
                         (with internet) the release's deploy files from GitHub at its tag, every image it runs (ours
                         from the registry, and the others: PostgreSQL, Keycloak, Valkey, nginx, Mayan) saved as files,
                         its release notes, the list of published releases, eax's own tools on Windows, and a checksum
                         for every file; plus install.ps1 and install.sh, to install from the pack on a machine with
                         nothing of EA Explorer on it
  eax release-pack check <pack>         every file against its checksum, and what the pack holds
  eax release-pack load <pack>          its images into Docker, named as the installation knows them
  eax release-pack install <pack> --to <folder> [laptop|server]
                         an installation made from the pack (no internet): the files copied, the images loaded, the
                         settings made, EA Explorer started
  eax upgrade --pack <pack>             (eaxcli/upgrade.py) the next release from a pack: the same DR check, upgrade
                                        and test as always, nothing downloaded

A pack:  eax-release-<version>/
  PACK.json      what it is: version, tag, commit, when and where it was made, the images (file, name, Docker's id),
                 the published releases then (an upgrade checks it is the next one), the release notes
  SHA256SUMS     every other file and its checksum
  files/         the deploy repository at the release's tag (what an installation from the deploy repository is)
  images/        one docker save file per image
  tools/windows  uv and its Python, when the pack was made on Windows (eax's Python commands need them; offline they
                 cannot be fetched)
  install.ps1, install.sh, README.md
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path

from . import releases as R
from .core import EAX, ROOT, WINDOWS, Failure, capture, say, setting

DEPLOY_REPO = "https://github.com/gauravvermaea/EA-Explorer-Deploy"
REGISTRY = "ghcr.io/gauravvermaea/eaexplorer-"
# ours, as images.OURS, and the eax tool image the deploy repository's ./eax runs in (D981)
OURS = ["api", "web", "backup", "library", "views", "ops", "drawio", "superset", "jenkins", "eax"]
TESTS_OURS = ["testrunner"]
# the others a test run alone needs (the compose file's test profile)
TEST_ONLY = ("grafana/k6", "sonarqube", "sonarsource/sonar-scanner-cli")
PACK_FILE = "PACK.json"
SUMS = "SHA256SUMS"
CHUNK = 1 << 20


# ---------------------------------------------------------------- pure parts
def pack_name(version: str) -> str:
    """A release pack's folder name: eax-release-<version>."""
    return f"eax-release-{version}"


def third_party(compose_text: str, with_tests: bool = False) -> list[str]:
    """The images not ours that a compose file runs (pure): each image: line, ${NAME:-default} read as its default;
    eaexplorer/<ours> left out (they come from the registry); the test-only ones left out unless with_tests."""
    out: list[str] = []
    for line in compose_text.splitlines():
        m = re.match(r"^\s*image:\s*['\"]?([^'\"#\s]+)", line)
        if not m:
            continue
        ref = m.group(1)
        d = re.fullmatch(r"\$\{[A-Z0-9_]+:?-([^}]+)\}", ref)
        if d:
            ref = d.group(1)
        if "$" in ref or ref.startswith("eaexplorer/"):
            continue
        if not with_tests and ref.split(":")[0].startswith(TEST_ONLY):
            continue
        if ref not in out:
            out.append(ref)
    return out


def safe(ref: str) -> str:
    """A file name for an image (pure): eaexplorer/api:19.5.0 -> eaexplorer_api_19.5.0.tar."""
    return re.sub(r"[^A-Za-z0-9._-]+", "_", ref) + ".tar"


def next_after(installed: str, published: list[str]) -> str:
    """The next published final release after the installed one (pure): one release at a time (D982)."""
    later = sorted((v for v in published if R.parse(v) and not R.is_rc(v) and R.newer(v, installed)), key=R.parse)
    return later[0] if later else ""


def sha256(path: Path) -> str:
    """A file's SHA-256, read in chunks (images are several GB)."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(CHUNK):
            h.update(chunk)
    return h.hexdigest()


def read_pack(pack: Path) -> dict:
    """A release pack's PACK.json; a plain Failure when the folder is not a pack."""
    p = Path(pack) / PACK_FILE
    if not p.is_file():
        raise Failure(f"{pack} is not a release pack: it has no {PACK_FILE} ({EAX} release-pack make <version> makes one).")
    return json.loads(p.read_text(encoding="utf-8"))


def check(pack: Path) -> list[str]:
    """Every file against SHA256SUMS: the problems, in words (none: the pack is whole)."""
    pack = Path(pack)
    meta = read_pack(pack)
    sums = pack / SUMS
    if not sums.is_file():
        return [f"{SUMS} is missing"]
    problems = []
    listed = set()
    for line in sums.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, _, rel = line.partition("  ")
        listed.add(rel)
        f = pack / rel
        if not f.is_file():
            problems.append(f"missing: {rel}")
        elif sha256(f) != digest:
            problems.append(f"changed or damaged: {rel}")
    for img in meta.get("images", []):
        if f"images/{img['file']}" not in listed:
            problems.append(f"not in {SUMS}: images/{img['file']}")
    return problems


def write_sums(pack: Path) -> int:
    """SHA256SUMS written for every file of the pack; how many files it lists."""
    rows = []
    for f in sorted(pack.rglob("*")):
        rel = f.relative_to(pack).as_posix()
        if f.is_file() and rel != SUMS:
            rows.append(f"{sha256(f)}  {rel}")
    (pack / SUMS).write_text("\n".join(rows) + "\n", encoding="utf-8")
    return len(rows)


# ---------------------------------------------------------------- making a pack (with internet)
def _do(run, args: list[str], what: str) -> str:
    code, out = run(args)
    if code != 0:
        raise Failure(f"{what} failed: {out.strip()[-400:] or 'no output'}")
    return out


PULL_WAITS = (30, 60, 120, 240, 450)     # the network gone for a while is waited out (D1349, as the upgrade test, D1347)
SLEEP = time.sleep


def capture_both(args: list[str]) -> tuple[int, str]:
    """A program's output, standard error too, not shown: docker pull --quiet says why it failed only there (the full
    test of 29 Dec 2026: "docker pull ... failed: no output")."""
    try:
        r = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    except FileNotFoundError:
        return 127, ""
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def _pull(run, ref: str) -> str:
    """docker pull of one image, tried again after each of PULL_WAITS when the network did not answer (or nothing was
    said); any other failure stops at once."""
    from .upgrade_test import network_hiccup
    for wait in (*PULL_WAITS, None):
        code, out = run(["docker", "pull", "--quiet", ref])
        if code == 0:
            return out
        if wait is None or not (network_hiccup(out) or not out.strip()):
            break
        say(f"   the network did not answer ({(out.strip().splitlines() or ['nothing said'])[-1][:120]}): "
            f"trying again in {wait} s", "yellow")
        SLEEP(wait)
    raise Failure(f"docker pull {ref} failed: {out.strip()[-400:] or 'no output'}")


def _published() -> list[dict]:
    try:
        return R.offered_releases(R.DEFAULT_REPO, "prod")
    except R.ReleaseError as exc:
        raise Failure(f"The published releases could not be read from GitHub ({exc}): a pack is made with internet.") from exc


def _tools_windows(pack: Path) -> bool:
    """uv and its Python, from this machine's work/tools, when it is Windows (offline they cannot be fetched)."""
    src = ROOT / "work" / "tools"
    if not (WINDOWS and (src / "uv.exe").is_file()):
        return False
    dest = pack / "tools" / "windows"
    dest.mkdir(parents=True, exist_ok=True)
    for name in ("uv.exe", "uvx.exe"):
        if (src / name).is_file():
            shutil.copy2(src / name, dest / name)
    if (src / "python").is_dir():
        shutil.copytree(src / "python", dest / "python", dirs_exist_ok=True)
    return True


def make(version: str, out: Path, with_tests: bool = False, run=capture, published=None) -> Path:
    """eax release-pack make: a published release whole in one folder (its deploy files, its images and the third-party
    images, the Windows tools), with the internet; the pack's folder."""
    rel = published if published is not None else _published()
    names = [r["version"] for r in rel]
    if version in ("", "latest"):
        if not names:
            raise Failure("No release is published.")
        version = names[0]
    version = version.lstrip("v")
    hit = next((r for r in rel if r["version"] == version), None)
    if not hit:
        raise Failure(f"{version} is not a published release (published: {', '.join(names[:8]) or 'none'}).")
    pack = Path(out) / pack_name(version)
    if pack.exists() and any(pack.iterdir()):
        raise Failure(f"{pack} is there already: remove it, or choose another --out.")
    (pack / "images").mkdir(parents=True, exist_ok=True)
    tag = f"v{version}"
    deploy = setting("EAX_DEPLOY_GIT_URL", "") or R.deploy_source(DEPLOY_REPO, tag)   # the tests: local (D1275)
    say(f"1. The deploy files of {version} ({deploy}, tag {tag})", "cyan")
    with tempfile.TemporaryDirectory() as tmp:
        clone = Path(tmp) / "deploy"
        _do(run, ["git", "clone", "--quiet", "--depth", "1", "--branch", tag, deploy, str(clone)], f"git clone of {tag}")
        commit = _do(run, ["git", "-C", str(clone), "rev-parse", "HEAD"], "git rev-parse").strip()
        shutil.rmtree(clone / ".git", ignore_errors=True)
        shutil.copytree(clone, pack / "files")
    compose = pack / "files" / "docker-compose.yml"
    if not compose.is_file():
        raise Failure(f"The deploy files of {version} have no docker-compose.yml: not a release EA Explorer can pack.")
    reg = setting("EAX_IMAGES_REGISTRY", "").strip() or REGISTRY
    ours = OURS + (TESTS_OURS if with_tests else [])
    others = third_party(compose.read_text(encoding="utf-8"), with_tests)
    say(f"2. The images: {len(ours)} of ours from {reg}, and {len(others)} others", "cyan")
    images = []
    pull = capture_both if run is capture else run          # a test's own runner as it is
    for name in ours:
        remote, local = f"{reg}{name}:{version}", f"eaexplorer/{name}:{version}"
        say(f"   {remote}")
        _pull(pull, remote)
        _do(run, ["docker", "tag", remote, local], f"docker tag {local}")
        images.append({"ref": local, "from": remote, "ours": True})
    for ref in others:
        say(f"   {ref}")
        _pull(pull, ref)
        images.append({"ref": ref, "from": ref, "ours": False})
    say("3. The images saved as files (a few minutes; several GB)", "cyan")
    for img in images:
        img["file"] = safe(img["ref"])
        img["id"] = _do(run, ["docker", "image", "inspect", "--format", "{{.Id}}", img["ref"]], f"inspect {img['ref']}").strip()
        _do(run, ["docker", "save", "-o", str(pack / "images" / img["file"]), img["ref"]], f"docker save {img['ref']}")
        say(f"   {img['file']}  {(pack / 'images' / img['file']).stat().st_size / 1e9:.2f} GB")
    tools = _tools_windows(pack)
    meta = {"pack": 1, "version": version, "tag": tag, "commit": commit, "deploy": deploy, "registry": reg,
            "made": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), "made_on": "windows" if WINDOWS else os.uname().sysname.lower(),
            "with_tests": with_tests, "tools_windows": tools, "images": images,
            "published": names, "notes": hit.get("notes", ""), "title": hit.get("title", version)}
    (pack / PACK_FILE).write_text(json.dumps(meta, indent=1), encoding="utf-8")
    (pack / "install.ps1").write_text(INSTALL_PS1.replace("{{VERSION}}", version), encoding="utf-8", newline="\r\n")
    (pack / "install.sh").write_text(INSTALL_SH.replace("{{VERSION}}", version), encoding="utf-8", newline="\n")
    (pack / "README.md").write_text(README.replace("{{VERSION}}", version), encoding="utf-8", newline="\r\n")
    n = write_sums(pack)
    size = sum(f.stat().st_size for f in pack.rglob("*") if f.is_file())
    say(f"4. Checked: {n} files, each with its checksum; {size / 1e9:.1f} GB in all", "cyan")
    say(f"The release pack of {version}: {pack}", "green")
    if not tools:
        say("It has no Windows tools (made on Linux or macOS, or this machine has not fetched them): to install on a "
            "Windows machine with no internet, make the pack on Windows.", "yellow")
    return pack


# ---------------------------------------------------------------- using a pack (no internet)
def load(pack: Path, run=capture) -> int:
    """Every image of the pack into Docker; returns how many. The names are in the saved files themselves."""
    pack = Path(pack)
    meta = read_pack(pack)
    for img in meta["images"]:
        code, out = run(["docker", "image", "inspect", "--format", "{{.Id}}", img["ref"]])
        if code == 0 and out.strip() == img.get("id"):
            say(f"   already here: {img['ref']}")
            continue
        say(f"   loading {img['ref']}")
        _do(run, ["docker", "load", "-q", "-i", str(pack / "images" / img["file"])], f"docker load {img['file']}")
    return len(meta["images"])


def checked(pack: Path) -> dict:
    """The pack checked file by file against SHA256SUMS before it is used; its PACK.json, or a Failure naming what is
    wrong."""
    meta = read_pack(pack)
    say(f"Checking the release pack of {meta['version']} (every file against its checksum)...")
    problems = check(pack)
    if problems:
        for p in problems[:20]:
            say(f"   {p}", "red")
        raise Failure(f"The pack in {pack} is not whole ({len(problems)} problem(s)): copy it again, or make it again.")
    return meta


def tools_into(pack: Path, folder: Path) -> None:
    """The pack's Windows tools (uv and its Python) copied into the installation's work/tools, so nothing is fetched."""
    src = Path(pack) / "tools" / "windows"
    if src.is_dir():
        shutil.copytree(src, Path(folder) / "work" / "tools", dirs_exist_ok=True)


def install(pack: Path, to: Path, kind: str = "laptop", run=capture, start=None) -> Path:
    """eax release-pack install: a new installation from the pack alone (its images loaded, its files copied, the
    settings made, started), with no internet; the installation's folder."""
    pack, to = Path(pack), Path(to)
    meta = checked(pack)
    if to.exists() and any(to.iterdir()):
        raise Failure(f"{to} is not empty: an installation from a pack goes into a new folder (to upgrade one, "
                      f"{EAX} upgrade --pack {pack} in it).")
    say(f"1. The files of {meta['version']} into {to}", "cyan")
    shutil.copytree(pack / "files", to, dirs_exist_ok=True)
    tools_into(pack, to)
    say(f"2. The {len(meta['images'])} images into Docker", "cyan")
    load(pack, run)
    say("3. The settings, then EA Explorer started (the first start takes several minutes)", "cyan")
    eax = [str(to / "eax.cmd")] if WINDOWS else ["bash", str(to / "eax")]
    go = start or (lambda argv: __import__("subprocess").run([*eax, *argv], cwd=to, check=False).returncode)
    for argv in (["init", kind], ["up", "--wait-all"]):
        if (to / "work" / "eaexplorer.env").is_file() and argv[0] == "init":
            continue
        if go(argv) != 0:
            raise Failure(f"eax {' '.join(argv)} failed in {to}: see what it said above.")
    go(["url"])
    go(["logins", "--admins", "--yes"])
    say(f"EA Explorer {meta['version']} is installed in {to}, from the pack (nothing downloaded).", "green")
    return to


def main(argv: list[str]) -> int:
    """eax release-pack make|check|load|install: what each does is in eaxcli/help.txt."""
    words = [a for a in argv if not a.startswith("--")]
    opt = lambda n: argv[argv.index(n) + 1] if n in argv and argv.index(n) + 1 < len(argv) else ""  # noqa: E731
    what = words[0] if words else ""
    if what == "make" and len(words) >= 2:
        make(words[1], Path(opt("--out") or ".").resolve(), "--with-tests" in argv)
        return 0
    if what == "check" and len(words) >= 2:
        meta = checked(Path(words[1]))
        say(f"The release pack of {meta['version']} is whole: {len(meta['images'])} images, made {meta['made']} "
            f"on {meta['made_on']}{', with the Windows tools' if meta.get('tools_windows') else ''}.", "green")
        return 0
    if what == "load" and len(words) >= 2:
        checked(Path(words[1]))
        say(f"{load(Path(words[1]))} images are in Docker.", "green")
        return 0
    if what == "install" and len(words) >= 2 and opt("--to"):
        kind = next((w for w in words[2:] if w in ("laptop", "server")), "laptop")
        install(Path(words[1]), Path(opt("--to")).resolve(), kind)
        return 0
    raise Failure(f"{EAX} release-pack make <version|latest> [--out <folder>] [--with-tests] | check <pack> | "
                  "load <pack> | install <pack> --to <folder> [laptop|server]")


# ---------------------------------------------------------------- what goes into a pack
README = """# EA Explorer {{VERSION}}: a release pack

Everything to install EA Explorer {{VERSION}}, or upgrade to it, on a machine with no internet. Docker must be installed
on that machine first (Docker Desktop on Windows; Docker Engine with the compose plugin on Linux).

| | |
|---|---|
| Install it (a new folder) | Windows, PowerShell: `powershell -ExecutionPolicy Bypass -File <this folder>\\install.ps1 -To C:\\EA-Explorer` |
| | Linux: `bash <this folder>/install.sh --to /opt/ea-explorer server` |
| Upgrade an installation to it | in the installation's folder: `eax upgrade --pack <this folder>` (19.5.0 or newer; the release before {{VERSION}} only: one release at a time) |
| Check it is whole (after copying it) | `eax release-pack check <this folder>`, or the install script does it first |

PACK.json says what it holds; SHA256SUMS has a checksum for every file. Do not change anything in it.
"""

INSTALL_SH = r"""#!/usr/bin/env bash
# EA Explorer {{VERSION}} installed from this release pack: no internet (D1196). Docker must be installed.
#   bash install.sh --to <new folder> [laptop|server]
set -euo pipefail
PACK="$(cd "$(dirname "$0")" && pwd)"
TO=""; KIND=laptop
while [ $# -gt 0 ]; do
  case "$1" in
    --to) TO="$2"; shift 2 ;;
    laptop|server) KIND="$1"; shift ;;
    *) echo "Unknown: $1 (bash install.sh --to <new folder> [laptop|server])"; exit 2 ;;
  esac
done
[ -n "$TO" ] || { echo "Where to? bash install.sh --to /opt/ea-explorer server"; exit 2; }
step() { printf '\n\033[36m== %s\033[0m\n' "$*"; }
fail() { printf '\033[31m   STOP  %s\033[0m\n' "$*"; exit 1; }
cd "$PACK"
step "1. The pack checked (every file against its checksum)"
command -v docker >/dev/null 2>&1 || fail "Docker is not installed on this machine."
docker info >/dev/null 2>&1 || fail "Docker is not answering: start it."
sha256sum --quiet -c SHA256SUMS || fail "a file of the pack is missing or damaged: copy the pack again."
echo "   whole"
step "2. The files into $TO"
if [ -d "$TO" ] && [ -n "$(ls -A "$TO")" ]; then fail "$TO is not empty: choose a new folder."; fi
mkdir -p "$TO"
cp -a "$PACK/files/." "$TO/"
step "3. The images into Docker"
for f in "$PACK"/images/*.tar; do echo "   $(basename "$f")"; docker load -q -i "$f" >/dev/null; done
cd "$TO"
step "4. The settings"
[ -f work/eaexplorer.env ] || bash ./eax init "$KIND"
step "5. EA Explorer started (the first start takes several minutes)"
bash ./eax up --wait-all
bash ./eax url || true
bash ./eax logins --admins --yes
echo
echo "EA Explorer {{VERSION}} is installed in $TO from the pack. Save the admin passwords in your password manager now."
"""

INSTALL_PS1 = r"""# EA Explorer {{VERSION}} installed from this release pack: no internet (D1196). Docker Desktop must be installed.
#   powershell -ExecutionPolicy Bypass -File <the pack>\install.ps1 -To C:\EA-Explorer [-Kind laptop|server]
param([Parameter(Mandatory = $true)][string]$To, [string]$Kind = 'laptop')
$ErrorActionPreference = 'Stop'
$Pack = $PSScriptRoot
Set-Location $Pack
Write-Host "In $Pack" -ForegroundColor DarkGray
function Step([string]$t) { Write-Host ''; Write-Host "== $t" -ForegroundColor Cyan }

Step '1. The pack checked (every file against its checksum)'
cmd /c "docker info >nul 2>&1"
if ($LASTEXITCODE) { throw 'Docker is not running: start Docker Desktop, wait for Engine running, then run this again.' }
$bad = 0
foreach ($line in Get-Content (Join-Path $Pack 'SHA256SUMS')) {
    if (-not $line.Trim()) { continue }
    $want, $rel = $line -split '  ', 2
    $file = Join-Path $Pack ($rel -replace '/', '\')
    if (-not (Test-Path $file)) { Write-Host "   missing: $rel" -ForegroundColor Red; $bad++; continue }
    if ((Get-FileHash -Algorithm SHA256 $file).Hash.ToLower() -ne $want) { Write-Host "   damaged: $rel" -ForegroundColor Red; $bad++ }
}
if ($bad) { throw "${bad} file(s) of the pack are missing or damaged: copy the pack again." }
Write-Host '   whole'

Step "2. The files into $To"
if ((Test-Path $To) -and (Get-ChildItem $To -Force | Select-Object -First 1)) { throw "$To is not empty: choose a new folder." }
New-Item -ItemType Directory -Force -Path $To | Out-Null
Copy-Item -Path (Join-Path $Pack 'files\*') -Destination $To -Recurse -Force
$tools = Join-Path $Pack 'tools\windows'
if (Test-Path $tools) {
    New-Item -ItemType Directory -Force -Path (Join-Path $To 'work\tools') | Out-Null
    Copy-Item -Path (Join-Path $tools '*') -Destination (Join-Path $To 'work\tools') -Recurse -Force
}

Step '3. The images into Docker'
foreach ($f in Get-ChildItem (Join-Path $Pack 'images') -Filter *.tar) {
    Write-Host "   $($f.Name)"
    cmd /c "docker load -q -i `"$($f.FullName)`" >nul 2>&1"
    if ($LASTEXITCODE) { throw "docker load of $($f.Name) failed." }
}

Set-Location $To
Write-Host "In $To" -ForegroundColor DarkGray
Step '4. The settings'
if (-not (Test-Path (Join-Path $To 'work\eaexplorer.env'))) {
    & .\eax.cmd init $Kind
    if ($LASTEXITCODE) { throw 'eax init failed: see above.' }
}
Step '5. EA Explorer started (the first start takes several minutes)'
& .\eax.cmd up --wait-all
if ($LASTEXITCODE) { throw 'eax up failed: see above.' }
& .\eax.cmd url
& .\eax.cmd logins --admins --yes
Write-Host ''
Write-Host "EA Explorer {{VERSION}} is installed in $To from the pack. Save the admin passwords in your password manager now." -ForegroundColor Green
"""
