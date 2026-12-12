"""eax images (R9.12; owner, 22 Nov 2026, 07:49: "this should be checked every 3 months when we check latest images.
Add a schedule to check for latets images every 3 months and we will tackle it there"; D841, D843).

  eax images [check] [--no-tell]   every image EA Explorer uses, the one in use and whether a newer one is published
  eax images pull [--with-tests] [--missing]   our published images for this version, from the registry, named as the code knows
                                   them (an installation made from the deploy repository, D973)

What it looks at: each image the installation runs or builds on. For our own images (api, web, ops and the rest, built
here) that is the image each Dockerfile starts FROM; for the others (PostgreSQL, Keycloak, Superset and the rest) the
image itself. For each: the one on this machine (its digest and when it was made) against the one published now under
the same name (`docker buildx imagetools inspect`, which reads the registry and downloads nothing; when buildx cannot
say, the registry is asked directly: a HEAD of the manifest, anonymously, with the token it asks for, D1144), and the
fixable high and critical findings the last security test found in it (security-findings.json of the newest test run).

Nothing is changed: taking the newer images is a deliberate step afterwards (a clean restart fetches them and builds on
them; then eax test full). A schedule runs this on the first of every month (D1140) (System Admin > Command centre >
Schedules); when it finds something newer, the Super Admins and IT Admins are told, with the report
(work/images/check-<time>.md).
"""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

from .core import EAX, ROOT, WORK, Failure, capture, compose_args, say, setting

FROM = re.compile(r"^\s*FROM\s+(?:--platform=\S+\s+)?(\S+)(?:\s+AS\s+(\S+))?", re.IGNORECASE)


def _arg_line(line: str) -> tuple[str, str] | None:
    """An `ARG NAME[=default]` line as (name, default) (pure); None for any other line."""
    words = line.strip().split(None, 1)
    if len(words) != 2 or words[0].upper() != "ARG":
        return None
    name, _, default = words[1].strip().partition("=")
    return name.strip(), default.strip().strip('"').strip("'")


def _filled(ref: str, values: dict[str, str]) -> str:
    """${NAME} and $NAME in a FROM filled from the values (pure); a name with no value is left as it is."""
    for name, value in values.items():
        if value:
            ref = ref.replace("${" + name + "}", value)
            if ref == "$" + name:
                ref = value
    return ref


def from_lines(dockerfile: str, args: dict | None = None) -> list[str]:
    """The images a Dockerfile builds on (pure): every FROM, leaving out its own stages. A variable in a FROM is filled
    from the build's args (compose's build: args) or else the ARG's default (D1144: draw.io's and Superset's FROM
    ${..._IMAGE} were left out before); one still a variable is left out."""
    stages: set[str] = set()
    out: list[str] = []
    values: dict[str, str] = {}
    for line in dockerfile.splitlines():
        arg = _arg_line(line)
        if arg:
            values[arg[0]] = str((args or {}).get(arg[0]) or arg[1])
            continue
        m = FROM.match(line)
        if not m:
            continue
        ref, alias = _filled(m.group(1), {**{k: str(v) for k, v in (args or {}).items() if v}, **values}), m.group(2)
        if ref.lower() not in stages and "$" not in ref and ref.lower() != "scratch" and ref not in out:
            out.append(ref)
        if alias:
            stages.add(alias.lower())
    return out


def images_of(config: dict, root: Path = ROOT) -> list[dict]:
    """Every image from `docker compose config` (pure but for reading the Dockerfiles): {ref, kind: base|image,
    services}. A service built here gives its Dockerfile's FROM images (base); the others their own image."""
    found: dict[str, dict] = {}
    for name, svc in sorted((config.get("services") or {}).items()):
        build = svc.get("build")
        refs: list[tuple[str, str]] = []
        if build:
            ctx = Path(build.get("context") or ".") if isinstance(build, dict) else Path(build)
            ctx = ctx if ctx.is_absolute() else root / ctx
            df = ctx / ((build.get("dockerfile") if isinstance(build, dict) else None) or "Dockerfile")
            try:
                refs = [(r, "base") for r in from_lines(df.read_text(encoding="utf-8"), build_args(build))]
            except OSError:
                refs = []
        elif svc.get("image"):
            refs = [(svc["image"], "image")]
        for ref, kind in refs:
            found.setdefault(ref, {"ref": ref, "kind": kind, "services": []})["services"].append(name)
    return list(found.values())


