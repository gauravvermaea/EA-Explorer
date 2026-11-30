"""Release 14.10 (D991, D993, D995): EA Explorer on AWS and Azure as native containers, made of deployment scripts only
(owner, 29 Nov 2026, 09:28: "no changes to core code only deployment scripts generated. Finally --url if none is provided
should work like today").

These check, with no cloud account: the cloud's description of the stack (deploy/repo/cloud/services.json) is in step
with docker-compose.yml and leaves nothing out unsaid; the front door's cloud template; what eax-cloud renders for each
cloud (no password in any setting, every ${...} filled, Fargate's and Container Apps' sizes, Azure's ports); that every
Terraform output eax-cloud reads is there; eax test --url and that eax test without it is as before; the deploy page's
AWS and Azure tile; and that the deploy repository carries the cloud's files. The real accounts are R14.10.8."""
from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
CLOUD = REPO / "deploy" / "repo" / "cloud"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


sys.path.insert(0, str(REPO / "tools"))
CS = _load("cloud_spec", REPO / "tools" / "cloud_spec.py")
E = _load("eax_cloud", CLOUD / "eax_cloud.py")
SPEC = json.loads((CLOUD / "services.json").read_text(encoding="utf-8"))
TEMPLATE = (REPO / "deploy" / "templates" / "eaexplorer.server.env").read_text(encoding="utf-8")
PROXY = (REPO / "deploy" / "proxy" / "templates" / "default.conf.template").read_text(encoding="utf-8")
CHOSEN = {"domain": "ea.example.com", "version": "14.10.0", "region": "eu-west-1", "size": "small", "jenkins": True,
          "name": "eax-ea", "db_host": "eax-ea.abc.eu-west-1.rds.amazonaws.com", "azure_domain": "calm.westeurope.azurecontainerapps.io"}


def _rendered(cloud: str, **over) -> dict:
    chosen = {**CHOSEN, **over}
    return E.render(SPEC, E.settings_for(SPEC, TEMPLATE, "", cloud, chosen), cloud, chosen)


# ---------------------------------------------------------------- the description of the stack
def test_services_json_is_in_step_with_docker_compose():
    assert CS.text() == (CLOUD / "services.json").read_text(encoding="utf-8"), \
        "deploy/repo/cloud/services.json is out of step with docker-compose.yml: run python tools/cloud_spec.py"


def test_every_compose_service_is_in_the_cloud_or_left_out_with_its_reason():
    yaml_, tags = CS._yaml()
    compose = yaml_.load((REPO / "docker-compose.yml").read_text(encoding="utf-8"), tags)["services"]
    for name, svc in compose.items():
        assert name in SPEC["services"] or name in CS.LEFT_OUT or "profiles" in svc, f"{name}: neither in the cloud nor left out"
    for name, why in CS.LEFT_OUT.items():
        assert len(why) > 20, f"{name}: say why it is left out"
    assert {"proxy", "web", "api", "library", "views", "keycloak", "reports", "dms", "dms-broker", "drawio", "db",
            "backup", "jenkins"} <= set(SPEC["services"]), "every service is included (owner: Everything)"
    assert {"setup", "reports-init", "selftest"} <= {k for k, v in SPEC["services"].items() if v["kind"] == "job"}


def test_the_database_is_the_external_db_relay_and_nothing_mounts_the_docker_socket():
    db = SPEC["services"]["db"]
    assert "TCP-LISTEN:5432" in " ".join(db["command"]) and "EAX_EXTERNAL_DB_HOST" in " ".join(db["command"])
    assert not db["secrets"] and not db["mounts"]
    for name, svc in SPEC["services"].items():
        for m in svc["mounts"]:
            assert "docker.sock" not in m["target"], name
            assert not m["target"].startswith(CS.BAKED), f"{name} mounts what the images hold: {m['target']}"


def test_each_password_reaches_the_containers_that_read_it_as_in_compose():
    yaml_, tags = CS._yaml()
    compose = yaml_.load((REPO / "docker-compose.yml").read_text(encoding="utf-8"), tags)["services"]
    for name, svc in SPEC["services"].items():
        if name in compose and name != "db":
            assert svc["secrets"] == list(compose[name].get("secrets") or []), name


