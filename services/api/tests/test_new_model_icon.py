"""The New model dialog sends the icon it picked (ModelOps.jsx); the API refused every create with 422 because its
schema had no such field (the owner, 29 Nov 2026, 17:26: "422 UNPROCESSABLE ENTITY (EAX-API-422)")."""
from __future__ import annotations

from pathlib import Path

from eax.api.models import CreateIn

ROOT = Path(__file__).resolve().parents[3]


def test_the_api_takes_every_field_the_new_model_dialog_sends():
    sent = {"kind": "project", "name": "Protea Claims (02 mirror)", "source": "ArchiMate 4", "parent": None,
            "copy": "metamodel", "version_label": "", "industry": "", "description": "", "framework": "", "icon": "building"}
    got = CreateIn().load(sent)
    assert got["icon"] == "building" and got["name"] == "Protea Claims (02 mirror)"
    jsx = (ROOT / "services/web/src/ModelOps.jsx").read_text(encoding="utf-8")
    assert 'framework: kind === "root" ? framework : "", icon: iconName,' in jsx   # what the dialog sends


def test_without_an_icon_it_is_still_made():
    assert CreateIn().load({"name": "x"})["icon"] is None
