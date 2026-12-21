"""EA Explorer on AWS and Azure as native containers (Release 14.10, D991, D993, D995): the cloud's description of the
stack, made from docker-compose.yml, so the containers in the cloud are the ones a laptop or server runs.

    python tools/cloud_spec.py            write deploy/repo/cloud/services.json (needs PyYAML, as the tests do)
    python tools/cloud_spec.py --check    say whether it is in step with docker-compose.yml, change nothing

Nothing of EA Explorer itself changes for the cloud (owner, 29 Nov 2026, 09:28: "no changes to core code only deployment
scripts generated"). What is made here:

- services.json: every container the cloud runs, as compose has it: its image, command, settings (compose's own
  ${NAME:-default} kept, filled in by the cloud script from the installation's settings), the passwords and keys it
  reads from /run/secrets, the folders it mounts (each one a folder of the cloud's file share), its port and health
  check. The database is the cloud's managed PostgreSQL, reached at db:5432 through the same relay as
  EAX_COMPOSE_EXTRA=external-db (D750). Left out, with the reason: the operations helper (it needs the Docker socket),
  the database container (managed), and the test profile (the self-test runs as a task of its own, kind "job").
- proxy_for_cloud(): the front door's template for the cloud (deploy_repo.py writes it to cloud/proxy/templates): the
  cloud's DNS server instead of Docker's, the services' names with the cloud's suffix, and a plain listener on 8080
  beside each HTTPS one, for the cloud's load balancer, which holds the real certificate.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "deploy" / "repo" / "cloud" / "services.json"
COMPOSE = ROOT / "docker-compose.yml"
EXTERNAL_DB = ROOT / "deploy" / "compose" / "scale" / "docker-compose.external-db.yml"
JENKINS = ROOT / "deploy" / "jenkins" / "docker-compose.jenkins.yml"
OURS = ("api", "web", "backup", "library", "views", "ops", "drawio", "superset", "jenkins", "testrunner", "eax")

# what the cloud runs, and what it does not (with the reason, for the guide and the tests)
LEFT_OUT = {
    "ops": "needs the Docker socket; in the cloud the cloud script does its work (updates, restarts, the self-test)",
    "testrunner": "runs as the job selftest, started by eax-cloud test or eax test --url",
    "testrunner-service": "the platform profile only",
    "k6": "the test profile only (the benchmark is not run in the cloud)",
    "sonarqube": "the test profile only (SonarQube runs on the developer's machine)",
    "sonar-scanner": "the test profile only",
    "clamav": "virus scanning is not in the cloud yet: uploads there are not checked, and the screens say so (D1236)",
}
JOBS = ("setup", "reports-init")          # run once per deploy or upgrade, to the end, before the services start
# each container's size in the cloud (CPU units of 1024 = 1 vCPU, memory in MiB): Fargate's and Container Apps' sizes
SIZES = {
    "proxy": (256, 512), "web": (256, 512), "api": (1024, 4096), "backup": (256, 1024), "library": (512, 1024),
    "views": (512, 1024), "db": (256, 512), "dms-broker": (256, 512), "keycloak": (1024, 2048), "drawio": (512, 1024),
    "reports": (1024, 2048), "dms": (1024, 4096), "setup": (512, 1024), "reports-init": (1024, 2048),
    "selftest": (2048, 8192), "jenkins": (1024, 2048), "loader": (256, 512), "dbprepare": (256, 512),
    "app-backup": (1024, 2048),
}
# the port each service answers on, inside (what other containers and the front door call it at)
PORTS = {"proxy": [8080], "web": [8080], "api": [8000, 8001], "library": [8100], "views": [8110], "db": [5432],
         "dms-broker": [6379], "keycloak": [8080], "drawio": [8080], "reports": [8088], "dms": [8000], "jenkins": [8080]}
# a compose mount's source -> the folder of the cloud's file share it becomes (repo/ is the deploy repository at the
# release's tag, put there by the loader job; the rest is the installation's own)
SHARE = [
    (r"^\$\{EAX_TLS_DIR:-eax-tls\}$", "tls"),
    (r"^eax-rendered$", "rendered"),
    (r"^eax-kc-import$", "kc-import"),
    (r"^\$\{EAX_DOCS_DIR:-eax-docs\}$", "docs"),
    (r"^\$\{EAX_IMPORT_DIR:-eax-imports\}$", "imports"),
    (r"^\$\{EAX_EXPORT_DIR:-eax-exports\}$", "exports"),
    (r"^\$\{EAX_REPORTS_DIR:-eax-superset-home\}$", "superset-home"),
    (r"^\$\{EAX_BACKUP_DIR:-\./work/backups\}$", "backups"),
    (r"^\$\{EAX_LOGS_DIR:-\./logs\}/web$", "logs/web"),
    (r"^\$\{EAX_LOGS_DIR:-\./logs\}$", "logs"),
    (r"^\$\{EAX_PERSIST_DIR:-\./persist\}$", "persist"),
    (r"^\$\{EAX_PACKS_DIR:-\./work/packs\}$", "work/packs"),
    (r"^\$\{EAX_LIBRARY_DIR:-\./library\}$", "repo/library"),
    (r"^\./work/proxy$", "work/proxy"),
    (r"^\./work/tests$", "work/tests"),
    (r"^\./work/dms$", "work/dms"),                                # Documents' processes (D1228): work/dms/workers.env
    (r"^\./work$", "work"),
    (r"^\./deploy/proxy/templates$", "repo/cloud/proxy/templates"),   # the cloud's copy (proxy_for_cloud)
    (r"^\./manual-tests$", "repo/manual-tests"),                    # the manual test pack (Self-test > Manual tests)
    (r"^\./deploy/(.+)$", r"repo/deploy/\1"),
    (r"^\./deploy$", "repo/deploy"),
    (r"^jenkins-home$", "jenkins-home"),
    (r"^\.\./\.\./work/jenkins$", "work/jenkins"),
]
# what the published images already hold (deploy_repo.BAKED_TARGETS): never mounted
BAKED = ("/data/docs", "/data/ea-explorer-templates", "/data/industry-packs", "/testdata")


def _yaml():
    import yaml   # only here: deploy_repo.py imports proxy_for_cloud without PyYAML

    class Tags(yaml.SafeLoader):
        """Compose's own tags: !reset as empty, !override as the value."""

    def tag(loader, suffix, node):
        if suffix == "reset":
            return [] if isinstance(node, yaml.SequenceNode) else {} if isinstance(node, yaml.MappingNode) else ""
        if isinstance(node, yaml.SequenceNode):
            return loader.construct_sequence(node, deep=True)
        if isinstance(node, yaml.MappingNode):
            return loader.construct_mapping(node, deep=True)
        return loader.construct_scalar(node)
    Tags.add_multi_constructor("!", tag)
    return yaml, Tags


