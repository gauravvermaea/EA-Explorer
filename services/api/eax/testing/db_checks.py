"""Database checks of the self-test (phase 36.1, D367): the database is what the API and the rules expect. Each check
is a read-only query on the live database (it changes nothing); a check passes when its query finds nothing wrong."""

from __future__ import annotations

import json
import os
import re
from collections.abc import Callable

# foreign keys left without an index on purpose (D648, migration 0063): a lookup of a few values, never deleted, on the
# busiest tables, where an index would only slow every write
FK_INDEX_EXCEPTIONS = tuple(f"core.{t}.status_code" for t in ("entities", "relationships", "attribute_values",
                                                               "allowed_relationships", "item_attributes"))

# (name, query finding what is wrong (each row one problem), outcome when it finds something)
CHECKS: list[tuple[str, str, str]] = [
    ("the text comparison indexes are there (R3.7)", """
        SELECT w.name FROM (VALUES ('entities_name_key_idx'), ('attribute_values_value_key_idx'),
                                   ('entities_display_id_lower_idx'), ('entities_display_id_trgm_idx'),
                                   ('entities_description_trgm_idx'), ('entity_aliases_old_name_trgm_idx'),
                                   ('entity_aliases_old_display_id_trgm_idx'), ('entities_name_trgm_idx')) AS w(name)
         WHERE to_regclass('core.' || w.name) IS NULL""", "failed"),
    ("every table has a primary key", """
        SELECT n.nspname || '.' || c.relname FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
         WHERE c.relkind = 'r' AND n.nspname IN ('core', 'proj', 'changelog')
           AND NOT EXISTS (SELECT 1 FROM pg_constraint k WHERE k.conrelid = c.oid AND k.contype = 'p')""", "failed"),
    ("every foreign key is validated", """
        SELECT conrelid::regclass || ': ' || conname FROM pg_constraint
         WHERE contype = 'f' AND NOT convalidated AND connamespace::regnamespace::text IN ('core', 'proj')""", "failed"),
    ("relationships join live entities of their own model", """
        SELECT r.guid::text FROM core.relationships r
          JOIN core.entities s ON s.id = r.source_entity_id JOIN core.entities t ON t.id = r.target_entity_id
         WHERE NOT r.is_deleted AND (s.is_deleted OR t.is_deleted OR s.model_id <> r.model_id OR t.model_id <> r.model_id)
         LIMIT 50""", "failed"),
    ("entities are of an entity type of their own model", """
        SELECT e.guid::text FROM core.entities e JOIN core.entity_types t ON t.id = e.entity_type_id
         WHERE t.model_id <> e.model_id LIMIT 50""", "failed"),
    ("a parent is in the same model", """
        SELECT e.guid::text FROM core.entities e JOIN core.entities p ON p.id = e.parent_entity_id
         WHERE p.model_id <> e.model_id LIMIT 50""", "failed"),
    ("display IDs are unique within a model", """
        SELECT model_id || ' ' || display_id FROM core.entities WHERE NOT is_deleted AND display_id IS NOT NULL
         GROUP BY model_id, display_id HAVING count(*) > 1 LIMIT 50""", "failed"),
    ("relationship attributes are limited to allowed relationships of their own type and model", """
        SELECT x.guid::text FROM core.item_attribute_mappings x
          JOIN core.item_attributes i ON i.id = x.item_attribute_id
          JOIN core.allowed_relationships a ON a.id = x.allowed_relationship_id
         WHERE NOT x.is_deleted AND (i.relationship_type_id IS DISTINCT FROM a.relationship_type_id
                                     OR i.model_id <> x.model_id OR a.model_id <> x.model_id)
         LIMIT 50""", "failed"),
    ("the reporting login only reads", """
        SELECT 'eax_report may ' || p FROM unnest(ARRAY['INSERT', 'UPDATE', 'DELETE']) p
         WHERE EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'eax_report')
           AND has_table_privilege('eax_report', 'core.entities', p)""", "failed"),
    # Release 19.9 (D1264): even a query a person got SQL into could not drop or change the schema; the installer's login
    # owns the database since D1274 (eax/db_owner.py); a session's own temporary tables (eax.get_entity) are not the schema
    ("the application's login cannot drop or change tables", """
        SELECT 'eax_app ' || x FROM (
            SELECT 'is a superuser or may make roles or databases' AS x FROM pg_roles
             WHERE rolname = 'eax_app' AND (rolsuper OR rolcreaterole OR rolcreatedb)
            UNION ALL
            SELECT 'may create in schema ' || n.nspname FROM pg_namespace n
             WHERE n.nspname IN ('core', 'proj', 'history', 'files', 'farm', 'operations', 'library_models', 'tests')
               AND EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'eax_app') AND has_schema_privilege('eax_app', n.oid, 'CREATE')
            UNION ALL
            SELECT 'owns ' || c.relnamespace::regnamespace::text || '.' || c.relname FROM pg_class c
              JOIN pg_roles r ON r.oid = c.relowner
             WHERE r.rolname = 'eax_app' AND c.relkind IN ('r', 'p', 'v', 'm', 'S') AND c.relpersistence <> 't'
        ) z LIMIT 50""", "failed"),
    ("self-test fixtures are named after their run", """
        SELECT f.kind || ' ' || f.name FROM tests.test_fixtures f JOIN tests.test_runs r ON r.id = f.run_id
         WHERE f.purged_at IS NULL AND position(substr(replace(r.run_guid::text, '-', ''), 1, 12) IN f.name) = 0
         LIMIT 50""", "failed"),
    # D577: history stays whole, values fit their attribute, relationship values belong to their mapping
    ("history is append-only (its guard is in place)", """
        SELECT 'history.row_versions has no working append-only guard' WHERE NOT EXISTS (
            SELECT 1 FROM pg_trigger WHERE tgname = 'row_versions_no_change'
               AND tgrelid = 'history.row_versions'::regclass AND tgenabled <> 'D')""", "failed"),
    ("every entity's current version is in its history", """
        SELECT e.guid::text || ' (version ' || e.row_version || ')' FROM core.entities e
         WHERE NOT EXISTS (SELECT 1 FROM history.row_versions h
                            WHERE h.table_name = 'entities' AND h.row_id = e.id AND h.row_version = e.row_version)
         LIMIT 50""", "failed"),
    ("every relationship's current version is in its history", """
        SELECT r.guid::text || ' (version ' || r.row_version || ')' FROM core.relationships r
         WHERE NOT EXISTS (SELECT 1 FROM history.row_versions h
                            WHERE h.table_name = 'relationships' AND h.row_id = r.id AND h.row_version = r.row_version)
         LIMIT 50""", "failed"),
    ("attribute values are stored as their attribute's type", """
        SELECT v.guid::text || ': ' || t.code || ' is ' || t.data_type_code FROM core.attribute_values v
          JOIN core.attribute_types t ON t.id = v.attribute_type_id JOIN core.data_types d ON d.code = t.data_type_code
         WHERE NOT v.is_deleted AND num_nonnulls(v.value_text, v.value_number, v.value_date, v.value_bool, v.value_ref) = 1
           AND NOT CASE d.storage WHEN 'text' THEN v.value_text IS NOT NULL WHEN 'number' THEN v.value_number IS NOT NULL
                                  WHEN 'date' THEN v.value_date IS NOT NULL WHEN 'boolean' THEN v.value_bool IS NOT NULL
                                  ELSE v.value_ref IS NOT NULL END
         LIMIT 50""", "failed"),
    ("attribute values are of their own model", """
        SELECT v.guid::text FROM core.attribute_values v JOIN core.attribute_types t ON t.id = v.attribute_type_id
         WHERE NOT v.is_deleted AND t.model_id <> v.model_id LIMIT 50""", "failed"),
    ("whole numbers are whole", """
        SELECT v.guid::text || ': ' || v.value_number FROM core.attribute_values v
          JOIN core.attribute_types t ON t.id = v.attribute_type_id
         WHERE NOT v.is_deleted AND t.data_type_code = 'integer' AND v.value_number <> trunc(v.value_number) LIMIT 50""", "failed"),
    ("pick-list values are on their pick list", """
        SELECT v.guid::text || ': ' || t.code || ' = ' || left(v.value_text, 60) FROM core.attribute_values v
          JOIN core.attribute_types t ON t.id = v.attribute_type_id
         WHERE NOT v.is_deleted AND t.data_type_code = 'list' AND v.value_text IS NOT NULL AND v.value_text <> ''
           AND NOT EXISTS (SELECT 1 FROM core.pick_list_values p
                            WHERE p.pick_list_id = t.pick_list_id AND p.value = v.value_text AND NOT p.is_deleted)
         LIMIT 50""", "warning"),
    ("links point to entities of the same model", """
        SELECT v.guid::text FROM core.attribute_values v JOIN core.entities e ON e.id = v.value_ref
         WHERE NOT v.is_deleted AND e.model_id <> v.model_id LIMIT 50""", "failed"),
    ("relationship attribute values belong to their relationship type", """
        SELECT v.guid::text || ': ' || t.code FROM core.attribute_values v
          JOIN core.relationships r ON r.id = v.relationship_id JOIN core.attribute_types t ON t.id = v.attribute_type_id
         WHERE NOT v.is_deleted AND NOT r.is_deleted
           AND NOT EXISTS (SELECT 1 FROM core.item_attributes i WHERE i.attribute_type_id = v.attribute_type_id
                              AND i.relationship_type_id = r.relationship_type_id AND NOT i.is_deleted)
         LIMIT 50""", "failed"),
    ("relationship attribute values belong to their mapping", """
        SELECT v.guid::text || ': ' || t.code FROM core.attribute_values v
          JOIN core.relationships r ON r.id = v.relationship_id JOIN core.attribute_types t ON t.id = v.attribute_type_id
          JOIN core.entities s ON s.id = r.source_entity_id JOIN core.entities g ON g.id = r.target_entity_id
          JOIN core.item_attributes i ON i.attribute_type_id = v.attribute_type_id
                                      AND i.relationship_type_id = r.relationship_type_id AND NOT i.is_deleted
         WHERE NOT v.is_deleted AND NOT r.is_deleted
           AND EXISTS (SELECT 1 FROM core.item_attribute_mappings x WHERE x.item_attribute_id = i.id AND NOT x.is_deleted)
           AND NOT EXISTS (SELECT 1 FROM core.item_attribute_mappings x
                             JOIN core.allowed_relationships a ON a.id = x.allowed_relationship_id
                            WHERE x.item_attribute_id = i.id AND NOT x.is_deleted
                              AND a.source_type_id = s.entity_type_id AND a.target_type_id = g.entity_type_id)
         LIMIT 50""", "failed"),
    # every foreign key has an index (D648, migration 0063), but the few left out on purpose (FK_INDEX_EXCEPTIONS)
    ("foreign keys have an index (speed)", f"""
        SELECT c.conrelid::regclass || '(' || a.attname || ')' FROM pg_constraint c
          JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = c.conkey[1]
         WHERE c.contype = 'f' AND c.connamespace::regnamespace::text NOT IN ('pg_catalog', 'information_schema', 'procrastinate')
           AND (c.conrelid::regclass::text || '.' || a.attname) NOT IN ({", ".join(f"'{x}'" for x in FK_INDEX_EXCEPTIONS)})
           AND NOT EXISTS (SELECT 1 FROM pg_index i WHERE i.indrelid = c.conrelid AND i.indkey[0] = c.conkey[1])
         LIMIT 100""", "failed"),
    # the owner's rule (13 Nov 2026): "There will never be cross DB or cross schema foreign keys" (D630, D648)
    ("no foreign key crosses schemas", """
        SELECT c.conrelid::regclass || ' -> ' || c.confrelid::regclass FROM pg_constraint c
          JOIN pg_class t ON t.oid = c.conrelid JOIN pg_class p ON p.oid = c.confrelid
         WHERE c.contype = 'f' AND t.relnamespace <> p.relnamespace
         LIMIT 100""", "failed"),
]


