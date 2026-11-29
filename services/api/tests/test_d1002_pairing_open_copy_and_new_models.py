"""Site pairings (owner, 29 Nov 2026, 17:48): "I need to be able to open the what was configured / edit it"; "When a key
is copied i need some sort of feedback its being copied"; "IF more models are added later will site sync pick them up?"."""
from __future__ import annotations

import inspect
from pathlib import Path

from eax import pairing as sp

ROOT = Path(__file__).resolve().parents[3]
JSX = (ROOT / "services/web/src/Pairings.jsx").read_text(encoding="utf-8")


def test_a_pairing_opens_with_what_it_was_set_up_with_and_saves_what_may_change():
    assert "function OpenDialog(" in JSX and '<button onClick={() => setEditing(true)}>Open</button>' in JSX
    assert 'action: "change", send_mode: d.send_mode, every_minutes: d.every_minutes, scope: d.scope' in JSX
    assert 'action: "change", commit_mode: d.commit_mode' in JSX
    for shown in ("Sends to", "Comes from", "Certificate trusted", "Batches", "Made"):
        assert shown in JSX, shown
    src = inspect.getsource(sp.decide)            # what the dialog saves is what change takes
    assert 'action == "change"' in src and '"every_minutes"' in src and '_clean_scope(d.get("scope", p["scope"])' in src


def test_copying_a_key_says_so():
    assert "export function CopyButton(" in JSX and '<CopyButton text={out.key} what="The key" />' in JSX
    assert "✓ Copied" in JSX and "is copied: paste it on the other site" in JSX
    assert "press Ctrl+C" in JSX                  # where the browser refuses the clipboard, the key is selected instead
    assert "navigator.clipboard?.writeText(out.key)}>Copy</button>" not in JSX


def test_the_entire_site_takes_in_models_and_projects_made_later():
    """The entire site's items are read at each sync (not when paired): a model made later goes at the next sync, and an
    automatic sync sends it as changed (it was never sent). Chosen models are only the ones chosen."""
    src = inspect.getsource(sp._scope_items)
    assert 'if scope.get("all", True):' in src and "FROM core.models WHERE NOT is_deleted" in src
    assert "FROM proj.projects WHERE NOT coalesce(is_test_data, false)" in src
    assert "_scope_items(core, pc, p)" in inspect.getsource(sp.enqueue)
    assert "sent.get((item[\"kind\"], item[\"id\"])) == fp" in inspect.getsource(sp.enqueue)   # never sent: it goes


def test_models_and_projects_are_chosen_with_a_filter():
    """17:52: "when we sync what can we sync projects or models or both? ... can I have a search ... filter on model and
    project selection"; 17:53: "show models in one tab project in another and allow me to filter": any mix; models,
    projects and the organisation each on a tab, each list with its own filter, only the chosen ones, tick or untick those shown."""
    assert 'role="tablist"' in JSX and '["models", `Models (${nM} chosen)`]' in JSX and '["projects", `Projects (${nP} chosen)`]' in JSX
    assert '<ChooseList items={ms} k="models"' in JSX and '<ChooseList items={ps} k="projects"' in JSX
    assert "placeholder={`Filter ${what} by name`}" in JSX and "the chosen ones" in JSX
    assert "const shown = items.filter((it) => hit(it.name) && (!onlyChosen" in JSX and "Tick those shown" in JSX
    assert "any mix of models, projects and the organisation's content" in JSX
