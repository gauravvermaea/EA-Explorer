"""D1297 (owner, 27 Dec 2026, 11:28: "do it"): the SonarQube scan of 27 Dec found 3 issues to fix. The Trade-offs
screen's two checkbox labels get a spoken name, the words people see (javascript:S6853); the laptop template's
development password inside the change log's database address is accepted in writing (secrets:S6698), as the laptop
template is development only. What can be abused here: nothing new: a label's name, and one finding accepted for one
file that holds only the laptop's printed development password."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def test_the_trade_off_checkboxes_have_a_spoken_name():
    jsx = (ROOT / "services/web/src/Tradeoffs.jsx").read_text(encoding="utf-8")
    assert '<label aria-label={`${x.label}${x.detail ? ` ${x.detail}` : ""}`}><input type="checkbox"' in jsx
    assert '<label className="to-optcheck" aria-label={`${o.letter} · ${o.name}`}><input type="checkbox"' in jsx


def test_the_laptop_template_password_is_accepted_for_that_file_only():
    acc = json.loads((ROOT / "services/api/eax/testing/sonar_accepted.json").read_text(encoding="utf-8"))["accepted"]
    mine = [a for a in acc if a["rule"] == "secrets:S6698"]
    assert len(mine) == 1 and mine[0]["file"] == "deploy/templates/eaexplorer.laptop.env" and "D1297" in mine[0]["by"]
