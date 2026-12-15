"""D1078, Release 16: EA Explorer Lite, one person on their own desktop (owner, 2 Dec 2026, 22:42 to 23:05; 3 Dec 2026).
Localhost only, no Keycloak and no sign-in, passwords only, its own deployment kind (eax init lite) with its own config
template and compose file. Written, not run (D1073)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import jwt
import pytest
import yaml

from eax import auth, health

REPO = Path(__file__).resolve().parents[3]
TEMPLATES = REPO / "deploy" / "templates"


def _values(name: str) -> dict[str, str]:
    out = {}
    for line in (TEMPLATES / name).read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            out[key.strip()] = value.strip()
    return out


# ---------------------------------------------------------------- the config template and the compose files

def test_the_lite_template_is_lite_localhost_and_has_no_shared_password():
    lite, server = _values("eaexplorer.lite.env"), _values("eaexplorer.server.env")
    assert lite["EAX_DEPLOYMENT"] == "lite" and lite["EAX_HOSTNAME"] == "localhost"
    for bind in ("EAX_HTTPS_BIND", "EAX_HTTP_BIND", "EAX_MTLS_BIND"):
        assert lite[bind] == "127.0.0.1", bind
    made_here = [k for k, v in server.items() if v.startswith("change-me")]
    assert made_here and all(lite[k] == "change-me" for k in made_here)       # made strong and random by eax init lite
    assert "P^55w0rd1234&" not in (TEMPLATES / "eaexplorer.lite.env").read_text(encoding="utf-8")
    assert lite["EAX_SUPERSET_AUTH"] == "remote" and lite["EAX_LITE_REMOTE_USER"] == lite["EAX_LITE_USER"] == "eaadmin"
    assert lite["EAX_MAYAN_AUTH_BACKEND"].endswith("UsernamePassword") and lite["EAX_MAYAN_WEB_WORKERS"] == "1"
    assert lite["EAX_DOCUMENTS_OCR"] == "off"


def test_the_published_ports_can_be_bound_to_this_computer():
    proxy = yaml.safe_load((REPO / "docker-compose.yml").read_text())["services"]["proxy"]
    assert "${EAX_HTTPS_BIND:-0.0.0.0}:${EAX_HTTPS_PORT:-443}:443" in proxy["ports"]
    assert "${EAX_HTTP_BIND:-0.0.0.0}:${EAX_HTTP_PORT:-80}:80" in proxy["ports"]
    assert "${EAX_MTLS_BIND:-0.0.0.0}:${EAX_MTLS_PORT:-9443}:9443" in proxy["ports"]
    assert proxy["environment"]["EAX_LITE_REMOTE_USER"] == "${EAX_LITE_REMOTE_USER:-}"   # empty unless Lite


class _Override(dict):
    pass


def _lite_compose() -> dict:
    loader = type("L", (yaml.SafeLoader,), {})
    loader.add_constructor("!override", lambda ld, node: _Override(ld.construct_mapping(node, deep=True)))
    loader.add_constructor("!reset", lambda ld, node: None)
    return yaml.load((REPO / "deploy" / "compose" / "docker-compose.lite.yml").read_text(), Loader=loader)["services"]


def test_lite_starts_no_keycloak_and_documents_does_not_wait_for_it():
    svc = _lite_compose()
    assert svc["keycloak"]["profiles"] == ["keycloak"]                       # never started
    deps = svc["dms"]["depends_on"]
    assert isinstance(deps, _Override) and set(deps) == {"db", "dms-broker"}
    assert svc["dms"]["environment"]["MAYAN_GUNICORN_WORKERS"] == "1"
    assert svc["reports"]["environment"]["SERVER_WORKER_AMOUNT"] == "1"


# ---------------------------------------------------------------- eax init lite

def test_lite_uses_passwords_only():
    sys.path.insert(0, str(REPO))
    from eaxcli import main as M
    assert M.auth_mode([], "lite", tty=False) == ("password", "Lite uses passwords only")
    assert M.auth_mode(["--password"], "lite", tty=False)[0] == "password"
    with pytest.raises(M.Failure):
        M.auth_mode(["--certificate"], "lite", tty=False)


def test_init_makes_lites_passwords_and_asks_no_name():
    text = (REPO / "eaxcli" / "main.py").read_text(encoding="utf-8")
    init = text[text.index("def init(rest"):text.index("BASE_ASK = ")]
    assert 'kind_ not in ("laptop", "lite", "lab")' in init                  # no host name asked (the Lab too, D1171)
    assert 'if kind_ == "lite":' in init and "_ask_base_folder()" in init     # no base folder asked for Lite
    assert 'if kind_ != "laptop":' in init                                    # passwords made for Lite as for a server


# ---------------------------------------------------------------- no sign-in: the API's own token for Lite's one person

@pytest.fixture()
def lite(monkeypatch):
    monkeypatch.setenv("EAX_DEPLOYMENT", "lite")
    monkeypatch.setenv("EAX_BREAK_GLASS_PASSWORD", "a-long-random-value-made-at-install")
    monkeypatch.setenv("EAX_LITE_USER", "eaadmin")


def test_lite_signs_its_one_person_in_as_super_admin(lite):
    claims = auth.decode_token(auth.make_lite_token())
    assert claims["iss"] == auth.LITE_ISSUER and claims["eax_lite"] is True
    user = auth.user_from_claims(claims)
    assert user.username == "eaadmin" and user.roles == ["super-admin"] and not user.break_glass


def test_a_lite_token_is_refused_anywhere_else(lite, monkeypatch):
    token = auth.make_lite_token()
    monkeypatch.setenv("EAX_DEPLOYMENT", "laptop")
    with pytest.raises(jwt.InvalidTokenError):
        auth.decode_token(token)
    with pytest.raises(RuntimeError):
        auth.make_lite_token()


def test_a_lite_token_is_not_a_break_glass_token(lite):
    with pytest.raises(jwt.InvalidTokenError):                                # signed with another key
        jwt.decode(auth.make_lite_token(), auth.break_glass_key(), algorithms=["HS256"], audience="eax-api",
                   issuer=auth.BREAK_GLASS_ISSUER)
    bg = auth.decode_token(auth.make_break_glass_token())
    assert auth.user_from_claims(bg).break_glass is True


def test_the_session_is_given_on_lite_only(client, lite, monkeypatch):
    got = client.get("/api/v1/lite/session")
    assert got.status_code == 200 and got.get_json()["username"] == "eaadmin" and got.get_json()["token"]
    monkeypatch.setenv("EAX_DEPLOYMENT", "laptop")
    assert client.get("/api/v1/lite/session").status_code == 404


def test_lite_needs_no_keycloak_in_health(lite):
    assert health.check_keycloak()["status"] == "off"


def test_the_start_up_list_has_no_keycloak_on_lite(lite):
    from eax import startup_status as S
    assert "keycloak" not in S.core() and "keycloak" in S.CORE


# ---------------------------------------------------------------- Superset and the screens

def test_superset_signs_lites_person_in_from_the_front_door_only():
    cfg = (REPO / "deploy" / "superset" / "superset_config.py").read_text(encoding="utf-8")
    assert 'LITE = env("EAX_SUPERSET_AUTH") == "remote"' in cfg and "AUTH_REMOTE_USER if LITE" in cfg
    assert 'AUTH_REMOTE_USER_ENV_VAR = "HTTP_X_EAX_REMOTE_USER"' in cfg and "authremoteuserview = EaxRemoteUserView" in cfg
    tpl = (REPO / "deploy" / "proxy" / "templates" / "default.conf.template").read_text(encoding="utf-8")
    assert '"reports.${EAX_HOSTNAME}" "${EAX_LITE_REMOTE_USER}";' in tpl and 'default "";' in tpl
    assert "proxy_set_header X-EAX-Remote-User $eax_remote_user;" in tpl
    assert not re.search(r"location[^{]*\{[^}]*proxy_set_header X-EAX-Remote-User", tpl)   # never set per location


def test_the_screens_take_lites_session():
    js = (REPO / "services" / "web" / "src" / "auth.js").read_text(encoding="utf-8")
    assert 'export const isLite = () => config.deployment === "lite";' in js
    assert 'fetch("/api/v1/lite/session"' in js and "lite?.token" in js and "if (lite) return;" in js


# ---------------------------------------------------------------- R27.6 frozen screens, R27.7 the theme in the profile

def test_lites_person_picks_their_own_theme(monkeypatch):
    from eax import branding as B

    class Conn:
        def execute(self, *_a, **_k):
            return type("R", (), {"scalar": lambda self: {"theme": "standard", "personal": False}})()

    assert B.get_choice(Conn())["personal"] is False
    monkeypatch.setenv("EAX_DEPLOYMENT", "lite")
    assert B.get_choice(Conn())["personal"] is True


def test_the_screens_freeze_from_one_list():
    src = REPO / "services" / "web" / "src"
    lite = (src / "lite.js").read_text(encoding="utf-8")
    for key in ("banner", "branding", "settings-transfer", "users", "security", "secrets", "pairings", "self-test"):
        assert f'"{key}"' in lite, key
    assert "frozenHref(it.href)" in (src / "menu.js").read_text(encoding="utf-8")
    assert "it.frozen" in (src / "TopMenu.jsx").read_text(encoding="utf-8")
    assert "frozenHref(href(t[0]))" in (src / "PageNav.jsx").read_text(encoding="utf-8")
    assert "frozenHref(route) ? <NotInLite />" in (src / "App.jsx").read_text(encoding="utf-8")
    assert 'liteOk("model.hand-over")' in (src / "ModelAdmin.jsx").read_text(encoding="utf-8")
    assert 'liteOk("project.sign-off-link")' in (src / "Projects.jsx").read_text(encoding="utf-8")
    assert 'liteOk("webhooks")' in (src / "Notifications.jsx").read_text(encoding="utf-8")
    assert 'liteOk("calendar.subscribe")' in (src / "Calendar.jsx").read_text(encoding="utf-8")


# ---------------------------------------------------------------- R27.9 and R27.13 the tray app and its backups

def _tray():
    sys.path.insert(0, str(REPO / "lite" / "tray"))
    import eax_tray
    return eax_tray


def test_the_tray_app_finds_its_folder_and_changes_one_setting(tmp_path):
    T = _tray()
    (tmp_path / "eax.ps1").write_text("", encoding="utf-8")
    (tmp_path / "sub").mkdir()
    assert T.find_root(tmp_path / "sub" / "EA Explorer Lite.exe") == tmp_path
    text = "EAX_DEPLOYMENT=lite\nEAX_BACKUP_DIR=\n"
    assert T.read_setting(text, "EAX_DEPLOYMENT") == "lite"
    changed = T.with_setting(text, "EAX_BACKUP_DIR", "C:/Users/me/OneDrive/EA backups")
    assert "EAX_BACKUP_DIR=C:/Users/me/OneDrive/EA backups\n" in changed and changed.count("EAX_BACKUP_DIR") == 1
    assert T.with_setting("A=1\n", "B", "2") == "A=1\nB=2\n"
    with pytest.raises(ValueError):
        T.with_setting(text, "EAX_BACKUP_DIR", "x\nEAX_DEPLOYMENT=laptop")


def test_the_tray_app_runs_eax_underneath(tmp_path):
    T = _tray()
    cmd = T.eax_command(tmp_path, ["backup", "tray"])
    assert cmd[-2:] == ["backup", "tray"] and ("eax.ps1" in cmd[-3] or "eax.sh" in cmd[-3])


def test_the_daily_backup_keeps_the_last_ten():
    T = _tray()
    assert T.DAILY["keep"] == 10 and T.DAILY["enabled"] is True and T.DAILY["accept_maintenance"] is True
    from eax import backup_schedule as bs
    assert bs.matches(T.DAILY["cron"], __import__("datetime").datetime(2026, 12, 3, 12, 30))


def test_restore_offers_only_good_backups_newest_first():
    T = _tray()
    listing = {"infrastructure": {"infrastructure": [
        {"name": "20261201T123000Z-daily", "status": "ok", "created": "2026-12-01T12:30:00Z"},
        {"name": "20261203T123000Z-daily", "status": "ok", "created": "2026-12-03T12:30:00Z"},
        {"name": "20261202T123000Z-daily", "status": "failed", "created": "2026-12-02T12:30:00Z"}]}}
    assert T.backup_names(listing) == ["20261203T123000Z-daily", "20261201T123000Z-daily"]
    assert T.backup_names({}) == []


def test_start_with_windows_is_one_line():
    T = _tray()
    assert T.startup_script(r"C:\Lite\EA Explorer Lite.exe") == '@echo off\r\nstart "" "C:\\Lite\\EA Explorer Lite.exe"\r\n'


def test_the_tray_app_never_logs_a_token():
    src = (REPO / "lite" / "tray" / "eax_tray.py").read_text(encoding="utf-8")
    assert "log.info(\"%s\", token" not in src and "log.info(token" not in src and "print(token" not in src


# ---------------------------------------------------------------- R27.10 and R27.11 the Lite install, the deploy page

def test_the_lite_install_finds_or_installs_docker_and_shows_no_password():
    raw = (REPO / "deploy" / "repo" / "downloads" / "ea-explorer-lite.cmd").read_bytes()
    s = raw.decode("utf-8")
    assert b"\r\n" in raw and "eax.cmd init lite" in s and "eaexplorer-lite" in s
    assert "winget install -e --id Docker.DockerDesktop" in s and "docs.docker.com" in s     # never carried inside it
    assert '[version]"2.24.4"' in s and "small organisations" in s
    assert "EA-Explorer-Lite.exe" in s and "logins" not in s and "P^55" not in s


def test_the_deploy_page_has_a_lite_tile_and_guide():
    page = (REPO / "deploy" / "repo" / "index.html").read_text(encoding="utf-8")
    assert '{ id: "lite", guides: ["lite", "lab"], title: "EA Explorer Lite"' in page   # the Lab's guide too (D1171) and "function renderLite()" in page
    assert 'basicDownload("cmd", "lite", liteVersion())' in page                 # D1088
    sys.path.insert(0, str(REPO))
    from eaxcli import setup as S
    assert "lite" in S.BY_ID
    assert (REPO / "docs" / "guides" / "lite.md").read_text(encoding="utf-8").replace("\r\n", "\n") == S.markdown("lite")
    assert '"lite"]' in (REPO / "tools" / "deploy_repo.py").read_text(encoding="utf-8")   # the tray app's source goes too
    assert "lite/dist/" in (REPO / ".gitignore").read_text(encoding="utf-8")


# ---------------------------------------------------------------- D1086 Lite on Windows only for now

def test_lite_is_windows_only_for_now():
    sys.path.insert(0, str(REPO))
    from eaxcli import setup as S
    lite = next(g for g in S.listing() if g["id"] == "lite")
    assert lite["windows_only"] and all(not st["unix"] for st in lite["steps"])
    assert "Linux or macOS" not in S.markdown("lite") and "Linux or macOS" in S.markdown("laptop")
    assert "EA Explorer Lite runs on Windows only for now" in (REPO / "eax.sh").read_text(encoding="utf-8")
    assert 'g.windows_only ? "windows"' in (REPO / "deploy" / "repo" / "index.html").read_text(encoding="utf-8")


def test_the_lite_tile_offers_lite_releases_and_a_release_candidate():
    """D1088: Lite came in 16.0.0; the page's own release is offered while it is newer than every published one."""
    page = (REPO / "deploy" / "repo" / "index.html").read_text(encoding="utf-8")
    assert 'const LITE_FROM = "16.0.0";' in page and "${liteVersionHtml()}" in page
    assert 'basicDownload("cmd", "lite", liteVersion())' in page
    assert "if (!candidate) text = text.replace(" in page          # a release candidate keeps the deploy repository's main
    assert "if (!IN_APP && !candidate)" in page


