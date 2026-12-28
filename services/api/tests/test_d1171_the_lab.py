"""D1171, Release 19: the Lab, EA Explorer to try in the browser in a GitHub Codespace (owner, 13 Dec 2026, 11:36: "the lab
profile I want to cut 1. Backup restore etc 2. Update and upgrade 3. Cert rotation 4. Self test 5. Jenkins 6. Sonar Qube
7. DOcuments dont get OCR ... 9. Remove authentication using Keycloak and give them full admin rights ... Just disable
screen and say its not available in Lab, but let them see it"; "on the homepage ... and deploy one there should be a
button on top right under theme etc Launch lab ... there should be a disclamer that they need to check on github and
account etc"; 12:00: "Please build the entire Release 19")."""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]


def _text(rel: str) -> str:
    return (REPO / rel).read_text(encoding="utf-8")


def _env(rel: str) -> dict[str, str]:
    out = {}
    for line in _text(rel).splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, _, v = line.partition("=")
            out[k.strip()] = v.strip()
    return out


# ---------------------------------------------------------------- R19.2: the Lab's settings
def test_the_lab_is_lite_with_the_lab_on_and_nothing_it_does_not_run():
    env = _env("deploy/templates/eaexplorer.lab.env")
    assert env["EAX_DEPLOYMENT"] == "lite" and env["EAX_LAB"] == "on"         # no Keycloak, one Super Admin
    for k in ("EAX_SERVICE_BACKUPS", "EAX_COVERAGE", "EAX_UPDATE_RC", "EAX_DOCUMENTS_OCR", "EAX_ROTATE_ON_LAPTOP"):
        assert env[k] == "off", k
    assert env["EAX_LAB_SCREENS_URL"] == "http://localhost:8000"
    assert env["EAX_LAB_REPORTS_URL"] == "http://localhost:8001" and env["EAX_LAB_DOCS_URL"] == "http://localhost:8002"
    pw = {k: v for k, v in env.items() if k.endswith("_PASSWORD")}
    assert pw and set(pw.values()) <= {"change-me", ""}                         # eax init lab makes them, never shown


def test_eax_adds_the_labs_compose_file_only_in_the_lab():
    core = _text("eaxcli/core.py")
    assert 'def lab() -> bool:' in core and 'setting("EAX_LAB", "").lower() == "on"' in core
    assert '"-f", "deploy/compose/docker-compose.lab.yml"' in core
    lab = _text("deploy/compose/docker-compose.lab.yml")
    assert "ports: !override" in lab                                           # not 443: the codespace's own ports
    for port in ("8000", "8001", "8002"):
        assert f"127.0.0.1:{port}:{port}" in lab
    assert 'profiles: ["backup"]' in lab                                       # the backup container never starts
    assert "limits: { memory: 4g }" in lab.split("  dms:", 1)[1]                 # Documents' room in the Lab (D1182)
    # D1184: every container that runs in the Lab has a memory limit and goes first if memory runs out, leaving the
    # codespace's own programs room (16 GB: about 3 GB kept for them)
    import yaml as _y

    class _L(_y.SafeLoader):
        pass
    _L.add_constructor("!override", lambda ld, n: ld.construct_sequence(n) if isinstance(n, _y.SequenceNode) else ld.construct_mapping(n))
    services = _y.load(lab, Loader=_L)["services"]
    size = {"m": 1 / 1024, "g": 1}
    total = 0.0
    for name in ("setup", "proxy", "web", "api", "library", "views", "ops", "db", "dms-broker", "drawio", "reports", "dms"):
        svc = services[name]
        mem = svc["deploy"]["resources"]["limits"]["memory"]
        assert svc["oom_score_adj"] == 500, name
        total += float(mem[:-1]) * size[mem[-1]]
    assert total <= 13.5, total
    assert "MAYAN_CSRF_TRUSTED_ORIGINS" in lab and "lab.conf.template" in lab
    # D1175: no file mounted inside the read-only templates folder: the proxy's volumes given whole, each template a file
    import yaml
    main = yaml.safe_load(_text("docker-compose.yml"))["services"]["proxy"]["volumes"]
    labv = [v for v in lab.split("volumes: !override", 1)[1].split("  dms:", 1)[0].splitlines() if v.strip().startswith("- ")]
    targets = [v.strip()[2:].split("#")[0].strip().split(":")[-2] if v.strip().endswith(":ro") or ":ro " in v
               else v.strip()[2:].split("#")[0].strip().split(":")[1] for v in labv]
    assert "/etc/nginx/templates" not in targets
    assert "/etc/nginx/templates/default.conf.template" in targets and "/etc/nginx/templates/lab.conf.template" in targets
    for v in main:                                     # every other mount of the front door kept
        if v.startswith("./deploy/proxy/static:"):     # the Lab's own page while it starts (D1189)
            assert "./deploy/proxy/lab/static:/etc/nginx/eax:ro" in lab
        elif not v.startswith("./deploy/proxy/templates:"):
            assert v in lab, v
    assert sorted(p.name for p in (REPO / "deploy/proxy/templates").iterdir()) == ["default.conf.template"]
    main = _text("eaxcli/main.py")
    assert 'kind_ in ("lite", "lab")' in main and 'kind_ == "lab"' in main


