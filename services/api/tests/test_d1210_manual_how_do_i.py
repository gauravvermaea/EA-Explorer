"""D1210 (owner, 16 Dec 2026, 09:46: "anything that has to be done manually or needs a person or cant be done unattened,
remove them from batch and add them to manual test. Make manual tests for them now"; 09:47: "Dont test the things that are
going to change for everyone remove them from testing in automated manner. Put them also in manual test suite"): 47 How do
I pages are manual tests, each naming its step in the manual test pack (areas 13 and 14, and 12's board step); none of
them is done by an automated journey."""

from __future__ import annotations

import json
import re
from pathlib import Path

from eax.testing import howdoi_check as H
from eax.testing import ui_flows as F

REPO = Path(__file__).resolve().parents[3]
PACK = REPO / "manual-tests"


def _manual_pages() -> dict[str, str]:
    out = {}
    for page, e in H.PAGES.items():
        m = re.match(r"manual test (\d\d-\d\d) ", e.get("why", "")) if e["how"] == "manual" else None
        if m:
            out[page] = m.group(1)
    return out


def test_each_page_names_a_step_that_is_there():
    steps = {s["id"]: s for a in json.loads((PACK / "cases.json").read_text(encoding="utf-8"))["areas"] for s in a["steps"]}
    pages = _manual_pages()
    assert len(pages) >= 47
    for page, step in pages.items():
        assert step in steps, (page, step)
        assert (REPO / "docs/site/how-do-i" / f"{page}.md").is_file(), page
        assert "How do I" in steps[step]["do"] or "(Accept a record" in steps[step]["do"], (page, step)


def test_the_two_areas_and_their_folders():
    areas = {a["area"]: a for a in json.loads((PACK / "cases.json").read_text(encoding="utf-8"))["areas"]}
    for name, folder in (("13 How do I by hand", "13-how-do-i-by-hand"), ("14 Changes for everyone", "14-changes-for-everyone")):
        assert name in areas and areas[name]["steps"][-1]["do"].startswith("Clean up")
        assert (PACK / folder / "STEPS.md").is_file() and (PACK / folder / "protea-claims-model.zip").is_file()
        assert f"[{folder}/]({folder})" in (PACK / "README.md").read_text(encoding="utf-8")
    assert "each setting put back" in (PACK / "README.md").read_text(encoding="utf-8")


def test_none_of_them_is_in_an_automated_batch():
    pages = set(_manual_pages())
    batched = set(F.BATCH_1) | set(F.BATCH_2) | set(F.BATCH_3) | set(F.BATCH_4) | set(F.BATCH_4_COMMANDS)
    assert not pages & batched
    everyone = {p for p, e in H.PAGES.items() if e["how"] == "manual" and H.EVERYONE in e.get("why", "")}
    assert {"set-the-branding", "rotate-everything", "set-the-ip-allow-list", "principles-library", "approve-and-publish"} <= everyone


def test_the_passwords_stay_on_the_screen():
    reset = next(a for a in json.loads((PACK / "cases.json").read_text(encoding="utf-8"))["areas"] if a["area"].startswith("13 "))
    step = next(s for s in reset["steps"] if "reset-password" in s["do"])
    assert "on the screen only" in step["do"] and "in no log or file" in step["expect"]
