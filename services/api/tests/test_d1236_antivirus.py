"""Virus scanning of every upload with ClamAV, off by default (D1236; owner, 18 Dec 2026, 19:31 to 19:41: "How do we
know someone didnt upload a virus"; "with warning that the container is off"; "during testing add test to turn it on,
ensure a file is uploaded and checked by it"; "On the file screens show a logo its been scanned by clam av"; "Also add a
manual test"; "off by default and one test tries it and turns it off again")."""

from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eax import antivirus as AV  # noqa: E402
from eax import services  # noqa: E402
from eax.metamodel_edit import EditError  # noqa: E402


class _Sock:
    def __init__(self, reply: bytes):
        self.sent, self.reply = b"", reply

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def sendall(self, b):
        self.sent += b

    def recv(self, n):
        r, self.reply = self.reply[:n], self.reply[n:]
        return r


def _connect(replies: dict):
    socks = []

    def connect(addr, timeout=None):
        assert addr == (AV.HOST, AV.PORT)
        s = _Sock(b"")
        socks.append(s)
        s.recv = lambda n, s=s: _reply(s, replies, n)
        return s
    connect.socks = socks
    return connect


def _reply(s, replies, n):
    if not hasattr(s, "_out"):
        s._out = next((v for k, v in replies.items() if s.sent.startswith(k)), b"")
    r, s._out = s._out[:n], s._out[n:]
    return r


@pytest.fixture
def scanning_on(monkeypatch):
    monkeypatch.setattr(services, "enabled", lambda key: key == "antivirus")


def test_off_on_a_laptop_only(monkeypatch, tmp_path):
    # owner, 18 Dec 2026, 19:51: "It should only be off in Laptop mode, everywhere else it will be on"
    monkeypatch.setattr(services, "FILES", [tmp_path / "none.env"])
    monkeypatch.delenv("EAX_SERVICE_ANTIVIRUS", raising=False)
    monkeypatch.setenv("EAX_DEPLOYMENT", "laptop")
    assert services.enabled("antivirus") is False and services.enabled("reports") is True
    monkeypatch.setenv("EAX_DEPLOYMENT", "server")
    assert services.enabled("antivirus") is True
    assert services.default_for("antivirus", "laptop") == "off" and services.default_for("antivirus", "server") == "on"
    assert services.default_for("reports", "laptop") == "on"
    assert "antivirus" in services.SERVICES and services.SERVICES["antivirus"][3] == ["clamav"]
    for name, value in (("eaexplorer.laptop.env", "off"), ("eaexplorer.server.env", "on")):
        assert f"\nEAX_SERVICE_ANTIVIRUS={value}" in (REPO / "deploy/templates" / name).read_text(encoding="utf-8"), name


def test_not_in_lite_or_the_lab(monkeypatch, tmp_path):
    # owner, 18 Dec 2026, 19:54: "Lite and Lab will not use antivirus, please remove them"
    for name in ("eaexplorer.lite.env", "eaexplorer.lab.env"):
        text = (REPO / "deploy/templates" / name).read_text(encoding="utf-8")
        assert "EAX_SERVICE_ANTIVIRUS" not in text and "EAX_DEPLOYMENT=lite" in text, name
    monkeypatch.setattr(services, "FILES", [tmp_path / "none.env"])
    monkeypatch.setenv("EAX_DEPLOYMENT", "lite")
    monkeypatch.setenv("EAX_SERVICE_ANTIVIRUS", "on")                  # even set on: not there
    assert services.enabled("antivirus") is False and services.used("antivirus") is False
    assert "antivirus" not in [s["key"] for s in services.describe()] and services.enabled("reports") is True
    stack = (REPO / "eaxcli/stack.py").read_text(encoding="utf-8")
    assert "def not_used()" in stack and "s not in off and s not in unused" in stack and '"pull", "--ignore-buildable", "--quiet", *wanted' in stack
    assert 'if key in NOT_IN and kind in NOT_IN[key]' in (REPO / "services/ops/ops.py").read_text(encoding="utf-8")
    ops = (REPO / "services/ops/ops.py").read_text(encoding="utf-8")
    assert '"antivirus": ("EAX_SERVICE_ANTIVIRUS", ["clamav"])' in ops and '(v.get("EAX_DEPLOYMENT") or "laptop")' in ops
    stack = (REPO / "eaxcli/stack.py").read_text(encoding="utf-8")
    assert '"antivirus": ("EAX_SERVICE_ANTIVIRUS", ["clamav"])' in stack and 'OFF_BY_DEFAULT and laptop' in stack