def test_the_proxy_answers_the_codespace_ports_on_plain_http_and_chains_to_itself():
    conf = _text("deploy/proxy/lab/lab.conf.template")
    assert conf.count("listen ") == 3 and all(f"listen {p}" in conf for p in ("8000", "8001", "8002"))
    assert conf.count("proxy_pass https://127.0.0.1:443") == 3
    for host in ("${EAX_HOSTNAME}", "reports.${EAX_HOSTNAME}", "docs.${EAX_HOSTNAME}"):
        assert f"proxy_set_header Host {host};" in conf
    assert conf.count('proxy_set_header X-EAX-Remote-User "";') == 3           # nobody signs in as someone else
    for url in ("EAX_LAB_SCREENS_URL", "EAX_LAB_REPORTS_URL", "EAX_LAB_DOCS_URL"):
        assert "${" + url + "}/" in conf                                       # redirects go back to the codespace


def test_the_screens_get_the_lab_and_its_addresses():
    compose = _text("docker-compose.yml")
    for k in ("EAX_LAB", "EAX_LAB_REPORTS_URL", "EAX_LAB_DOCS_URL"):
        assert f"{k}: ${{{k}:-}}" in compose
    nginx = _text("services/web/nginx/default.conf.template")
    assert '"lab":"${EAX_LAB}"' in nginx and '"reportsUrl":"${EAX_LAB_REPORTS_URL}"' in nginx
    cfg = _text("services/web/src/config.js")
    assert 'lab: raw.lab === "on"' in cfg and "raw.reportsUrl ||" in cfg and "raw.docsUrl ||" in cfg
    assert 'WTF_CSRF_SSL_STRICT = False' in _text("deploy/superset/superset_config.py")
    services = json.loads(_text("deploy/repo/cloud/services.json"))              # the cloud's copy in step (D991)
    assert "EAX_LAB" in json.dumps(services)


# ---------------------------------------------------------------- R19.3: refused at the source
@pytest.fixture()
def lab(monkeypatch):
    spec = importlib.util.spec_from_file_location("eax_lab_d1171", REPO / "services/api/eax/lab.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["eax_lab_d1171"] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("method,path,what", [
    ("POST", "/api/v1/admin/backups", "backups and restores"),
    ("POST", "/api/v1/admin/restores/7", "backups and restores"),
    ("POST", "/api/v1/models/abc/backups", "model backups"),
    ("POST", "/api/v1/projects/p1/backups", "project backups"),
    ("POST", "/api/v1/operations/updates", "updates and upgrades"),
    ("POST", "/api/v1/admin/secrets/rotate", "password rotation"),
    ("PUT", "/api/v1/admin/front-certificate", "certificates"),
    ("POST", "/api/v1/admin/tests", "the self-test"),
    ("POST", "/api/v1/projects/p1/git/push", "backing a project up to GitHub"),
    ("PUT", "/api/v1/documents-ocr", "reading documents' text (OCR)"),
])
def test_what_the_lab_does_not_run_is_refused(lab, method, path, what):
    assert lab.refused(method, path) == what
    body, status = lab.answer(what)
    assert status == 403 and body["error_code"] == "EAX-LAB-001" and what in body["message"]


@pytest.mark.parametrize("method,path", [
    ("GET", "/api/v1/admin/backups"),                 # reading stays open: the greyed screens still draw
    ("POST", "/api/v1/models"),                       # everything else works
    ("POST", "/api/v1/models/abc/entities"),
    ("POST", "/api/v1/projects"),
    ("POST", "/api/v1/documents"),
    ("POST", "/api/v1/admin/backupsX"),
])
def test_everything_else_goes_ahead(lab, method, path):
    assert lab.refused(method, path) is None


