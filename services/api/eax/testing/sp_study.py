"""The run's scenario planning study (D1345; owner, 28 Dec 2026, 23:00: "Please write detailed test cases for these ...
please always write UI and api test cases for anything new thats developed").

A finished study in the run's own project, made with the fixtures, through the same code the MCP tools run
(eax.scenario_planning, each part confirmed as after the person's yes), so the Scenario planning tab's journey has
something to read in every run, and the API scenario that refuses wrong input (AS-180) has signposts to point at. One
uncertainty, two futures, a signpost, two players in a price war, two options scored in both futures; Buy is the most
robust (its worst case, 3, beats Build's 2), and both players do best cutting prices (a dominant option), though holding
would be better for both. The words and numbers here are what the journey expects on the screen.

What can be abused: nothing new: it lives in the run's own project, removed with the run's test data.
"""

from __future__ import annotations

QUESTION = "Self-test: where should the claims platform run?"
FORCE, LOW, HIGH = "Cloud prices", "Prices fall", "Prices rise"
CHEAP, DEAR = "Cheap cloud", "Dear cloud"
SIGN = "A provider cuts its prices by a fifth"
BUILD, BUY = "Build", "Buy"
GAME, US, RIVAL = "Price war", "Us", "Rival"
RECOMMENDATION = "Buy: its worst case is the best of the options' worst cases."

PARTS: list[tuple[str, list[dict]]] = [
    ("forces", [{"name": FORCE, "kind": "economic", "impact": 4, "uncertainty": 5, "note": "Self-test"}]),
    ("uncertainties", [{"name": FORCE, "low": LOW, "high": HIGH, "force": FORCE}]),
    ("futures", [{"name": CHEAP, "story": "Prices fall by a third.", "true": ["Three providers compete"], "when": "2028",
                  "positions": {FORCE: "low"}},
                 {"name": DEAR, "story": "Prices rise by a quarter.", "true": ["One provider leads"], "when": "2028",
                  "positions": {FORCE: "high"}}]),
    ("signposts", [{"future": CHEAP, "sign": SIGN, "watch": "The providers' price lists", "level": "20%"}]),
    ("players", [{"name": US, "kind": "organisation", "goals": "Low running cost"},
                 {"name": RIVAL, "kind": "competitor", "goals": "Market share"}]),
    ("games", [{"name": GAME, "kind": "simultaneous", "players": [US, RIVAL],
                "options": {US: ["Hold", "Cut"], RIVAL: ["Hold", "Cut"]},
                "payoffs": [{"options": {US: "Hold", RIVAL: "Hold"}, "values": {US: 3, RIVAL: 3}},
                            {"options": {US: "Hold", RIVAL: "Cut"}, "values": {US: 0, RIVAL: 5}},
                            {"options": {US: "Cut", RIVAL: "Hold"}, "values": {US: 5, RIVAL: 0}},
                            {"options": {US: "Cut", RIVAL: "Cut"}, "values": {US: 1, RIVAL: 1}}]}]),
    ("options", [{"name": BUILD, "description": "Run it ourselves"}, {"name": BUY, "description": "A hosted service"}]),
    ("scores", [{"option": BUILD, "future": CHEAP, "value": 2, "why": "Our own hardware costs the same"},
                {"option": BUILD, "future": DEAR, "value": 4, "why": "Our own hardware is cheaper then"},
                {"option": BUY, "future": CHEAP, "value": 3, "why": "Cheaper"},
                {"option": BUY, "future": DEAR, "value": 3, "why": "The contract fixes the price"}]),
]
# what the screen then says, worked out by eax.game_theory (checked by a unit test against the code itself)
ROBUST = f"Most robust: {BUY} (its worst case, 3, is the best of the options' worst cases)."
DOMINANT = f"{US} does best with Cut whatever the others do (a dominant option)."


def make(pc, project: str, user) -> int:
    """The study made and finished in the project (pc: the projects' connection); its version number."""
    from .. import scenario_planning as sp
    started = sp.start(pc, project, user, QUESTION, "single", confirm=True)
    for part, items in PARTS:
        sp.save(pc, project, user, part, items, confirm=True)
    sp.finish(pc, project, user, RECOMMENDATION, BUY, confirm=True)
    return int(started["version"])