def share_path(source: str) -> str | None:
    """The file share's folder a compose mount's source becomes (None: not in the cloud)."""
    for pat, to in SHARE:
        if re.match(pat, source):
            return re.sub(pat, to, source)
    return None


def mounts(volumes: list) -> list[dict]:
    """A service's compose volumes as the share's folders (what the images hold and the Docker socket left out)."""
    out = []
    for v in volumes or []:
        if not isinstance(v, str):
            continue
        parts = v.split(":")
        if len(parts) < 2:
            continue
        # a source like ${EAX_TLS_DIR:-eax-tls} holds a colon of its own
        if v.startswith("${"):
            end = v.index("}") + 1
            source, rest = v[:end] + (v[end:].split(":", 1)[0]), v[end:].split(":", 1)[1]
            parts = [source, *rest.split(":")]
        source, target = parts[0], parts[1]
        ro = len(parts) > 2 and parts[2] == "ro"
        if target in BAKED or any(target.startswith(b + "/") for b in BAKED) or source.startswith("/var/run/"):
            continue
        if source.endswith((".yml", ".toml", ".md", ".txt", ".json")):   # a single file: the images hold it
            continue
        path = share_path(source)
        if path is None:
            raise ValueError(f"no folder of the cloud's file share for the mount {v!r}: add it to SHARE")
        out.append({"path": path, "target": target, "ro": ro})
    return out


