"""D1331: the clickable demo's code keeps SonarQube's rules that the full test of 28 Dec 2026 found broken there
(javascript:S2871 a sort with no compare function, S7773 isNaN, S3923 a condition with the same value both ways)."""
import re
from pathlib import Path

DEMO = Path(__file__).resolve().parents[2] / "web" / "demo"


def _sources():
    return [p for p in DEMO.rglob("*.js") if "node_modules" not in p.parts]


def test_the_demo_sources_are_there():
    assert DEMO.is_dir() and len(_sources()) >= 8


def test_no_sort_without_a_compare_function():
    bad = [f"{p.name}:{i}" for p in _sources() for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
           if ".sort()" in line]
    assert not bad, bad


def test_number_isnan_not_isnan():
    bad = [f"{p.name}:{i}" for p in _sources() for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
           if re.search(r"(?<![.\w])isNaN\(", line)]
    assert not bad, bad


def test_no_condition_with_the_same_value_both_ways():
    same = re.compile(r"\?\s*(\{[^{}?:]*\}|\"[^\"]*\"|\w+)\s*:\s*\1(?=\s*[,;)\]}])")
    bad = [f"{p.name}:{i}" for p in _sources() for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
           if same.search(line)]
    assert not bad, bad


def test_the_fixed_lines():
    proj = (DEMO / "api" / "projects.js").read_text(encoding="utf-8")
    assert proj.count("localeCompare") >= 2
    assert "Number.isNaN(+v)" in (DEMO / "api" / "content.js").read_text(encoding="utf-8")
    assert 'type === "WorkPackage" ?' not in (DEMO / "api" / "store.js").read_text(encoding="utf-8")