# which version of a standard each metamodel item belongs to (D965, D966): ArchiMate 4.0 is there, the ArchiMate root
# metamodel says it (but for the extensions), an end is never before its start, and what replaces an item is in its model
_VERSIONED = ("domains", "entity_types", "relationship_types", "allowed_relationships")
_ARCHIMATE_ROOT = "060b8041-a7aa-5b8f-a0f3-ca1562a15105"      # eax.seed.build.TEMPLATE_ID: gid("model", "archimate4-template")
_EXTENSIONS = ("BusinessScenario", "Contract", "Control", "Junction", "Measure", "ProductLifecycleStage", "ValueStreamStage")
CHECKS += [
    ("ArchiMate 4.0 is a standard version (D965)", """
        SELECT 'ArchiMate 4.0 is missing from core.standard_versions'
         WHERE NOT EXISTS (SELECT 1 FROM core.standard_versions WHERE standard = 'ArchiMate' AND version = '4.0')""", "failed"),
    ("the ArchiMate root metamodel says its ArchiMate version (D965)", f"""
        SELECT x.what FROM (
            SELECT 'domain ' || d.code AS what, d.standard_version_start_id AS v FROM core.domains d
              JOIN core.models m ON m.id = d.model_id WHERE m.guid = '{_ARCHIMATE_ROOT}' AND NOT d.is_deleted
            UNION ALL
            SELECT 'element type ' || t.code, t.standard_version_start_id FROM core.entity_types t
              JOIN core.models m ON m.id = t.model_id WHERE m.guid = '{_ARCHIMATE_ROOT}' AND NOT t.is_deleted
               AND t.code NOT IN ({", ".join(f"'{c}'" for c in _EXTENSIONS)})
            UNION ALL
            SELECT 'relationship type ' || r.code, r.standard_version_start_id FROM core.relationship_types r
              JOIN core.models m ON m.id = r.model_id WHERE m.guid = '{_ARCHIMATE_ROOT}' AND NOT r.is_deleted
        ) x LEFT JOIN core.standard_versions v ON v.id = x.v
         WHERE v.id IS NULL OR v.standard <> 'ArchiMate' OR v.version <> '4.0'
         LIMIT 50""", "failed"),
    ("an extension says no ArchiMate version (D965)", f"""
        SELECT m.name || ': ' || t.code FROM core.entity_types t JOIN core.models m ON m.id = t.model_id
         WHERE m.guid = '{_ARCHIMATE_ROOT}' AND t.code IN ({", ".join(f"'{c}'" for c in _EXTENSIONS)})
           AND t.standard_version_start_id IS NOT NULL
         LIMIT 50""", "failed"),
    ("an item's end version is not before its start (D965)", " UNION ALL ".join(f"""
        SELECT '{t} ' || x.id FROM core.{t} x
          JOIN core.standard_versions s ON s.id = x.standard_version_start_id
          JOIN core.standard_versions e ON e.id = x.standard_version_end_id
         WHERE e.standard <> s.standard OR e.sort_order < s.sort_order""" for t in _VERSIONED) + " LIMIT 50", "failed"),
    ("an item has an end version only with a start (D965)", " UNION ALL ".join(f"""
        SELECT '{t} ' || x.id FROM core.{t} x
         WHERE x.standard_version_end_id IS NOT NULL AND x.standard_version_start_id IS NULL""" for t in _VERSIONED)
     + " LIMIT 50", "failed"),
    ("what replaces an item is another item of its own model (D965)", " UNION ALL ".join(f"""
        SELECT '{t} ' || x.id FROM core.{t} x JOIN core.{t} r ON r.id = x.replaced_by_id
         WHERE r.model_id <> x.model_id OR r.id = x.id""" for t in _VERSIONED) + " LIMIT 50", "failed"),
    ("a copied metamodel item keeps its origin's version (D965)", " UNION ALL ".join(f"""
        SELECT '{t} ' || x.id FROM core.{t} x JOIN core.{t} o ON o.guid = x.origin_guid
         WHERE NOT x.is_deleted AND NOT o.is_deleted
           AND (x.standard_version_start_id IS DISTINCT FROM o.standard_version_start_id
                OR x.standard_version_end_id IS DISTINCT FROM o.standard_version_end_id)""" for t in _VERSIONED)
     + " LIMIT 50", "failed"),
]


