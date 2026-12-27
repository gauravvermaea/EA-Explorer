"""19.6, batch 6 (D1212; owner, 16 Dec 2026, 12:02: "do batch 6"): the last How do I pages only opened: projects made
(blank, from a template, derived), changed and finished; gaps given a work package and a migration plan; a maturity
assessment, a compliance review, a document from a template, reference folders, a link attribute, extend, a model
package downloaded and uploaded. With them every How do I page is done by a journey, a suite, a command or by hand."""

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
    assert len(F.BATCH_6) == 20 and len(F.BATCH_6_JOURNEYS) == 10
    assert len(keys) == len(F.JOURNEYS), "every journey has a key of its own"
    assert set(F.BATCH_6.values()) == {F.key(j) for j in F.BATCH_6_JOURNEYS}
    earlier = (set(F.BATCH_1) | set(F.BATCH_2) | set(F.BATCH_3) | set(F.BATCH_4) | set(F.BATCH_4_COMMANDS)
               | set(F.BATCH_5))
    assert not set(F.BATCH_6) & earlier, "a page is in one batch only"
    for page in F.BATCH_6:
        assert (REPO / "docs" / "site" / "how-do-i" / f"{page}.md").is_file(), page
        # still opened only, or (D1306) a page with a video done by this batch's own journey
        assert H.PAGES[page]["how"] == "view" or H.PAGES[page] == {"how": "journey", "journey": next(j["name"] for j in F.JOURNEYS if F.key(j) == F.BATCH_6[page])}, page
    for j in F.BATCH_6_JOURNEYS:
        assert j in F.JOURNEYS and j["roles"] == ["super-admin"]
        assert j.get("refused") or j.get("why_no_refusal"), j["name"]
        assert all(next(iter(s)) in F.STEP_KINDS for s in j["steps"]), j["name"]
        if j.get("headless_only"):
            assert j.get("why_headless"), j["name"]


def test_no_page_is_left_only_opened():
    done = (set(F.BATCH_1) | set(F.BATCH_2) | set(F.BATCH_3) | set(F.BATCH_4) | set(F.BATCH_4_COMMANDS)
            | set(F.BATCH_5) | set(F.BATCH_6))
    left = [p for p, v in H.PAGES.items() if v["how"] == "view" and p not in done]
    assert left == [], left


def test_what_a_journey_makes_carries_the_runs_id():
    plain = {"Name or description", "Search the library", "Search standards", "Search by name or ID", "Filter entity types",
             "Link 1 address", "Link 1 note", "Web address", "Search name, description, owner, industry"}
    for j in F.BATCH_6_JOURNEYS:
        for s in j["steps"]:
            if "fill" in s and s["fill"] not in plain:
                assert "{sid}" in s["value"], (j["name"], s)
            if "answer" in s:
                assert "{sid}" in s["answer"], (j["name"], s)
        if any(s.get("click") == "Create the project" for s in j["steps"]):
            assert any("remember" in x for x in j["steps"]), j["name"]      # the new project found again by its address


def test_a_downloaded_file_can_be_uploaded_in_the_same_journey():
    py = (REPO / "services" / "api" / "eax" / "testing" / "ui_flows.py").read_text(encoding="utf-8")
    js = (WEB / "selfTestDriver.js").read_bytes().decode("utf-8")
    assert 'state.setdefault("files", {})[s["keep"]] = (d.value.suggested_filename, Path(path).read_bytes())' in py
    assert 'got = state.setdefault("files", {}).get(s["kept"])' in py
    assert "if (s.kept) return" in js and ("\r\n" not in js or "\n" not in js.replace("\r\n", ""))  # one line ending throughout (git keeps LF, a Windows checkout CRLF: either is right, never a mix)
    rt = next(j for j in F.BATCH_6_JOURNEYS if F.key(j) == "model package round trip")
    kinds = [(next(iter(s)), s.get("keep") or s.get("kept")) for s in rt["steps"] if s.get("keep") or s.get("kept")]
    assert kinds == [("download", "package"), ("upload", "package")] and rt["headless_only"]