def env_of(svc: dict) -> dict[str, str]:
    """A service's environment as compose has it (lists and maps alike), its ${...} kept."""
    env = svc.get("environment") or {}
    if isinstance(env, list):
        env = dict(e.split("=", 1) if "=" in e else (e, "") for e in env)
    return {str(k): "" if v is None else str(v) for k, v in env.items()}


def image_of(image: str) -> dict:
    """eaexplorer/api:${EAX_VERSION:-dev} -> ours (pulled from the registry by its release); else the image's setting."""
    m = re.match(r"^eaexplorer/(\w+):", image)
    if m and m.group(1) in OURS:
        return {"ours": m.group(1)}
    return {"image": image}


def health_of(svc: dict) -> list[str] | None:
    """A compose service's health check as the cloud's container definition takes it; None when it has none or it is switched off."""
    hc = svc.get("healthcheck") or {}
    test = hc.get("test")
    if not test or hc.get("disable"):
        return None
    return test if isinstance(test, list) else ["CMD-SHELL", test]


def service(name: str, svc: dict, kind: str) -> dict:
    """One compose service as the cloud runs it: its image, size, ports, whether it faces the internet, its start command and health check."""
    cpu, mem = SIZES.get(name, (512, 1024))
    out = {"kind": kind, **image_of(svc.get("image", "")), "cpu": cpu, "memory": mem,
           "ports": PORTS.get(name, []), "public": name == "proxy",
           "entrypoint": svc.get("entrypoint"), "command": svc.get("command"),
           "user": str(svc["user"]) if svc.get("user") is not None else None,
           "settings": bool(svc.get("env_file")),       # the installation's settings (work/config.env) as its environment
           "env": env_of(svc), "secrets": list(svc.get("secrets") or []),
           "mounts": mounts(svc.get("volumes")), "health": health_of(svc)}
    return out


def build() -> dict:
    """services.json, from the compose files (pure apart from reading them)."""
    yaml, Tags = _yaml()
    base = yaml.load(COMPOSE.read_text(encoding="utf-8"), Tags)
    ext = yaml.load(EXTERNAL_DB.read_text(encoding="utf-8"), Tags)
    jen = yaml.load(JENKINS.read_text(encoding="utf-8"), Tags)
    services: dict[str, dict] = {}
    for name, svc in base["services"].items():
        if name in LEFT_OUT or "profiles" in svc:
            continue
        if name == "db":                         # the managed database, through the external-db relay (D750)
            svc = {**svc, **ext["services"]["db"]}
        services[name] = service(name, svc, "job" if name in JOBS else "service")
    # the proxy in the cloud: its template is the cloud's copy, and it learns the cloud's DNS server at start
    p = services["proxy"]
    p["entrypoint"] = ["/bin/sh", "-c", "export EAX_DNS_RESOLVER=$(awk '/^nameserver/{print $2; exit}' /etc/resolv.conf); "
                       "exec /docker-entrypoint.sh nginx -g 'daemon off;'"]
    p["command"] = None
    p["env"]["EAX_DNS_RESOLVER"] = ""      # set by the entrypoint above; the EAX_UP_* addresses by the cloud script
    p["mounts"] = [m for m in p["mounts"] if m["target"] != "/var/log/eax-web"] + \
        [{"path": "logs/web", "target": "/var/log/eax-web", "ro": False}]
    # the self-test, as a job: the test runner with the api's settings, its results on the share and printed
    tr = base["services"]["testrunner"]
    st = service("selftest", tr, "job")
    # ($$: compose's own escape, so the job's shell reads these when it runs; eax-cloud test sets them)
    st["command"] = ["sh", "-c", "python -m eax.testing run --level $${EAX_CLOUD_TEST_LEVEL:-smoke} "
                     "--suites $${EAX_CLOUD_TEST_SUITES:-api,db,jobs,mcp,ui,reports} --trigger eax --by eax-cloud "
                     "--folder $${EAX_CLOUD_TEST_FOLDER:-cloud}; rc=$?; python -m eax.testing.cli last; exit $rc"]
    services["selftest"] = st
    # Jenkins (D748), every service included (owner, 29 Nov 2026: "Everything"): at jenkins.<your domain>
    j = service("jenkins", jen["services"]["jenkins"], "service")
    j["env"]["EAX_JENKINS_URL"] = "https://jenkins.${EAX_HOSTNAME:-localhost}/"
    j["public"] = False
    j["optional"] = True
    services["jenkins"] = j
    return {
        "about": "Made by tools/cloud_spec.py from docker-compose.yml (Release 14.10, D995): change it there, not here.",
        "left_out": LEFT_OUT,
        "jobs_order": ["loader", "dbprepare", "setup", "reports-init"],
        "services": services,
        "share": sorted({m["path"] for s in services.values() for m in s["mounts"]} | {"repo", "work/tests"}),
    }


