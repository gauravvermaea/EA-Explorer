"""D1012 (run 6, 29 Nov 2026, 23:11: the self-test stopped after 72 s: "column "kind" does not exist", the library model
looked for by a column core.models does not have; the full test went on to the backup and restore test with no
self-test). The fixtures' queries name only columns the migrations make, and a missing library model never stops a run."""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eax.testing import fixtures  # noqa: E402

API = Path(__file__).resolve().parents[1]
MIGRATIONS = "\n".join(p.read_text(encoding="utf-8", errors="replace")
                       for p in [*(API / "migrations/sql").glob("*.sql"), *(API / "migrations/versions").glob("*.py")])
CONDITION = re.compile(r"\b(?:WHERE|AND|OR|NOT)\s+(?:COALESCE\()?(?:\w+\.)?([a-z_]+)\b")
WORDS = {"not", "exists", "coalesce", "lower", "upper", "true", "false", "null", "cast", "select", "in", "is"}


def columns_named(sql: str) -> set[str]:
    """The columns a query's conditions name (WHERE a = …, AND NOT b, COALESCE(c, …))."""
    return {m.group(1) for m in CONDITION.finditer(sql)} - WORDS


def test_the_library_model_is_found_by_columns_that_exist():
    cols = columns_named(fixtures.LIBRARY_SQL)
    assert {"kind_code", "is_deleted", "is_test_data", "name"} <= cols
    for c in cols:
        assert re.search(rf"\b{c}\b", MIGRATIONS), f"core.models has no column {c}"
    assert not re.search(r"\bkind\s*=", fixtures.LIBRARY_SQL)


def test_every_core_models_condition_in_the_self_test_names_a_column_that_exists():
    bad = []
    for f in sorted((API / "eax/testing").glob("*.py")):
        src = f.read_text(encoding="utf-8")
        for q in re.findall(r"FROM core\.models\b(?: \w+)?\s+WHERE ([^\"]+)", src):
            for c in columns_named("WHERE " + q):
                if not re.search(rf"\b{c}\b", MIGRATIONS):
                    bad.append(f"{f.name}: {c}")
    assert not bad, bad


def test_no_library_model_or_a_failed_look_never_stops_the_run():
    said = []

    class Boom:
        def connect(self):
            raise RuntimeError('column "kind" does not exist\nmore')
    assert fixtures.library_model_name(Boom(), said.append) == ""
    assert said == ['no library model to start from: column "kind" does not exist']

    class Conn:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def execute(self, *_a):
            return type("R", (), {"scalar": lambda _s: None})()

    class Empty:
        def connect(self):
            return Conn()
    assert fixtures.library_model_name(Empty(), said.append) == ""
