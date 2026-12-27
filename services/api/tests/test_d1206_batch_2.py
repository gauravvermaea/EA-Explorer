"""19.6, batch 2 (D1206; owner, 16 Dec 2026, 09:04: "do batch 2"): 25 more How do I pages done on the screens by fifteen
journeys, written from the JSX: commits (the run's model is a project model), the grid (a new step, "type"), propagation,
archive, pin and icon, the hierarchy, a gap analysis, views, the graph, the report designer, evidence and the repository's
measures. Run with eax test ui --journey <key>; the pages move from "opened" only once the owner has seen them pass."""

from __future__ import annotations

import json
import re
from pathlib import Path

from eax.testing import howdoi_check as H
from eax.testing import ui_flows as F

REPO = Path(__file__).resolve().parents[3]
WEB = REPO / "services" / "web" / "src"


def _jsx(name: str) -> str:
    return (WEB / name).read_text(encoding="utf-8")


def test_twenty_five_pages_each_on_a_journey_of_the_batch():
    keys = {F.key(j) for j in F.BATCH_2_JOURNEYS}
    assert len(F.BATCH_2) == 25 and len(F.BATCH_2_JOURNEYS) == 15
    assert set(F.BATCH_2.values()) == keys
    assert not set(F.BATCH_2) & set(F.BATCH_1), "a page is in one batch only"
    for page in F.BATCH_2:
        assert (REPO / "docs" / "site" / "how-do-i" / f"{page}.md").is_file(), page
        # still opened only, or (D1306) a page with a video done by this batch's own journey
        assert H.PAGES[page]["how"] == "view" or H.PAGES[page] == {"how": "journey", "journey": next(j["name"] for j in F.JOURNEYS if F.key(j) == F.BATCH_2[page])}, page
    for j in F.BATCH_2_JOURNEYS:
        assert j in F.JOURNEYS and j["roles"] == ["super-admin"]
        assert j.get("refused") or j.get("why_no_refusal"), j["name"]
        assert all(next(iter(s)) in F.STEP_KINDS for s in j["steps"]), j["name"]
        if any("drawio_ready" in s for s in j["steps"]):
            assert j.get("headless_only") and j.get("why_headless"), j["name"]


def test_each_journey_only_touches_what_it_made():
    for j in F.BATCH_2_JOURNEYS:
        text = json.dumps(j["steps"], ensure_ascii=False)
        assert re.search(r"\{(m|other|model_name|other_name|view)\}", text) or "#/repository" in text or "#/admin/quality" in text, j["name"]
        for s in j["steps"]:
            if "fill" in s and "Filter" not in s["fill"] and "Search" not in s["fill"] and "Start from" not in s["fill"]:
                assert "{sid}" in s["value"] or s["value"].startswith("Self-test"), (j["name"], s)   # what it types carries the run's id
    words = json.dumps([j["steps"] for j in F.BATCH_2_JOURNEYS], ensure_ascii=False)
    assert "Measure now" not in words and "Silence" not in words      # nothing of the installation's own is changed
    archive = next(j for j in F.BATCH_2_JOURNEYS if F.key(j) == "archive")
    steps = json.dumps(archive["steps"])                              # the Archive card moves the run's second model to
    assert '"{other_name}"' in steps and '"Cancel"' in steps          # the archive: opened on it, then cancelled (D1222)
    pins = [s.get("click") for s in next(j for j in F.BATCH_2_JOURNEYS if F.key(j) == "pin and icon")["steps"]]
    assert pins.index("Pin") < pins.index("Pinned")                   # pinned, then unpinned


def test_commits_are_of_what_the_journey_made():
    for j in F.BATCH_2_JOURNEYS:
        for i, s in enumerate(j["steps"]):
            if s.get("click") == "Commit all" and "within" not in s:
                assert "{sid}" in j["steps"][i - 1].get("value", ""), j["name"]   # with the run's own message
    review = next(j for j in F.BATCH_2_JOURNEYS if F.key(j) == "commit review")
    roles = [s["as"] for s in review["steps"] if "as" in s]
    assert roles == ["architect", "{role}", "architect", "{role}"]      # asked, sent back, asked again, committed


