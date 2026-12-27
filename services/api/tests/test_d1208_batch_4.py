"""19.6, batch 4 (D1208; owner, 16 Dec 2026, 09:35: "buuild batch 4"): System admin's pages whose task is to look, done by
the journeys that already look at them; three pages whose task is a command on the machine, done by the commands suite;
seven new journeys (databases and licences, this run watched, AI activity and release notes, the standard look, a model
package, data out with an empty template, a delivery declined)."""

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
    assert len(F.BATCH_4) + len(F.BATCH_4_COMMANDS) == 22 and len(F.BATCH_4_JOURNEYS) == 7
    assert set(F.BATCH_4.values()) <= keys
    assert {F.key(j) for j in F.BATCH_4_JOURNEYS} <= set(F.BATCH_4.values())
    earlier = set(F.BATCH_1) | set(F.BATCH_2) | set(F.BATCH_3)
    assert not (set(F.BATCH_4) | set(F.BATCH_4_COMMANDS)) & earlier, "a page is in one batch only"
    for page in F.BATCH_4:
        assert (REPO / "docs" / "site" / "how-do-i" / f"{page}.md").is_file(), page
        # still opened only, or (D1306) a page with a video done by this batch's own journey
        assert H.PAGES[page]["how"] == "view" or H.PAGES[page] == {"how": "journey", "journey": next(j["name"] for j in F.JOURNEYS if F.key(j) == F.BATCH_4[page])}, page
    for page in F.BATCH_4_COMMANDS:
        assert H.PAGES[page] == {"how": "suite", "where": H.COMMANDS}, page
    for j in F.BATCH_4_JOURNEYS:
        assert j in F.JOURNEYS and j["roles"] == ["super-admin"]
        assert j.get("refused") or j.get("why_no_refusal"), j["name"]
        assert all(next(iter(s)) in F.STEP_KINDS for s in j["steps"]), j["name"]


def test_the_commands_suite_runs_those_commands():
    cmds = (REPO / "eaxcli" / "command_tests.py").read_text(encoding="utf-8")
    for c in ('(["status"],', '(["status", "problems"],', '(["errors", "EAX-AUTH-001"],', '(["access", "admins"],'):
        assert c in cmds, c


def test_nothing_of_the_installation_is_changed():
    words = json.dumps([j["steps"] for j in F.BATCH_4_JOURNEYS], ensure_ascii=False)
    for never in ("Stop", "Silence", "Rotate", "Save the settings", "#/admin/branding", "#/admin/secrets", "#/admin/sql"):
        assert f'"{never}"' not in words and never not in words.replace("Stop is never pressed", ""), never
    for j in F.BATCH_4_JOURNEYS:
        for s in j["steps"]:
            if "fill" in s:
                assert "{sid}" in s["value"], (j["name"], s)       # what it makes carries the run's id


def test_the_words_are_the_screens():
    for words, src in [
        (["What it holds", "Answers"], _jsx("Databases.jsx")), (["Product or library", "How it is used"], _jsx("Admin.jsx")),
        (["Results so far", ">Watch</button>", '["history", "History"]', "Skipped, warnings"], _jsx("TestRuns.jsx")),
        (["Watching self-test"], _jsx("TestWatch.jsx")), (["mcp-activity", "<label>Last <select", "days</option>"], _jsx("Mcp.jsx")),
        (["?group=<name>"], _jsx("Documentation.jsx")), (['window.history.replaceState(null, "", "#/my-profile")'], _jsx("branding.jsx")),
        (["Zip (JSON and CSV)", "This computer", '"Download"}'], _jsx("ModelOps.jsx")),
        (["⬆ Take data out", "Empty template", "Build and download"], _jsx("Sheets.jsx")),
        (['["file", "A file for another system"', 'file: ["What is it for?", "Download the file", "Done"]'], _jsx("importWizardLists.js")),
        (["+ Add a source", '<Field label="Name">', "Decline this delivery", '<Field label="Why"', ">Change</button>",
          "On (when off, nothing is taken from it)"], _jsx("Deliveries.jsx")),
    ]:
        for w in words:
            assert w in src, w


def test_what_is_left_out_is_said():
    src = (REPO / "services" / "api" / "eax" / "testing" / "ui_flows.py").read_text(encoding="utf-8")
    for why in ("run SQL signs in to the database with its own login", "change the installation for everyone",
                "follow a setup guide shows the deploy\n# page in a frame"):
        assert why in src, why
