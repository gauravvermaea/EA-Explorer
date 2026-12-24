"""What a service that does not get ready is stuck on, and the commands that put it right (owner, 24 Dec 2026, 09:53:
"If something like this happens it should tell us with a log and also print out commands").

On the release of 19.6.0 the API waited for ten minutes with nothing but "eaexplorer-api-1: starting" on the screen,
while its own log said, every few seconds, "database not reachable: ... ssl/tls alert certificate expired". The waits
of eax up (eax.ps1, eax.sh and eaxcli.stack) now read the log of a service that is still starting after a minute, and
of one that stopped, and when a line in it is one of the known causes below they say what is wrong, the line itself,
and the commands to run, in order. All of it goes into the command's log in work/logs as well as on the screen.

  eaxpy stuck [service...]    the same for the services named (default api and keycloak), from their last 80 log lines;
                              prints nothing when nothing known is found. Called by .\\eax and ./eax.sh, not typed.

What can be abused here: nothing is run, only shown; a log line is shown cut to 300 characters, with anything that looks
like a password, a token or a key after "=" or ":" blanked, so a secret a service prints never reaches the screen or
the log from here.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass

from .core import EAX, capture, compose_args

TAIL = 80
SHOWN = 300
CORE = ("api", "keycloak")


@dataclass(frozen=True)
class Known:
    """A cause a service's log can show: its key, the line to look for, what it means and the commands, in order."""

    key: str
    pattern: re.Pattern
    what: str
    commands: tuple[str, ...]        # {eax}, {db}: filled in by explain()


def _p(text: str) -> re.Pattern:
    return re.compile(text, re.IGNORECASE)


# the most particular first: the first that matches a service's log is the one said
KNOWN: tuple[Known, ...] = (
    Known("certificate-expired", _p(r"certificate (has )?expired|CRL has expired|alert certificate expired"),
          "The database refused this service's certificate as expired. Usually the database is still using the "
          "certificates or the revocation list it read when it started, and newer ones are already written.",
          ("{eax} certs reload", "{eax} certs renew --force", "docker restart {db}")),
    Known("certificate-other", _p(r"certificate verify failed|unknown ca|bad certificate|certificate unknown|"
                                  r"no pg_hba\.conf entry|tlsv1 alert"),
          "The database and this service do not accept each other's certificates (certificate mode).",
          ("{eax} certs check", "{eax} certs renew --force", "docker restart {db}")),
    Known("password", _p(r"password authentication failed"),
          "The database refused this service's password: the config file and the database no longer agree.",
          ("{eax} logs db", "{eax} status")),
    Known("db-down", _p(r"could not translate host name|Name or service not known|Connection refused|"
                        r"the database system is (starting up|shutting down|in recovery mode)"),
          "This service cannot reach the database: it is not running, or still starting.",
          ("{eax} status", "{eax} logs db", "{eax} up")),
    Known("too-many", _p(r"too many clients already|remaining connection slots are reserved"),
          "The database has no connections left.",
          ("{eax} status", "{eax} restart")),
    Known("disk-full", _p(r"No space left on device|could not extend file"),
          "The disk Docker writes to is full.",
          ("docker system df", "{eax} footprint", "{eax} cleanup --help")),
    Known("memory", _p(r"out of memory|MemoryError|Killed\b|OOMKilled"),
          "This service ran out of memory.",
          ("{eax} status", "docker stats --no-stream")),
    Known("migration", _p(r"migration.{0,80}(failed|error)|alembic.{0,80}error|relation \S+ does not exist"),
          "The database upgrade stopped: the database is not at the step this release expects.",
          ("{eax} logs api", "{eax} databases")),
    Known("traceback", _p(r"Traceback \(most recent call last\)"),
          "This service stopped with an error in its own code.",
          ("{eax} logs {service}",)),
)

SECRET = re.compile(r"(?i)((?:password|passwd|secret|token|api[_-]?key|private[_-]?key)\s*[=:]\s*)\S+")


def clean(line: str) -> str:
    """A log line fit to show: secrets blanked, cut to SHOWN characters."""
    line = SECRET.sub(r"\1***", line.strip())
    return line if len(line) <= SHOWN else line[:SHOWN - 3] + "..."


def find(lines: list[str]) -> tuple[Known, str] | None:
    """The first known cause in these log lines, and the newest line that shows it."""
    for k in KNOWN:
        hits = [ln for ln in lines if k.pattern.search(ln)]
        if hits:
            if k.key == "traceback":            # the error itself is the last line of the traceback's block
                tail = [ln for ln in lines[lines.index(hits[-1]):] if ln.strip()]
                return k, (tail[-1] if tail else hits[-1])
            return k, hits[-1]
    return None


def db_container() -> str:
    """The database's container name, as docker restart takes it."""
    project = os.environ.get("COMPOSE_PROJECT_NAME") or "eaexplorer"
    return f"{project}-db-1"


def explain(service: str, lines: list[str], eax: str = EAX) -> tuple[str, list[str]]:
    """(the cause's key, the lines to say) for a service's log; ("", []) when nothing known is in it."""
    found = find(lines)
    if not found:
        return "", []
    k, line = found
    cmds = [c.format(eax=eax, db=db_container(), service=service) for c in k.commands]
    out = [f"{service} is stuck: {k.what}",
           f"  Seen in {service}'s log: {clean(line)}",
           "  To put it right, run these one at a time, the next only if the one before did not help:"]
    out += [f"    {i}. {c}" for i, c in enumerate(cmds, 1)]
    out.append(f"  The whole log: {eax} logs {service}")
    return k.key, out


def log_lines(service: str, tail: int = TAIL) -> list[str]:
    """A service's last log lines (empty when docker does not answer)."""
    code, out = capture(compose_args(["logs", "--no-log-prefix", "--tail", str(tail), service]))
    return out.splitlines() if code == 0 else []


def main(rest: list[str]) -> int:
    """eaxpy stuck [service...]: plain lines (the launchers put them on the screen and in their log); always 0."""
    for service in [s for s in rest if re.fullmatch(r"[a-z0-9-]+", s)] or list(CORE):
        _, out = explain(service, log_lines(service))
        for line in out:
            print(line, flush=True)
    return 0