def text() -> str:
    """services.json as it should be, made from docker-compose.yml (sorted, so a change shows as a small difference)."""
    return json.dumps(build(), indent=2, sort_keys=True) + "\n"


# ---------------------------------------------------------------- the front door's template for the cloud
NAMES = ("web", "api", "dms", "drawio", "keycloak", "ops", "reports", "library", "views", "jenkins")
UPSTREAM = re.compile(r"http://(" + "|".join(NAMES) + r"):(\d+)")


def upstream_setting(name: str, port: int | str) -> str:
    """The front door's setting for one container's address in the cloud: web:8080 -> EAX_UP_WEB_8080."""
    return f"EAX_UP_{name.upper().replace('-', '_')}_{port}"


def proxy_for_cloud(template: str) -> str:
    """deploy/proxy/templates/default.conf.template for the cloud (pure): the cloud's DNS server instead of Docker's, each
    container's address a setting the cloud script fills in (nginx looks names up itself, so it needs the cloud's full
    name, and Azure gives three containers other ports), and a plain listener on 8080 beside each HTTPS one: the cloud's
    load balancer holds the real certificate and sends the https traffic there as plain http."""
    out = ["# Made by tools/deploy_repo.py from deploy/proxy/templates/default.conf.template for the cloud (Release 14.10,",
           "# D995): change it there, not here."]
    t = template.replace("resolver 127.0.0.11 ", "resolver ${EAX_DNS_RESOLVER} ")
    t = UPSTREAM.sub(lambda m: "http://${" + upstream_setting(m.group(1), m.group(2)) + "}", t)
    t = re.sub(r"^(\s*)listen 443 ssl default_server;$", r"\1listen 443 ssl default_server;\n\1listen 8080 default_server;", t, flags=re.M)
    t = re.sub(r"^(\s*)listen 443 ssl;$", r"\1listen 443 ssl;\n\1listen 8080;", t, flags=re.M)
    return "\n".join(out) + "\n" + t


def upstreams(template: str) -> list[tuple[str, int]]:
    """Every container the front door names by itself (web:8080 ...), for the cloud script's EAX_UP_* settings."""
    return sorted({(m.group(1), int(m.group(2))) for m in UPSTREAM.finditer(template)})


def main(argv: list[str]) -> int:
    """Writes deploy/repo/cloud/services.json from docker-compose.yml, or with --check says whether it is in step; the exit code."""
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="say whether services.json is in step, change nothing")
    a = ap.parse_args(argv)
    made = text()
    now = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if a.check:
        print("services.json is in step with docker-compose.yml." if made == now else
              "services.json is out of step: run python tools/cloud_spec.py")
        return 0 if made == now else 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(made, encoding="utf-8", newline="\n")
    print(f"Wrote {OUT.relative_to(ROOT)} ({len(json.loads(made)['services'])} containers).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
