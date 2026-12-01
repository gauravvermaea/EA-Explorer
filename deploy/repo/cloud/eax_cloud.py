"""eax-cloud: EA Explorer on AWS or Azure as native containers, from this computer (Release 14.10, D991, D993, D995).

    ./eax-cloud check    --cloud aws|azure                    the tools and the sign-in, nothing changed
    ./eax-cloud deploy   --cloud aws|azure --domain D [--region R] [--version V] [--size small|medium|large]
                         [--no-jenkins] [--yes]               a new installation, or the same one brought up to date
    ./eax-cloud dns      --cloud aws|azure                    the DNS records to add at your DNS provider
    ./eax-cloud status   --cloud aws|azure                    what runs, and its version
    ./eax-cloud test     --cloud aws|azure [--smoke|--full]   checks from here over the address, then the self-test
                                                              inside the cloud, its report saved in work/tests
    ./eax-cloud backup   --cloud aws|azure                    a cloud snapshot of the database and EA Explorer's own backup
    ./eax-cloud upgrade  --cloud aws|azure [--dr-test smoke|full] [--test smoke|full] [--yes]
                                                              one release up, never more (D982)
    ./eax-cloud secret   --cloud aws|azure show|set NAME      a password or key: shown on screen, or typed in
    ./eax-cloud logs     --cloud aws|azure SERVICE            the service's last log lines
    ./eax-cloud teardown --cloud aws|azure                    everything removed (asks you to type the domain)

You need Terraform 1.6 or later and the cloud's own command line (aws, or az), signed in as someone who may create
what is listed in guides/cloud.md. Nothing here holds a password: every password and key is made in the cloud by
Terraform, kept in the cloud's secret store (AWS Secrets Manager, Azure Key Vault) and shown only on screen when you ask
(eax-cloud secret show). Terraform's state, which holds them too, is kept in work/cloud/<cloud>/ on this computer,
readable by you only; keep that folder safe or move the state to your own backend (guides/cloud.md).

Everything is written to work/cloud/<cloud>/: the settings you chose (settings.json), the installation's settings with no
password in them (settings.env, from deploy/templates/eaexplorer.server.env; change it there and deploy again), the
cloud's description of the stack (rendered.json, from cloud/services.json), Terraform's state and each run's log.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                                  # the deploy repository
SPEC = HERE / "services.json"
TEMPLATE = ROOT / "deploy" / "templates" / "eaexplorer.server.env"
TF = {"aws": HERE / "terraform" / "aws", "azure": HERE / "terraform" / "azure"}
DEPLOY_REPO = "{{DEPLOY_REPO}}"
REGISTRY = "{{REGISTRY}}"
VERSION = "{{VERSION}}"
INTERNAL = "eax.internal"                           # AWS: the private DNS namespace (and the VPC's search domain)
# Azure Container Apps: a TCP port is the environment's, one app each, so the three on 8080 and the two on 8000 get
# their own there; every address that names them is written with these (the containers inside still listen as before)
AZURE_PORTS = {("keycloak", 8080): 8180, ("drawio", 8080): 8280, ("dms", 8000): 8300}
SIZES = {"small": 1.0, "medium": 1.5, "large": 2.0}  # each container's CPU and memory, times this
GENERATED_EMPTY = re.compile(r"^EAX_\w+_DB_URL$|^EAX_SMTP_PASSWORD$")   # empty unless you set them (eax-cloud secret set)
SAME_AS = {"EAX_DMS_BROKER_PASSWORD_URLENC": "EAX_DMS_BROKER_PASSWORD"}   # made of letters and digits: the same value
HOSTS = ("", "reports.", "docs.")                   # the names people open; jenkins. too with Jenkins
UNATTENDED = bool(os.environ.get("EAX_NONINTERACTIVE"))


# ---------------------------------------------------------------- small helpers
def say(msg: str = "") -> None:
    print(msg, flush=True)


def work(cloud: str) -> Path:
    w = ROOT / "work" / "cloud" / cloud
    w.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(w, 0o700)                          # Terraform's state holds the passwords: this user only
    except OSError:
        pass
    return w


def ask(prompt: str, choices: tuple[str, ...], default: str = "") -> str:
    if UNATTENDED:
        return default
    while True:
        try:
            a = input(prompt).strip()
        except EOFError:
            return default
        if a in choices:
            return a
        say(f"Please type one of: {', '.join(choices)}")


def tool(name: str) -> str:
    found = shutil.which(name)
    if not found:
        raise SystemExit(f"{name} is not installed or not on the PATH (see guides/cloud.md: what you need).")
    return found


def run(args: list[str], *, capture: bool = True, check: bool = True, cwd: Path | None = None,
        log: Path | None = None) -> str:
    """Runs a command (never through a shell); its output returned, and kept in the run's log."""
    exe = [tool(args[0]), *args[1:]]
    r = subprocess.run(exe, cwd=cwd, capture_output=capture, text=True, check=False)
    if log is not None:
        with log.open("a", encoding="utf-8") as f:
            f.write(f"$ {' '.join(args)}\n{(r.stdout or '') if capture else ''}{(r.stderr or '') if capture else ''}\n")
    if check and r.returncode != 0:
        raise SystemExit(f"This failed ({r.returncode}): {' '.join(args[:4])} ...\n{(r.stderr or r.stdout or '').strip()[-2000:]}")
    return (r.stdout or "").strip() if capture else ""


# ---------------------------------------------------------------- settings
def read_env(text: str) -> dict[str, str]:
    """KEY=VALUE lines (comments and blanks skipped), as the config file is read."""
    out: dict[str, str] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def secret_names(spec: dict) -> list[str]:
    """Every password and key any container reads from /run/secrets."""
    return sorted({s for svc in spec["services"].values() for s in svc.get("secrets", [])})