def test_nothing_is_offered_to_everyone():
    words = json.dumps([j["steps"] for j in F.BATCH_6_JOURNEYS], ensure_ascii=False)
    assert '"option": "A project model"' in words              # the uploaded package: never a library model
    assert "Make the model a library" not in words and "Promote" not in words
    for never in ("Make it a library project", "Save as a project template", "Make it and send it"):
        assert never not in words, never
    maturity = next(j for j in F.BATCH_6_JOURNEYS if F.key(j) == "maturity assessment")["steps"]
    assert {"click": "Delete", "exact": True} in maturity      # the draft goes again


def test_the_words_are_the_screens():
    for words, src in [
        (["+ Select existing models", "+ Select existing</button>", 'aria-label="Its role in the project"', "Kind of project",
          'placeholder="e.g. Regulatory change"', '"Create the project"', '"Save the changes"', "Started from ",
          "Build the repository now", "Repository: <RepoState", ": read only.", 'title="Finish the project"',
          "<b>Freeze it</b>", '"Freeze"', 'aria-label="Finish the project"', '"Segment"', "Derive and keep the parent-child link",
          'placeholder="Name or description"', "Add {n ||", "Add the model", "📚 Add a template from a library…",
          "＋ New document from it", ">Templates <span"], _jsx("Projects.jsx")),
        (["+ New gap analysis", "Source (baseline) <select"], _jsx("ProjectTabs.jsx")),
        (["Compare and keep", "+ work package", "Save as a gap analysis..."], _jsx("Versions.jsx")),
        (['placeholder = "Search by name or ID"'], _jsx("DataEntry.jsx")),
        (["Against the baseline"], _jsx("Scenarios.jsx")),
        (["Offered from"], _jsx("ProjectGovernance.jsx")),
        (['label="Gap analysis"', 'label="First grouping"', "One per gap", '"The roadmap as a tracking sheet in a project"',
          '"Make the work packages"', "Open the roadmap sheet", '"The solution or change reviewed"', "Record it in the governance log",
          "Logged as <b>"], _jsx("GuidedWizards.jsx")),
        (["＋ New assessment", "Make a draft", 'Title <span className="quiet">', '"Delete this draft?"'], _jsx("Surveys.jsx")),
        (['placeholder="Search the library"', "＋ Add</button>", ">Done</button>"], _jsx("TemplateBrowser.jsx")),
        (["＋ Folder", "🔗 Add a link", '"Add the link"', 'label="Web address"', "Take the folder away", "Reference material"],
         _jsx("References.jsx")),
        (['["url", "Link (one or more, with notes)"]'], _jsx("MetamodelEditor.jsx")),
        (["aria-label={`Link ${i + 1} address`}", "aria-label={`Link ${i + 1} note`}"], _jsx("Links.jsx")),
        (['label="Take from the metamodel of"', "`Add ${count"], _jsx("ModelAdmin.jsx")),
        (['title="Upload a model"', 'label="Upload it as"', "A project model (you become its Model Admin)", '"3. Name"'],
         _jsx("ModelOps.jsx")),
    ]:
        for w in words:
            assert w in src, w


def test_the_upload_dialog_is_opened_by_the_models_list_button():
    """There is no upload wizard: "Upload a model" is a dialog the Models list's button opens (ModelOps.jsx UploadButton);
    "#/model-admin/wizards?wizard=upload" only showed the button's words, so the file input was never in a dialog (the
    full test of 16 Dec 2026, D1217)."""
    rt = next(j for j in F.JOURNEYS if j["name"].startswith("model package round trip"))
    steps = rt["steps"]
    assert not any("wizard=upload" in str(s.get("open", "")) for s in steps)
    at = next(i for i, s in enumerate(steps) if s.get("upload"))
    assert steps[at - 1] == {"click": "⬆ Upload a model", "exact": True, "opens": F.DIALOG}