# checks of the self-test's own tables: they run on the tests database (store.tests), the rest on the repository
IN_TESTS_DB = {"self-test fixtures are named after their run"}


def run(conn, api_version: str, record: Callable[[str, str, str, int], None]) -> None:
    """conn: a read-only SQLAlchemy connection. Records one result per check."""
    import time

    from sqlalchemy import text
    t0 = time.time()
    have = [r[0] for r in conn.execute(text("SELECT version FROM core.schema_versions")).all()]
    if api_version in have:
        record("the database is at the API's version", "passed", api_version, int((time.time() - t0) * 1000))
    else:
        record("the database is at the API's version", "failed",
               f"the API is {api_version}; the database has {', '.join(sorted(have)[-3:]) or 'none'}", 0)
    from . import store
    for name, sql, bad in CHECKS:
        t0 = time.time()
        try:
            if name in IN_TESTS_DB:                  # the self-test's own tables are in the tests database (R2.28)
                with store.tests(conn) as tc:
                    rows = [str(r[0]) for r in tc.execute(text(sql)).all()]
            else:
                rows = [str(r[0]) for r in conn.execute(text(sql)).all()]
        except Exception as exc:  # noqa: BLE001
            conn.rollback()
            record(name, "failed", f"the check could not run: {exc}", 0)
            continue
        ms = int((time.time() - t0) * 1000)
        record(name, bad if rows else "passed", "; ".join(rows[:50]) + (f" (and {len(rows) - 50} more)" if len(rows) > 50 else "")
               if rows else "nothing wrong", ms)
    run_outside(conn, record)


