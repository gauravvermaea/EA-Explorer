"""The deploy repository, made from this one (Release 14.8.1, D973, D976; owner, 27 Nov 2026: "From our github repo we
still create docker containers and thats simply just how to deploy"; 28 Nov 2026: "Remember we will need both the
repos to point to each other").

    python tools/deploy_repo.py --to ../EA-Explorer-Deploy          write it (only the files it manages)
    python tools/deploy_repo.py --to ../EA-Explorer-Deploy --check  say what would change, change nothing
    python tools/deploy_repo.py --web                               the same deploy page for EA Explorer itself
                                                                    (services/web/public/deploy/: System admin > Tools >
                                                                    Setup shows it; eax dev check makes it, D1028)

Everything in the deploy repository is made here, so the two never disagree: what an installation needs to run (the
eax command and its launchers, the settings files the third-party images read, the DR tools, the version), a compose
file that runs the published images instead of building them, and the deploy repository's own pages (deploy/repo/: its
README, guides, the deploy page and the folders for advanced users), and the cloud's files (cloud/: services.json made
by tools/cloud_spec.py, the Terraform for AWS and Azure, eax-cloud; the front door's template for the cloud, made here). Only git's files are taken (never work/, a local
TOGAF file or a password). The files it manages are listed in its MANIFEST.txt; a file of the deploy repository that is
not in the list (its .git, its LICENSE) is never touched.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))   # tools/cloud_spec.py
if str(ROOT) not in sys.path:
    sys.path.insert(1, str(ROOT))                         # eaxcli/setup.py: the setup guides (D1028)
CODE_REPO = "https://github.com/gauravvermaea/EA-Explorer"
DEPLOY_REPO = "https://github.com/gauravvermaea/EA-Explorer-Deploy"
REGISTRY = "ghcr.io/gauravvermaea/eaexplorer-"
OURS = ("api", "web", "backup", "library", "views", "ops", "drawio", "superset", "jenkins", "testrunner", "eax")

# what is copied as it is (git's files only)
COPY = ["eaxcli", "dr", "eax.sh", "eax.ps1", "eax.cmd", "eaxpy.py", "eaxpy.sh", "eaxpy.ps1", "eaxpy.cmd",
        "eax-deploy.sh", "eax-deploy.ps1", "eax-deploy.cmd", "services/api/version.toml",
        "library/templates/togaf/.gitignore", "library/templates/togaf/README.md", "library/templates/own/README.md",
        "manual-tests",                                  # the manual test pack: Self-test > Manual tests (owner, 29 Nov 2026)
        "lite"]                                          # EA Explorer Lite's tray app and how it is built (R27.9, D1078)
# never copied, even when git has them: The Open Group's TOGAF templates (their licence forbids redistributing them)
NEVER = re.compile(r"(?:^library/templates/togaf/(?!\.gitignore$|README\.md$))|(?:\.(?:docx|xlsx|pptx|pdf)$)", re.IGNORECASE)
DEPLOY_SKIP = ("deploy/release/", "deploy/eax/", "deploy/repo/")   # how images are made, and the deploy repo's own pages
# a mount of what the published images hold (D973): left out of the deploy repository's compose file
BAKED_TARGETS = ("/data/docs", "/data/ea-explorer-templates", "/data/industry-packs", "/testdata")


def baked(line: str) -> bool:
    """A compose line that mounts something the published images hold (a "- ./path:/inside[:ro]" volume)."""
    item = line.split("#", 1)[0].strip()
    if not item.startswith("- ./") or ":" not in item:
        return False
    inside = item[2:].split(":")[1]
    return inside == "/data/docs" or inside.startswith("/data/docs/") or inside in BAKED_TARGETS


def git_files(prefix: str) -> list[str]:
    """git's files under a path (or the file itself)."""
    out = subprocess.run(["git", "ls-files", "-z", "--", prefix], cwd=ROOT, capture_output=True, check=True).stdout
    return [p for p in out.decode("utf-8").split("\0") if p and not NEVER.search(p)]