def test_the_api_asks_before_anything_else_and_only_in_the_lab(lab, monkeypatch):
    monkeypatch.delenv("EAX_LAB", raising=False)
    assert lab.on() is False
    monkeypatch.setenv("EAX_LAB", "on")
    assert lab.on() is True
    app = _text("services/api/eax/app.py")
    assert app.index("def _lab():") < app.index("def _dr_copy():")
    assert "lab.refused(request.method, request.path)" in app
    assert "if lab.on():" in _text("services/api/eax/jobs.py")                  # no update watch in the Lab
    errors = json.loads(_text("services/api/eax/errors.json"))
    entry = errors["EAX-LAB-001"] if isinstance(errors, dict) and "EAX-LAB-001" in errors else \
        next(e for e in (errors if isinstance(errors, list) else errors.get("errors", [])) if e.get("code") == "EAX-LAB-001")
    assert "403" in json.dumps(entry)
    assert '("LAB", "The Lab")' in _text("tools/error_guide.py")
    assert "EAX-LAB-001" in _text("docs/site/guides/error-codes.md")


def test_eax_refuses_what_the_lab_does_not_run(monkeypatch):
    from eaxcli import commands as C
    for argv, what in ((["backup"], "backups"), (["restore", "latest"], "restores"), (["update"], "updates"),
                       (["test", "full"], "the self-test"), (["jenkins", "up"], "Jenkins"), (["sonar"], "SonarQube"),
                       (["secrets", "rotate"], "password rotation"), (["certs", "renew"], "certificate rotation")):
        why = C.lab_refusal(argv)
        assert why and what in why and "EAX-LAB-001" in why, argv
    for argv in (["up"], ["status"], ["logs", "api"], ["secrets", "show"], ["certs", "show"], ["site", "links"], []):
        assert C.lab_refusal(argv) is None, argv
    monkeypatch.setenv("EAX_LAB", "on")
    assert C.lab_on() is True
    assert "cmds.lab_refusal([command, *rest]) if cmds.lab_on()" in _text("eaxcli/main.py")


# ---------------------------------------------------------------- R19.4: the screens, greyed not hidden
def test_the_screens_freeze_what_the_lab_does_not_run_and_say_so():
    lite = _text("services/web/src/lite.js")
    assert "export const LAB = LITE && config.lab === true;" in lite
    assert '"Not available in the Lab"' in lite
    assert 'LAB_FROZEN_ADMIN = ["backups", "restores", "updates"]' in lite
    assert 'LAB_FROZEN_CONTROLS = ["project.git", "project.backup", "model.backup"]' in lite
    assert "lab && LAB_FROZEN_ADMIN.includes(a.page)" in lite and "lab && LAB_FROZEN_CONTROLS.includes(key)" in lite
    app = _text("services/web/src/App.jsx")
    assert "{LAB && <LabBanner />}" in app
    banner = _text("services/web/src/LabBanner.jsx")
    assert "/site/tutorials" in banner and "/site/videos" in banner and "codespace" in banner
    tabs = _text("services/web/src/ProjectTabs.jsx")
    assert 'liteOk("project.git")' in tabs and 'liteOk("project.backup")' in tabs