def test_the_type_step_on_both_sides():
    # the browser's step kinds end with "type" and then "answer" (the window.prompt step, D1215)
    assert "type" in F.STEP_KINDS
    js = _jsx("selfTestDriver.js")
    assert '"type", "answer"]' in js and '("type" in s)' in js and 'new (f.win().MouseEvent)("dblclick"' in js
    src = (REPO / "services" / "api" / "eax" / "testing" / "ui_flows.py").read_text(encoding="utf-8")
    assert 'elif "type" in s:' in src and ".dblclick()" in src
    grid = next(j for j in F.BATCH_2_JOURNEYS if F.key(j) == "grid")
    typed = next(s for s in grid["steps"] if "type" in s)
    assert typed["cell"] == "Description" and typed["row"]
    # Grid.jsx: a double click edits a cell, Enter keeps it; the entity grid has a Description column
    g, gp = _jsx("Grid.jsx"), _jsx("GridPages.jsx")
    assert "onDoubleClick={() => { setActive({ r, c: ci }); setTimeout(() => startEdit(), 0); }}" in g
    assert '{ key: "description", label: "Description"' in gp


def test_the_words_are_the_screens():
    ch, gp, g, ma, gw, q, pin, meta, mo, mm, tr, ver, vw, ba, eg, mv, rd, dv, ar = (_jsx(n) for n in (
        "Changes.jsx", "GridPages.jsx", "Grid.jsx", "ModelAdmin.jsx", "GuidedWizards.jsx", "Quality.jsx", "PinButton.jsx",
        "Metamodel.jsx", "ModelOps.jsx", "ModelMarks.jsx", "Trees.jsx", "Versions.jsx", "Views.jsx", "BusinessArchitecture.jsx",
        "EntityGraph.jsx", "ModelViews.jsx", "ReportDesigner.jsx", "DrawnView.jsx", "ArchitectureRepository.jsx"))
    for words, src in [
        (["My uncommitted changes", "Commit message (optional)", '"Commit all"', "Committed as commit", ">Commits</button>",
          "Roll back the whole commit", "Roll back anyway", "Rolled back as commit", "A note for the committers (optional)",
          "Ask for a commit", "Asked for a commit", "Send back...", "What to change", '"Send back"', "Sent back to the author",
          "clash with content committed since", "All mine", "Commit with these choices"], ch),
        (["Grid of", "Save view", 'placeholder="for example Cloud apps by owner"', "Keeps the columns shown"], gp),
        (["Columns (", "Saved ${batch.length} row", "Filter ${items.length} rows"], g),
        (["Into which child", "Read and compare", '"Merge"', 'label="Run it on"', 'k: "archive"', "Improve the data quality"
          if "Improve the data quality" in ma else 'k: "quality"'], ma),
        (["Improve the data quality of", "Start with", "Stop here"], gw),
        (["Every model"], q), (["☆ Pin", "★ Pinned"], pin), (["+ icon", "Search name, description, owner, industry", ">Hierarchy</button>"], meta),
        (["Shown wherever the model is named"], mo), (["Show self-test runs"], mm),
        (["Open all", "Filter: entity type, entity, ID or value", "Download Excel"], tr),
        (["Compare with the defaults", "Save as a gap analysis...", "Store the gaps in", "Compare and keep", "← Gap analyses"], ver),
        (['"Catalog"', '"Heat map"', '"Matrix"', '"Relationships"', '"Diagram"', "Copy as my model's view", ">Edit</button>", ">Delete</button>"], vw),
        (["<th>Artifact</th>", "ba-table"], ba), (["Start from an entity...", "Follow", "lines coming in", "graph-matches"], eg),
        (['"Impact chain"'], mv), (["1. About", "Show the first rows", "Name it, e.g.", ">Delete</button>"], rd),
        (["Use as project evidence", "a deliverable's artifact", "Deliverable<select", "Note (optional)", "Add as evidence"], dv),
        (['"Data quality"', '"Project completion"', '"Governance health"', '"Sign-off turnaround"', '"Repository coverage"'], ar),
    ]:
        for w in words:
            assert w in src, w


def test_what_is_left_out_is_said():
    src = (REPO / "services" / "api" / "eax" / "testing" / "ui_flows.py").read_text(encoding="utf-8")
    for why in ('"silence a check" silences a real check', '"give people roles on a model" needs a person in Keycloak',
                '"add\n# documents to a model" names a Documents tab', "the reports and dashboards open\n# in the reporting tool"):
        assert why in src, why
