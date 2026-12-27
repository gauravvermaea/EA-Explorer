"""19.6, batch 3 (D1207; owner, 16 Dec 2026, 09:23: "do batch 3 and fix the help pages"): 25 How do I pages done on the
screens by nine journeys, written from the JSX: the run's project (phase documents checked out and in, steps, the charter, a
key question answered, task statuses, a principle refined, the calendar's link, the content framework and a kind of record)
and finding things (the governance log, the board, the portfolio, search, the notifications). The "type" step now also types
into a rich-text box ("into"). Six help pages that named screens EA Explorer has not got are put right."""

from __future__ import annotations

import json
import re
from pathlib import Path

from eax.testing import howdoi_check as H
from eax.testing import ui_flows as F

REPO = Path(__file__).resolve().parents[3]
WEB = REPO / "services" / "web" / "src"
HOWDOI = REPO / "docs" / "site" / "how-do-i"


def _jsx(name: str) -> str:
    return (WEB / name).read_text(encoding="utf-8")


def _page(name: str) -> str:
    return (HOWDOI / f"{name}.md").read_text(encoding="utf-8")


def test_twenty_five_pages_each_on_a_journey_of_the_batch():
    keys = {F.key(j) for j in F.BATCH_3_JOURNEYS}
    assert len(F.BATCH_3) == 25 and len(F.BATCH_3_JOURNEYS) == 9
    assert set(F.BATCH_3.values()) == keys
    assert not set(F.BATCH_3) & (set(F.BATCH_1) | set(F.BATCH_2)), "a page is in one batch only"
    for page in F.BATCH_3:
        assert (HOWDOI / f"{page}.md").is_file(), page
        # still opened only, or (D1306) a page with a video done by this batch's own journey
        assert H.PAGES[page]["how"] == "view" or H.PAGES[page] == {"how": "journey", "journey": next(j["name"] for j in F.JOURNEYS if F.key(j) == F.BATCH_3[page])}, page
    for j in F.BATCH_3_JOURNEYS:
        assert j in F.JOURNEYS and j["roles"] == ["super-admin"]
        assert j.get("refused") or j.get("why_no_refusal"), j["name"]
        assert all(next(iter(s)) in F.STEP_KINDS for s in j["steps"]), j["name"]
        if "has-text" in json.dumps(j["steps"]) and "charter" in j["name"]:
            assert j.get("headless_only") and j.get("why_headless"), j["name"]


def test_each_journey_only_touches_what_it_made():
    for j in F.BATCH_3_JOURNEYS:
        text = json.dumps(j["steps"], ensure_ascii=False)
        if F.key(j) != "finding things":
            assert "#/projects/{p}" in text, j["name"]               # the run's project only
        for s in j["steps"]:
            typed = s["type"] if "type" in s else s.get("value", "") if "fill" in s else ""
            if "fill" in s and s["fill"] in ("Name, ID, description, tag or any value", "Entity type"):
                continue                                              # a search: it finds, it saves nothing
            if typed:
                assert "{sid}" in typed or typed.startswith(("#/projects/{p}", "KS")), (j["name"], s)
    words = json.dumps([j["steps"] for j in F.BATCH_3_JOURNEYS], ensure_ascii=False)
    assert "#/project-admin/principles" not in words                  # the Organisation base's principles are everyone's
    assert "Send for approval" not in words                           # no sign-off people on the run's project


def test_rich_text_is_typed_into_on_both_sides():
    src = (REPO / "services" / "api" / "eax" / "testing" / "ui_flows.py").read_text(encoding="utf-8")
    assert 'elif s.get("into"):' in src and 'if s.get("then", "Enter"):' in src
    js = _jsx("selfTestDriver.js")
    assert "if (s.into) {" in js and "box.innerText = String(s.type);" in js
    rich = _jsx("RichText.jsx")
    assert 'className="rich-edit" contentEditable' in rich and "onInput={(e) => onChange(e.currentTarget.innerHTML)}" in rich