# ---------------------------------------------------------------- R19.5 and R19.6: the codespace
def test_the_codespace_is_made_and_started_by_the_lab_script():
    dc = json.loads(_text("deploy/repo/.devcontainer/lab/devcontainer.json"))
    assert "docker-in-docker" in json.dumps(dc["features"])
    assert dc["hostRequirements"]["cpus"] == 4 and dc["hostRequirements"]["memory"] == "16gb"
    assert dc["forwardPorts"] == [8000, 8001, 8002]
    # D1179: 8000 opens as soon as the front door answers: it shows the starting page until EA Explorer is ready
    assert dc["portsAttributes"]["8000"]["onAutoForward"] == "openBrowser" and "open this" in dc["portsAttributes"]["8000"]["label"]
    watch = dc["customizations"]["vscode"]["settings"]["files.watcherExclude"]
    assert all(watch.get(f"**/{d}/**") for d in ("work", "logs", "library", "backups"))   # the editor stays connected
    # D1174, D1179: prepared while it is made; EA Explorer started in the background at every start, so nothing waits
    # for the editor (in a browser it may never connect); the editor, when it connects, only shows how far it has got
    # D1188: the newest Lab scripts first, so a codespace from an older prebuild never runs an older start
    assert dc["postCreateCommand"] == "git pull --ff-only -q || true; bash lab/start.sh prepare"
    assert dc["postStartCommand"] == "git pull --ff-only -q || true; bash lab/start.sh background"
    assert dc["postAttachCommand"] == "bash lab/start.sh watch"
    # D1185: the images fetched in onCreateCommand, which a GitHub prebuild runs, with no eax init (no shared passwords)
    assert dc["onCreateCommand"] == "bash lab/start.sh prebuild"
    pre = re.search(r"(?s)\nprebuild\(\) \{.*?\n\}", _text("deploy/repo/lab/start.sh")).group(0)
    assert "eax images pull --missing" in pre and "eax init" not in pre and "MAYAN" in pre
    assert "ghcr.io/devcontainers/features/sshd:1" in dc["features"]
    start = _text("deploy/repo/lab/start.sh")
    assert start.startswith("#!/usr/bin/env bash") and "set -euo pipefail" in start
    assert "eax init lab" in start and "eax up --wait-all" in start
    assert "${CODESPACE_NAME}-8000." in start and "GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN" in start
    assert "delete this codespace" in start
    # D1179, D1186: no maintenance page of the Lab's own (the owner's call): EA Explorer opens as soon as it answers;
    # one start at a time; in the background
    assert "> work/proxy/maintenance" not in start and "rm -f work/proxy/maintenance" in start
    assert "flock -n 9" in start and "setsid -f bash lab/start.sh up </dev/null >/dev/null 2>&1" in start
    # D1183: the editor's terminal opens EA Explorer's tab as soon as the front door answers
    w = re.search(r"(?s)\nwatch\(\) \{.*?\n\}", start).group(0)
    assert "if ready; then" in w and '"$BROWSER" "$(screens_url)"' in w   # when the API answers (D1189)
    # D1181: the codespace's own steps write to the log file only, no pipe to tee left holding its start-up
    assert "prepare|create|start|background) exec >>work/lab-start.log 2>&1 </dev/null ;;" in start
    assert re.search(r"(?m)^  background\) background ;;$", start) and re.search(r"(?m)^  watch\) watch ;;$", start)
    assert "tee -a work/lab-start.log" in start and "free -h" in start and "docker stats --no-stream" in start
    # D1177: Docker below the editor's priority, before EA Explorer starts, best effort (no sudo: nothing changes)
    assert "sudo -n renice -n 10" in start and "sudo -n ionice -c 2 -n 7" in start
    up = re.search(r"(?s)\nup\(\) \{.*?\n\}", start).group(0)
    assert up.index("calm_docker") < up.index("eax up --wait-all")
    assert re.search(r"(?s)prepare\(\) \{.*?\n\}", start) and "eax up" not in re.search(r"(?s)prepare\(\) \{.*?\n\}", start).group(0)
    assert not re.search(r"(?i)password\s*=", start)                           # no password, ever
    assert "\r" not in start                                                   # bash reads it in the codespace
    assert "Delete" in _text("deploy/repo/lab/README.md") or "delete" in _text("deploy/repo/lab/README.md")


# ---------------------------------------------------------------- R19.7: Launch the Lab, with what it needs first
def test_the_website_has_the_launch_button_and_a_page_saying_what_the_lab_needs():
    spec = importlib.util.spec_from_file_location("build_website_d1171", REPO / "tools/build_website.py")
    bw = importlib.util.module_from_spec(spec)
    sys.modules["build_website_d1171"] = bw
    spec.loader.exec_module(bw)
    assert bw.LAB_URL.startswith("https://codespaces.new/gauravvermaea/EA-Explorer-Deploy/tree/lab?")   # the release (D1191)
    assert "devcontainer_path=.devcontainer%2Flab%2Fdevcontainer.json" in bw.LAB_URL
    page = bw.lab_page()
    words = page.body_md + page.extra_html if hasattr(page, "extra_html") else page.body_md
    for said in ("GitHub account", "free", "Delete the codespace", "do not put real data", "Not available in the Lab",
                 "What happens when you open it", "EA Explorer (open this)", "-8000.app.github.dev"):
        assert said.lower() in words.lower(), said
    assert bw.LAB_URL.replace("&", "&amp;") in words or bw.LAB_URL in words
    src = _text("tools/build_website.py")
    assert '{_theme_pick()}<div class="top-buttons">{_lab_button(page)}{_deploy_button()}{_managed_button()}</div>' in src   # Deploy beside it (D1192)
    css = _text("docs/site/assets/site.css")
    assert "a.launch-lab" in css and ".lab-notice" in css