def test_the_container():
    import yaml
    compose = yaml.safe_load((REPO / "docker-compose.yml").read_text(encoding="utf-8"))
    c = compose["services"]["clamav"]
    assert "clamav/clamav" in c["image"] and "backend" in c["networks"] and "eax-clamav:/var/lib/clamav" in c["volumes"]
    assert c["environment"]["CLAMD_CONF_StreamMaxLength"] == "200M" and "clamdcheck.sh" in c["healthcheck"]["test"]
    assert "eax-clamav" in compose["volumes"]


def test_a_clean_file_passes_and_is_sent_as_clamd_reads_it(scanning_on):
    connect = _connect({b"zINSTREAM": b"stream: OK\0", b"zVERSION": b"ClamAV 1.4.1/27490\0"})
    got = AV.scan(b"x" * (AV.CHUNK + 10), "notes.txt", connect)
    assert got["scanned"] and got["clean"] and got["engine"] == "ClamAV 1.4.1/27490" and len(got["sha256"]) == 64
    sent = connect.socks[0].sent
    assert sent.startswith(b"zINSTREAM\0" + struct.pack("!L", AV.CHUNK)) and sent.endswith(struct.pack("!L", 10) + b"x" * 10 + struct.pack("!L", 0))


def test_a_virus_is_refused_by_name_and_audited(scanning_on, monkeypatch):
    seen = []
    monkeypatch.setattr(AV, "_audit", lambda name, virus, sha: seen.append((name, virus)))
    with pytest.raises(AV.VirusFound) as e:
        AV.scan(AV.EICAR, "eicar.txt", _connect({b"zINSTREAM": b"stream: Eicar-Test-Signature FOUND\0"}))
    assert e.value.status == 422 and "Eicar-Test-Signature" in str(e.value) and "not kept" in str(e.value)
    assert seen == [("eicar.txt", "Eicar-Test-Signature")]


def test_on_but_not_answering_is_the_admins_choice(scanning_on, monkeypatch):
    # owner, 18 Dec 2026, 19:53: "this needs to be an admin setting, what to do. By default enable documents to be uploaded"
    def down(addr, timeout=None):
        raise ConnectionRefusedError("no")
    monkeypatch.setattr(AV, "when_down", lambda: "keep")
    got = AV.scan(b"x", "a.txt", down)
    assert got["scanned"] is False and "not answering" in got["why"]              # kept, without the mark
    assert AV.status(down)["answering"] is False and "kept unchecked" in AV.status(down)["warning"]
    monkeypatch.setattr(AV, "when_down", lambda: "refuse")
    with pytest.raises(EditError) as e:
        AV.scan(b"x", "a.txt", down)
    assert e.value.status == 503 and "not answering" in str(e.value)
    assert "refused" in AV.status(down)["warning"]


def test_the_setting_defaults_to_keep():
    text = (REPO / "services/api/eax/settings.py").read_text(encoding="utf-8")
    assert '"antivirus_unavailable": ("security", "Virus scan: while ClamAV is not answering", "choice", "keep", ["keep", "refuse"]' in text


