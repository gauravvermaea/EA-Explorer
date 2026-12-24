"""D1271 (owner, 24 Dec 2026, 09:52 to 09:54): on the release of 19.6.0 the API never started: "database not reachable:
... ssl/tls alert certificate expired", while eax up showed only "eaexplorer-api-1: starting". The database had run for
days with the revocation list it read at its start, valid two days; setup had written a new one, but PostgreSQL never
read it. Now: the list lasts as long as the authority; the database's start watches the certificates and the list and
reloads when they change; eax certs reload; renew always reloads. And a service stuck on a known cause is said, with its
log line and the commands to run (owner: "it should tell us with a log and also print out commands": eaxcli/stuck.py).

What can be abused here: a long revocation list could keep a revoked certificate in, so revoking still writes a new list
and reloads at once (tested by a real database below); the stuck lines blank secrets a log may hold."""
from __future__ import annotations

import datetime as dt
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from eax import certs as C

REPO = Path(__file__).resolve().parents[3]
PG = Path("/usr/lib/postgresql/16/bin")
sys.path.insert(0, str(REPO))

from eaxcli import certs as CLI  # noqa: E402
from eaxcli import stack, stuck  # noqa: E402

TODAY = ('EA Explorer: database not reachable: connection failed: connection to server at "172.18.0.8", port 5432 '
         'failed: SSL error: ssl/tls alert certificate expired')


# ---------------------------------------------------------------- the revocation list
def test_the_revocation_list_lasts_as_long_as_the_authority(tmp_path):
    C.ensure(tmp_path, 30)
    from cryptography import x509
    crl = x509.load_pem_x509_crl((tmp_path / "db" / "crl.pem").read_bytes())
    ca = C.load_cert(tmp_path / "ca" / "ca.crt")
    assert crl.next_update_utc >= ca.not_valid_after_utc - dt.timedelta(minutes=1)
    assert crl.next_update_utc > dt.datetime.now(dt.UTC) + dt.timedelta(days=364)
    near_end = ca.not_valid_after_utc - dt.timedelta(days=3)                 # never less than a year ahead
    assert C.crl_until(ca, near_end) >= near_end + dt.timedelta(days=365)


def _expired_crl(root: Path) -> None:
    """The list as it was written before D1271, two days old: its next update passed."""
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    key, cert = C.authority(root)
    then = dt.datetime.now(dt.UTC) - dt.timedelta(days=3)
    crl = (x509.CertificateRevocationListBuilder().issuer_name(cert.subject).last_update(then)
           .next_update(then + dt.timedelta(days=2)).sign(key, hashes.SHA256()))
    (root / "db" / "crl.pem").write_bytes(crl.public_bytes(serialization.Encoding.PEM))


@pytest.mark.skipif(not (PG / "initdb").exists() or os.geteuid() != 0 or not shutil.which("psql"),
                    reason="needs PostgreSQL 16's binaries and root (to run them as postgres)")
