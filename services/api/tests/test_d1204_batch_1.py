"""19.6, batch 1 (D1204; owner, 16 Dec 2026, 06:52: "Lets do them in batches of 25 in the next release"): 25 How do I pages
of models and content done on the screens by nine journeys, each written from its screen's JSX. They are run with
eax test ui --journey <key>; the pages move from "opened" to the journeys only once the owner has seen them pass."""

from __future__ import annotations

import re
from pathlib import Path

from eax.testing import howdoi_check as H
from eax.testing import ui_flows as F

REPO = Path(__file__).resolve().parents[3]
WEB = REPO / "services" / "web" / "src"


def _jsx(name: str) -> str:
    return (WEB / name).read_text(encoding="utf-8")


def test_twenty_five_pages_each_on_a_journey_of_the_batch():
    keys = {F.key(j): j for j in F.BATCH_1_JOURNEYS}
    assert len(F.BATCH_1) == 25 and len(F.BATCH_1_JOURNEYS) == 9
    for page, key in F.BATCH_1.items():
        assert key in keys or key in {F.key(j) for j in F.JOURNEYS}, (page, key)
        assert (REPO / "docs" / "site" / "how-do-i" / f"{page}.md").is_file(), page
        # still opened only, or (D1306) a page with a video done by this batch's own journey
        assert H.PAGES[page]["how"] == "view" or H.PAGES[page] == {"how": "journey", "journey": next(j["name"] for j in F.JOURNEYS if F.key(j) == F.BATCH_1[page])}, page
    for j in F.BATCH_1_JOURNEYS:
        assert j in F.JOURNEYS and j["roles"] == ["super-admin"]
        assert j.get("refused") or j.get("why_no_refusal"), j["name"]
        assert all(next(iter(s)) in F.STEP_KINDS for s in j["steps"]), j["name"]


def test_each_journey_only_touches_what_it_made():
    for j in F.BATCH_1_JOURNEYS:
        text = str(j["steps"])
        made = any(k in s for s in j["steps"] for k in ("fill", "click_re")) or "Save" in text
        assert "{sid}" in text or not made, j["name"]               # what it makes carries the run's id
        assert "#/metamodel/{m}" in text or "{other" in text or "{model_name}" in text, j["name"]   # the run's models only
    words = str([j["steps"] for j in F.BATCH_1_JOURNEYS])
    assert "{other}" in words and "Freeze for good" in words and "Unfreeze" in words   # frozen and back, the second model


def test_the_words_are_the_screens():
    """Each button, label and message the journeys use is in the JSX they were written from."""
    de, mv, mme, mo, ma, ver, q, k, rel = (_jsx(n) for n in ("DataEntry.jsx", "ModelViews.jsx", "MetamodelEditor.jsx", "ModelOps.jsx",
                                                         "ModelAdmin.jsx", "Versions.jsx", "Quality.jsx", "Kpis.jsx", "RelAttributes.jsx"))
    meta = _jsx("Metamodel.jsx")
    for words, src in [
        (["+ Relationship", "Relationship and the type at the other end", "Search by name or ID", ">Add</button>", ">Done</button>",
          "Added: ", "\"⋯\"", "✕</button>", "↶ Roll back to here", ">Roll back</button>", "✎ Edit"], de),
        (['aria-label="Relationship name"', '"Saved."'], rel),
        (["◀ Earlier", '"Neighbourhood"', '"Both ways"', '"Family tree"', '["history", "History"]', '["graph", "Graph"]'], mv),
        (["Saved as metamodel version", 'label: "Data type"', 'label: "Checks"', 'label: "Message shown when it fails"',
          'label: "Target entity type"', '["mandatory", "Mandatory"'], mme),
        (['label="+ Entity type"', 'label="+ Attribute"', 'label="+ Mapping"', 'label="+ Rule"'], meta),
        (["definition and rules"], mv),
        ([">+ New draft</button>", "Changes to a model", "Create the draft", "+ Comment", "Send back...", "Reject...", "Resubmit...",
          '"Send back for changes"', '"Resubmit for review"', 'reject: ["Reject", "Why'], mo),
        (['label="Run it on"', ">Unfreeze</button>" if ">Unfreeze</button>" in ma else '"Unfreeze"', "Freeze for good",
          "Why (shown on the model)", "Type the model's name"], ma),
        (["Tag name, e.g. Baseline 2026", "Tag the model now", "Make this the latest...", "Type the tag's name to confirm",
          "Overwrite the model", "(the latest)", "automatic"], ver),
        (["The score:", '"Measure now"', "Completeness by entity type", "Settings, weights and rules", "Stale after", "+ New rule",
          "What would it find?", ">Delete</button>"], q),
        (["+ Add a KPI", "Stop keeping it", "Entity type <select"], k),
    ]:
        for w in words:
            assert w in src, w
    assert "Lock..." in mme and 'placeholder="Why (shown to everyone)"' in mme and ">Unlock</button>" in mme
    assert 'placeholder="Search entity or message"' in mme


def test_what_is_left_out_is_said():
    src = (REPO / "services" / "api" / "eax" / "testing" / "ui_flows.py").read_text(encoding="utf-8")
    for why in ("are in batch 2", "types into a cell", '"comment on an entity" has no screen', '"tag entities with labels" is the Tags'):
        assert why in src, why
    # no comment on an entity anywhere in the screens: the page names a screen that is not there
    assert not re.search(r"entities/\$\{[^}]+\}/comments", "".join(p.read_text(encoding="utf-8") for p in WEB.glob("*.jsx")))


def test_what_it_made_is_committed_before_its_history_is_read():
    """The run's model is a project model: only committed content has a history (D1206 put this right before any run)."""
    hist = next(j for j in F.BATCH_1_JOURNEYS if F.key(j) == "entity history")
    words = [s.get("fill") or s.get("click") for s in hist["steps"]]
    assert words.index("Commit all") < words.index("History")
    family = next(j for j in F.BATCH_1_JOURNEYS if F.key(j) == "metamodel download and the model family")
    assert F._SHOW_SELF_TEST in family["steps"]                    # the run's models are hidden until this is ticked
