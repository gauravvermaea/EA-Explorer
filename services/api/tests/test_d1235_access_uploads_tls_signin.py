"""Four more kinds of security test (D1235; owner, 18 Dec 2026, 19:25: "build 1-4"): whose data (the account with no
role tries every write on someone else's thing), malicious uploads (and the zip bomb they found), TLS and the
containers' settings, and the sign-in settings with a real lockout."""

from __future__ import annotations

import io
import json
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eax import sheets  # noqa: E402
from eax.metamodel_edit import EditError  # noqa: E402
from eax.testing import api_writes as W  # noqa: E402
from eax.testing import attack_scope, security_gate, signin_check  # noqa: E402
from eax.testing import upload_attacks as U  # noqa: E402


def _ops():
    import importlib.util
    spec = importlib.util.spec_from_file_location("attackscans", REPO / "services/ops/attackscans.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ---------------------------------------------------------------- 1. whose data
IDS = {"model": "M1", "other_model": "M2", "project": "P1", "entity": "E1", "sid": "S"}


def test_what_belongs_to_someone_is_tried_by_the_account_with_no_role():
    w = lambda **k: {"area": "x", "what": "y", "method": "post", "who": "architect", **k}  # noqa: E731
    assert W.owned(w(path="/api/v1/models/M1/content/entities"), IDS)
    assert W.owned(w(path="/api/v1/projects/P1/tasks"), IDS)
    assert W.owned(w(path="/api/v1/service-desk/tickets/{ticket}"), IDS)          # someone's ticket
    assert W.owned(w(path="/api/v1/me/saved-views/{sview}", method="delete"), IDS)  # someone's saved view
    assert not W.owned(w(path="/api/v1/surveys"), IDS)                             # nothing of anyone's in the path
    assert not W.owned(w(path="/api/v1/admin/sizing/{sizing}/json"), IDS)          # the API matrix does /admin/
    assert not W.owned(w(path="/api/v1/models/M1/x", refused=True), IDS)           # already a refusal
    assert not W.owned(w(path="/api/v1/models/M1/x", who="no-role"), IDS)
    assert not W.owned(w(path="/api/v1/models/M1/x", data="deliveries/good.xlsx"), IDS)
    assert not W.owned(w(path="/api/v1/admin/tests/{thisrun}/report", area="self-test"), IDS)


@pytest.mark.parametrize("method,status,outcome", [
    ("post", 403, "passed"), ("delete", 404, "passed"), ("patch", 401, "passed"), ("post", 400, "warning"),
    ("post", 201, "failed"), ("delete", 204, "failed"), ("get", 200, "warning"), ("get", 500, "failed")])
def test_judged(method, status, outcome):
    assert W.judge_access(method, status)[0] == outcome


def test_tried_first_with_the_same_body_and_recorded_as_an_attack(monkeypatch):
    calls, got = [], []
    monkeypatch.setattr(W, "plan", lambda ids, sid: [
        {"area": "content", "what": "create an entity", "method": "post", "path": "/api/v1/models/M1/content/entities",
         "body": {"name": "x"}, "who": "model-admin", "ok": {201}}])

    def fake(base, method, path, token, body=None, timeout=60):
        calls.append((token, method, path, body))
        return (201, {"id": "e"}) if token == "MA" else (403, {"message": "no"})
    monkeypatch.setattr(W, "call", fake)
    W.run("http://api", {"model-admin": "MA", "no-role": "NR"}, IDS, lambda *a, **k: got.append(a))
    assert calls[0] == ("NR", "post", "/api/v1/models/M1/content/entities", {"name": "x"}) and calls[1][0] == "MA"
    assert got[0][0] == "attack: access: content: create an entity" and got[0][1] == "passed"
    assert got[1][0] == "write content: create an entity" and got[1][1] == "passed"


def test_not_tried_in_a_repeat_or_without_the_account(monkeypatch):
    calls = []
    monkeypatch.setattr(W, "plan", lambda ids, sid: [
        {"area": "content", "what": "edit", "method": "patch", "path": "/api/v1/models/M1/x", "who": "model-admin", "ok": {200}}])
    monkeypatch.setattr(W, "call", lambda *a, **k: calls.append(a[3]) or (200, {}))
    W.run("http://api", {"model-admin": "MA"}, IDS, lambda *a, **k: None)
    W.run("http://api", {"model-admin": "MA", "no-role": "NR"}, IDS, lambda *a, **k: None, only={"write content: edit"})
    assert calls == ["MA", "MA"]


# ---------------------------------------------------------------- 2. malicious uploads, and the zip bomb they found
def test_the_files_are_what_they_say():
    for make in (U.xxe_workbook, U.laughs_workbook):
        z = zipfile.ZipFile(io.BytesIO(make()))
        assert "<!DOCTYPE" in z.read("xl/worksheets/sheet1.xml").decode()
    assert "file:///etc/passwd" in zipfile.ZipFile(io.BytesIO(U.xxe_workbook())).read("xl/worksheets/sheet1.xml").decode()
    names = zipfile.ZipFile(io.BytesIO(U.climbing_zip())).namelist()
    assert all(n.startswith("../../") for n in names)
    bomb = U.zip_bomb(mb=8)
    info = zipfile.ZipFile(io.BytesIO(bomb)).getinfo("data.csv")
    assert info.file_size > 8 * 1024 * 1024 and len(bomb) < 100 * 1024


def test_a_zip_bomb_is_refused_before_anything_is_read():
    with pytest.raises(EditError) as e:
        sheets.check_zip(U.zip_bomb(mb=8), "attack-bomb.zip")
    assert "times its size" in str(e.value) and e.value.status == 413
    with pytest.raises(EditError):
        sheets.read(U.zip_bomb(mb=8), "attack-bomb.zip")
    with pytest.raises(EditError):
        sheets.read(U.zip_bomb(mb=8), "attack-bomb.xlsx")


def test_too_much_or_too_many_is_refused_and_real_data_is_not(monkeypatch):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("master.csv", "file,kind,entity_type\n")
        z.writestr("data.csv", "".join(f"App {i},owner {i * 7},{i * 13 % 97}\n" for i in range(40000)))
    sheets.check_zip(buf.getvalue())                                    # a real CSV set: through
    monkeypatch.setattr(sheets, "MAX_UNPACKED", 1000)
    with pytest.raises(EditError, match="unpacks to"):
        sheets.check_zip(buf.getvalue())
    monkeypatch.setattr(sheets, "MAX_UNPACKED", 10 ** 12)
    monkeypatch.setattr(sheets, "MAX_MEMBERS", 1)
    with pytest.raises(EditError, match="holds 2 files"):
        sheets.check_zip(buf.getvalue())
    sheets.check_zip(b"not a zip")                                      # the reader says why


def test_kept_images_and_files_judged():
    assert U.served_safely({"content-security-policy": "default-src 'none'; style-src 'unsafe-inline'",
                            "x-content-type-options": "nosniff"})[0]
    assert not U.served_safely({"content-security-policy": "default-src 'none'"})[0]
    assert not U.served_safely({"x-content-type-options": "nosniff"})[0]
    assert U.downloaded_safely({"content-disposition": "attachment; filename*=UTF-8''attack.html"})[0]
    assert not U.downloaded_safely({"content-type": "text/html"})[0]


def test_deliveries_refused_kept_harmlessly_or_failed(monkeypatch):
    got, asked = [], []
    answers = iter([(201, {}, b'{"id": "src"}'), (400, {}, b"{}"), (202, {}, b'{"load": {"id": "L1"}}'),
                    (500, {}, b"boom"), (413, {}, b"{}")])
    loads = {"L1": b'{"status": "failed", "message": "This file cannot be read"}'}

    def ask(base, method, path, token, body=None, files=None, timeout=300):
        asked.append((method, path))
        if path.startswith("/api/v1/loads/") and method == "GET":
            return 200, {}, loads[path.split("/")[4]]
        if path.endswith("/decline") or method == "PATCH":
            return 200, {}, b"{}"
        return next(answers)
    monkeypatch.setattr(U, "ask", ask)
    U.deliveries("http://api", "T", "M1", "self_test_S", lambda *a: got.append(a[:2]), wait=1)
    assert [o for _n, o in got] == ["passed", "passed", "failed", "passed"]
    assert ("POST", "/api/v1/loads/L1/decline") in asked and asked[-1][0] == "PATCH"     # the source switched off
    loads["L1"] = json.dumps({"status": "previewed", "rows": [U.LEAK_MARK]}).encode()
    assert U._kept_load("http://api", "T", "L1", 1)[0] == "failed"


def test_icons_and_project_uploads(monkeypatch):
    got = []
    safe = {"content-security-policy": "default-src 'none'", "x-content-type-options": "nosniff"}

    def ask(base, method, path, token, body=None, files=None, timeout=300):
        if method == "POST" and path.endswith("/icon"):
            return (400, {}, b"{}") if "script" in files["file"][1].decode() else (200, {}, b"{}")
        if method == "GET" and path.endswith("/icon"):
            return 200, safe, b"<svg/>"
        if method == "POST" and path.endswith("/other-uploads"):
            return 201, {}, b'{"uploads": [{"id": "D1"}]}'
        if method == "GET" and path.endswith("/download"):
            return 200, {"content-disposition": "attachment; filename=x"}, b""
        return 200, {}, b"{}"
    monkeypatch.setattr(U, "ask", ask)
    U.entity_icons("http://api", "T", "M1", "E1", lambda *a: got.append(a[:2]))
    U.project_uploads("http://api", "T", "P1", lambda *a: got.append(a[:2]))
    assert len(got) == len(U.SVGS) + 2 and all(o == "passed" for _n, o in got)


def test_the_look_is_put_back_when_a_check_changed_it(monkeypatch):
    got, calls = [], []

    def ask(base, method, path, token, body=None, files=None, timeout=300):
        calls.append((method, path))
        if path == "/api/v1/branding/logo":
            return 200, {"content-type": "image/png"}, b"\x89PNGold"
        if path == "/api/v1/admin/branding/logo" and method == "POST":
            return 200, {}, b"{}"                                       # kept by mistake
        return 400, {}, b"{}"
    monkeypatch.setattr(U, "ask", ask)
    U.the_look("http://api", "SA", "self_test_S", lambda *a: got.append(a[:2]))
    assert got[0] == ("attack: upload: a logo SVG with a script", "failed")
    assert calls.count(("POST", "/api/v1/admin/branding/logo")) == 2         # the old logo put back
    assert all(o == "passed" for _n, o in got[1:])


def test_wired_into_the_attacks():
    text = (ROOT / "eax/testing/attacks.py").read_text(encoding="utf-8")
    assert "upload_attacks.run(base, tokens, ids, record)" in text and "signin_check.run(record" in text


# ---------------------------------------------------------------- 3. TLS and the containers' settings
def test_testssl_and_the_configuration_scan_run_with_the_other_scanners():
    ops = _ops()
    assert "testssl" in ops.IMAGES and "trivy" in ops.IMAGES and "https://proxy:443" in ops.TESTSSL
    ran = []

    def run(args, timeout=0, env=None):
        ran.append(args)
        return 0, ""
    ops.testssl("/w/tests/run", "eax_frontend", lambda *_: None, run)
    ops.dockerfiles("/w/tests/run", "/repo", lambda *_: None, run)
    assert "--network" in ran[0] and "--jsonfile" in ran[0] and ran[1][-1] == "/src/services" and "config" in ran[1]
    src = (REPO / "services/ops/attackscans.py").read_text(encoding="utf-8")
    assert 'container_settings(here, H["containers"]()' in src


def test_a_containers_settings_become_findings():
    ops = _ops()
    info = {"HostConfig": {"Privileged": True, "NetworkMode": "host", "CapAdd": ["SYS_ADMIN"],
                           "PortBindings": {"5432/tcp": [{"HostIp": "0.0.0.0", "HostPort": "5432"}]},
                           "SecurityOpt": ["seccomp=unconfined"]},
            "Config": {"User": ""}, "Mounts": [{"Source": "/var/run/docker.sock"}]}
    ids = {f["id"]: f["severity"] for f in ops.container_findings({"service": "db"}, info)}
    assert ids == {"containers:privileged": "high", "containers:host-network": "high", "containers:capabilities": "high",
                   "containers:open-port": "medium", "containers:unconfined": "high", "containers:docker-socket": "high",
                   "containers:root": "low"}
    calm = {"HostConfig": {"PortBindings": {"443/tcp": [{"HostIp": ""}]}}, "Config": {"User": "eax"}}
    assert ops.container_findings({"service": "proxy"}, calm) == []          # the front door is meant to be reached


def test_the_gate_reads_them_and_a_laptops_own_certificate_is_not_a_failure(tmp_path):
    (tmp_path / "testssl.json").write_text(json.dumps([
        {"id": "cert_chain_of_trust", "severity": "CRITICAL", "finding": "failed (self signed)", "ip": "proxy/1.2.3.4", "port": "443"},
        {"id": "SSLv3", "severity": "HIGH", "finding": "offered"}, {"id": "cipher_order", "severity": "OK", "finding": "ok"}]))
    (tmp_path / "dockerfiles.json").write_text(json.dumps({"Results": [{"Target": "ops/Dockerfile", "Misconfigurations": [
        {"ID": "DS002", "Severity": "HIGH", "Title": "Image user should not be 'root'", "Status": "FAIL"},
        {"ID": "DS026", "Severity": "LOW", "Title": "No HEALTHCHECK", "Status": "PASS"}]}]}))
    (tmp_path / "containers-config.json").write_text(json.dumps([
        {"id": "containers:docker-socket", "severity": "high", "title": "socket", "where": "ops", "fix": True}]))
    found = security_gate.collect(tmp_path)
    by = {f["id"]: f for f in found if f["source"] in ("testssl", "dockerfiles", "containers")}
    assert by["testssl:cert_chain_of_trust"]["severity"] == "medium" and by["testssl:SSLv3"]["severity"] == "high"
    assert "testssl:cipher_order" not in by and by["dockerfile:DS-0002"]["where"] == "ops/Dockerfile"   # one form (D1243)
    g = security_gate.gate(found, security_gate.accepted())
    failing = {f["id"] for f in g["failing"]}
    assert failing == {"testssl:SSLv3"}                         # the socket and ops' root are accepted, by design (D183)
    assert {r[2] for r in attack_scope.REPORTS} >= {"testssl.json", "dockerfiles.json", "containers-config.json"}


# ---------------------------------------------------------------- 4. sign-in settings and a real lockout
def _realm():
    raw = (REPO / "deploy/keycloak/realm-eaexplorer.json.tmpl").read_text(encoding="utf-8")
    import re
    raw = re.sub(r":\s*\$\{[A-Z0-9_]+\}(\s*[,\n])", r": true\1", raw)       # an unquoted value (true or false)
    return json.loads(re.sub(r"\$\{[A-Z0-9_]+\}", "x", raw))


def test_the_shipped_realm_against_the_policy():
    realm = _realm()
    got = {n.removeprefix("attack: sign-in: "): (o, w) for n, o, w in signin_check.judge_realm(realm, realm.get("clients"))}
    assert got["brute-force protection is on"][0] == "passed"
    assert got["nobody may register themselves"][0] == "passed" and got["TLS is required"][0] == "passed"
    assert got["the clients allow nothing loose"][0] == "passed", got["the clients allow nothing loose"]
    assert got["access tokens are short-lived"][0] == "passed"
    # not set in the shipped realm: noted, not a warning (owner, 19:42: real installations use SSO or MFA)
    assert got["a password policy asks for long passwords"][0] == "passed"
    assert "noted" in got["a password policy asks for long passwords"][1]


def test_loose_settings_fail():
    realm = {"bruteForceProtected": False, "registrationAllowed": True, "sslRequired": "none", "accessTokenLifespan": 7200,
             "passwordPolicy": "length(14) and digits(1)", "failureFactor": 5, "ssoSessionMaxLifespan": 3600}
    clients = [{"clientId": "a", "implicitFlowEnabled": True}, {"clientId": "b", "redirectUris": ["*"]},
               {"clientId": "c", "publicClient": True, "directAccessGrantsEnabled": True},
               {"clientId": "eax-odata", "publicClient": True, "directAccessGrantsEnabled": True}]
    got = {n.removeprefix("attack: sign-in: "): (o, w) for n, o, w in signin_check.judge_realm(realm, clients)}
    for name in ("brute-force protection is on", "nobody may register themselves", "TLS is required",
                 "access tokens are short-lived", "the clients allow nothing loose"):
        assert got[name][0] == "failed", name
    assert "a: the implicit flow" in got["the clients allow nothing loose"][1] and "eax-odata" not in got["the clients allow nothing loose"][1]
    assert got["a password policy asks for long passwords"][0] == "passed" and signin_check.policy_length("length(14)") == 14


class _KC:
    base, realm, token = "http://kc/auth", "eaexplorer", "t"

    def __init__(self, locks=True, right=401):
        self.locks, self.right, self.calls, self.removed = locks, right, [], []

    def make(self, username, password, role):
        self.password = password
        return "U1"

    def remove(self, uid):
        self.removed.append(uid)
        return True

    def _call(self, method, path, body=None, form=None):
        self.calls.append((method, path))
        if form:
            return (self.right if form["password"] == self.password else 401), {}, {}
        if path.startswith("/attack-detection/") and method == "GET":
            return 200, {"disabled": self.locks}, {}
        return 204, None, {}


def test_a_user_made_for_it_is_locked_and_removed_again():
    got, kc = [], _KC()
    signin_check.lockout(kc, "S", 6, lambda *a: got.append(a[:2]), pause=0)
    assert got == [("attack: sign-in: an account is locked after too many wrong passwords", "passed"),
                   ("attack: sign-in: a locked account refuses even the right password", "passed")]
    assert sum(1 for c in kc.calls if c[0] == "POST") == 7 and kc.removed == ["U1"]
    assert ("DELETE", "/attack-detection/brute-force/users/U1") in kc.calls
    got, kc = [], _KC(locks=False, right=200)
    signin_check.lockout(kc, "S", 6, lambda *a: got.append(a[:2]), pause=0)
    assert [o for _n, o in got] == ["failed", "failed"] and kc.removed == ["U1"]