def test_off_too_big_or_over_clamav_limit_is_kept_without_the_mark(monkeypatch, scanning_on):
    monkeypatch.setattr(AV, "MAX_BYTES", 5)
    assert AV.scan(b"123456", "big.bin", _connect({}))["scanned"] is False
    monkeypatch.setattr(AV, "MAX_BYTES", 10 ** 9)
    assert AV.scan(b"1", "a", _connect({b"zINSTREAM": b"INSTREAM size limit exceeded. ERROR\0"}))["scanned"] is False
    monkeypatch.setattr(services, "enabled", lambda key: False)
    assert AV.scan(b"1", "a", _connect({}))["scanned"] is False
    st = AV.status(_connect({}))
    assert st["on"] is False and "not checked for viruses" in st["warning"]


def test_every_way_in_is_scanned_first():
    eax = REPO / "services/api/eax"
    mayan = (eax / "mayan.py").read_text(encoding="utf-8")
    up = mayan.split("def upload(", 1)[1].split("\ndef ", 1)[0]
    assert up.index("antivirus.scan(content, file_name)") < up.index('_request("POST", "/documents/upload/"') \
        < up.index("antivirus.record(doc.get(\"id\"), file_name, checked)")
    nv = mayan.split("def new_version(", 1)[1].split("\ndef ", 1)[0]
    assert nv.index("antivirus.scan(content, file_name)") < nv.index("_request(") < nv.index("antivirus.record(document_id")
    assert "antivirus.scan(content, name)" in (eax / "deliveries.py").read_text(encoding="utf-8")
    assert "antivirus.scan(data, name)" in (eax / "servicedesk.py").read_text(encoding="utf-8")
    assert "antivirus.scan(data, f.filename)" in (eax / "api/backups.py").read_text(encoding="utf-8")


def test_the_mark_comes_from_the_newest_scan_of_the_newest_file():
    sql = AV.mark_columns()
    assert "core.file_scans" in sql and "ORDER BY s.id DESC LIMIT 1" in sql and "AS scanned_by" in sql and "AS scanned_at" in sql
    eax = REPO / "services/api/eax"
    assert "antivirus.mark_columns()" in (eax / "projects.py").read_text(encoding="utf-8")
    other = (eax / "other_uploads.py").read_text(encoding="utf-8")
    assert "antivirus.mark_columns()" in other and '"virus_scan": {"on": antivirus.on(), "chosen": not antivirus.on()}' in other
    mig = (REPO / "services/api/migrations/sql/0149_virus_scans.sql").read_text(encoding="utf-8")
    assert "CREATE TABLE IF NOT EXISTS core.file_scans" in mig and "'not scanned'" in mig
    assert 'down_revision = "0148_release_19_5_0"' in (REPO / "services/api/migrations/versions/0149_virus_scans.py").read_text()


def test_the_screens_show_the_mark_and_the_warning():
    web = REPO / "services/web/src"
    v = (web / "VirusScan.jsx").read_text(encoding="utf-8")
    assert "🛡 Scanned by ClamAV" in v and "Virus scanning is switched off: uploaded files are not checked" in v
    assert "<ScannedMark by={u.scanned_by} at={u.scanned_at} />" in (web / "OtherDocs.jsx").read_text(encoding="utf-8")
    p = (web / "Projects.jsx").read_text(encoding="utf-8")
    assert "<ScannedMark by={d.scanned_by} at={d.scanned_at} />" in p and "<VirusScanOff scan={p.virus_scan} />" in p
    assert ".scanned-mark" in (web / "styles.css").read_text(encoding="utf-8")
    assert '@blp.route("/antivirus")' in (REPO / "services/api/eax/api/admin.py").read_text(encoding="utf-8")


def test_the_manual_test():
    steps = (REPO / "manual-tests/11-other-manual-checks/STEPS.md").read_text(encoding="utf-8")
    assert "Virus scanning off (D1236)" in steps and "Virus scanning on (D1236)" in steps and "Scanned by ClamAV" in steps
    assert "Virus scanning on (D1236)" in (REPO / "manual-tests/cases.json").read_text(encoding="utf-8")