def compose_for_deploy(text: str) -> str:
    """docker-compose.yml for an installation from the deploy repository (pure): every build: section out (our images are
    pulled, D973), never pulled from Docker Hub by their local names (pull_policy: never; eax images pull names them),
    and no mount of what the published images hold."""
    out: list[str] = ["# Made by tools/deploy_repo.py from EA Explorer's docker-compose.yml: change it there, not here.",
                      "# Our images (eaexplorer/<image>) are pulled from the registry and named by eax images pull (eax up",
                      "# does it); they are never built here. See guides/images.md for what each image is."]
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^(\s*)build:\s*(\S.*)?$", line)
        if m:                                            # the build section and everything indented under it
            indent = len(m.group(1))
            i += 1
            while i < len(lines) and (not lines[i].strip() or len(lines[i]) - len(lines[i].lstrip()) > indent):
                i += 1
            continue
        if baked(line):
            i += 1
            continue
        out.append(line)
        im = re.match(r"^(\s*)image:\s*eaexplorer/(\w+):", line)
        if im and im.group(2) in OURS:
            out.append(f"{im.group(1)}pull_policy: never")
        i += 1
    return "\n".join(drop_empty_keys(out)) + "\n"


def drop_empty_keys(lines: list[str]) -> list[str]:
    """A volumes: whose every mount was left out (Library's: all of them are in its image) taken out with its comments:
    an empty one is null, and docker compose refuses it ("services.library.volumes must be a array"; run 7's release
    test, D1016)."""
    out: list[str] = []
    i = 0
    while i < len(lines):
        m = re.match(r"^(\s*)volumes:\s*(#.*)?$", lines[i])
        if m:
            indent, j = len(m.group(1)), i + 1
            while j < len(lines) and (not lines[j].strip() or lines[j].lstrip().startswith("#")):
                j += 1
            nxt = lines[j] if j < len(lines) else ""
            if not nxt.strip() or len(nxt) - len(nxt.lstrip()) <= indent:
                i = j                                    # nothing under it: the key and its comments go
                continue
        out.append(lines[i])
        i += 1
    return out


def template_for_deploy(text: str, version: str) -> str:
    """A case template (deploy/templates/*.env) for the deploy repository (pure): this release's version, and our images
    from the registry."""
    text = re.sub(r"^EAX_VERSION=.*$", f"EAX_VERSION={version}", text, flags=re.M)
    extra = ("\n# Made from the deploy repository (D973): our images are pulled from the registry, never built here.\n"
             "EAX_IMAGES_FROM=registry\n"
             f"EAX_IMAGES_REGISTRY={REGISTRY}\n")
    return text.rstrip("\n") + "\n" + extra


