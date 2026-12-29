"""19.6, batch 5 (D1211; owner, 16 Dec 2026, 09:54: "do batch 5"): a model's own wizards (a separate copy, the archive and
back, a split, delete, detach and reparent, another framework), a model of what two models share, a drawn view and its
stencil, the bring-in guide, tags typed on an entity; three pages done by journeys that were already there."""

from __future__ import annotations

import json
from pathlib import Path

from eax.testing import howdoi_check as H
from eax.testing import ui_flows as F

REPO = Path(__file__).resolve().parents[3]
WEB = REPO / "services" / "web" / "src"


def _jsx(name: str) -> str:
    return (WEB / name).read_text(encoding="utf-8")


def test_the_pages_and_where_they_are_done():
    keys = {F.key(j) for j in F.JOURNEYS}
    assert len(F.BATCH_5) == 16 and len(F.BATCH_5_JOURNEYS) == 7
    assert set(F.BATCH_5.values()) <= keys
    assert {F.key(j) for j in F.BATCH_5_JOURNEYS} <= set(F.BATCH_5.values())
    assert len({F.key(j) for j in F.JOURNEYS}) == len(F.JOURNEYS), "every journey has a key of its own"
    earlier = set(F.BATCH_1) | set(F.BATCH_2) | set(F.BATCH_3) | set(F.BATCH_4) | set(F.BATCH_4_COMMANDS)
    assert not set(F.BATCH_5) & earlier, "a page is in one batch only"
    for page in F.BATCH_5:
        assert (REPO / "docs" / "site" / "how-do-i" / f"{page}.md").is_file(), page
        # still opened only, or (D1306) a page with a video done by this batch's own journey
        assert H.PAGES[page]["how"] == "view" or H.PAGES[page] == {"how": "journey", "journey": next(j["name"] for j in F.JOURNEYS if F.key(j) == F.BATCH_5[page])}, page
    for j in F.BATCH_5_JOURNEYS:
        assert j in F.JOURNEYS and j["roles"] == ["super-admin"]
        assert j.get("refused") or j.get("why_no_refusal"), j["name"]
        assert all(next(iter(s)) in F.STEP_KINDS for s in j["steps"]), j["name"]
        if j.get("headless_only"):
            assert j.get("why_headless"), j["name"]


def test_what_a_journey_makes_carries_the_runs_id_and_is_removed():
    for j in F.BATCH_5_JOURNEYS:
        for s in j["steps"]:
            if "fill" in s and s["fill"] not in ("Search name, description, owner, industry", "Find a stencil group or type"):
                assert "{sid}" in s["value"], (j["name"], s)
    made = json.dumps([j["steps"] for j in F.BATCH_5_JOURNEYS])
    assert "self_test_{sid} copy {role}" in made and "self_test_{sid} split {role}" in made
    copies = next(j for j in F.BATCH_5_JOURNEYS if F.key(j) == "model copies")["steps"]
    deleted = [s["value"] for i, s in enumerate(copies)
               if s.get("fill") == "Type the model's name" and copies[i + 1].get("click") == "Delete the model"]
    # only the split is deleted; the copy lives on, removed with the run's test data (owner, 29 Dec 2026; D1345)
    assert deleted == ["self_test_{sid} split {role}"], "the split deleted, the copy kept"
    family = next(j for j in F.BATCH_5_JOURNEYS if F.key(j) == "model family")["steps"]
    assert [s.get("expect") for s in family if s.get("open") == "#/model-admin/{other}/family"] == [
        "Has no parent model.", "Merges into"], "the run's child is given its parent back"


def test_a_dropdown_with_no_label_is_found_by_a_selector():
    py = (REPO / "services" / "api" / "eax" / "testing" / "ui_flows.py").read_text(encoding="utf-8")
    js = (WEB / "selfTestDriver.js").read_bytes().decode("utf-8")
    assert 'if not s.get("sel")' in py and "s.sel ? [...root.querySelectorAll(s.sel)].find(visible)" in js
    assert "\r\n" not in js or "\n" not in js.replace("\r\n", "")  # one line ending throughout (git keeps LF, a Windows checkout CRLF: either is right, never a mix)
    assert 'className="side-picker"' in _jsx("Versions.jsx")


def test_the_words_are_the_screens():
    for words, src in [
        (['label="Run it on"', '{ k: "copy",', '{ k: "split",', '{ k: "upgrade",', '{ k: "delete",', '{ k: "archive-db",',
          '{ k: "family",', "<b>A separate model</b>", "<b>Detach</b> from", "<b>Derive from</b>", '"Saving…" : "Save"',
          'placeholder="Filter entities"', "Has no parent model.", "Merges into"], _jsx("ModelAdmin.jsx")),
        (["Type the model's name (${m.name}) to confirm", '"Deleting..." :', '"Creating..." : "Create"',
          '"1. The root metamodel to move to"', "The new model's name", '"Create the moved copy"',
          "2. Where each entity type goes"], _jsx("ModelOps.jsx")),
        (["<label>Why<input", '"Bring back"', '"Move to the archive"'], _jsx("Archive.jsx")),
        (["Next: choose what counts", "3. Name it and where it is stored", '<Field label="Stored in"', "Find what is common",
          "Make a model of the {sel ? \"ticked\" : \"common\"} elements…", '"Make the model"'], _jsx("Commons.jsx")),
        (["+ New drawn view", '"Create and open"', ">Stencil</button>", "Stencil size", 'aria-label="Find a stencil group or type"',
          '>Delete the view</button>'], _jsx("DrawnView.jsx")),
        (["⬇ Bring data in", "⬆ Upload and preview"], _jsx("Sheets.jsx")),
        (['["file", "A file I have (Excel or CSV)"'], _jsx("importWizardLists.js")),
        (['placeholder="for example cloud, critical"'], _jsx("DataEntry.jsx")),
        (["placeholder={`Filter ${items.length} rows`}"], _jsx("Grid.jsx")),
        (['placeholder="Search name, description, owner, industry"'], _jsx("Metamodel.jsx")),
    ]:
        for w in words:
            assert w in src, w


def test_what_is_left_for_batch_6_is_said():
    src = (REPO / "services" / "api" / "eax" / "testing" / "ui_flows.py").read_text(encoding="utf-8")
    for why in ("extend from another model needs a metamodel part", "a model package to\n# upload has to be a file from a download",
                "save the whole project wizard"):
        assert why in src, why
