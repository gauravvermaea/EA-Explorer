"""D1098: every wizard of Model admin and Project admin is a journey of the self-test that finds the run's model or project
in its "Run it on" list (owner, 4 Dec 2026, 15:42: "are there tests for every project and model wizard like imprive data
quality, right now model list is coming empty in drop down"), and a list that could not be read says so."""
from __future__ import annotations

import re
from pathlib import Path

from eax.testing import ui_flows as F

SRC = Path(__file__).resolve().parents[3] / "services" / "web" / "src"


def _cards(block: str) -> list[dict]:
    out = []
    for m in re.finditer(r"\{ k: \"([^\"]+)\", title: \"([^\"]+)\"([^\n]*)\}", block):
        rest = m.group(3)
        kinds = re.search(r"kinds: \[([^\]]*)\]", rest)
        out.append({"k": m.group(1), "title": m.group(2), "none": "none: true" in rest, "drafts": "drafts: true" in rest,
                    "kinds": re.findall(r'"(\w+)"', kinds.group(1)) if kinds else None})
    return out


def test_every_model_wizard_a_project_model_may_run_is_a_journey():
    text = (SRC / "wizardLists.js").read_text(encoding="utf-8")
    model = _cards(text[text.index("export const MODEL_WIZARDS"):text.index("export const PROJECT_WIZARDS")])
    want = {c["title"] for c in model if not c["none"] and not c["drafts"] and (c["kinds"] is None or "project" in c["kinds"])}
    assert want == set(F.MODEL_WIZARD_TITLES)
    assert "Improve data quality" in want


def test_every_project_wizard_is_a_journey():
    text = (SRC / "wizardLists.js").read_text(encoding="utf-8")
    proj = _cards(text[text.index("export const PROJECT_WIZARDS"):text.index("export const SYSTEM_WIZARDS")])
    assert {c["title"] for c in proj} == set(F.PROJECT_WIZARD_TITLES)


def test_each_wizard_journey_chooses_the_runs_model_or_project():
    names = {j["name"]: j for j in F.JOURNEYS}
    for t in F.MODEL_WIZARD_TITLES:
        j = names[f"{t}: the model admin wizard offers the run's model"]
        assert {"select": "Run it on", "option": "{model_name}"} in j["steps"]
    for t in F.PROJECT_WIZARD_TITLES:
        j = names[f"{t}: the project admin wizard offers the run's project"]
        assert {"select": "Run it on", "option": "{project_name}"} in j["steps"]


def test_a_list_that_could_not_be_read_says_so():
    admin = (SRC / "ModelAdmin.jsx").read_text(encoding="utf-8")
    assert "The models could not be read: {error}" in admin and "Reading the models…" in admin
    projects = (SRC / "Projects.jsx").read_text(encoding="utf-8")
    assert "The projects could not be read: {error}" in projects and "error={listError}" in projects


def test_each_wizard_journey_has_its_own_key():
    # D1100: the dev check of 5 Dec 2026 found the keys (the name up to the colon) the same for all 31 wizard journeys
    keys = [F.key(j) for j in F.JOURNEYS]
    assert len(keys) == len(set(keys))
    assert F.key(next(j for j in F.JOURNEYS if j["name"].startswith("Improve data quality:"))) == "Improve data quality"
