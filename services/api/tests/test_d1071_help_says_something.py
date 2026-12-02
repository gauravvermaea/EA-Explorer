"""Every field's help says something (D1071, R15.4: the screen help to the same bar): a tooltip that only repeats
its field ("The date.", "Why.") tells nobody anything, so a field's help has at least three words and a button's at
least two, and a tab, pop-up or page says what it is in at least three words and how to use it."""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
CATALOGUE = json.loads((REPO / "services/web/src/help/catalogue.json").read_text(encoding="utf-8"))


def too_short(key: str, value) -> bool:
    """Whether one catalogue entry's help is too short to help."""
    kind = key.split(":", 1)[0]
    if isinstance(value, str):
        return len(value.split()) < (3 if kind == "field" else 2)
    return len(value.get("what", "").split()) < 3 or not value.get("how")


def test_every_entry_says_something():
    """No field, button, tab, pop-up or page in the help catalogue is too short to help."""
    bad = [k for k, v in CATALOGUE.items() if k != "_about" and too_short(k, v)]
    assert not bad, f"{len(bad)} help entries to write again: {bad[:20]}"


def test_a_tooltip_that_only_repeats_its_field_is_caught():
    """The check finds "The date." on a field, and passes a tooltip that explains."""
    assert too_short("field:Date", "The date.")
    assert not too_short("field:Date", "The date, as day, month and year.")
    assert too_short("tab:Results", {"what": "The results.", "how": ["Download them."]})
    assert too_short("tab:Results", {"what": "The results so far.", "how": []})
