"""D1306: the How do I pages that have a video are done on the screens, not only opened.

The owner, 27 Dec 2026, 17:40: "have you added new how do i ui test cases based on new how do i videos" and
"meke new tests". 37 pages with a YouTube video (the videos workbook, sheet "How DO I") were tested by opening
their screen only. Each is now done by the journey its batch (D1204 to D1212) wrote for it, as the video shows.
What can be abused: nothing new; a journey only touches what it made itself (the batches' own tests).
"""
from __future__ import annotations

from eax.testing import howdoi_check as H
from eax.testing import ui_flows as F

VIDEO_PAGES = [
    "edit-entities-in-the-grid", "add-a-relationship", "comment-on-an-entity", "commit-your-changes",
    "add-an-entity-type", "add-an-attribute", "allow-a-relationship", "download-a-metamodel", "add-a-quality-rule",
    "add-your-own-kpi", "extend-from-another-model", "detach-a-model-from-its-parent", "archive-a-model",
    "bring-a-model-back-from-the-archive", "delete-a-model", "download-a-model-package", "add-documents-to-a-model",
    "copy-a-view-into-your-model", "choose-the-stencil", "build-your-own-report", "bring-data-in-with-the-guide",
    "download-an-empty-template", "decline-a-delivery", "derive-a-new-project", "edit-a-project",
    "choose-a-projects-base", "answer-a-key-question", "compare-business-scenarios", "assess-ea-capability-maturity",
    "approve-a-project-charter", "build-a-projects-repository", "add-a-document-from-a-template",
    "add-a-link-to-a-document", "check-a-document-out", "check-a-document-in", "add-a-kind-of-governance-record",
    "accept-an-answer",
]


def _batches() -> dict:
    out = {}
    for n in ("BATCH_1", "BATCH_2", "BATCH_3", "BATCH_4", "BATCH_5", "BATCH_6"):
        out.update(getattr(F, n))
    return out


def test_thirty_seven_pages_once_each():
    assert len(VIDEO_PAGES) == 37 and len(set(VIDEO_PAGES)) == 37


def test_each_is_done_by_its_batchs_journey():
    names = {F.key(j): j["name"] for j in F.JOURNEYS}
    batches = _batches()
    for page in VIDEO_PAGES:
        assert page in batches, page
        assert H.PAGES[page] == {"how": "journey", "journey": names[batches[page]]}, page


def test_none_of_them_is_only_opened():
    assert [p for p in VIDEO_PAGES if H.PAGES[p]["how"] == "view"] == []


def test_every_journey_named_by_a_page_is_there():
    names = {j["name"] for j in F.JOURNEYS}
    for page in VIDEO_PAGES:
        assert H.PAGES[page]["journey"] in names, page


def test_the_journeys_run_as_super_admin_and_say_what_is_refused():
    by_name = {j["name"]: j for j in F.JOURNEYS}
    for page in VIDEO_PAGES:
        j = by_name[H.PAGES[page]["journey"]]
        assert j["roles"] == ["super-admin"], page
        assert j.get("refused") or j.get("why_no_refusal"), page


def test_the_source_says_why():
    src = open(H.__file__, encoding="utf-8").read()
    assert src.count("(D1306)") == 37
