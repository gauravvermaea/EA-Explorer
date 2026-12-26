"""SR-22 Impact analysis, faster (migration 0157; the full test of 26 Dec 2026: "not loaded after 120 seconds" as a
Super Admin): the new rpt.sr22_impact answers exactly what 0009's did, on a real PostgreSQL, over a repository of
random relationships with entities the reader may not see (their names left out of a path, as before).

What can be abused here: the view showing a name the reader may not see in a path (left out, as before); a loop in the
relationships going on for ever (a path never goes back to an entity it has been through, four steps at most).
"""

from __future__ import annotations

import os
import random
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

SQL = Path(__file__).resolve().parents[1] / "migrations" / "sql"
PG = Path("/usr/lib/postgresql/16/bin")


def _old_view() -> str:
    s = (SQL / "0009_reports.sql").read_text(encoding="utf-8")
    m = re.search(r"CREATE VIEW rpt\.sr22_impact AS.*?;\n", s, re.S)
    return m.group(0)


def test_the_new_view_reads_each_name_once():
    s = (SQL / "0157_r19_9_impact_analysis.sql").read_text(encoding="utf-8")
    s = s[s.index("CREATE OR REPLACE VIEW"):]                               # the statement, not its heading
    assert "ent AS MATERIALIZED (\n    SELECT entity_id, name FROM rpt.entities" in s
    assert "string_agg" not in s and s.count("rpt.entities") == 3          # once for names, twice for the ends
    assert "WHERE d.depth < 4 AND NOT e.dependant = ANY (d.path)" in s


@pytest.mark.skipif(not (PG / "initdb").exists() or os.geteuid() != 0 or not shutil.which("psql"),
                    reason="needs PostgreSQL 16's binaries and root")
def test_the_same_rows_as_before_on_a_real_database():
    tmp = Path(tempfile.mkdtemp(prefix="eax-sr22-", dir="/tmp"))
    os.chmod(tmp, 0o755)
    subprocess.run(["chown", "-R", "postgres", str(tmp)], check=True)
    port = "55476"
    su = lambda c: subprocess.run(["su", "postgres", "-c", c], capture_output=True, text=True)  # noqa: E731
    su(f"{PG}/initdb -D {tmp}/data -U postgres -A trust")
    su(f'{PG}/pg_ctl -D {tmp}/data -l {tmp}/log -o "-p {port} -k {tmp} -c listen_addresses=" -w start')

    def psql(sql: str) -> str:
        r = subprocess.run(["psql", "-h", str(tmp), "-p", port, "-U", "postgres", "-d", "postgres", "-v", "ON_ERROR_STOP=1",
                            "-qAtX"], input=sql, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        return r.stdout

    try:
        rnd = random.Random(1274)
        ents = [(i, f"E{i}", i % 3 != 0 or i < 4) for i in range(1, 61)]        # every third hidden from the reader
        kinds = ["serving", "realization", "access", "uses", "flow", "association", "Serving"]
        rels = [(rnd.randint(1, 60), rnd.randint(1, 60), rnd.choice(kinds)) for _ in range(160)]
        psql("CREATE SCHEMA rpt;"
             "CREATE TABLE rpt.e (entity_id bigint, model_id bigint, model_name text, name text, entity_type text, link text, seen boolean);"
             "CREATE TABLE rpt.r (model_id bigint, source_id bigint, target_id bigint, relationship_type text, relationship_type_code text);"
             "CREATE FUNCTION rpt.f_entities() RETURNS SETOF rpt.e LANGUAGE sql STABLE AS $$ SELECT * FROM rpt.e WHERE seen $$;"
             "CREATE VIEW rpt.entities AS SELECT entity_id, model_id, model_name, name, entity_type, link FROM rpt.f_entities();"
             "CREATE VIEW rpt.relationships AS SELECT * FROM rpt.r;"
             + "".join(f"INSERT INTO rpt.e VALUES ({i}, 1, 'M', '{n}', 'T', '#/{i}', {str(s).lower()});" for i, n, s in ents)
             + "".join(f"INSERT INTO rpt.r VALUES (1, {a}, {b}, '{k}', '{k}');" for a, b, k in rels if a != b))
        q = "SELECT model_id, model_name, chosen_entity, chosen_type, depth, dependant, dependant_type, last_relationship, path, link FROM rpt.sr22_impact ORDER BY 1,2,3,4,5,6,7,8,9,10;"
        psql(_old_view())
        before = psql(q)
        psql((SQL / "0157_r19_9_impact_analysis.sql").read_text(encoding="utf-8"))
        after = psql(q)
        assert before and before.count("\n") > 50
        assert after == before
        assert not re.search(r"\bE(6|9|12|15|18|21) →|→ E(6|9|12|15|18|21)\b", after)   # hidden entities' names never shown
    finally:
        su(f"{PG}/pg_ctl -D {tmp}/data -m immediate stop")
        shutil.rmtree(tmp, ignore_errors=True)