def test_a_real_database_refused_an_old_list_and_takes_the_new_one_on_reload():
    import tempfile
    tmp = Path(tempfile.mkdtemp(prefix="eax-d1271-", dir="/tmp"))
    os.chmod(tmp, 0o755)
    root = tmp / "certs"
    C.ensure(root, 30)
    _expired_crl(root)
    base = tmp / "pg"
    base.mkdir()
    shutil.copy(REPO / "deploy/postgres/certificate/pg_hba.conf", base)
    shutil.copy(REPO / "deploy/postgres/certificate/pg_ident.conf", base)
    subprocess.run(["chown", "-R", "postgres", str(tmp)], check=True)
    os.chmod(root / "db" / "server.key", 0o600)
    port = "55471"
    su = lambda cmd: subprocess.run(["su", "postgres", "-c", cmd], capture_output=True, text=True)  # noqa: E731
    su(f"{PG}/initdb -D {base}/data -U postgres")
    opts = (f"-p {port} -k {base} -c listen_addresses=127.0.0.1 -c ssl=on -c ssl_cert_file={root}/db/server.crt "
            f"-c ssl_key_file={root}/db/server.key -c ssl_ca_file={root}/db/ca.crt -c ssl_crl_file={root}/db/crl.pem "
            f"-c hba_file={base}/pg_hba.conf -c ident_file={base}/pg_ident.conf")
    su(f'{PG}/pg_ctl -D {base}/data -l {base}/log -o "{opts}" -w start')
    try:
        su(f"psql -h {base} -p {port} -U postgres -c \"CREATE ROLE eax_app LOGIN\"")
        mine = tmp / "mine"
        shutil.copytree(root / "api", mine)
        os.chmod(mine / "client.key", 0o600)

        def connect() -> tuple[str, str]:
            env = {**os.environ, "PGUSER": "eax_app", "PGSSLMODE": "verify-full", "PGSSLROOTCERT": str(root / "api" / "ca.crt"),
                   "PGSSLCERT": str(mine / "client.crt"), "PGSSLKEY": str(mine / "client.key")}
            r = subprocess.run(["psql", f"host=localhost port={port} dbname=postgres", "-tAc", "select current_user"],
                               env=env, capture_output=True, text=True)
            return (r.stdout.strip() if r.returncode == 0 else "refused"), r.stderr
        who, why = connect()
        assert who == "refused" and "expired" in why                    # what the API met on 24 Dec 2026
        assert stuck.find([why.strip()])[0].key == "certificate-expired"
        key, cert = C.authority(root)
        C.write_crl(root, key, cert, [])                                 # what setup writes now
        subprocess.run(["chown", "-R", "postgres", str(root)], check=True)
        assert connect()[0] == "refused"                                 # written, but not read yet: the bug
        su(f"psql -h {base} -p {port} -U postgres -c 'select pg_reload_conf()'")   # eax certs reload / the watcher
        time.sleep(1)
        assert connect()[0] == "eax_app"
        C.revoke("api", root)                                            # revoking still works with a long list
        subprocess.run(["chown", "-R", "postgres", str(root)], check=True)
        su(f"psql -h {base} -p {port} -U postgres -c 'select pg_reload_conf()'")
        time.sleep(1)
        assert connect()[0] == "refused"
    finally:
        su(f"{PG}/pg_ctl -D {base}/data -m immediate stop")
        shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------- the database's start watches them
START = REPO / "deploy" / "postgres" / "start" / "db-start.sh"


def test_the_start_watches_only_in_certificate_mode_and_never_stops_the_database():
    s = START.read_text()
    assert "\r" not in s
    watch = s.split("if [ -f /eax-certs/crl.pem ]")[1].split("\nfi\n")[0]
    assert "kill -HUP 1" in watch and ") &" in watch and "set +e" in watch and "while :" in watch
    assert "exit" not in watch                                           # the watcher never ends on its own
    assert s.index("if [ -f /eax-certs/crl.pem ]") < s.index('exec docker-entrypoint.sh "$@"')


@pytest.mark.skipif(not shutil.which("sh"), reason="no sh")
def test_the_watcher_tells_the_database_when_the_list_changes(tmp_path):
    certs = tmp_path / "certs"
    certs.mkdir()
    for f in ("server.crt", "ca.crt", "crl.pem"):
        (certs / f).write_text("one\n")
    got = tmp_path / "hup"
    # a stand-in for PostgreSQL (process 1 in the container): counts the reloads it is told to do
    fake = subprocess.Popen(["sh", "-c", f"trap 'echo x >> {got}' HUP; while :; do sleep 0.2; done"])
    time.sleep(0.3)
    script = (START.read_text().replace("/eax-certs", str(certs)).replace("kill -HUP 1", f"kill -HUP {fake.pid}")
              .replace("sleep 60", "sleep 1").replace("/eax-db/memory.env", str(tmp_path / "none"))
              .replace('exec docker-entrypoint.sh "$@"', "sleep 6"))
    (tmp_path / "s.sh").write_text(script)
    run = subprocess.Popen(["sh", str(tmp_path / "s.sh")], stdout=subprocess.PIPE, text=True, start_new_session=True)
    try:
        time.sleep(2.5)
        assert not got.exists()                                          # nothing changed: no reload
        (certs / "crl.pem").write_text("two\n")
        time.sleep(2.5)
        assert got.exists() and len(got.read_text().split()) == 1        # once, for the one change
    finally:
        os.killpg(run.pid, signal.SIGTERM)
        fake.kill()
    out = run.communicate()[0]
    assert "watching the certificates" in out and "told to read them again" in out