def test_the_deploy_page_has_the_launch_button_too():
    for rel in ("deploy/repo/index.html", "services/web/public/deploy/index.html"):
        page = _text(rel)
        assert 'class="button primary launch-lab"' in page, rel
        assert "https://gauravvermaea.github.io/EA-Explorer/lab.html" in page, rel


# ---------------------------------------------------------------- R19.8: which tutorials work in the Lab
def test_each_tutorial_says_whether_it_works_in_the_lab():
    spec = importlib.util.spec_from_file_location("tutorials_d1171", REPO / "tools/tutorials.py")
    T = importlib.util.module_from_spec(spec)
    sys.modules["tutorials_d1171"] = T
    spec.loader.exec_module(T)
    assert T.lab_fit({"id": "F-03"}) == (True, "")
    ok, why = T.lab_fit({"id": "S-04"})
    assert not ok and "backups" in why
    assert T.lab_fit({"id": "S-04", "lab": True}) == (True, "")                  # the catalogue overrides the list
    assert T.lab_fit({"id": "F-03", "lab": "it needs two people"}) == (False, "it needs two people")
    assert "Works in the Lab" in T.lab_note({"id": "F-03"}) and "../lab.html" in T.lab_note({"id": "F-03"})
    assert "Needs the full EA Explorer" in T.lab_note({"id": "S-05"})
    assert set(T.LAB_NOT) >= {"F-02", "S-03", "S-04", "S-05", "S-06", "S-07"}
    src = _text("tools/tutorials.py")
    assert '"extra_html": lab_note(t) + box + nav' in src and "Not in the Lab" in src
    assert ".lab-fit" in _text("docs/site/assets/site.css")


# ---------------------------------------------------------------- R19.9: the guides
def test_the_lab_has_its_setup_guide_and_its_how_do_i():
    from eaxcli import setup as S
    g = S.BY_ID["lab"]
    assert g["title"] == "The Lab" and all(not c for _t, _s, c, _k in g["steps"])   # nothing to type: GitHub does it
    assert (REPO / "docs/guides/lab.md").read_text(encoding="utf-8").replace("\r\n", "\n") == S.markdown("lab")
    how = _text("docs/site/how-do-i/try-ea-explorer-in-the-lab.md")
    assert "title: Try EA Explorer in the Lab" in how and "screen: #/" in how and "../lab.html" in how


def test_the_labs_compose_file_never_touches_an_installation_that_is_not_the_lab(monkeypatch):
    """Owner, 13 Dec 2026, 18:09: "Please ensure this doesnt break the existing eax when run from command line" (D1175):
    a laptop, a server or Lite (EAX_LAB empty or off) runs exactly the compose files it ran before."""
    from eaxcli import core
    for value, wanted in (("", False), ("off", False), ("on", True)):
        monkeypatch.setattr(core, "setting", lambda k, d="", v=value: v if k == "EAX_LAB" else d)
        args = core._compose_base(["up"])
        assert ("deploy/compose/docker-compose.lab.yml" in args) is wanted, value


def test_the_lab_page_shows_what_opening_it_looks_like():
    """Owner, 13 Dec 2026, 19:01: "can u also add it in the description when they launch codespace with screen shots?"
    (D1180): lab.html shows each picture of opening the Lab that is there, in order, with what it shows."""
    spec = importlib.util.spec_from_file_location("build_website_d1180", REPO / "tools/build_website.py")
    bw = importlib.util.module_from_spec(spec)
    sys.modules["build_website_d1180"] = bw
    spec.loader.exec_module(bw)
    shots = bw.lab_shots()
    for name in ("lab-1-editor.png", "lab-2-ports.png", "lab-3-ready.png"):
        assert (REPO / "docs/site/shots" / name).is_file() and f'src="shots/{name}"' in shots, name
    assert shots.index("lab-1-editor") < shots.index("lab-2-ports") < shots.index("lab-3-ready")
    assert "lab-shot" in bw.lab_page().extra_html and ".lab-shot img" in _text("docs/site/assets/site.css")
    # 14 Dec 2026, 17:42: "The lab page is ugly, fix the images": numbered cards, no picture larger than it needs
    css = _text("docs/site/assets/site.css")
    assert '<div class="lab-shots">' in shots and 'href="shots/' not in shots   # no link the site check calls nowhere
    assert "counter(lab)" in css and "max-height: 360px" in css