def build_args(build) -> dict[str, str]:
    """A compose service's build args as a dict (pure): compose gives a mapping, or a list of NAME=value."""
    args = build.get("args") if isinstance(build, dict) else None
    if isinstance(args, dict):
        return {str(k): "" if v is None else str(v) for k, v in args.items()}
    out: dict[str, str] = {}
    for item in args or []:
        name, _, value = str(item).partition("=")
        out[name] = value
    return out


def _digest_of(text: str) -> str:
    m = re.search(r"sha256:[0-9a-f]{64}", text or "")
    return m.group(0) if m else ""


def local(ref: str, run=capture) -> dict:
    """The image on this machine: its registry digests and when it was made (empty when it is not here)."""
    code, out = run(["docker", "image", "inspect", ref, "--format", "{{json .RepoDigests}}|{{.Created}}"])
    if code != 0:
        return {}
    digests, _, created = out.strip().partition("|")
    try:
        names = json.loads(digests) or []
    except ValueError:
        names = []
    return {"digests": [_digest_of(x) for x in names if _digest_of(x)], "created": created.strip()[:19]}


def _buildx(ref: str, run=capture) -> str:
    code, out = run(["docker", "buildx", "imagetools", "inspect", ref, "--format", "{{json .Manifest}}"])
    if code != 0:
        return ""
    try:
        return str(json.loads(out).get("digest") or "")
    except (ValueError, AttributeError):
        return _digest_of(out)


def published(ref: str, run=capture, ask=None) -> str:
    """The digest published now under the same name (read from the registry, nothing downloaded): docker buildx first,
    then, when it cannot say and `ask` is given, the registry asked directly (registry_digest, D1144); "" when unknown."""
    found = _buildx(ref, run)
    if found or ask is None:
        return found
    try:
        return str(ask(ref) or "")
    except (OSError, ValueError):
        return ""


DOCKER_HUB = "registry-1.docker.io"
MANIFESTS = ("application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution.manifest.list.v2+json, "
             "application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json")


def parse_ref(ref: str) -> tuple[str, str, str]:
    """An image reference as the registry names it (pure): (registry host, repository, tag or digest). Docker Hub's
    official images are library/<name>; no tag is latest."""
    name, at, digest = ref.partition("@")
    first, slash, rest = name.partition("/")
    if slash and ("." in first or ":" in first or first == "localhost"):
        host, path = first, rest
    else:
        host, path = DOCKER_HUB, name
    if host == DOCKER_HUB and "/" not in path:
        path = "library/" + path
    head, sep, last = path.rpartition("/")
    repo_name, colon, tag = last.partition(":")
    path = head + sep + repo_name
    return host, path, digest if at else (tag if colon else "latest")


def _challenge(header: str) -> dict[str, str]:
    """A WWW-Authenticate Bearer challenge's realm, service and scope (pure). Read without a regular expression: the one
    it had could backtrack on a long header (SonarQube python:S8786, the full test of 12 Dec 2026; D1162)."""
    s, out, i = header or "", {}, 0
    while (eq := s.find('="', i)) >= 0:
        end = s.find('"', eq + 2)
        if end < 0:
            break
        start = eq
        while start > i and (s[start - 1].isalnum() or s[start - 1] == "_"):
            start -= 1
        if start < eq:
            out[s[start:eq]] = s[eq + 2:end]
        i = end + 1
    return out


def registry_digest(ref: str, opener=urllib.request.urlopen) -> str:
    """The digest a registry publishes under the name, asked over HTTPS with a HEAD of the manifest (nothing
    downloaded); anonymously, with the pull token the registry asks for when it answers 401 (D1144). Raises OSError
    when the registry cannot be reached or refuses."""
    host, path, tag = parse_ref(ref)
    url = f"https://{host}/v2/{path}/manifests/{tag}"

    def head(token: str = ""):
        headers = {"Accept": MANIFESTS, **({"Authorization": f"Bearer {token}"} if token else {})}
        req = urllib.request.Request(url, method="HEAD", headers=headers)
        with opener(req, timeout=20) as r:  # https to the image's own registry
            return str(r.headers.get("Docker-Content-Digest") or "")

    try:
        return head()
    except urllib.error.HTTPError as e:
        if e.code != 401:
            raise
        wanted = _challenge(str((e.headers or {}).get("WWW-Authenticate") or ""))
    realm = wanted.pop("realm", "")
    if not realm.startswith("https://"):
        raise OSError(f"{host} asked for sign-in this check cannot give")
    query = urllib.parse.urlencode({k: v for k, v in wanted.items() if k in ("service", "scope")})
    req = urllib.request.Request(realm + ("&" if "?" in realm else "?") + query, method="GET")
    with opener(req, timeout=20) as r:  # the registry's own token service
        answer = json.loads(r.read() or b"{}")
    token = str(answer.get("token") or answer.get("access_token") or "")
    if not token:
        raise OSError(f"{host} gave no pull token")
    return head(token)