def test_the_installers_powershell_has_no_variable_before_a_colon():
    """D1089: "$cv:" in a PowerShell string is read as a drive ($cv:...) and stops the script before it starts."""
    for name in ("ea-explorer-lite.cmd", "ea-explorer-basic.cmd"):
        s = (REPO / "deploy" / "repo" / "downloads" / name).read_text(encoding="utf-8")
        bad = [m.group(0) for m in re.finditer(r"\$(\w+):(?!:)", s) if m.group(1).lower() not in ("env", "global", "script", "using")]
        assert not bad, (name, bad)


def test_the_start_waits_for_keycloak_only_where_there_is_one():
    """D1092: Lite has no Keycloak, so the core's wait needs the API alone (it waited the whole 15 minutes)."""
    ps = (REPO / "eax.ps1").read_text(encoding="utf-8")
    assert "function Wait-Core([int]$Minutes = 15, [int]$Want = 2)" in ps and "$rows.Count -ge $Want" in ps
    assert 'Wait-Core -Want $(if ($t.First -contains "keycloak") { 2 } else { 1 })' in ps


def test_documents_on_lite_is_told_how_long_a_session_lasts():
    """D1093: Mayan's user name and password sign-in needs maximum_session_length ("{}" stopped it at its start)."""
    import json
    dms = _lite_compose()["dms"]["environment"]
    args = json.loads(dms["MAYAN_AUTHENTICATION_BACKEND_ARGUMENTS"])
    assert args == {"maximum_session_length": 2592000}                        # Mayan's own default: 30 days


