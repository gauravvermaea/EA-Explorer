"""Optional services: switched on or off in the config file, with the eax command or from the administration console
(owner, 5 Nov 2026, D191). Every one is on unless the config file says off, but for virus scanning, which on a laptop
is off unless it says on (D1236; owner, 18 Dec 2026, 19:51: "It should only be off in Laptop mode, everywhere else it
will be on").

    EAX_SERVICE_REPORTS     reports (Apache Superset: containers reports-init and reports)
    EAX_SERVICE_DOCUMENTS   documents (Mayan EDMS: containers dms-broker and dms)
    EAX_SERVICE_DRAWIO      diagrams (the draw.io container)
    EAX_SERVICE_MCP         the MCP server inside the api container
    EAX_SERVICE_CHANGE_LOG  the change log shipper inside the api container (no new entries while off)
    EAX_SERVICE_BACKUPS     the backup container
    EAX_SERVICE_ANTIVIRUS   virus scanning of every upload (ClamAV: container clamav); off by default on a laptop (D1236)

The core never switches off: the database, Keycloak, the API, the web screens, the proxy and the operations helper.

The config file is the one source of truth. The eax command and the operations helper copy its switches (no secrets)
into work/services.env, which the api container reads at /eax-work/services.env (the config file itself may not be
readable there: on Linux it is private to its owner). So a switch made in the console is known at once, without
recreating the container. Without that file (tests, the command line) the environment is read.

    python -m eax.services is-on mcp     exit code 0 when on (the api container's entrypoint)
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

WORK = Path(os.environ.get("EAX_WORK_MOUNT", "/eax-work"))
FILES = [WORK / "services.env", WORK / "eaexplorer.env"]

# key: (setting, name, what it is, containers in start order, what is hidden or stops while off)
SERVICES: dict[str, tuple[str, str, str, list[str], str]] = {
    "reports": ("EAX_SERVICE_REPORTS", "Reports", "Apache Superset", ["reports-init", "reports"],
                "The Reports tab, report links and dashboards."),
    "documents": ("EAX_SERVICE_DOCUMENTS", "Documents", "Mayan EDMS", ["dms-broker", "dms"],
                  "The document links and the documents tile."),
    "drawio": ("EAX_SERVICE_DRAWIO", "Diagrams", "draw.io", ["drawio"], "The draw.io editor (/drawio/)."),
    "mcp": ("EAX_SERVICE_MCP", "MCP server", "inside the API", ["api"],
            "Language models can no longer connect at /mcp; the MCP page says it is off."),
    "change_log": ("EAX_SERVICE_CHANGE_LOG", "Change log", "inside the API", ["api"],
                   "No new change log entries while off; the ones already there stay and can be read."),
    "backups": ("EAX_SERVICE_BACKUPS", "Backups", "the backup container", ["backup"],
                "No backups are taken; eax backup and restore say the service is off."),
    "library": ("EAX_SERVICE_LIBRARY", "Library", "the library service", ["library"],
                "The enterprise and project libraries are unavailable (their content is kept); the Library pages say it is off."),
    "views": ("EAX_SERVICE_VIEWS", "Drawn views", "the views service", ["views"],
              "Drawn views and the models' own views cannot be opened or saved (they are kept); the Views tab says it is off. "
              "Tags, copies, merges and packages go on without them and say so."),
    "antivirus": ("EAX_SERVICE_ANTIVIRUS", "Virus scan", "ClamAV", ["clamav"],
                  "Uploaded files are not checked for viruses: the upload screens say so. Off by default (about 1 to 1.5 GB "
                  "of memory when on)."),
}
OFF_BY_DEFAULT = {"antivirus"}         # off unless set on, on a laptop only; every other one is on unless set off
NOT_IN = {"antivirus": ("lite",)}       # not part of Lite or the Lab at all (owner, 18 Dec 2026, 19:54: "Lite and Lab will
                                        # not use antivirus, please remove them"): never on, not listed, no container


def _deployment() -> str:
    return (_file_values().get("EAX_DEPLOYMENT") or os.environ.get("EAX_DEPLOYMENT") or "laptop").strip().lower()


def used(key: str, deployment: str | None = None) -> bool:
    """Whether an optional service is part of this kind of installation at all (D1236: virus scanning is not in Lite)."""
    return (deployment if deployment is not None else _deployment()) not in NOT_IN.get(key, ())


def default_for(key: str, deployment: str | None = None) -> str:
    """A switch's value when the config file does not set it: on, but for virus scanning on a laptop (D1236)."""
    kind = deployment if deployment is not None else _deployment()
    return "off" if key in OFF_BY_DEFAULT and kind == "laptop" or not used(key, kind) else "on"
OFF = {"off", "false", "0", "no", "disabled"}

# the core: always on, never switched off; shown beside the optional ones (restart only)
CORE: dict[str, tuple[str, str, list[str], str]] = {
    "web": ("Web screens", "nginx serving the React app", ["web"], "The screens you are using."),
    "api": ("API", "Flask", ["api"], "Every screen, report and the MCP server read and write through it."),
    "keycloak": ("Sign-in", "Keycloak", ["keycloak"], "Sign-in, people and their roles."),
    "db": ("Database", "PostgreSQL", ["db"], "The repository: models, history, settings."),
    "proxy": ("Proxy", "nginx", ["proxy"], "The one address everything is reached through (HTTPS)."),
    "ops": ("Operations helper", "inside Docker", ["ops"], "Restarts and switches services for this console."),
}


def _file_values() -> dict[str, str]:
    lines: list[str] = []
    for f in FILES:
        try:
            lines = f.read_text(encoding="utf-8").splitlines()
            break
        except OSError:
            continue
    out = {}
    for line in lines:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip().strip("'\"")
    return out


def raw(key: str) -> str:
    """An optional service's switch as set (the config file first, then the environment)."""
    setting = SERVICES[key][0]
    file = _file_values()
    if setting in file:
        return file[setting]
    if key == "mcp" and "EAX_MCP_ENABLED" in file:            # the name before phase 10
        return file["EAX_MCP_ENABLED"]
    default = default_for(key)
    return os.environ.get(setting, os.environ.get("EAX_MCP_ENABLED", "on") if key == "mcp" else default)


def enabled(key: str) -> bool:
    """Whether an optional service is switched on (never one this kind of installation does not have)."""
    return used(key) and raw(key).strip().lower() not in OFF


def switches() -> dict[str, bool]:
    """Every optional service's switch."""
    return {k: enabled(k) for k in SERVICES}


def describe() -> list[dict]:
    """The optional services, each with its setting, product, containers and state."""
    return [{"key": k, "setting": s[0], "name": s[1], "product": s[2], "containers": s[3], "when_off": s[4], "on": enabled(k)}
            for k, s in SERVICES.items() if used(k)]


def describe_core() -> list[dict]:
    """The core services, which are always on."""
    return [{"key": k, "name": c[0], "product": c[1], "containers": c[2], "about": c[3], "on": True, "core": True}
            for k, c in CORE.items()]


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "is-on" and sys.argv[2] in SERVICES:
        sys.exit(0 if enabled(sys.argv[2]) else 1)
    print("usage: python -m eax.services is-on " + "|".join(SERVICES))
    sys.exit(2)
