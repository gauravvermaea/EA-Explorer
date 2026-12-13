"""The Lab (Release 19, D1171): EA Explorer Lite in a GitHub Codespace, for one person who comes to try it.

The owner, 13 Dec 2026, 11:36: "1. Backup restore etc 2. Update and upgrade 3. Cert rotation 4. Self test 5. Jenkins
6. Sonar Qube 7. DOcuments dont get OCR but the document still lives 8. Keep reprots 9. Remove authentication using
Keycloak and give them full admin rights 10. Disable things like backups restores anything else thats not needed";
"Just disable screen and say its not available in Lab, but let them see it".

The Lab is Lite (EAX_DEPLOYMENT=lite: no Keycloak, one person, a Super Admin) with EAX_LAB=on. What it does not run is
refused here at its source, whoever asks (the screens, MCP, a script): a change to it answers 403 with EAX-LAB-001 and
what it is. Reading stays open, so a page that shows a backup's state still draws, greyed on the screens (lite.js).
Jenkins and SonarQube have no API: their containers are never started in the Lab, and eax refuses them
(eaxcli/commands.py LAB_OFF).
"""

from __future__ import annotations

import os
import re

CODE = "EAX-LAB-001"
WHY = ("Not available in the Lab: {what}. The Lab is EA Explorer to try in your browser; the full EA Explorer does this. "
       "Everything else works here as it does there.")
READS = ("GET", "HEAD", "OPTIONS")

# (the start of the address, what it is) for every change the Lab refuses; the addresses are the API's own (api/*.py)
OFF: list[tuple[str, str]] = [
    (r"/api/v1/admin/backups(/|$)", "backups and restores"),
    (r"/api/v1/admin/restores(/|$)", "backups and restores"),
    (r"/api/v1/models/[^/]+/backups(/|$)", "model backups"),
    (r"/api/v1/projects/[^/]+/backups(/|$)", "project backups"),
    (r"/api/v1/projects/restore$", "project backups"),
    (r"/api/v1/operations/updates(/|$)", "updates and upgrades"),
    (r"/api/v1/operations/deploys(/|$)", "deploying another installation"),
    (r"/api/v1/admin/secrets/rotate$", "password rotation"),
    (r"/api/v1/admin/front-certificate$", "certificates"),
    (r"/api/v1/pairings(/|$)", "site pairing and disaster recovery"),
    (r"/api/v1/sync-batches(/|$)", "site pairing and disaster recovery"),
    (r"/api/v1/admin/tests(/|$)", "the self-test"),
    (r"/api/v1/admin/testbench(/|$)", "the self-test"),
    (r"/api/v1/admin/scaling(/|$)", "the self-test"),
    (r"/api/v1/admin/settings-transfer(/|$)", "moving settings between sites"),
    (r"/api/v1/remote-instances(/|$)", "other sites"),
    (r"/api/v1/admin/ssh-sessions(/|$)", "other sites"),
    (r"/api/v1/admin/ssh-key$", "other sites"),
    (r"/api/v1/machine-access/service-accounts(/|$)", "service accounts"),
    (r"/api/v1/projects/[^/]+/git(/|$)", "backing a project up to GitHub"),
    (r"/api/v1/projects/git/pull$", "backing a project up to GitHub"),
    (r"/api/v1/documents-ocr$", "reading documents' text (OCR)"),
]
_OFF = [(re.compile("^" + p), what) for p, what in OFF]


def on() -> bool:
    """Whether this installation is the Lab: EAX_LAB=on (deploy/templates/eaexplorer.lab.env)."""
    return (os.environ.get("EAX_LAB") or "").strip().lower() == "on"


def refused(method: str, path: str) -> str | None:
    """What the Lab does not run, when this call would change it; None when the call may go ahead (pure)."""
    if (method or "").upper() in READS:
        return None
    for rx, what in _OFF:
        if rx.match(path or ""):
            return what
    return None


def answer(what: str) -> tuple[dict, int]:
    """The Lab's refusal: 403, its code and what to do."""
    return {"message": WHY.format(what=what), "error_code": CODE, "lab": True}, 403
