"""D1382: the website's test reports show how many tests did not pass (owner, 1 Jan 2027, 07:22: "in reports please also
show number of tests failed"), in the words D1301 keeps ("not passed"): a column in the steps table, the tests by kind and
the list of runs, a line in the headline and a figure on each step's card."""

import re

from test_d1301_test_reports_on_the_website import _builder


def test_the_run_page_shows_the_number_not_passed(monkeypatch, tmp_path):
    W, _pages = _builder(monkeypatch, tmp_path, runs=1, notes=1)
    r = W.test_runs()[0]
    page = W.run_html(r, {"20.0.0"})
    tot = r["tests"]["total"]
    assert "<th>Passed</th><th>Not passed</th><th>Total</th>" in page
    assert "<th>Passed</th><th>Not passed</th><th>Skipped</th>" in page
    assert f"{int(tot[3]):,} not passed" in page
    assert f"<td><b>{int(tot[2]):,}</b></td><td><b>{int(tot[3]):,}</b></td><td><b>{int(tot[2]) + int(tot[3]):,}</b></td>" in page
    assert "<dt>not passed</dt>" in page or re.search(r">not passed<", page)
    assert "fail" not in page.lower()


def test_every_row_of_the_steps_table_has_its_cells(monkeypatch, tmp_path):
    W, _pages = _builder(monkeypatch, tmp_path, runs=1, notes=0)
    page = W.run_html(W.test_runs()[0], set())
    table = page[page.index('<table class="steps">'):]
    table = table[:table.index("</table>")]
    counts = {row.count("<td>") for row in re.findall(r"<tr>(.*?)</tr>", table) if "<td>" in row}
    assert counts == {8}


def test_the_list_of_runs_shows_the_number_not_passed(monkeypatch, tmp_path):
    W, _pages = _builder(monkeypatch, tmp_path, runs=1, notes=0)
    r = W.test_runs()[0]
    table = W.runs_table([r], "")
    assert "<th>Passed</th><th>Not passed</th>" in table
    assert f"<td>{int(r['tests']['total'][3]):,}</td>" in table