# ---------------------------------------------------------------- outside the main database (D577)
EA_ID = re.compile(r'\bea_id="([0-9a-fA-F-]{36})"')
MAX_VIEWS = 500


def persist_json(folder: str | None) -> tuple[str, str]:
    """persist/ (D558): every .json file there reads as JSON. The folder is mounted read-only into the runner."""
    if not folder or not os.path.isdir(folder):
        return "skipped", "persist/ is not mounted in the runner (EAX_SELFTEST_PERSIST)"
    bad, seen = [], 0
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".json"):
            continue
        seen += 1
        try:
            with open(os.path.join(folder, name), encoding="utf-8") as f:
                json.load(f)
        except (OSError, ValueError) as exc:
            bad.append(f"{name}: {str(exc)[:120]}")
    if bad:
        return "failed", "; ".join(bad)
    return "passed", f"{seen} file(s) read as JSON" if seen else "no settings saved yet"


def bindings(views: dict[str, list[str]], found: dict[str, tuple[str, bool]]) -> tuple[str, str]:
    """Drawn-view bindings (D354): views maps 'view (model guid)' to the entity ids its shapes are bound to; found maps
    an entity id to (its model guid, deleted). Bound to an entity that does not exist or is another model's: failed;
    to a deleted entity: a warning (the view shows it struck through until someone tidies it)."""
    missing, foreign, deleted = [], [], []
    for key, ids in views.items():
        model = key.rsplit("(", 1)[-1].rstrip(")")
        for e in ids:
            hit = found.get(e.lower())
            if hit is None:
                missing.append(f"{key}: {e}")
            elif hit[0] != model:
                foreign.append(f"{key}: {e}")
            elif hit[1]:
                deleted.append(f"{key}: {e}")
    if missing or foreign:
        return "failed", "; ".join([f"bound to no entity: {x}" for x in missing[:20]]
                                    + [f"bound to another model's entity: {x}" for x in foreign[:20]])
    if deleted:
        return "warning", f"{len(deleted)} shape(s) bound to a deleted entity: " + "; ".join(deleted[:20])
    n = sum(len(v) for v in views.values())
    return "passed", f"{len(views)} view(s), {n} bound shape(s), every one an entity of its own model"