def repo(ref: str) -> str:
    """An image's name without its tag or digest (pure): postgres:16-alpine and postgres@sha256:... are postgres."""
    ref = ref.split("@")[0]
    head, _, last = ref.rpartition("/")
    return (head + "/" if head else "") + last.split(":")[0]


def fixable(findings: list[dict], ref: str) -> int:
    """How many fixable high or critical findings the last security test found in an image (pure); our own images are
    matched by their service's name (eaexplorer/<service>)."""
    name = repo(ref)
    return sum(1 for f in findings if f.get("source") == "trivy" and f.get("fix") and f.get("severity") in ("high", "critical")
               and repo(str(f.get("where", "")).removeprefix("image ")) == name)


def last_findings(work: Path = WORK) -> tuple[list[dict], str]:
    """The newest test run's security findings, and the run's folder name ("" when there is none)."""
    runs = sorted((p for p in (work / "tests").glob("*/security-findings.json")), key=lambda p: p.stat().st_mtime)
    if not runs:
        return [], ""
    try:
        return json.loads(runs[-1].read_text(encoding="utf-8")).get("findings") or [], runs[-1].parent.name
    except (OSError, ValueError):
        return [], runs[-1].parent.name


def status(here: dict, latest: str) -> str:
    """newer, current, not here (never fetched) or unknown (the registry not reached) (pure)."""
    if not here:
        return "not here"
    if not latest:
        return "unknown"
    return "current" if latest in here.get("digests", []) else "newer"


def check(images: list[dict], findings: list[dict], run=capture, ask=None) -> list[dict]:
    """Each image looked at: what is here, what is published (asking the registry itself when buildx cannot, if `ask`
    is given), the fixable findings."""
    rows = []
    for im in images:
        here = local(im["ref"], run)
        latest = published(im["ref"], run, ask)
        rows.append({**im, "created": here.get("created", ""), "status": status(here, latest),
                     "fixable": fixable(findings, im["ref"]) if im["kind"] == "image" else
                     sum(fixable(findings, f"eaexplorer/{s}") for s in im["services"])})
    return rows


def report(rows: list[dict], findings_from: str, folder: Path) -> Path:
    """work/images/check-<time>.json and .md: a line an image, the newer ones first."""
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    order = {"newer": 0, "unknown": 1, "not here": 2, "current": 3}
    rows = sorted(rows, key=lambda r: (order.get(r["status"], 9), r["ref"]))
    newer = [r for r in rows if r["status"] == "newer"]
    (folder / f"check-{stamp}.json").write_text(json.dumps({"at": stamp, "findings_from": findings_from, "images": rows},
                                                           indent=1), encoding="utf-8")
    md = ["# Images: what is in use and what is published", "",
          f"{len(newer)} of {len(rows)} images have a newer one published. Fixable high and critical findings from the "
          f"security test of {findings_from or '(no test run yet)'}. Nothing was changed: to take the newer images, "
          f"`{EAX} clean-restart` (it fetches them and builds on them), then `{EAX} test full`.", "",
          "| Image | Used by | On this machine since | Published | Fixable findings |", "|---|---|---|---|---|"]
    md += [f"| `{r['ref']}`{' (base of ours)' if r['kind'] == 'base' else ''} | {', '.join(r['services'])} | "
           f"{r['created'] or '-'} | {r['status']} | {r['fixable']} |" for r in rows]
    path = folder / f"check-{stamp}.md"
    path.write_text("\n".join(md) + "\n", encoding="utf-8")
    return path


def tell(rows: list[dict], path: Path, post=None) -> bool:
    """The Super Admins and IT Admins told when something newer is published (through the API, as the operations
    helper tells them of containers); False when the API cannot be reached from here (the report stays)."""
    newer = [r for r in rows if r["status"] == "newer"]
    if not newer:
        return False
    event = {"event": "reminder", "service": "images", "kind": "images",
             "text": f"Newer images published: {len(newer)} of {len(rows)} (the monthly image check)",
             "detail": "; ".join(f"{r['ref']} ({r['fixable']} fixable findings)" for r in newer)[:1500]
             + f". The report: {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}."}
    if post:
        return post(event)
    token = setting("EAX_OPS_TOKEN", "")
    url = os.environ.get("EAX_API_URL", "http://api:8000") + "/api/v1/internal/container-alerts"
    req = urllib.request.Request(url, data=json.dumps({"events": [event]}).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "X-Ops-Token": token})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:  # noqa: S310 - the API on EA Explorer's own network
            return r.status == 200
    except OSError:
        return False