# ---------------------------------------------------------------- eax certs reload; renew always reloads
def test_eax_certs_reload_and_renew_tell_the_database(monkeypatch, tmp_path):
    calls = []
    env = tmp_path / "eaexplorer.env"
    env.write_text("EAX_AUTH_MODE=certificate\n")
    monkeypatch.setattr(CLI, "ENV_FILE", env)
    monkeypatch.setattr(CLI, "setting", lambda name, default="": "certificate" if name == "EAX_AUTH_MODE" else default)
    monkeypatch.setattr(CLI, "_reload_db", lambda: calls.append("reload"))
    monkeypatch.setattr(CLI, "say", lambda *a, **k: None)
    monkeypatch.setattr(CLI, "_in_setup", lambda args: {"renewed": []})
    src = (REPO / "eaxcli" / "certs.py").read_text()
    main = CLI.main
    assert main(["reload"]) == 0
    assert calls == ["reload"]
    main(["renew"])                                                      # nothing due: the list is new, so still
    assert calls == ["reload", "reload"]
    assert "eax certs reload" in src
    help_txt = (REPO / "eaxcli" / "help.txt").read_text(encoding="utf-8")
    assert "### certs [list|check|reload|" in help_txt and "$ {eax} certs reload" in help_txt


# ---------------------------------------------------------------- what a stuck service is stuck on
def test_todays_line_is_known_and_said_with_its_commands(monkeypatch):
    monkeypatch.setenv("COMPOSE_PROJECT_NAME", "eaexplorer")
    key, lines = stuck.explain("api", ["EA Explorer: starting", TODAY, TODAY], eax=".\\eax")
    assert key == "certificate-expired"
    text = "\n".join(lines)
    assert lines[0].startswith("api is stuck: The database refused this service's certificate as expired")
    assert "ssl/tls alert certificate expired" in lines[1]
    assert "1. .\\eax certs reload" in text and "2. .\\eax certs renew --force" in text
    assert "3. docker restart eaexplorer-db-1" in text and "The whole log: .\\eax logs api" in text


def test_the_most_particular_cause_wins_and_unknown_says_nothing():
    assert stuck.find(["connection refused", TODAY])[0].key == "certificate-expired"
    assert stuck.find(['could not translate host name "db" to address'])[0].key == "db-down"
    assert stuck.find(["FATAL:  password authentication failed for user \"eax_app\""])[0].key == "password"
    assert stuck.find(["No space left on device"])[0].key == "disk-full"
    k, line = stuck.find(["Traceback (most recent call last):", '  File "x.py", line 1', "KeyError: 'models'", ""])
    assert k.key == "traceback" and line == "KeyError: 'models'"
    assert stuck.explain("api", ["Uvicorn running", "seed: 3 of 9"]) == ("", [])
    assert stuck.find([]) is None


def test_secrets_in_a_log_line_are_never_shown():
    line = stuck.clean("connect password=Sup3r-Secret token: abc.def api_key=XYZ " + "x" * 400)
    assert "Sup3r" not in line and "abc.def" not in line and "XYZ" not in line
    assert "password=***" in line and len(line) <= stuck.SHOWN


def test_the_python_wait_says_a_known_cause_once(monkeypatch):
    said = []
    monkeypatch.setattr(stack, "say", lambda text="", colour="": said.append((text, colour)))
    monkeypatch.setattr(stuck, "log_lines", lambda service: [TODAY] if service == "api" else ["Keycloak started"])
    seen: set[str] = set()
    parts = [["eaexplorer-api-1", "running", "starting"], ["eaexplorer-keycloak-1", "running", "healthy"]]
    stack.say_stuck(parts, seen)
    stack.say_stuck(parts, seen)                                         # the same cause: not said again
    assert said[0][1] == "red" and "api is stuck" in said[0][0]
    assert sum("is stuck" in t for t, _ in said) == 1
    assert any("certs reload" in t for t, _ in said)