# ---------------------------------------------------------------- the self-test's check
class _API:
    def __init__(self, was_on=False, answers=True, virus_refused=True, marked=True):
        self.was_on, self.answers, self.virus_refused, self.marked = was_on, answers, virus_refused, marked
        self.calls, self.on = [], was_on

    def __call__(self, base, method, path, token, body=None, files=None, timeout=300):
        self.calls.append((method, path, (body or {}).get("on") if isinstance(body, dict) else None))
        if path == "/api/v1/admin/services":
            return 200, {}, json.dumps({"services": [{"key": "antivirus", "on": self.was_on}]}).encode()
        if path == "/api/v1/admin/services/antivirus":
            self.on = body["on"]
            return 202, {}, b"{}"
        if path == "/api/v1/antivirus":
            return 200, {}, json.dumps({"on": self.on, "answering": self.on and self.answers, "engine": "ClamAV 1.4"}).encode()
        if method == "POST" and path.endswith("/other-uploads"):
            if files["file"][0] == "eicar-test.txt":
                return (422, {}, b'{"message": "eicar-test.txt holds a virus (Eicar-Test-Signature)"}') if self.virus_refused \
                    else (201, {}, b'{"uploads": [{"id": "BAD"}]}')
            self.clean = files["file"][1]
            return 201, {}, b'{"uploads": [{"id": "D1"}]}'
        if method == "GET" and path.endswith("/other-uploads"):
            return 200, {}, json.dumps({"uploads": [{"id": "D1", "scanned_by": "ClamAV 1.4" if self.marked else None}]}).encode()
        if path.endswith("/download"):
            return 200, {}, self.clean
        return 200, {}, b"{}"


def _run(monkeypatch, api, wait=1.0):
    from eax.testing import antivirus_check as C
    from eax.testing import upload_attacks as U
    monkeypatch.setattr(C, "ask", api)
    monkeypatch.setattr(U, "ask", api)      # when_stored asks through upload_attacks (D1243; D1254)
    got = []
    C.run("http://api", {"super-admin": "SA", "architect": "AR"}, {"project": "P1"}, lambda *a: got.append(a[:2]), wait=wait,
          sleep=lambda s: None)
    return got


def test_switched_on_a_virus_refused_a_clean_file_marked_and_switched_off_again(monkeypatch):
    api = _API()
    got = _run(monkeypatch, api)
    assert [o for _n, o in got] == ["passed"] * 6, got
    switches = [c[2] for c in api.calls if c[1] == "/api/v1/admin/services/antivirus"]
    assert switches == [True, False] and api.on is False
    assert ("DELETE", "/api/v1/projects/P1/other-uploads/D1", None) in api.calls


def test_left_on_when_it_was_on_and_failures_are_failures(monkeypatch):
    api = _API(was_on=True, virus_refused=False, marked=False)
    got = dict(_run(monkeypatch, api))
    assert not any(c[1] == "/api/v1/admin/services/antivirus" for c in api.calls)
    assert got["attack: virus scan: a file with a virus is refused"] == "failed"
    assert got["attack: virus scan: a clean file is kept and marked"] == "failed"


def test_skipped_where_there_is_no_virus_scanning(monkeypatch):
    api = _API()
    real = api.__call__

    def lite(base, method, path, token, body=None, files=None, timeout=300):
        if path == "/api/v1/admin/services":
            return 200, {}, b'{"services": [{"key": "reports", "on": true}]}'
        return real(base, method, path, token, body, files, timeout)
    got = _run(monkeypatch, lite)
    assert got == [("attack: virus scan", "skipped")]


def test_switched_off_again_even_when_clamav_never_answers(monkeypatch):
    api = _API(answers=False)
    got = dict(_run(monkeypatch, api, wait=0.0))
    assert got["attack: virus scan: ClamAV answers"] == "warning" and got["attack: virus scan: switched off again"] == "passed"
    assert api.on is False