def settings_for(spec: dict, template: str, own: str, cloud: str, chosen: dict) -> dict[str, str]:
    """The installation's settings in the cloud (pure): the server template, without a password or key, then your own
    settings.env, then what the cloud decides (the name, the addresses, the managed database)."""
    secrets = set(secret_names(spec))
    env = {k: v for k, v in read_env(template).items() if k not in secrets and not v.startswith("change-me")}
    env.update({k: v for k, v in read_env(own).items() if k not in secrets})
    env.update({
        "EAX_HOSTNAME": chosen["domain"], "EAX_DEPLOYMENT": "server", "EAX_HTTPS_PORT": "443", "EAX_HTTP_PORT": "80",
        "EAX_HSTS": env.get("EAX_HSTS") or "max-age=31536000", "EAX_VERSION": chosen["version"],
        "EAX_IMAGES_FROM": "registry", "EAX_IMAGES_REGISTRY": REGISTRY, "EAX_CLOUD": cloud,
        "EAX_DB_ADMIN_USER": "eax_admin",           # deploy/external-db/prepare.sql's login for backups (D750)
        "EAX_EXTERNAL_DB_HOST": chosen.get("db_host", "pending"), "EAX_EXTERNAL_DB_PORT": "5432",
        "EAX_DB_HOST": "db", "EAX_KEYCLOAK_DB_HOST": "db", "EAX_SUPERSET_DB_HOST": "db", "EAX_MAYAN_DB_HOST": "db",
        "EAX_LIBRARY_DB_HOST": "db", "EAX_VIEWS_DB_HOST": "db",
    })
    for (name, port) in (("api", 8000), ("library", 8100), ("views", 8110), ("keycloak", 8080), ("dms", 8000)):
        a = address(cloud, name, port, chosen)
        if name == "api":
            for k in ("EAX_API_UPSTREAM", "EAX_OPERATIONS_UPSTREAM", "EAX_PERSONAL_UPSTREAM"):
                env[k] = a
        elif name == "library":
            env["EAX_LIBRARY_UPSTREAM"], env["EAX_LIBRARY_URL"] = a, f"http://{a}"
        elif name == "views":
            env["EAX_VIEWS_UPSTREAM"], env["EAX_VIEWS_URL"] = a, f"http://{a}"
        elif name == "keycloak":
            env["EAX_KEYCLOAK_INTERNAL_URL"] = f"http://{a}/auth"
        elif name == "dms":
            env["EAX_MAYAN_URL"] = f"http://{a}"
    return env


def address(cloud: str, name: str, port: int, chosen: dict) -> str:
    """Where a container reaches another, in this cloud (pure). AWS: the private namespace's name (the VPC's search domain
    makes the short name work too, so compose's own addresses keep working). Azure: the app's name with its port there;
    for the front door (nginx looks names up itself) the full internal name once the environment exists."""
    if cloud == "aws":
        return f"{name}.{INTERNAL}:{port}"
    p = AZURE_PORTS.get((name, port), port)
    dom = chosen.get("azure_domain")
    return f"{name}.internal.{dom}:{p}" if dom else f"{name}:{p}"


VAR = re.compile(r"\$\$|\$\{(\w+)(?:(:?[-?])((?:[^{}]|\{[^{}]*\})*))?\}")


def fill(text: str, values: dict[str, str]) -> str:
    """Compose's ${NAME}, ${NAME:-default}, ${NAME-default}, ${NAME:?message} and $$, filled from the settings (pure)."""
    def one(m: re.Match) -> str:
        if m.group(0) == "$$":
            return "$"
        name, op, rest = m.group(1), m.group(2), m.group(3) or ""
        v = values.get(name)
        if op == ":-":
            return v if v else fill(rest, values)
        if op == "-":
            return v if v is not None else fill(rest, values)
        if op in (":?", "?"):
            if not v:
                raise SystemExit(f"{name} must be set: {rest}")
            return v
        return v or ""
    return VAR.sub(one, text)


def cloud_addresses(text: str, cloud: str, chosen: dict) -> str:
    """compose's own address of a container (keycloak:8080) as this cloud has it (pure; only Azure's ports differ)."""
    if cloud != "azure":
        return text
    for (name, port), p in AZURE_PORTS.items():
        text = re.sub(rf"\b{re.escape(name)}:{port}\b", f"{name}:{p}", text)
    return text


def image(svc: dict, values: dict[str, str]) -> str:
    if "ours" in svc:
        return f"{REGISTRY}{svc['ours']}:{values['EAX_VERSION']}"
    return fill(svc["image"], values)


FARGATE = {256: (512, 2048, 512), 512: (1024, 4096, 1024), 1024: (2048, 8192, 1024), 2048: (4096, 16384, 1024),
           4096: (8192, 30720, 1024)}