def test_the_labs_video_plays_on_the_lab_page_the_home_page_and_the_videos_page():
    """Owner, 15 Dec 2026, 09:18: "the youtube video is published https://youtu.be/lZHBs1GXwKI for labs Please
    immediately publish it": at the top of the Lab page, on the home page and in Start here on the Videos page; kept in
    the builder, so a videos.json made again from the owner's workbook never drops it."""
    spec = importlib.util.spec_from_file_location("build_website_lab_video", REPO / "tools/build_website.py")
    bw = importlib.util.module_from_spec(spec)
    sys.modules["build_website_lab_video"] = bw
    spec.loader.exec_module(bw)
    assert bw.LAB_VIDEO["id"] == "lZHBs1GXwKI" and bw.LAB_VIDEO["url"].endswith("watch?v=lZHBs1GXwKI")
    assert bw._published()[bw.LAB_VIDEO_KEY]["id"] == "lZHBs1GXwKI"
    places = json.loads(_text("docs/site/video-places.json"))["pages"]
    assert places["lab.html"] == [bw.LAB_VIDEO_KEY] and bw.LAB_VIDEO_KEY in places["index.html"]
    for out in ("lab.html", "index.html"):
        got = bw._video_html(bw.Page(out, "x", "", out))
        assert 'data-video="lZHBs1GXwKI"' in got and "<iframe" not in got, out
    videos = bw._video_html(bw.Page("videos.html", "Videos", "", "videos.html"), [])
    overview = videos.split('id="overview"')[1].split('id="ea-explorer-at-work"')[0]   # first in Overview since 28 Dec 2026
    assert 'data-video="lZHBs1GXwKI"' in overview and 'data-video="lZHBs1GXwKI"' not in videos.split('id="overview"')[0]


def test_the_lab_never_shows_under_maintenance_while_it_starts():
    """Owner, 14 Dec 2026, 11:49: "I am still getting mantainance page"; 11:50: "can u please carefully look at code and
    see why mantaiancne page is on the lab?" (D1189). Two causes: the front door shows its own page for a 502 while the
    API is still starting, and that page said "Under maintenance"; and the tab was opened as soon as the front door
    answered, a 502 included. The Lab mounts its own copy of the page, saying Starting, with the same script (so the
    front door's CSP hash still allows it), and opens the tab only when the API answers."""
    lab = REPO / "deploy/proxy/lab/static"
    main = REPO / "deploy/proxy/static"
    page = (lab / "eax-maintenance.html").read_text(encoding="utf-8")
    assert "Starting</h2>" in page and "under maintenance" not in page.lower().replace('says "under maintenance"', "")
    assert "<title>EA Explorer: starting</title>" in page
    script = re.compile(r"<script>(.*?)</script>", re.S)
    assert script.search(page).group(1) == script.search((main / "eax-maintenance.html").read_text(encoding="utf-8")).group(1)
    for f in main.iterdir():                                       # every other file the front door serves from there
        assert (lab / f.name).is_file(), f.name
        if f.suffix == ".json":
            assert (lab / f.name).read_bytes() == f.read_bytes(), f.name
    compose = _text("deploy/compose/docker-compose.lab.yml")
    assert "./deploy/proxy/lab/static:/etc/nginx/eax:ro" in compose and "./deploy/proxy/static:" not in compose
    assert "./deploy/proxy/static:/etc/nginx/eax:ro" in _text("docker-compose.yml")   # every other installation: unchanged
    start = _text("deploy/repo/lab/start.sh")
    watch = start[start.index("\nwatch() {"):start.index("\n}", start.index("\nwatch() {"))]
    assert "if ready; then" in watch and "curl -s -o /dev/null -m 5 http://localhost:8000/;" not in start
    ready = start[start.index("\nready() {"):start.index("\n}", start.index("\nready() {"))]
    assert "/api/v1/heartbeat" in ready and "-lt 500" in ready and '"000"' in ready
    assert "Under maintenance" not in _text("tools/build_website.py")