def version() -> str:
    """This release's version, from services/api/version.toml ("dev" when it cannot be read)."""
    m = re.search(r'^version = "(.*)"', (ROOT / "services/api/version.toml").read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else "dev"


# ---------------------------------------------------------------- the deploy page, for both repositories (D1028)
# owner, 30 Nov 2026, 21:16: "can the tools -> Setup be in line with our deployment page and viceversa. The two need to be
# in sync ... Overall both need to be identical and show full aspects. Both should link to guides where applicable": one
# page, made here twice from deploy/repo/index.html: the deploy repository's (its index.html, with the written setup guides
# in guides/setup/) and EA Explorer's own (services/web/public/deploy/, System admin > Tools > Setup), where the screens'
# Content-Security-Policy runs scripts only from files, so its script is a file of its own (deploy.js).
WEB_DEPLOY = "services/web/public/deploy"
SCRIPT = re.compile(r"<script>\n(.*)\n</script>", re.S)


def setup_guides_json() -> str:
    """eaxcli/setup.py's guides (the list System admin > Setup read from the operations helper) as the page's JSON, safe
    inside a script (pure but for reading eaxcli/setup.py)."""
    import json

    from eaxcli import setup as guides
    out = [{**g, "doc": f"guides/setup/{g['id']}.md"} for g in guides.listing()]
    return json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def _tool(name: str):
    """A tool next to this one (tools/<name>.py), loaded on its own."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# the deploy page's videos (D1169; owner, 13 Dec 2026, 11:02: "on all the sites both for core and deploy sites"): by
# their names in docs/site/videos.json (the website's, made from the owner's workbook); one not published yet is left out
# and the command line's and Jenkins' guides (owner, 14 Dec 2026, 16:09: "The deploy site has 4 videos and empty space for 2
# more can we put command line, Jenkins guide videos also on it"; D1192): six, two rows of three
DEPLOY_VIDEOS = [("01-introduction", ""), ("", "03-install"), ("", "20-upgrade"), ("", "12-disaster-recovery"),
                 ("", "15-eax-commands"), ("", "16-jenkins")]


def deploy_videos_json() -> str:
    """[{title, id}] of the deploy page's videos that are out."""
    sv = _tool("site_videos")
    data = sv.load()
    named, guides, out = data.get("named") or {}, data.get("guides") or {}, []
    for name, guide in DEPLOY_VIDEOS:
        v = named.get(name) if name else next(iter(guides.get(guide) or []), None)
        if isinstance(v, dict) and sv.youtube_id(v.get("url", "")):
            out.append({"title": str(v.get("title", "")), "id": sv.youtube_id(v["url"])})
    return json.dumps(out, ensure_ascii=False)


def fill_page(text: str, v: str, guides_json: str = "[]") -> str:
    """A page of deploy/repo/ with its placeholders filled; the themes and videos only where the page has them (D1169)."""
    if "{{THEMES" in text or "{{VIDEOS}}" in text:
        st = _tool("site_themes")
        text = (text.replace("/*{{THEMES_CSS}}*/", st.themes_css({"--quiet": "--muted"}).strip())
                .replace("/*{{THEMES}}*/[]", st.themes_json()).replace("/*{{VIDEOS}}*/[]", deploy_videos_json()))
    return text.replace("/*{{SETUP_GUIDES}}*/[]", guides_json).replace("{{VERSION}}", v).replace("{{CODE_REPO}}", CODE_REPO) \
        .replace("{{DEPLOY_REPO}}", DEPLOY_REPO).replace("{{REGISTRY}}", REGISTRY)


def setup_guide_files() -> dict[str, bytes]:
    """The written setup guides (docs/guides/, made from eaxcli/setup.py) for the deploy repository's guides/setup/."""
    return {f"guides/setup/{p.name}": p.read_bytes() for p in sorted((ROOT / "docs/guides").glob("*.md"))}


IN_APP_OFF, IN_APP_ON = "const IN_APP = false; /*IN_APP*/", "const IN_APP = true; /*IN_APP*/"


ANALYTICS_TAG = re.compile(r'<script src="analytics\.js" defer></script>\r?\n?')   # Google Analytics, after consent (D1344)


def web_copy(v: str | None = None, guides_json: str | None = None) -> dict[str, bytes]:
    """EA Explorer's own copy of the deploy page (services/web/public/deploy/): the same page with its script in deploy.js,
    and the basic install's files it falls back to when GitHub cannot be reached (from inside EA Explorer it never can:
    connect-src 'self')."""
    v = v or version()
    guides_json = setup_guides_json() if guides_json is None else guides_json
    page = fill_page((ROOT / "deploy/repo/index.html").read_text(encoding="utf-8"), v, guides_json)
    m = SCRIPT.search(page)
    if not m:
        raise ValueError("deploy/repo/index.html has no <script> block to put in deploy.js")
    html = page[:m.start()] + '<script src="deploy.js"></script>' + page[m.end():]
    html = ANALYTICS_TAG.sub("", html)                    # no analytics inside EA Explorer (D1344): public pages only
    script = m.group(1).replace(IN_APP_OFF, IN_APP_ON)        # never asks GitHub from inside EA Explorer (D1030)
    if IN_APP_ON not in script:
        raise ValueError("deploy/repo/index.html has no IN_APP line to switch on for EA Explorer's copy")
    out = {f"{WEB_DEPLOY}/index.html": html.encode("utf-8"), f"{WEB_DEPLOY}/deploy.js": (script + "\n").encode("utf-8")}
    for p in sorted((ROOT / "deploy/repo/downloads").glob("*")):
        text = fill_page(p.read_text(encoding="utf-8"), v)
        if p.suffix == ".cmd":
            text = text.replace("\r\n", "\n").replace("\n", "\r\n")
        out[f"{WEB_DEPLOY}/downloads/{p.name}"] = text.encode("utf-8")
    return out


def write_web(check: bool = False) -> list[str]:
    """Writes EA Explorer's copy of the deploy page; returns what changed."""
    changed = []
    for rel, data in web_copy().items():
        p = ROOT / rel
        if p.exists() and p.read_bytes() == data:
            continue
        changed.append(f"{'changed' if p.exists() else 'added'}  {rel}")
        if not check:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
    return changed


def plan() -> dict[str, bytes]:
    """Every file of the deploy repository it manages: path -> content."""
    v = version()
    files: dict[str, bytes] = {}
    for prefix in COPY:
        for f in git_files(prefix):
            if "__pycache__" not in f:
                files[f] = (ROOT / f).read_bytes()
    for f in git_files("deploy"):
        if f.startswith(DEPLOY_SKIP):
            continue
        data = (ROOT / f).read_bytes()
        if f.startswith("deploy/templates/") and f.endswith(".env"):
            data = template_for_deploy(data.decode("utf-8"), v).encode("utf-8")
        files[f] = data
    files["docker-compose.yml"] = compose_for_deploy((ROOT / "docker-compose.yml").read_text(encoding="utf-8")).encode("utf-8")
    for f in git_files("deploy/compose"):
        if f.endswith(".yml"):
            files[f] = compose_for_deploy((ROOT / f).read_text(encoding="utf-8")).encode("utf-8")
    jenkins = "deploy/jenkins/docker-compose.jenkins.yml"
    if (ROOT / jenkins).exists():
        files[jenkins] = compose_for_deploy((ROOT / jenkins).read_text(encoding="utf-8")).encode("utf-8")
    # the cloud (Release 14.10, D995): the front door's template for the cloud's load balancer and DNS
    from cloud_spec import proxy_for_cloud
    proxy = (ROOT / "deploy/proxy/templates/default.conf.template").read_text(encoding="utf-8")
    files["cloud/proxy/templates/default.conf.template"] = proxy_for_cloud(proxy).encode("utf-8")
    files["guides/images.md"] = (ROOT / "docs/images.md").read_bytes()
    files.update(setup_guide_files())                    # the setup guides the deploy page links to (D1028)
    guides_json = setup_guides_json()
    files["releases/LATEST.md"] = (ROOT / "releases" / f"{v}.md").read_bytes() if (ROOT / "releases" / f"{v}.md").exists() \
        else f"# EA Explorer {v}\n\nThe release notes: {CODE_REPO}/tree/main/releases\n".encode()
    for f in git_files("deploy/repo"):
        if "__pycache__" in f:
            continue
        rel = f[len("deploy/repo/"):]
        data = (ROOT / f).read_bytes()
        if rel.endswith((".md", ".html", ".sh", ".ps1", ".cmd", ".txt", ".yml", ".py")) or rel in ("eax", "eax-cloud", ".gitignore"):
            text = fill_page(data.decode("utf-8"), v, guides_json if rel == "index.html" else "[]")
            if rel.endswith(".cmd"):                     # cmd.exe reads a batch file with Windows line ends only
                text = text.replace("\r\n", "\n").replace("\n", "\r\n")
            data = text.encode("utf-8")
        files[rel] = data
    files["MANIFEST.txt"] = ("# The files tools/deploy_repo.py made, from EA Explorer " + v + " (" + CODE_REPO + ").\n"
                             "# Change them there; a file not listed here (.git, LICENSE) is this repository's own.\n"
                             + "".join(f"{hashlib.sha256(files[p]).hexdigest()[:16]}  {p}\n" for p in sorted(files))).encode()
    return files


def write(target: Path, files: dict[str, bytes], check: bool = False) -> list[str]:
    """Writes the files into the deploy repository; removes the files it made before that are no longer made. Returns
    what changed (added, changed, removed)."""
    before = set()
    man = target / "MANIFEST.txt"
    if man.exists():
        before = {ln.split("  ", 1)[1] for ln in man.read_text(encoding="utf-8").splitlines() if ln and not ln.startswith("#")}
    changed = []
    for rel, data in sorted(files.items()):
        p = target / rel
        if not p.exists():
            changed.append(f"added    {rel}")
        elif p.read_bytes() != data:
            changed.append(f"changed  {rel}")
        else:
            continue
        if not check:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
            if rel in ("eax", "eax-cloud") or rel.endswith(".sh"):
                p.chmod(0o755)
    for rel in sorted(before - set(files)):
        changed.append(f"removed  {rel}")
        if not check and (target / rel).is_file():
            (target / rel).unlink()
    return changed


def main(argv: list[str]) -> int:
    """python tools/deploy_repo.py --to <folder> [--check]."""
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--to", help="the deploy repository's folder")
    ap.add_argument("--check", action="store_true", help="say what would change, change nothing")
    ap.add_argument("--web", action="store_true", help="EA Explorer's own copy of the deploy page (System admin > Tools > Setup)")
    a = ap.parse_args(argv)
    if a.web:
        changed = write_web(a.check)
        for c in changed:
            print(c)
        print(f"The deploy page in EA Explorer: {len(changed)} file(s) {'would change' if a.check else 'changed'}.")
        return 0
    if not a.to:
        print("Give --to <the deploy repository's folder>, or --web.")
        return 2
    target = Path(a.to).resolve()
    if target == ROOT or ROOT in target.parents:
        print("The deploy repository is another folder, not this one or inside it.")
        return 2
    if not (target / ".git").exists() and not a.check:
        print(f"{target} is not a git repository: clone {DEPLOY_REPO} there first.")
        return 2
    changed = write(target, plan(), a.check)
    for c in changed:
        print(c)
    print(f"{len(changed)} file(s) {'would change' if a.check else 'changed'} in {target}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