# ---------------------------------------------------------------- the front door's template for the cloud
def test_the_cloud_proxy_template():
    t = CS.proxy_for_cloud(PROXY)
    assert "127.0.0.11" not in t and "resolver ${EAX_DNS_RESOLVER} " in t
    assert not re.search(r"http://(" + "|".join(CS.NAMES) + r"):\d", t), "a container named by its compose address"
    https = len(re.findall(r"^\s*listen 443 ssl", t, re.M))
    assert https and len(re.findall(r"^\s*listen 8080", t, re.M)) == https, "a plain 8080 listener beside each https one"
    assert t.count("listen 8080 default_server;") == 1
    assert set(CS.upstreams(PROXY)) == set(E.UPSTREAMS), "eax-cloud's EAX_UP_* settings must match the template's names"
    for name, port in E.UPSTREAMS:
        assert "${" + CS.upstream_setting(name, port) + "}" in t


def test_the_proxy_learns_the_clouds_dns_server_and_gets_every_address():
    for cloud in ("aws", "azure"):
        p = _rendered(cloud)["services"]["proxy"]
        assert "resolv.conf" in " ".join(p["entrypoint"])
        for name, port in E.UPSTREAMS:
            assert p["env"][CS.upstream_setting(name, port)], (cloud, name)
        assert p["env"]["EAX_API_UPSTREAM"].startswith("api"), cloud
        assert p["ports"] == [8080] and p["public"]


# ---------------------------------------------------------------- what eax-cloud renders
@pytest.mark.parametrize("cloud", ["aws", "azure"])
def test_no_password_in_any_setting_and_every_setting_filled(cloud):
    r = _rendered(cloud)
    secrets = set(r["secrets"])
    for name, svc in r["services"].items():
        assert not secrets & set(svc["env"]), f"{name}: a password or key as a setting"
        for k, v in svc["env"].items():
            assert "${" not in v, f"{name}: {k} not filled: {v}"
            assert not v.startswith("change-me"), f"{name}: {k}"
        assert svc["image"] and "${" not in svc["image"], name
    assert r["services"]["api"]["image"].endswith("api:14.10.0")
    assert r["services"]["api"]["env"]["EAX_HOSTNAME"] == "ea.example.com"
    assert r["services"]["api"]["env"]["EAX_DEPLOYMENT"] == "server", "a server: no logins printed by the setup"


def test_the_jobs_own_shell_reads_its_settings_when_it_runs():
    r = _rendered("aws")["services"]
    assert "${EAX_LOADER:-fetch}" in r["loader"]["command"][0] and "${EAX_TAG:-v14.10.0}" in r["loader"]["command"][0]
    assert "${EAX_CLOUD_TEST_LEVEL:-smoke}" in r["selftest"]["command"][2]
    assert "${EAX_BACKUP_TAG:-cloud}" in r["app-backup"]["command"][0]
    assert r["app-backup"]["secrets"] == r["api"]["secrets"]
    assert "prepare.sql" in r["dbprepare"]["command"][0] and "EAX_CLOUD_DB_MASTER_PASSWORD" in r["dbprepare"]["secrets"]


def test_the_secrets_made_empty_or_the_same():
    s = _rendered("aws")["secrets"]
    assert s["EAX_DB_PASSWORD"] == "generate" and s["EAX_CLOUD_DB_MASTER_PASSWORD"] == "generate"
    assert s["EAX_PROJECTS_DB_URL"] == "empty" and s["EAX_SMTP_PASSWORD"] == "empty"
    assert s["EAX_DMS_BROKER_PASSWORD_URLENC"] == "same:EAX_DMS_BROKER_PASSWORD"
    assert {"EAX_JENKINS_AGENT_TOKEN", "EAX_JENKINS_ADMIN_PASSWORD"} <= set(s)
    assert "EAX_JENKINS_ADMIN_PASSWORD" not in _rendered("aws", jenkins=False)["secrets"]


def test_azure_gives_the_clashing_ports_their_own_and_every_address_says_so():
    r = _rendered("azure")["services"]
    assert r["keycloak"]["azure_ports"] == {"8080": 8180}
    assert r["drawio"]["azure_ports"] == {"8080": 8280} and r["dms"]["azure_ports"] == {"8000": 8300}
    exposed = [p for s in r.values() for p in s["azure_ports"].values() if s["kind"] == "service" and not s["public"]
               and s is not r.get("jenkins")]
    assert len(exposed) == len(set(exposed)), f"a port used twice in the environment: {sorted(exposed)}"
    assert "keycloak:8180" in r["dms"]["env"]["MAYAN_AUTHENTICATION_BACKEND_ARGUMENTS"]
    assert r["api"]["env"]["EAX_KEYCLOAK_INTERNAL_URL"].startswith("http://keycloak") and ":8180/" in r["api"]["env"]["EAX_KEYCLOAK_INTERNAL_URL"]
    aws = _rendered("aws")["services"]
    assert "keycloak:8080" in aws["dms"]["env"]["MAYAN_AUTHENTICATION_BACKEND_ARGUMENTS"], "AWS keeps compose's addresses"