def test_the_words_are_the_screens():
    pj, kq, gov, tasks, pr, cal, cf, gr, grid, ar = (_jsx(n) for n in (
        "Projects.jsx", "KeyQuestions.jsx", "ProjectGovernance.jsx", "ProjectTasks.jsx", "Principles.jsx", "Calendar.jsx",
        "ContentFramework.jsx", "GovernanceRecords.jsx", "GridPages.jsx", "ArchitectureRepository.jsx"))
    for words, src in [
        (["Templates/documents not in use", "⬆ Add a document", '<Field label="Document class">', "＋ A new class…",
          '<Field label="New class name"', '<Field label="Phase">', '<Field label="Document name"', '"Add it"', ">Check out</button>",
          ">Check in…</button>", "History (${d.versions})", "Won't need</button>", '<Field label="Why">', "Mark it not needed",
          "↺ Bring it back", '<Field label="What changed"', '"Check in"}', "＋ Add a step", "＋ sub step", '<Field label="Step">',
          '<Field label="Note"', "Add the step", "Open the sub step", ">Take away</button>", " open</span>"], pj),
        (["The project's architecture charter", "✎ Change", "Approve the charter", "approved by", "＋ New kind",
          "A new kind of record", '<Field label="Reference prefix"', ">Add</button>", "Remove the kind", "governance log"], gov),
        (["+ Add a key question", "Add the question", "✎ Answer it", "kq-answer-form", "+ a link", "aria-label={`Link ${i + 1}`}",
          '"Answer it"', "Record the stakeholder's decision…", 'aria-label="Who decided"', ">Record it</button>", "kq-card"], kq),
        (["Statuses…", 'aria-label="New status"', "＋ Add</button>", ">✕</button>", "a scratchpad, not a plan"], tasks),
        (["＋ Add a principle", "＋ Refine it", "Refined by", ">Take out</button>", ': "A new principle"', 'aria-label={`Principle ${r.name}`}'], pr),
        (["🔗 Subscribe…", 'aria-label="Subscription link"', ">Copy</button>", 'setMsg("Copied.")', ">Done</button>"], cal),
        (["▦ Map", "🏷 Tag items", 'aria-label="Area"'], cf), (['aria-label="Kind"', "ADRs", "Every kind"], gr),
        (["Name, ID, description, tag or any value", 'placeholder="Entity type"', ">Search</button>"], grid),
        (["function Board()"], ar),
    ]:
        for w in words:
            assert w in src, w
    assert "Show self-test runs" in _jsx("ModelMarks.jsx")


def test_the_help_pages_name_screens_that_are_there():
    """D1207: six pages named screens EA Explorer has not got (found writing batches 1 to 3)."""
    tags = _page("tag-entities-with-labels")
    assert "screen: #/metamodel/{m}/entry" in tags and "**Tags**" in tags and "Open the model, **Tags**" not in tags
    rel = _page("relate-an-entity-to-many")
    assert "**+ Relationship**" in rel and "**Done**" in rel and "**Relate to**" not in rel
    com = _page("comment-on-an-entity")
    assert "no comments on entities" in com and "screen: #/notifications/new" in com and "**Resolve**" not in com
    assert not re.search(r"entities/\$\{[^}]+\}/comments", "".join(p.read_text(encoding="utf-8") for p in WEB.glob("*.jsx")))
    docs = _page("add-documents-to-a-model")
    assert "screen: #/projects/{p}/otherdocs" in docs and "**Change documents**" in docs
    level = _page("set-a-models-architecture-level")
    assert "screen: #/projects/{p}/edit" in level and "**Depth**" in level and "has no level of its own" in level
    assert 'const DEPTHS = [["strategic", "Strategic"' in _jsx("Projects.jsx")
    base = _page("choose-a-projects-base")
    assert "**Take**" in base and "**Derive from**" in base and "Pick each model and the tag" not in base
    assert "Offered from" in _jsx("ProjectGovernance.jsx") and 'aria-label="Derive from"' in _jsx("ProjectGovernance.jsx")
    for page in ("tag-entities-with-labels", "comment-on-an-entity", "add-documents-to-a-model", "set-a-models-architecture-level"):
        screen = re.search(r"^screen:\s*(.*)$", _page(page), re.M).group(1).strip()
        assert H.PAGES[page]["how"] == "journey" or H.PAGES[page]["steps"][0]["open"] == screen, page   # opened where it says (D1306: or its journey)


def test_what_is_left_out_is_said():
    src = (REPO / "services" / "api" / "eax" / "testing" / "ui_flows.py").read_text(encoding="utf-8")
    for why in ("the sign-off pages need the project's sign-off\n# people set", '"organise project documents in folders" names its folder in a window.prompt',
                "the principles library is the\n# Organisation base's", '"choose a project\'s base" named a model and tag\n# picker'):
        assert why in src, why