def test_the_python_wait_looks_after_a_minute_and_when_it_ends(monkeypatch):
    clock = {"t": 0.0}
    monkeypatch.setattr(stack.time, "time", lambda: clock["t"])
    monkeypatch.setattr(stack.time, "sleep", lambda s: clock.__setitem__("t", clock["t"] + s))
    monkeypatch.setattr(stack, "compose_out", lambda args: ["eaexplorer-api-1|running|starting", "eaexplorer-keycloak-1|running|healthy"])
    monkeypatch.setattr(stack, "setting", lambda *a: "laptop")
    monkeypatch.setattr(stack, "say", lambda *a, **k: None)
    looks = []
    monkeypatch.setattr(stack, "say_stuck", lambda parts, said: looks.append(clock["t"]))
    assert stack.wait_core(minutes=3) is False
    assert looks and looks[0] >= stack.STUCK_AFTER                       # not in the first minute
    assert all(b - a >= stack.STUCK_EVERY for a, b in zip(looks, looks[1:], strict=False))


def test_the_launchers_say_it_too():
    ps = (REPO / "eax.ps1").read_bytes()
    assert b"\r\n" in ps and b"\n" not in ps.replace(b"\r\n", b"")      # one line ending throughout
    ps_text = ps.decode("utf-8")
    wait = ps_text.split("function Wait-Core")[1].split("\nfunction ")[0]
    assert wait.count("Show-Stuck $said") == 3 and "TotalSeconds -ge 60" in wait
    assert '@("stuck", "api", "keycloak")' in ps_text.split("function Show-Stuck")[1].split("\nfunction ")[0]
    assert '($Command -eq "stuck")' in ps_text                          # handed to eaxpy like the other Python commands
    sh = (REPO / "eax.sh").read_text()
    wait_sh = sh.split("wait_core() {")[1].split("\n}\n")[0]
    assert wait_sh.count("show_stuck") == 3 and '"$BASH" ./eaxpy.sh stuck api keycloak' in sh
    main = (REPO / "eaxcli" / "main.py").read_text()
    assert 'if command == "stuck":' in main and "stuck.main(rest)" in main
    assert subprocess.run(["bash", "-n", str(REPO / "eax.sh")]).returncode == 0


# ---------------------------------------------------------------- renewed by themselves (owner, 09:57)
def test_the_certificates_renew_by_themselves_unless_an_admin_chose_off(monkeypatch, tmp_path):
    sys.path.insert(0, str(REPO / "services" / "ops"))
    import commandcentre as CC
    assert next(s for s in CC.SYSTEM_SCHEDULES if s["id"] == "r6certs")["enabled"] is True
    assert "r6certs" not in CC.OFF_UNTIL_CHOSEN and "r6rotate" in CC.OFF_UNTIL_CHOSEN

    class Store:
        def __init__(self, items):
            self.items = items

        def path(self):
            return tmp_path / "s.json"

        def load(self):
            return self.items, ""

        def save(self, items):
            self.items = items
    (tmp_path / "s.json").write_text("[]")
    old_rule = Store([{"id": "r6certs", "enabled": False, "system": True}])           # switched off by the old rule
    monkeypatch.setattr(CC, "S", old_rule)
    CC.ensure_system_schedules()
    assert next(x for x in old_rule.items if x["id"] == "r6certs")["enabled"] is True
    admin = Store([{"id": "r6certs", "enabled": False, "chosen": True, "system": True}])  # an admin chose off: kept
    monkeypatch.setattr(CC, "S", admin)
    CC.ensure_system_schedules()
    assert next(x for x in admin.items if x["id"] == "r6certs")["enabled"] is False
    fresh = Store([])                                                                  # a new installation: on
    monkeypatch.setattr(CC, "S", fresh)
    CC.ensure_system_schedules()
    assert next(x for x in fresh.items if x["id"] == "r6certs")["enabled"] is True
