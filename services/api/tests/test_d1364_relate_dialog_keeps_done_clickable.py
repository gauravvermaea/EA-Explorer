"""D1364: in the Relate dialog (DataEntry.jsx AddRelationshipDialog) the search box takes the focus when the dialog
opens, not again after each Add. The server's full test, 30 Dec 2026: the journey "relationships: one entity related to
two ..." stopped at "click Done: Timeout 30000ms exceeded". After an Add the picked entity is cleared, the search box came
back with autoFocus, and focusing it opens its list (up to 30 entities), which lay over the Done button: a person had to
close the list first. The laptop's slower list had not filled before the click. A screen bug, not the test's."""

from __future__ import annotations

from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "web" / "src" / "DataEntry.jsx"


def _dialog() -> str:
    text = SRC.read_text(encoding="utf-8")
    start = text.index("function AddRelationshipDialog(")
    return text[start:text.index("\nfunction ", start + 10)]


def test_the_search_box_is_focused_only_before_the_first_add():
    d = _dialog()
    assert "<EntityPicker model={model} autoFocus={added.length === 0}" in d
    assert "<EntityPicker model={model} autoFocus value=" not in d


def test_done_is_never_disabled_and_the_list_opens_on_focus():
    d = _dialog()
    assert '<button className="ed-btn secondary" onClick={onClose}>Done</button>' in d     # what the journey clicks
    picker = SRC.read_text(encoding="utf-8").split("export function EntityPicker(")[1].split("\nexport function ")[0]
    assert "onFocus={() => setOpen(true)}" in picker        # why a focused box covers the buttons below it