def drawn_view_bindings(conn, views_dsn: str | None) -> tuple[str, str]:
    """Reads the latest version of each live drawn view from the views' database (read only), then the entities they name."""
    if not views_dsn:
        return "skipped", "the views service is off, or its database settings are not in the runner"
    if os.environ.get("EAX_AUTH_MODE") == "certificate":
        # in certificate mode eax_views signs in only with the views service's own certificate, which the runner does not
        # hold (and should not: only the API's folder is mounted, R11); not a fault (the full test of 24 Nov 2026 said
        # "certificate authentication failed for user eax_views" as a warning)
        return "skipped", "certificate mode: only the views service holds eax_views' certificate; checked in password mode"
    import psycopg
    from sqlalchemy import text
    with psycopg.connect(views_dsn, connect_timeout=10) as vc:
        vc.read_only = True
        rows = vc.execute(f"""SELECT v.name, v.model_guid::text, x.xml FROM views.drawn_views v
                               JOIN LATERAL (SELECT xml FROM views.drawn_view_versions y WHERE y.view_id = v.id
                                              ORDER BY version_no DESC LIMIT 1) x ON true
                              WHERE NOT v.is_deleted ORDER BY v.modified_at DESC LIMIT {MAX_VIEWS}""").fetchall()
    views = {f"{name} ({model})": sorted({m.lower() for m in EA_ID.findall(xml or "")}) for name, model, xml in rows}
    ids = sorted({e for v in views.values() for e in v})
    found: dict[str, tuple[str, bool]] = {}
    for i in range(0, len(ids), 1000):
        for g, mg, dele in conn.execute(text("""SELECT e.guid::text, m.guid::text, e.is_deleted FROM core.entities e
                                                  JOIN core.models m ON m.id = e.model_id
                                                 WHERE e.guid = ANY(CAST(:ids AS uuid[]))"""), {"ids": ids[i:i + 1000]}).all():
            found[g.lower()] = (mg.lower(), dele)
    return bindings(views, found)


