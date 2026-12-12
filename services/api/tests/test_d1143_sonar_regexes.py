"""D1143 (Release 18; SonarQube of 9 Dec 2026: 3 to fix, python:S8786): three regular expressions that backtrack on
some inputs are rewritten as string work and give the same answers. Each test keeps the old expression as the
specification and compares it with the new code on thousands of generated texts (as test_r8_regex_rewrites, D804)."""

from __future__ import annotations

import importlib.util
import random
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))


def _tool(name: str):
    spec = importlib.util.spec_from_file_location(f"tool_{name}_d1143", REPO / "tools" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def texts(alphabet: list[str], runs: int = 6000, longest: int = 14, seed: int = 20261210):
    rnd = random.Random(seed)
    for _ in range(runs):
        yield "".join(rnd.choice(alphabet) for _ in range(rnd.randrange(longest)))


def test_website_notes_removed_as_before():
    site = _tool("build_website")
    old_bracket = re.compile(r"\s*\(([^()]*)\)")

    def old(md: str) -> str:
        return old_bracket.sub(lambda m: "" if site.MARKER.search(m.group(1)) else m.group(0), md)
    for s in texts([" ", "  ", "\n", "\t", "(", ")", "D863", "R16.3", "owner", "phase 2", "text", "a b"]):
        assert site.without_notes(s) == old(s), repr(s)
    assert site.without_notes("Read it (D863) now (see below).") == "Read it now (see below)."
    assert not hasattr(site, "BRACKET")                      # the backtracking pattern is gone


def test_full_report_reads_pytest_summaries_as_before():
    from eaxcli import fullreport as F

    def old_duration(line: str) -> bool:
        return bool(re.search(r" in [\d.]+s\b", line))

    def old_counts(summary: str) -> dict[str, int]:
        return {w: int(n) for n, w in re.findall(r"(\d+) (failed|passed|error|errors)\b", summary)}
    alphabet = [" ", "3", "10", "failed", "passed", "error", "errors", ",", "in", "2.5s", "s", "x", "_", "."]
    for s in texts(alphabet):
        assert F._has_duration(s) == old_duration(s), repr(s)
        assert F._summary_counts(s) == old_counts(s), repr(s)
    assert F._summary_counts("3 failed, 10 passed, 2 errors") == {"failed": 3, "passed": 10, "errors": 2}
    assert F._has_duration("===== 3 failed, 10 passed in 4.2s =====")
    assert 're.search(r" in [\\d.]+s\\b"' not in (REPO / "eaxcli" / "fullreport.py").read_text(encoding="utf-8")


def test_tutorials_answer_sheets_read_as_before():
    from eax.testing import tutorials_check as T

    def old_rows(xml: str):
        return re.findall(r'<row[^>]*r="(\d+)"[^>]*>(.*?)</row>', xml, re.S)

    def old_c(cells: str):
        c = re.search(r'<c r="C\d+"([^>]*)>(.*?)</c>', cells, re.S)
        return (c.group(1), c.group(2)) if c else None
    rnd = random.Random(20261210)
    cells = ['<c r="A2" t="s"><v>0</v></c>', '<c r="C2" t="s"><v>1</v></c>', '<c r="C3"><is><t>x</t></is></c>',
             '<c r="B2"><v>5</v></c>', '<c r="C9" t="inlineStr"><is><t xml:space="preserve">a b</t></is></c>']
    for _ in range(4000):
        rows = [f'<row r="{n + 1}" spans="1:3">' + "".join(rnd.choice(cells) for _ in range(rnd.randrange(4))) + "</row>"
                for n in range(rnd.randrange(5))]
        xml = "<sheetData>" + "".join(rows) + "</sheetData>"
        assert T.sheet_rows(xml) == old_rows(xml), xml
        for _n, inner in old_rows(xml):
            assert T.cell_c(inner) == old_c(inner), inner
    assert T._text_of('<is><t xml:space="preserve">a b</t></is>') == "a b"
    assert T._between("<v>12</v>", "<v>", "</v>") == "12" and T._between("<x/>", "<v>", "</v>") is None
    assert "re.findall(r'<row" not in (REPO / "services/api/eax/testing/tutorials_check.py").read_text(encoding="utf-8")