@pytest.mark.parametrize("size", ["small", "medium", "large"])
def test_every_size_is_one_the_clouds_offer(size):
    for name, svc in _rendered("aws", size=size)["services"].items():
        lo, hi, step = E.FARGATE[svc["cpu"]]
        assert lo <= svc["memory"] <= hi and svc["memory"] % step == 0, (name, svc["cpu"], svc["memory"])
        assert 0.25 <= svc["azure_cpu"] <= 4 and (svc["azure_cpu"] * 4).is_integer(), name
        assert svc["azure_memory"] == f"{svc['azure_cpu'] * 2:g}Gi", name


def test_fill_reads_compose_s_forms():
    v = {"A": "1", "EMPTY": ""}
    assert E.fill("${A}-${B:-x}-${EMPTY:-d}-${EMPTY-d}-$$HOME", v) == "1-x-d--$HOME"
    assert E.fill("${EAX_KEYCLOAK_HEAP:--Xms64m -Xmx512m}", {}) == "-Xms64m -Xmx512m"
    with pytest.raises(SystemExit):
        E.fill("${NEEDED:?set it}", v)


def test_the_settings_never_take_a_password_from_your_own_settings_file():
    v = E.settings_for(SPEC, TEMPLATE, "EAX_DB_PASSWORD=mine\nEAX_SMTP_HOST=smtp.example.com\n", "aws", CHOSEN)
    assert "EAX_DB_PASSWORD" not in v and v["EAX_SMTP_HOST"] == "smtp.example.com"


# ---------------------------------------------------------------- Terraform and eax-cloud agree
@pytest.mark.parametrize("cloud", ["aws", "azure"])
def test_every_output_eax_cloud_reads_is_there(cloud):
    outputs = set(re.findall(r'^output "(\w+)"', (CLOUD / "terraform" / cloud / "outputs.tf").read_text(encoding="utf-8"), re.M))
    src = (CLOUD / "eax_cloud.py").read_text(encoding="utf-8")
    read = set(re.findall(r'out\["(\w+)"\]', src))
    common = {"jobs"}
    only = {"aws": {"region", "cluster", "private_subnets", "tasks_sg", "log_group", "alb_dns", "db_id", "secret_arn",
                    "own_secret_name", "services"},
            "azure": {"resource_group", "environment", "environment_domain", "verification_id", "proxy_app", "proxy_fqdn",
                      "jenkins_app", "jenkins_fqdn", "apps", "job_images", "db_server", "key_vault"}}
    assert read <= only["aws"] | only["azure"] | common | {"db_host"}, f"eax-cloud reads an output no cloud has: {read}"
    assert only[cloud] | common | {"db_host"} <= outputs, f"{cloud}: {sorted(only[cloud] | common - outputs)}"


@pytest.mark.parametrize("cloud", ["aws", "azure"])
def test_terraform_reads_only_what_render_writes_and_holds_no_password(cloud):
    tf = (CLOUD / "terraform" / cloud / "main.tf").read_text(encoding="utf-8")
    for field in re.findall(r"each\.value\.(\w+)", tf):
        assert field in _rendered(cloud)["services"]["api"], f"main.tf reads {field}, which render does not write"
    assert not re.search(r"(password|secret)\s*=\s*\"[^\"$]", tf, re.I), "a password written in Terraform"
    variables = set(re.findall(r'^variable "(\w+)"', (CLOUD / "terraform" / cloud / "variables.tf").read_text(encoding="utf-8"), re.M))
    w = Path("/tmp") / f"eax-cloud-test-{cloud}"
    w.mkdir(exist_ok=True)
    given = set(json.loads(E.tfvars(cloud, CHOSEN, w, True).read_text(encoding="utf-8")))
    assert given <= variables, f"eax-cloud gives variables {cloud} does not have: {given - variables}"


def test_no_password_is_ever_logged_or_put_on_a_command_line_by_eax_cloud():
    src = (CLOUD / "eax_cloud.py").read_text(encoding="utf-8")
    body = src[src.index("def cmd_secret("):src.index("def cmd_logs(")]
    assert "run(" not in body.replace("subprocess.run(", ""), "secret show and set never go through run() (it logs)"
    assert "getpass" in body
    assert "print(f\"{name}: {value}\")" in body   # on screen only