def views_dsn() -> str | None:
    """The views' database, from the same settings the views service reads (work/eaexplorer.env)."""
    e = os.environ.get
    if e("EAX_SERVICE_VIEWS", "on") == "off":
        return None
    laptop = e("EAX_DEPLOYMENT", "laptop") == "laptop"
    pw = e("EAX_VIEWS_DB_PASSWORD") or (e("EAX_DB_PASSWORD", "") if laptop else "")
    if not pw:
        return None
    from psycopg.conninfo import make_conninfo
    return make_conninfo(host=e("EAX_VIEWS_DB_HOST", e("EAX_DB_HOST", "db")), port=e("EAX_VIEWS_DB_PORT", e("EAX_DB_PORT", "5432")),
                         dbname=e("EAX_VIEWS_DB_NAME", "eaxviews"), user=e("EAX_VIEWS_DB_USER", "eax_views"), password=pw)


# D1274: each login tried for real, each in a transaction rolled back. The application's login is refused before any
# lock is taken (PostgreSQL checks the owner first); the owner's own tries touch only a table it makes there and then
APP_TRIES = (
    ("change a table (ALTER TABLE)", "ALTER TABLE core.models ADD COLUMN eax_probe_d1274 integer"),
    ("make a table (CREATE TABLE)", "CREATE TABLE core.eax_probe_d1274 (x integer)"),
    ("make a schema (CREATE SCHEMA)", "CREATE SCHEMA eax_probe_d1274"),
    ("drop a table (DROP TABLE)", "DROP TABLE core.models"),
    ("switch the history guard off", "ALTER TABLE history.row_versions DISABLE TRIGGER row_versions_no_change"),
    ("empty the history (TRUNCATE)", "TRUNCATE history.row_versions"),
)
OWNER_TRIES = (
    "CREATE TABLE core.eax_probe_d1274 (x integer)",
    "ALTER TABLE core.eax_probe_d1274 ADD COLUMN y integer",
    "DROP TABLE core.eax_probe_d1274",
)
REFUSED = ("must be owner", "permission denied")