# ---------------------------------------------------------------- our published images (Release 14.8.1, D973)
OURS = ["api", "web", "backup", "library", "views", "ops", "drawio", "superset", "jenkins"]   # + testrunner, when testing
REGISTRY = "ghcr.io/gauravvermaea/eaexplorer-"      # where they are published; EAX_IMAGES_REGISTRY changes it


def published_mode() -> bool:
    """An installation made from the deploy repository: our images come from a registry, never built here."""
    return setting("EAX_IMAGES_FROM", "").strip().lower() == "registry"


def registry() -> str:
    """Where our images are pulled from: <registry><image>:<version> (EAX_IMAGES_REGISTRY; GitHub's registry by
    default, or Docker Hub, e.g. eaexplorer/)."""
    return setting("EAX_IMAGES_REGISTRY", "").strip() or REGISTRY


def wanted_version() -> str:
    """The version to run: EAX_VERSION in the case file (the deploy repository sets the release), else this folder's."""
    from .core import version
    v = setting("EAX_VERSION", "").strip()
    return v if v and v != "dev" else version()


def pull(version: str, names: list[str] | None = None, run=capture, only_missing: bool = False) -> list[str]:
    """Each image pulled from the registry and named eaexplorer/<image>:<version>, as the compose file and the code know
    them (the test runner, the drill and the scans find them by that name). Returns the ones that failed, with why."""
    failed = []
    for name in names or OURS:
        local_ref = f"eaexplorer/{name}:{version}"
        if only_missing and run(["docker", "image", "inspect", local_ref])[0] == 0:
            continue
        remote = f"{registry()}{name}:{version}"
        say(f"  pulling {remote}")
        code, out = run(["docker", "pull", "--quiet", remote])
        if code != 0:
            failed.append(f"{remote}: {out.strip().splitlines()[-1] if out.strip() else 'the pull failed'}")
            continue
        code, out = run(["docker", "tag", remote, local_ref])
        if code != 0:
            failed.append(f"{local_ref}: {out.strip()[-200:]}")
    return failed


def pull_main(argv: list[str], run=capture) -> int:
    """eax images pull [--with-tests] [--version V]."""
    v = argv[argv.index("--version") + 1] if "--version" in argv and argv.index("--version") + 1 < len(argv) else wanted_version()
    names = OURS + (["testrunner"] if "--with-tests" in argv else [])
    say(f"Pulling EA Explorer {v}'s images from {registry()} ...", "cyan")
    failed = pull(v, names, run, only_missing="--missing" in argv)
    for f in failed:
        say(f"  NOT PULLED {f}", "red")
    if failed:
        say("Is the version published, and can this machine reach the registry? A private package needs "
            "docker login ghcr.io first.", "yellow")
        return 1
    say(f"The {len(names)} images are here, named eaexplorer/<image>:{v}.", "green")
    return 0


def main(argv: list[str], run=capture) -> int:
    """eax images [check] [--no-tell]."""
    words = [a for a in argv if not a.startswith("--")]
    if words and words[0] == "pull":
        return pull_main(argv[1:], run)
    if words and words[0] != "check":
        raise Failure(f"{EAX} images [check|pull] [--no-tell] [--with-tests]")
    code, out = run(compose_args(["--profile", "test", "--profile", "platform", "config", "--format", "json"]))
    if code != 0:
        raise Failure(f"docker compose config failed: {out.strip()[-300:]}")
    images = images_of(json.loads(out))
    findings, findings_from = last_findings()
    say(f"Looking at {len(images)} images (nothing is downloaded or changed)...")
    rows = check(images, findings, run, registry_digest)
    path = report(rows, findings_from, WORK / "images")
    for r in sorted(rows, key=lambda r: r["status"] != "newer"):
        colour = "yellow" if r["status"] == "newer" else "red" if r["status"] == "unknown" else None
        say(f"  {r['status']:9} {r['ref']}  ({', '.join(r['services'])}; {r['fixable']} fixable findings)",
            *([colour] if colour else []))
    newer = sum(1 for r in rows if r["status"] == "newer")
    say(f"{newer} of {len(rows)} images have a newer one published. The report: {path}")
    if "--no-tell" not in argv and newer:
        say("The Super Admins and IT Admins were told." if tell(rows, path) else
            "The admins could not be told from here (the report stays); a schedule run tells them.")
    return 0