def fargate(cpu: int, memory: int) -> tuple[int, int]:
    """The nearest size Fargate offers at or above what is asked (pure): CPU 256 to 4096, memory in its range."""
    for c, (lo, hi, step) in FARGATE.items():
        if c >= cpu and memory <= hi:
            m = max(lo, -(-memory // step) * step)
            return c, m
    return 4096, 30720


def azure_size(cpu: int, memory: int) -> tuple[float, str]:
    """Container Apps' consumption sizes (pure): 0.25 to 4 cores in quarters, 2 GiB of memory per core."""
    cores = max(cpu / 1024, memory / 2048, 0.25)
    cores = min(4.0, -(-cores // 0.25) * 0.25)
    return cores, f"{cores * 2:g}Gi"


def extra_jobs(chosen: dict) -> dict[str, dict]:
    """What the cloud runs that compose does not (written as compose would: $$ for the job's own shell to read): the loader (this release's files onto the share), the database's
    preparation (deploy/external-db/prepare.sql, once) and EA Explorer's own backup."""
    tag = f"v{chosen['version']}"
    folders = " ".join(f"/share/{p}" for p in chosen["share"] if not p.startswith("repo"))
    loader = ("set -eu; apk add --no-cache git >/dev/null 2>&1 || true; "
              f"mkdir -p {folders}; chmod 0777 {folders}; "
              "case \"$${EAX_LOADER:-fetch}\" in "
              "maintenance-on) echo upgrade > /share/work/proxy/maintenance ;; "
              "maintenance-off) rm -f /share/work/proxy/maintenance ;; "
              f"*) rm -rf /share/repo.next; git clone --depth 1 --branch \"$${{EAX_TAG:-{tag}}}\" {DEPLOY_REPO} /share/repo.next; "
              "rm -rf /share/repo.old; [ -d /share/repo ] && mv /share/repo /share/repo.old; mv /share/repo.next /share/repo; "
              "rm -rf /share/repo.old; echo \"files of $(cat /share/repo/services/api/version.toml | grep ^version)\" ;; esac")
    prepare = ("set -eu; export PGPASSWORD=\"$(cat /run/secrets/EAX_CLOUD_DB_MASTER_PASSWORD)\"; "
               "if psql -h \"$EAX_EXTERNAL_DB_HOST\" -U eaxmaster -d postgres -tAc \"SELECT 1 FROM pg_roles WHERE rolname='eax_admin'\" | grep -q 1; "
               "then echo 'The database is already prepared.'; exit 0; fi; "
               "s() { cat \"/run/secrets/$1\"; }; "
               "psql -h \"$EAX_EXTERNAL_DB_HOST\" -U eaxmaster -d postgres -v ON_ERROR_STOP=1 "
               "-v admin_pw=\"$(s EAX_DB_SUPERUSER_PASSWORD)\" -v app_pw=\"$(s EAX_DB_PASSWORD)\" "
               "-v report_pw=\"$(s EAX_DB_REPORT_PASSWORD)\" -v migrator_pw=\"$(s EAX_DB_MIGRATOR_PASSWORD)\" "
               "-v keycloak_pw=\"$(s EAX_KEYCLOAK_DB_PASSWORD)\" -v superset_pw=\"$(s EAX_SUPERSET_DB_PASSWORD)\" "
               "-v mayan_pw=\"$(s EAX_MAYAN_DB_PASSWORD)\" -v library_pw=\"$(s EAX_LIBRARY_DB_PASSWORD)\" "
               "-v views_pw=\"$(s EAX_VIEWS_DB_PASSWORD)\" -v console_it_pw=\"$(s EAX_CONSOLE_IT_PASSWORD)\" "
               "-v console_super_pw=\"$(s EAX_CONSOLE_SUPER_PASSWORD)\" -f /share/repo/deploy/external-db/prepare.sql")
    db_secrets = ["EAX_CLOUD_DB_MASTER_PASSWORD", "EAX_DB_SUPERUSER_PASSWORD", "EAX_DB_PASSWORD", "EAX_DB_REPORT_PASSWORD",
                  "EAX_DB_MIGRATOR_PASSWORD", "EAX_KEYCLOAK_DB_PASSWORD", "EAX_SUPERSET_DB_PASSWORD",
                  "EAX_MAYAN_DB_PASSWORD", "EAX_LIBRARY_DB_PASSWORD", "EAX_VIEWS_DB_PASSWORD", "EAX_CONSOLE_IT_PASSWORD",
                  "EAX_CONSOLE_SUPER_PASSWORD"]
    return {
        "loader": {"kind": "job", "image": "alpine/git:2.47.2", "entrypoint": ["/bin/sh", "-c"], "command": [loader],
                   "cpu": 256, "memory": 512, "ports": [], "settings": False, "env": {}, "secrets": [],
                   "mounts": [{"path": "", "target": "/share", "ro": False}], "health": None, "user": "0"},
        "dbprepare": {"kind": "job", "image": "${EAX_IMAGE_POSTGRES:-postgres:17-alpine}", "entrypoint": ["/bin/sh", "-c"],
                      "command": [prepare], "cpu": 256, "memory": 512, "ports": [], "settings": False,
                      "env": {"EAX_EXTERNAL_DB_HOST": "${EAX_EXTERNAL_DB_HOST}"}, "secrets": db_secrets,
                      "mounts": [{"path": "repo", "target": "/share/repo", "ro": True}], "health": None, "user": None},
        "app-backup": {"kind": "job", "ours": "api", "entrypoint": ["/bin/sh", "-c"],
                       "command": ["python -m eax.backups_cli backup \"$${EAX_BACKUP_TAG:-cloud}\" && "
                                   "python -m eax.backups_cli check latest"],
                       "cpu": 1024, "memory": 2048, "ports": [], "settings": True, "env": {},
                       "secrets": [], "mounts": [{"path": "backups", "target": "/data/backups", "ro": False}],
                       "health": None, "user": None, "secrets_like": "api"},
    }


def render(spec: dict, values: dict[str, str], cloud: str, chosen: dict) -> dict:
    """The stack as this cloud runs it (pure): each container's image, command, settings, passwords' names, folders,
    ports, size and health check, filled in. Terraform reads this and nothing else."""
    factor = SIZES.get(chosen.get("size", "small"), 1.0)
    services = {**spec["services"], **extra_jobs({**chosen, "share": spec["share"]})}
    out: dict[str, dict] = {}
    for name, svc in services.items():
        if name == "jenkins" and not chosen.get("jenkins", True):
            continue
        secrets = list(services[svc["secrets_like"]]["secrets"]) if svc.get("secrets_like") else list(svc["secrets"])
        env = {k: cloud_addresses(fill(v, values), cloud, chosen) for k, v in svc["env"].items()}
        if svc.get("settings"):
            env = {**values, **env}
        if name == "proxy":                          # the front door's own names for each upstream (proxy_for_cloud)
            for (n, p) in UPSTREAMS:
                env[f"EAX_UP_{n.upper()}_{p}"] = address(cloud, n, p, chosen)
            env.pop("EAX_NAME_SUFFIX", None)
        env = {k: v for k, v in env.items() if k not in secrets}
        cmd = lambda c: None if c is None else [cloud_addresses(fill(str(x), values), cloud, chosen) for x in c] \
            if isinstance(c, list) else ["/bin/sh", "-c", cloud_addresses(fill(c, values), cloud, chosen)]
        ports = svc.get("ports", [])
        out[name] = {
            "kind": svc["kind"], "image": image(svc, values),
            "cpu": fargate(int(svc["cpu"] * factor), int(svc["memory"] * factor))[0],
            "memory": fargate(int(svc["cpu"] * factor), int(svc["memory"] * factor))[1],
            "azure_cpu": azure_size(int(svc["cpu"] * factor), int(svc["memory"] * factor))[0],
            "azure_memory": azure_size(int(svc["cpu"] * factor), int(svc["memory"] * factor))[1],
            "entrypoint": cmd(svc.get("entrypoint")), "command": cmd(svc.get("command")),
            "user": svc.get("user"), "env": dict(sorted(env.items())), "secrets": secrets,
            "mounts": svc["mounts"], "ports": ports, "public": bool(svc.get("public")),
            "azure_ports": {str(p): AZURE_PORTS.get((name, p), p) for p in ports},
            "health": [svc["health"][0], *[fill(str(x), values) for x in svc["health"][1:]]] if svc.get("health") else None,
        }
    names = sorted({n for svc in out.values() for n in svc["secrets"]})   # only what the containers that run read
    return {
        "version": chosen["version"], "domain": chosen["domain"], "cloud": cloud,
        "hosts": [h + chosen["domain"] for h in HOSTS] + ([f"jenkins.{chosen['domain']}"] if chosen.get("jenkins", True) else []),
        "share": [""] + spec["share"],
        "secrets": {n: ("empty" if GENERATED_EMPTY.match(n) else f"same:{SAME_AS[n]}" if n in SAME_AS else "generate")
                    for n in names},
        "services": out,
    }


# every container the front door names by itself (tools/cloud_spec.py upstreams(); a test keeps the two in step)
UPSTREAMS = (("api", 8001), ("dms", 8000), ("drawio", 8080), ("keycloak", 8080), ("ops", 8091), ("reports", 8088),
             ("web", 8080))


# ---------------------------------------------------------------- Terraform
def tfvars(cloud: str, chosen: dict, w: Path, started: bool, protect: bool = True) -> Path:
    v = {"name": chosen["name"], "domain": chosen["domain"], "rendered_file": str(w / "rendered.json"),
         "started": started, "domain_ready": bool(chosen.get("domain_ready")), "with_jenkins": chosen.get("jenkins", True),
         "set_secrets": sorted(chosen.get("set_secrets", [])), "deletion_protection": protect}
    v["region" if cloud == "aws" else "location"] = chosen["region"]
    f = w / "vars.tfvars.json"
    f.write_text(json.dumps(v, indent=2), encoding="utf-8")
    return f


def terraform(cloud: str, w: Path, args: list[str], log: Path, capture: bool = False) -> str:
    return run(["terraform", f"-chdir={TF[cloud]}", *args], capture=capture, log=log if capture else None)


def tf_init(cloud: str, w: Path, log: Path) -> None:
    terraform(cloud, w, ["init", "-input=false", "-upgrade", f"-backend-config=path={w / 'terraform.tfstate'}"], log)


def tf_apply(cloud: str, w: Path, chosen: dict, started: bool, log: Path, yes: bool) -> None:
    vf = tfvars(cloud, chosen, w, started)
    plan = w / "tfplan"
    terraform(cloud, w, ["plan", "-input=false", f"-var-file={vf}", f"-out={plan}"], log)
    if not yes:
        if ask("Type YES to make these changes in your cloud account, or NO to stop: ", ("YES", "NO"), "NO") != "YES":
            raise SystemExit("Nothing was changed.")
    terraform(cloud, w, ["apply", "-input=false", str(plan)], log)


def outputs(cloud: str, w: Path, log: Path) -> dict:
    raw = terraform(cloud, w, ["output", "-json"], log, capture=True)
    return {k: v.get("value") for k, v in json.loads(raw or "{}").items()}


# ---------------------------------------------------------------- one-off jobs (the loader, setup, the self-test ...)
def run_job(cloud: str, out: dict, name: str, log: Path, env: dict[str, str] | None = None, wait_min: int = 60) -> tuple[int, str]:
    """Runs a job to its end; its exit code and its printed lines."""
    say(f"  running {name} ...")
    if cloud == "aws":
        net = {"awsvpcConfiguration": {"subnets": out["private_subnets"], "securityGroups": [out["tasks_sg"]],
                                       "assignPublicIp": "DISABLED"}}
        overrides = {"containerOverrides": [{"name": name, "environment": [{"name": k, "value": v} for k, v in (env or {}).items()]}]}
        arn = run(["aws", "ecs", "run-task", "--region", out["region"], "--cluster", out["cluster"],
                   "--task-definition", out["jobs"][name], "--launch-type", "FARGATE",
                   "--network-configuration", json.dumps(net), "--overrides", json.dumps(overrides),
                   "--query", "tasks[0].taskArn", "--output", "text"], log=log)
        end = time.time() + wait_min * 60
        code = None
        while time.time() < end:
            d = json.loads(run(["aws", "ecs", "describe-tasks", "--region", out["region"], "--cluster", out["cluster"],
                                "--tasks", arn, "--output", "json"], log=log))
            t = (d.get("tasks") or [{}])[0]
            if t.get("lastStatus") == "STOPPED":
                c = next((c for c in t.get("containers", []) if c["name"] == name), {})
                code = c.get("exitCode", 1 if c.get("reason") else 0)
                if code is None:
                    code = 1
                break
            time.sleep(10)
        task_id = arn.rsplit("/", 1)[-1]
        text = run(["aws", "logs", "get-log-events", "--region", out["region"], "--log-group-name", out["log_group"],
                    "--log-stream-name", f"{name}/{name}/{task_id}", "--query", "events[].message", "--output", "text"],
                   check=False, log=log)
        return (code if code is not None else 124), text
    # Azure: a Container Apps job, started by hand
    args = ["az", "containerapp", "job", "start", "-n", out["jobs"][name], "-g", out["resource_group"], "-o", "json"]
    if env:
        args += ["--env-vars", *[f"{k}={v}" for k, v in env.items()]]
        args += ["--image", out["job_images"][name]]
    exe = json.loads(run(args, log=log) or "{}")
    execution = exe.get("name") or exe.get("id", "").rsplit("/", 1)[-1]
    end = time.time() + wait_min * 60
    status = "Running"
    while time.time() < end:
        status = run(["az", "containerapp", "job", "execution", "show", "-n", out["jobs"][name], "-g", out["resource_group"],
                      "--job-execution-name", execution, "--query", "properties.status", "-o", "tsv"], log=log)
        if status in ("Succeeded", "Failed", "Stopped", "Degraded"):
            break
        time.sleep(10)
    text = run(["az", "containerapp", "job", "logs", "show", "-n", out["jobs"][name], "-g", out["resource_group"],
                "--execution", execution, "--container", name, "--format", "text"], check=False, log=log)
    return (0 if status == "Succeeded" else 1), text


def job_ok(cloud: str, out: dict, name: str, log: Path, env: dict[str, str] | None = None) -> str:
    code, text = run_job(cloud, out, name, log, env)
    if code != 0:
        raise SystemExit(f"The job {name} failed ({code}). Its last lines:\n{text[-3000:]}\nThe whole log: {log}")
    return text


# ---------------------------------------------------------------- the domain
def dns_records(cloud: str, out: dict, chosen: dict) -> list[tuple[str, str, str]]:
    """The records to add at your DNS provider: (name, type, value)."""
    hosts = [h + chosen["domain"] for h in HOSTS] + ([f"jenkins.{chosen['domain']}"] if chosen.get("jenkins", True) else [])
    if cloud == "aws":
        recs = [(h, "CNAME", out["alb_dns"]) for h in hosts]
        recs += [(r["name"].rstrip("."), r["type"], r["value"].rstrip(".")) for r in out.get("cert_validation", [])]
        return recs
    recs = []
    for h in hosts:
        target = out["jenkins_fqdn"] if h.startswith("jenkins.") else out["proxy_fqdn"]
        recs.append((h, "CNAME", target))
        recs.append((f"asuid.{h}", "TXT", out["verification_id"]))
    return recs


def points_here(host: str, out: dict, cloud: str) -> bool:
    """Whether a name already resolves to where it must point (the load balancer or the app)."""
    try:
        mine = {a[4][0] for a in socket.getaddrinfo(host, 443)}
        target = out["alb_dns"] if cloud == "aws" else (out["jenkins_fqdn"] if host.startswith("jenkins.") else out["proxy_fqdn"])
        theirs = {a[4][0] for a in socket.getaddrinfo(target, 443)}
        return bool(mine & theirs)
    except OSError:
        return False


def show_dns(cloud: str, out: dict, chosen: dict) -> None:
    say("Add these records at your DNS provider (or check they are there):")
    for name, typ, value in dns_records(cloud, out, chosen):
        say(f"  {name:<45} {typ:<6} {value}")


def bind_domains(cloud: str, out: dict, chosen: dict, log: Path) -> None:
    """Azure: each name added to its app with a managed certificate (AWS: Terraform does it with the certificate)."""
    if cloud != "azure":
        return
    for h in [h + chosen["domain"] for h in HOSTS] + ([f"jenkins.{chosen['domain']}"] if chosen.get("jenkins", True) else []):
        app = out["jenkins_app"] if h.startswith("jenkins.") else out["proxy_app"]
        have = run(["az", "containerapp", "hostname", "list", "-n", app, "-g", out["resource_group"], "--query", "[].name",
                    "-o", "tsv"], log=log)
        if h in have.split():
            continue
        say(f"  {h}: added, its certificate made by Azure (a few minutes)")
        run(["az", "containerapp", "hostname", "add", "-n", app, "-g", out["resource_group"], "--hostname", h], log=log)
        run(["az", "containerapp", "hostname", "bind", "-n", app, "-g", out["resource_group"], "--hostname", h,
             "--environment", out["environment"], "--validation-method", "CNAME"], log=log)


def wait_ready(url: str, minutes: int = 20) -> bool:
    end = time.time() + minutes * 60
    while time.time() < end:
        try:
            with urllib.request.urlopen(url + "/api/health", timeout=10) as r:   # noqa: S310 - https, our own address
                if r.status == 200:
                    return True
        except Exception:  # noqa: BLE001 - not yet
            pass
        time.sleep(15)
    return False


# ---------------------------------------------------------------- the commands
def chosen_for(cloud: str, a: argparse.Namespace, w: Path) -> dict:
    f = w / "settings.json"
    chosen = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    if getattr(a, "domain", None):
        chosen["domain"] = a.domain.lower().strip(".")
    if getattr(a, "region", None):
        chosen["region"] = a.region
    if getattr(a, "version", None):
        chosen["version"] = a.version
    if getattr(a, "size", None):
        chosen["size"] = a.size
    if getattr(a, "no_jenkins", False):
        chosen["jenkins"] = False
    chosen.setdefault("version", VERSION)
    chosen.setdefault("region", "eu-west-1" if cloud == "aws" else "westeurope")
    chosen.setdefault("size", "small")
    chosen.setdefault("jenkins", True)
    if not chosen.get("domain"):
        raise SystemExit("Which address will people open? --domain eaexplorer.example.com (a name of your own domain).")
    chosen.setdefault("name", "eax-" + re.sub(r"[^a-z0-9]", "", chosen["domain"].split(".")[0])[:12])
    return chosen


def save(w: Path, chosen: dict) -> None:
    (w / "settings.json").write_text(json.dumps(chosen, indent=2, sort_keys=True), encoding="utf-8")


def rendered(cloud: str, chosen: dict, w: Path) -> dict:
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    own = w / "settings.env"
    if not own.exists():
        own.write_text("# Your own settings for EA Explorer in the cloud, over deploy/templates/eaexplorer.server.env.\n"
                       "# No password or key here: they are in the cloud's secret store (eax-cloud secret set NAME).\n",
                       encoding="utf-8")
    values = settings_for(spec, TEMPLATE.read_text(encoding="utf-8"), own.read_text(encoding="utf-8"), cloud, chosen)
    r = render(spec, values, cloud, chosen)
    (w / "rendered.json").write_text(json.dumps(r, indent=2, sort_keys=True), encoding="utf-8")
    return r


def cmd_check(cloud: str, a, w: Path) -> int:
    tool("terraform")
    say(run(["terraform", "version"]).splitlines()[0])
    if cloud == "aws":
        who = json.loads(run(["aws", "sts", "get-caller-identity", "--output", "json"]))
        say(f"AWS: signed in as {who.get('Arn')} (account {who.get('Account')}).")
    else:
        acc = json.loads(run(["az", "account", "show", "-o", "json"]))
        say(f"Azure: signed in as {acc.get('user', {}).get('name')} (subscription {acc.get('name')}).")
    say("Nothing was changed.")
    return 0


def cmd_deploy(cloud: str, a, w: Path) -> int:
    chosen = chosen_for(cloud, a, w)
    log = w / f"deploy-{datetime.now():%Y%m%d-%H%M%S}.log"
    say(f"EA Explorer {chosen['version']} on {cloud.upper()} at https://{chosen['domain']} ({chosen['region']}, "
        f"{chosen['size']}{', with Jenkins' if chosen['jenkins'] else ''}). The log: {log}")
    first = not chosen.get("deployed")
    tf_init(cloud, w, log)
    rendered(cloud, chosen, w)
    say("1. The network, the database, the file share, the secret store and the containers (not started yet):")
    tf_apply(cloud, w, chosen, False, log, a.yes)
    out = outputs(cloud, w, log)
    chosen["db_host"] = out["db_host"]
    if cloud == "azure":
        chosen["azure_domain"] = out["environment_domain"]
    save(w, chosen)
    rendered(cloud, chosen, w)                       # again, with the database's address and Azure's names
    tf_apply(cloud, w, chosen, False, log, True)
    out = outputs(cloud, w, log)
    say("2. This release's files onto the file share, the database prepared, the setup:")
    job_ok(cloud, out, "loader", log)
    if first:
        job_ok(cloud, out, "dbprepare", log)
    job_ok(cloud, out, "setup", log)
    say("3. The containers started:")
    tf_apply(cloud, w, chosen, True, log, True)
    out = outputs(cloud, w, log)
    job_ok(cloud, out, "reports-init", log)
    chosen["deployed"] = True
    save(w, chosen)
    say("4. Your domain:")
    if not all(points_here(h, out, cloud) for h in [h + chosen["domain"] for h in HOSTS]):
        show_dns(cloud, out, chosen)
        say("When the records are there (minutes to an hour), run the same command again: it carries on from here.")
        return 0
    if not chosen.get("domain_ready"):
        chosen["domain_ready"] = True
        save(w, chosen)
        tf_apply(cloud, w, chosen, True, log, True)  # AWS: the certificate checked and the https listener made
    bind_domains(cloud, out, chosen, log)
    url = f"https://{chosen['domain']}"
    say(f"5. Waiting for {url} to answer ...")
    if not wait_ready(url):
        say(f"It does not answer yet. Look with ./eax-cloud status --cloud {cloud} and ./eax-cloud logs --cloud {cloud} api")
        return 1
    say(f"EA Explorer is at {url}. The first Super Admin's password: ./eax-cloud secret --cloud {cloud} show EAX_FIRST_ADMIN_PASSWORD")
    return cmd_test(cloud, argparse.Namespace(level="smoke", url_only=False), w)


def cmd_dns(cloud: str, a, w: Path) -> int:
    chosen = chosen_for(cloud, a, w)
    show_dns(cloud, outputs(cloud, w, w / "dns.log"), chosen)
    return 0


def cmd_status(cloud: str, a, w: Path) -> int:
    chosen = chosen_for(cloud, a, w)
    log = w / "status.log"
    out = outputs(cloud, w, log)
    say(f"EA Explorer {chosen['version']} on {cloud.upper()} at https://{chosen['domain']}")
    if cloud == "aws":
        names = list(out["services"].values())
        d = json.loads(run(["aws", "ecs", "describe-services", "--region", out["region"], "--cluster", out["cluster"],
                            "--services", *names, "--output", "json"], log=log))
        for s in d.get("services", []):
            say(f"  {s['serviceName']:<28} {s['runningCount']}/{s['desiredCount']} running  {s.get('status')}")
    else:
        rows = json.loads(run(["az", "containerapp", "list", "-g", out["resource_group"], "-o", "json"], log=log))
        for r in rows:
            p = r.get("properties", {})
            say(f"  {r['name']:<28} {p.get('runningStatus') or p.get('provisioningState')}")
    return 0


def cmd_test(cloud: str, a, w: Path) -> int:
    """From here over the address (eaxcli/remote_test.py), then the self-test inside the cloud as a job."""
    chosen = chosen_for(cloud, a, w)
    level = getattr(a, "level", "smoke")
    stamp = f"{datetime.now():%Y%m%d-%H%M%S}"
    folder = ROOT / "work" / "tests" / f"cloud-{cloud}-{level}-{stamp}"
    folder.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(ROOT))
    from eaxcli import remote_test
    rc = remote_test.main([level, "--url", f"https://{chosen['domain']}", "--folder", str(folder), "--no-cloud-hint"])
    if getattr(a, "url_only", False):
        return rc
    log = folder / "selftest.log"
    out = outputs(cloud, w, log)
    say(f"The self-test inside the cloud ({level}): the test runner, with the api's settings, against the installation ...")
    env = {"EAX_CLOUD_TEST_LEVEL": "smoke" if level == "smoke" else "detailed",
           "EAX_CLOUD_TEST_FOLDER": f"cloud-{stamp}"}
    code, text = run_job(cloud, out, "selftest", log, env, wait_min=180)
    (folder / "selftest.txt").write_text(text, encoding="utf-8")
    say(text[-4000:])
    say(f"{'Passed' if code == 0 and rc == 0 else 'FAILED'}. The report: {folder}")
    return 0 if code == 0 and rc == 0 else 1


def cmd_backup(cloud: str, a, w: Path) -> int:
    chosen = chosen_for(cloud, a, w)
    stamp = f"{datetime.now():%Y%m%d-%H%M%S}"
    log = w / f"backup-{stamp}.log"
    out = outputs(cloud, w, log)
    snap = snapshot(cloud, out, f"{chosen['name']}-{stamp}", log)
    say(f"The database's snapshot: {snap}")
    job_ok(cloud, out, "app-backup", log, {"EAX_BACKUP_TAG": f"cloud-{stamp}"})
    say("EA Explorer's own backup is on the file share (backups/), checked; the cloud's backup keeps the share too.")
    return 0


def snapshot(cloud: str, out: dict, name: str, log: Path) -> str:
    if cloud == "aws":
        run(["aws", "rds", "create-db-snapshot", "--region", out["region"], "--db-instance-identifier", out["db_id"],
             "--db-snapshot-identifier", name], log=log)
        run(["aws", "rds", "wait", "db-snapshot-available", "--region", out["region"], "--db-snapshot-identifier", name], log=log)
        return name
    run(["az", "postgres", "flexible-server", "backup", "create", "-g", out["resource_group"], "-n", out["db_server"],
         "--backup-name", name], log=log)
    return name


def cmd_upgrade(cloud: str, a, w: Path) -> int:
    """One release up (D982): a snapshot first (the cloud's DR check), the site under maintenance, the new release's images
    and files, its database scripts run by the API as it starts, then a test. A failed upgrade asks ROLLBACK or LEAVE; a
    failed test after it never rolls back (D986)."""
    chosen = chosen_for(cloud, a, w)
    sys.path.insert(0, str(ROOT))
    from eaxcli import releases as R
    if getattr(a, "to", None) and not R.parse(a.to.lstrip("v")):
        raise SystemExit(f"{a.to} is not a release (14.10.0, or 14.10.0-rc.1).")
    try:
        offered = [R.Version(channel=a.channel, version=r["version"], ref=r["tag"], date=r.get("date", ""),
                             title=r.get("title", ""), notes=r.get("notes", ""))
                   for r in R.offered_releases(R.DEFAULT_REPO, a.channel) if R.newer(r["version"], chosen["version"])]
        if not offered:
            say(f"Nothing to upgrade to: {chosen['version']} is the newest published release.")
            return 0
        target = R.plan(offered, getattr(a, "to", None) or "", installed=chosen["version"]).version
    except R.ReleaseError as e:
        raise SystemExit(str(e)) from e
    stamp = f"{datetime.now():%Y%m%d-%H%M%S}"
    log = w / f"upgrade-{stamp}.log"
    say(f"Upgrade {chosen['version']} -> {target} on {cloud.upper()} (one release at a time). The log: {log}")
    if not a.yes and ask("Type YES to go ahead: ", ("YES", "NO"), "NO") != "YES":
        return 1
    out = outputs(cloud, w, log)
    if a.dr_test:
        say(f"The DR check: a {a.dr_test} test before anything changes ...")
        if cmd_test(cloud, argparse.Namespace(level=a.dr_test, url_only=False), w) != 0:
            raise SystemExit("The installation fails its test before the upgrade: nothing was changed.")
    before_time = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")   # Azure restores the database to a time
    snap = snapshot(cloud, out, f"{chosen['name']}-before-{target.replace('.', '-')}", log)
    say(f"The database's snapshot before the upgrade: {snap}")
    before = chosen["version"]
    job_ok(cloud, out, "loader", log, {"EAX_LOADER": "maintenance-on"})
    try:
        chosen["version"] = target
        rendered(cloud, chosen, w)
        tf_apply(cloud, w, chosen, True, log, True)
        out = outputs(cloud, w, log)
        job_ok(cloud, out, "loader", log, {"EAX_TAG": f"v{target}"})
        job_ok(cloud, out, "setup", log)
        job_ok(cloud, out, "reports-init", log)
        job_ok(cloud, out, "loader", log, {"EAX_LOADER": "maintenance-off"})
        if not wait_ready(f"https://{chosen['domain']}"):
            raise RuntimeError("it does not answer after the upgrade")
    except (SystemExit, RuntimeError) as e:
        say(f"The upgrade failed: {e}")
        choice = ask("ROLLBACK to " + before + " (its images and files, the database from the snapshot) or LEAVE it as it is "
                     "to look at? Type ROLLBACK or LEAVE: ", ("ROLLBACK", "LEAVE"), "LEAVE")
        if choice == "ROLLBACK":
            chosen["version"] = before
            say("The database put back as it was before the upgrade, on a server of its own (the upgraded one is kept "
                "until you remove it), and the containers pointed at it ...")
            chosen["db_host"] = restore_db(cloud, out, chosen, snap, before_time, log)
            save(w, chosen)
            rendered(cloud, chosen, w)
            tf_apply(cloud, w, chosen, True, log, True)
            out = outputs(cloud, w, log)
            job_ok(cloud, out, "loader", log, {"EAX_TAG": f"v{before}"})
            job_ok(cloud, out, "setup", log)
            job_ok(cloud, out, "loader", log, {"EAX_LOADER": "maintenance-off"})
            say(f"Rolled back to {before}. The database now runs on {chosen['db_host']}; guides/cloud.md says how to "
                "remove the upgraded server once you are sure.")
        else:
            chosen["version"] = target
        save(w, chosen)
        return 1
    save(w, chosen)
    say(f"Upgraded to {target}. Now the {a.test} test (a failure here never rolls the upgrade back, D986):")
    return cmd_test(cloud, argparse.Namespace(level=a.test, url_only=False), w)


def restore_db(cloud: str, out: dict, chosen: dict, snap: str, when: str, log: Path) -> str:
    """The database as it was before an upgrade, on a new server beside the old one (the relay, db, then points at it):
    AWS from the snapshot, Azure to the time just before the upgrade. Its address."""
    stamp = f"{datetime.now():%m%d%H%M}"
    if cloud == "aws":
        name = f"{out['db_id']}-r{stamp}"
        d = json.loads(run(["aws", "rds", "describe-db-instances", "--region", out["region"], "--db-instance-identifier",
                            out["db_id"], "--output", "json"], log=log))["DBInstances"][0]
        run(["aws", "rds", "restore-db-instance-from-db-snapshot", "--region", out["region"], "--db-instance-identifier",
             name, "--db-snapshot-identifier", snap, "--db-subnet-group-name", d["DBSubnetGroup"]["DBSubnetGroupName"],
             "--vpc-security-group-ids", *[g["VpcSecurityGroupId"] for g in d["VpcSecurityGroups"]],
             "--db-parameter-group-name", d["DBParameterGroups"][0]["DBParameterGroupName"],
             "--db-instance-class", d["DBInstanceClass"]], log=log)
        run(["aws", "rds", "wait", "db-instance-available", "--region", out["region"], "--db-instance-identifier", name], log=log)
        d = json.loads(run(["aws", "rds", "describe-db-instances", "--region", out["region"], "--db-instance-identifier",
                            name, "--output", "json"], log=log))["DBInstances"][0]
        return d["Endpoint"]["Address"]
    name = f"{out['db_server']}-r{stamp}"
    r = json.loads(run(["az", "postgres", "flexible-server", "restore", "-g", out["resource_group"], "--name", name,
                        "--source-server", out["db_server"], "--restore-time", when, "-o", "json"], log=log))
    return r.get("fullyQualifiedDomainName") or f"{name}.postgres.database.azure.com"


def cmd_secret(cloud: str, a, w: Path) -> int:
    """A password or key: shown on screen only (never written to a file or a log), or typed in and kept in the cloud's
    secret store apart from the ones Terraform made, so a later deploy never puts the old one back."""
    chosen = chosen_for(cloud, a, w)
    out = outputs(cloud, w, w / "secret.log")
    name = a.name.upper()
    own = name in chosen.get("set_secrets", [])
    if a.action == "show":
        _secret_show(cloud, out, name, own)
    else:
        _secret_set(cloud, out, name, chosen, w)
    return 0


def _secret_show(cloud: str, out: dict, name: str, own: bool) -> None:
    """eax-cloud secret show: on the screen only (D1039: one return in cmd_secret, Sonar python:S3516)."""
    if cloud == "aws":
        sid = out["own_secret_name"] if own else out["secret_arn"]
        raw = subprocess.run([tool("aws"), "secretsmanager", "get-secret-value", "--region", out["region"],
                              "--secret-id", sid, "--query", "SecretString", "--output", "text"],
                             capture_output=True, text=True, check=True).stdout
        value = json.loads(raw).get(name, "")
    else:
        value = subprocess.run([tool("az"), "keyvault", "secret", "show", "--vault-name", out["key_vault"], "-n",
                                name.replace("_", "-"), "--query", "value", "-o", "tsv"],
                               capture_output=True, text=True, check=True).stdout.strip()
    print(f"{name}: {value}")


def _secret_set(cloud: str, out: dict, name: str, chosen: dict, w: Path) -> None:
    """eax-cloud secret set: typed, not shown, kept in the cloud's secret store, never in a file or a log."""
    import getpass
    value = getpass.getpass(f"{name} (typed, not shown): ")
    if cloud == "aws":
        sid = out["own_secret_name"]
        r = subprocess.run([tool("aws"), "secretsmanager", "get-secret-value", "--region", out["region"], "--secret-id",
                            sid, "--query", "SecretString", "--output", "text"], capture_output=True, text=True, check=False)
        data = json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else {}
        data[name] = value
        verb = ["put-secret-value", "--secret-id", sid] if r.returncode == 0 else ["create-secret", "--name", sid]
        # the value never touches a file: on its standard input (Linux, macOS), or on its command line on Windows
        # (which has no /dev/stdin; seen only by this user's own processes, for the second the command runs)
        arg = "file:///dev/stdin" if os.name != "nt" else json.dumps(data)
        subprocess.run([tool("aws"), "secretsmanager", *verb, "--region", out["region"], "--secret-string", arg],
                       input=json.dumps(data) if os.name != "nt" else None, text=True, capture_output=True, check=True)
    else:
        how = ["--file", "/dev/stdin", "--encoding", "utf-8"] if os.name != "nt" else ["--value", value]
        subprocess.run([tool("az"), "keyvault", "secret", "set", "--vault-name", out["key_vault"], "-n",
                        name.replace("_", "-"), *how], input=value if os.name != "nt" else None, text=True,
                       capture_output=True, check=True)
    chosen["set_secrets"] = sorted(set(chosen.get("set_secrets", [])) | {name})
    save(w, chosen)
    say(f"{name} is kept in the secret store. The containers read it when they next start: ./eax-cloud deploy --cloud {cloud}")


def cmd_logs(cloud: str, a, w: Path) -> int:
    out = outputs(cloud, w, w / "logs.log")
    if cloud == "aws":
        subprocess.run([tool("aws"), "logs", "tail", out["log_group"], "--region", out["region"], "--since", "30m",
                        "--log-stream-name-prefix", a.service], check=False)
    else:
        subprocess.run([tool("az"), "containerapp", "logs", "show", "-n", out["apps"].get(a.service, a.service), "-g",
                        out["resource_group"], "--tail", "200"], check=False)
    return 0


def cmd_teardown(cloud: str, a, w: Path) -> int:
    chosen = chosen_for(cloud, a, w)
    log = w / f"teardown-{datetime.now():%Y%m%d-%H%M%S}.log"
    say(f"This removes EA Explorer at https://{chosen['domain']} from {cloud.upper()}: its containers, file share and "
        "database (AWS keeps a final snapshot of the database; the backup vault keeps its recovery points).")
    if UNATTENDED or input(f"Type the domain ({chosen['domain']}) to remove it: ").strip() != chosen["domain"]:
        say("Nothing was removed.")
        return 1
    vf = tfvars(cloud, chosen, w, False, protect=False)
    terraform(cloud, w, ["apply", "-input=false", "-auto-approve", f"-var-file={vf}"], log)   # the database's protection off
    terraform(cloud, w, ["destroy", "-input=false", "-auto-approve", f"-var-file={vf}"], log)
    chosen["deployed"] = False
    save(w, chosen)
    say("Removed. Delete the DNS records too.")
    return 0


COMMANDS = {"check": cmd_check, "deploy": cmd_deploy, "dns": cmd_dns, "status": cmd_status, "test": cmd_test,
            "backup": cmd_backup, "upgrade": cmd_upgrade, "secret": cmd_secret, "logs": cmd_logs, "teardown": cmd_teardown}


def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="eax-cloud", description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("\n\n", 1)[1])
    ap.add_argument("command", choices=sorted(COMMANDS))
    ap.add_argument("rest", nargs="*", help="secret: show|set NAME; logs: SERVICE")
    ap.add_argument("--cloud", choices=["aws", "azure"], required=True)
    ap.add_argument("--domain", help="the address people open, a name of your own domain (eaexplorer.example.com)")
    ap.add_argument("--region", help="AWS region (eu-west-1) or Azure location (westeurope)")
    ap.add_argument("--version", help=f"the release (default {VERSION}, this deploy repository's)")
    ap.add_argument("--size", choices=sorted(SIZES), help="each container's CPU and memory: small (default), medium, large")
    ap.add_argument("--no-jenkins", action="store_true", help="leave Jenkins out")
    ap.add_argument("--smoke", dest="level", action="store_const", const="smoke", default="smoke", help="test: smoke (default)")
    ap.add_argument("--full", dest="level", action="store_const", const="full", help="test: the full checks and self-test")
    ap.add_argument("--url-only", action="store_true", help="test: only the checks from here over the address")
    ap.add_argument("--to", help="upgrade: the release (default: the next one published)")
    ap.add_argument("--channel", choices=["prod", "rc"], default="prod", help="upgrade: rc offers release candidates too")
    ap.add_argument("--dr-test", choices=["smoke", "full"], default="smoke", help="upgrade: the test before (default smoke)")
    ap.add_argument("--test", choices=["smoke", "full"], default="smoke", help="upgrade: the test after (default smoke)")
    ap.add_argument("--yes", action="store_true", help="no questions (unattended): a failed upgrade is left as it is")
    return ap


def main(argv: list[str]) -> int:
    a = parser().parse_args(argv)
    global UNATTENDED
    UNATTENDED = UNATTENDED or a.yes
    if a.command == "secret":
        if len(a.rest) != 2 or a.rest[0] not in ("show", "set"):
            raise SystemExit("eax-cloud secret --cloud aws|azure show|set NAME")
        a.action, a.name = a.rest
    if a.command == "logs":
        if len(a.rest) != 1:
            raise SystemExit("eax-cloud logs --cloud aws|azure SERVICE")
        a.service = a.rest[0]
    return COMMANDS[a.command](a.cloud, a, work(a.cloud))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