def _try(engine, statements) -> str:
    """'' when every statement ran, else the database's answer (first line); always rolled back."""
    from sqlalchemy import text
    with engine.connect() as c:
        tx = c.begin()
        try:
            c.execute(text("SET LOCAL lock_timeout = '3s'"))
            c.execute(text("SET LOCAL statement_timeout = '10s'"))
            for s in statements:
                c.execute(text(s))
            return ""
        except Exception as exc:  # noqa: BLE001 - the answer is what is judged
            return (str(getattr(exc, "orig", exc)).splitlines() or [type(exc).__name__])[0][:200]
        finally:
            tx.rollback()


def logins_tried(app=None, owner=None, split=None) -> tuple[str, str]:
    """The application's login tries to change, make, drop and empty tables and switch the history guard off, and is
    refused every time; the installer's login, the owner, makes, changes and drops a table of its own (D1274)."""
    from .. import db, db_owner
    if not (db_owner.split() if split is None else split):
        return "failed", ("the installer's login does not own the repository database, so the application's login still "
                          "does: python -m eax.db_owner settle did not hand it over (the API's start log says why)")
    app, owner = app or db.base_engine(), owner or db.installer_engine()
    allowed, unclear = [], []
    for what, sql in APP_TRIES:
        said = _try(app, [sql])
        if not said:
            allowed.append(what)
        elif not any(r in said.lower() for r in REFUSED):
            unclear.append(f"{what}: {said}")
    if allowed:
        return "failed", "the application's login may " + "; ".join(allowed) + " (every try rolled back)"
    said = _try(owner, OWNER_TRIES)
    if said:
        return "failed", f"the owner (the installer's login) could not make, change and drop a table: {said}"
    if unclear:
        return "warning", "refused, but not for its rights: " + "; ".join(unclear)
    return "passed", (f"the application's login was refused all {len(APP_TRIES)} (" + ", ".join(w for w, _s in APP_TRIES)
                      + "); the owner made, changed and dropped a table; every try rolled back")


def run_outside(conn, record: Callable[..., None]) -> None:
    """The checks outside the main database: persist/, the drawn views' bindings, and the logins tried (D1274)."""
    import time
    for name, fn in (("persist/ settings are valid JSON", lambda: persist_json(os.environ.get("EAX_SELFTEST_PERSIST", "/persist"))),
                     ("drawn views are bound only to their own model's entities", lambda: drawn_view_bindings(conn, views_dsn())),
                     ("the application's login is refused changing tables and the owner is not (tried)", logins_tried)):
        t0 = time.time()
        try:
            outcome, detail = fn()
        except Exception as exc:  # noqa: BLE001
            outcome, detail = "warning", f"the check could not run: {str(exc).splitlines()[0][:200]}"
        record(name, outcome, detail, int((time.time() - t0) * 1000))