# ---------------------------------------------------------------- eax test --url, and eax test without it
def test_eax_test_without_url_is_as_before():
    main = (REPO / "eaxcli" / "main.py").read_text(encoding="utf-8")
    assert 'if command == "test" and "--url" in rest:' in main
    assert main.count("remote_test") == 2, "remote_test is reached only with --url"
    assert '*" --url "*' in (REPO / "eax.sh").read_text(encoding="utf-8")
    assert '$RestArgs -contains "--url"' in (REPO / "eax.ps1").read_text(encoding="utf-8")


def test_remote_checks_pass_and_fail_as_they_should(tmp_path, monkeypatch):
    R = _load("remote_test", REPO / "eaxcli" / "remote_test.py")
    good = {
        "/api/health": (200, {}, b'{"status": "ok"}'),
        "/": (200, {"strict-transport-security": "max-age=31536000", "x-content-type-options": "nosniff",
                    "x-frame-options": "SAMEORIGIN", "content-security-policy": "default-src 'self'"}, b"<html>"),
        "/auth/realms/eaexplorer/.well-known/openid-configuration": (200, {}, b'{"issuer": "https://ea.example.com/auth/realms/eaexplorer"}'),
        "/api/library/v1/health": (200, {}, b'{"status": "ok", "version": "14.10.0"}'),
        "/api/views/v1/health": (200, {}, b'{"status": "ok"}'),
        "/drawio/": (200, {}, b""), "/health": (200, {}, b"OK"), "/api/v1/does-not-exist-eax-check": (404, {}, b""),
    }

    def fake(url, insecure=False, follow=True, timeout=20):
        if url.startswith("http://"):
            return 301, {"location": "https://ea.example.com/"}, b"", 0.1
        path = "/" + url.split("/", 3)[3] if url.count("/") >= 3 else "/"
        s, h, b = good.get(path, (200, {}, b""))
        return s, h, b, 0.1
    monkeypatch.setattr(R, "fetch", fake)
    monkeypatch.setattr(R, "cert_days", lambda host, port=443: (80, host))
    assert R.main(["full", "--url", "https://ea.example.com", "--folder", str(tmp_path), "--expect-version", "14.10.0"]) == 0
    assert "| pass | the version |" in (tmp_path / "report.md").read_text(encoding="utf-8")
    good["/api/health"] = (502, {}, b"")
    assert R.main(["smoke", "--url", "https://ea.example.com", "--folder", str(tmp_path)]) == 1
    assert R.main(["smoke", "--url", "http://ea.example.com"]) == 2, "only the https address"


# ---------------------------------------------------------------- the deploy page and the deploy repository
def test_the_deploy_page_has_the_aws_and_azure_tile_and_no_vm():
    page = (REPO / "deploy" / "repo" / "index.html").read_text(encoding="utf-8")
    assert 'id: "cloud", title: "AWS and Azure"' in page and "function makeCloud()" in page
    assert "./eax-cloud ${args}" in page and "eax-cloud.ps1 ${args}" in page
    assert '["aws", "AWS (ECS on Fargate' in page
    assert 'choices: [["local", "This machine"], ["ssh", "A remote server (over SSH)"]]' in page, "no VM in a cloud"


def test_the_deploy_repository_carries_the_cloud():
    import shutil
    if not shutil.which("git"):
        pytest.skip("no git here: the deploy tool reads the files git keeps (the test runner has none; eax dev check on "
                    "the machine runs it)")
    D = _load("deploy_repo", REPO / "tools" / "deploy_repo.py")
    files = D.plan()
    assert "cloud/proxy/templates/default.conf.template" in files
    assert files["cloud/proxy/templates/default.conf.template"].decode("utf-8") == CS.proxy_for_cloud(PROXY)


def test_the_cloud_scripts_parse():
    assert subprocess.run(["bash", "-n", str(REPO / "deploy" / "repo" / "eax-cloud")], check=False).returncode == 0
    compile((CLOUD / "eax_cloud.py").read_text(encoding="utf-8"), "eax_cloud.py", "exec")
    assert E.parser().parse_args(["deploy", "--cloud", "aws", "--domain", "x.example.com"]).command == "deploy"
    guide = (REPO / "deploy" / "repo" / "guides" / "cloud.md").read_text(encoding="utf-8")
    for cmd in E.COMMANDS:
        assert cmd in guide, f"guides/cloud.md does not mention eax-cloud {cmd}"