def test_lite_loads_the_sample_data_as_a_laptop_does():
    """D1094: the sample models, projects and content on Lite too; the test runs and test users' roles laptop only."""
    later = (REPO / "services" / "api" / "eax" / "seed" / "later.py").read_text(encoding="utf-8")
    assert 'samples = settings.deployment in ("laptop", "lite") and with_sample' in later
    assert later.count("    if samples:") == 3 and 'steps.append(("Sample architecture project", sample_project))' in later
    tests_step = later.index("sample_tests))")
    assert later.rfind("    if laptop:", 0, tests_step) > later.rfind("    if samples:", 0, tests_step)   # test runs: laptop only
    demo = (REPO / "services" / "api" / "eax" / "seed" / "versions_demo.py").read_text(encoding="utf-8")
    assert 'get_settings().deployment not in ("laptop", "lite")' in demo
    assert _values("eaexplorer.lite.env")["EAX_SEED_SAMPLE"] == "true"


def test_full_test_findings_of_3_dec_put_right():
    """D1096: the full test of 3 Dec 2026 found Lite's template with the laptop's password twice, a token read before it
    was checked, and the GitHub addresses refused only after the sign-in."""
    lite = (REPO / "deploy" / "templates" / "eaexplorer.lite.env").read_text(encoding="utf-8")
    assert "\nEAX_REPLICATION_PASSWORD=\n" in lite.replace("\r\n", "\n") and "\nEAX_CHANGELOG_DB_URL=\n" in lite.replace("\r\n", "\n")
    authpy = (REPO / "services" / "api" / "eax" / "auth.py").read_text(encoding="utf-8")
    assert '"verify_signature": False' not in authpy
    git = (REPO / "services" / "api" / "eax" / "api" / "lite_git.py").read_text(encoding="utf-8")
    assert "@blp.before_request" in git and 'message="Not found."' not in git
