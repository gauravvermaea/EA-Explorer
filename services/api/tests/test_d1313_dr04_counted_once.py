"""D1313: DR-04 Dependency counts and hot spots counts each entity's dependencies once for all entities.

The full test of 27 Dec 2026 (owner, 19:36: "FAILED reports: DR-04 Dependency counts and hot spots as super-admin: not
loaded after 120 seconds"): rpt.dr_fan counted with two sub-queries per entity, each reading rpt.dependency_edges (every
relationship of every model) again; 7 seconds for the reports suite's 33 entities, past 120 seconds across the test
database. Checked on PostgreSQL 16 with 4,000 entities and 12,500 relationships: the same rows (none differing either
way), the same columns and types; 3.3 to 5.6 seconds a chart before, 15 milliseconds after.
What can be abused: nothing new; a read-only view with the same columns and the same grant.
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SQL = REPO / "services/api/migrations/sql/0160_r19_9_dr04_counted_once.sql"
PY = REPO / "services/api/migrations/versions/0160_r19_9_dr04_counted_once.py"
OLD = REPO / "services/api/migrations/sql/0012_viewpoints.sql"


def _view(text: str) -> str:
    start = re.search(r"CREATE (OR REPLACE )?VIEW rpt\.dr_fan AS", text).start()
    return text[start:text.index(";", start)]


def _columns(view: str) -> list[str]:
    select = view[view.index("\nSELECT ") + 8:view.index("\n  FROM rpt.entities e")]
    out = []
    for part in re.split(r",\s*(?![^()]*\))", select):
        part = " ".join(part.split())
        m = re.search(r"\bAS (\w+)$", part)
        out.append(m.group(1) if m else part.split(".")[-1])
    return out


def test_counted_once_not_per_entity():
    view = _view(SQL.read_text(encoding="utf-8"))
    assert "WHERE d.provider = e.entity_id" not in view and "WHERE d.dependant = e.entity_id" not in view
    assert view.count("rpt.dependency_edges") == 1 and "AS MATERIALIZED" in view
    assert "GROUP BY provider" in view and "GROUP BY dependant" in view
    assert "coalesce(dn.dependants, 0)" in view and "coalesce(up.depends_on, 0)" in view


def test_the_same_columns_in_the_same_order():
    old = _columns(_view(OLD.read_text(encoding="utf-8")))
    new = _columns(_view(SQL.read_text(encoding="utf-8")))
    assert old == new == ["model_id", "model_name", "entity_type", "domain", "display_id", "name", "criticality",
                          "lifecycle", "dependants", "depends_on", "link"]


def test_replaced_in_place_so_reports_and_the_grant_stay():
    text = SQL.read_text(encoding="utf-8")
    assert "CREATE OR REPLACE VIEW rpt.dr_fan AS" in text and "DROP " not in text


def test_the_migration_follows_the_last():
    py = PY.read_text(encoding="utf-8")
    assert 'revision = "0160_r19_9_dr04_counted_once"' in py and 'down_revision = "0159_r19_9_sync_batch_ids"' in py
    assert "0160_r19_9_dr04_counted_once.sql" in py


def test_dr04_still_built_on_it():
    from eax.setup import superset_reports as SR
    assert SR.HEAT["dr_fan_heat"][0] == "dr_fan"
