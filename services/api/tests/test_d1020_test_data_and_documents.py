"""D1020: the full test of 30 Nov 2026 (run 7): four API checks failed. The coverage report was made again for each role
and the second ran past its minute; a project upload answered 503 because Documents (Mayan) timed out, slowed by every
earlier run's test project folders (mayan.delete_cabinet did not exist, so the purge and archiving never removed them);
and the purge refused the create checks' models and projects ("self_test_<run> model ...") and so could not delete the
run's model they were built on."""
import contextlib
from pathlib import Path

from eax import coverage_probe as cp
from eax import mayan
from eax.testing import api_writes as aw
from eax.testing import fixtures as fx

ROOT = Path(__file__).resolve().parents[3]


# ---------------------------------------------------------------- the coverage report, made once and kept
def _now(fn):
    fn()                                                    # the background run, here at once


def test_the_coverage_report_is_made_once_and_kept(monkeypatch, tmp_path):
    # since D1152 a report is made in the background and kept in the shared coverage folder for every worker
    made = []
    monkeypatch.setattr(cp, "enabled", lambda: True)
    monkeypatch.setenv("EAX_COVERAGE_DIR", str(tmp_path))
    monkeypatch.setattr(cp, "_build", lambda: made.append(1) or {"on": True, "percent": 50.0})
    cp.report(background=_now)
    assert cp.report(background=_now)["percent"] == 50.0
    assert len(made) == 1                                   # the second role reads the kept one
    cp.report(fresh=True)
    assert len(made) == 2                                   # the self-test's own reading at its end is made now


def test_no_data_yet_is_not_kept(monkeypatch, tmp_path):
    made = []
    monkeypatch.setattr(cp, "enabled", lambda: True)
    monkeypatch.setenv("EAX_COVERAGE_DIR", str(tmp_path))
    monkeypatch.setattr(cp, "_build", lambda: made.append(1) or {"on": True, "percent": None, "why": "No coverage data yet"})
    cp.report(background=_now)
    cp.report(background=_now)
    assert len(made) == 2


def test_the_self_test_asks_for_a_fresh_report():
    run = (ROOT / "services/api/eax/testing/run.py").read_text(encoding="utf-8")
    assert "/api/v1/admin/coverage?fresh=true" in run
    admin = (ROOT / "services/api/eax/api/admin.py").read_text(encoding="utf-8")
    assert 'coverage_probe.report(fresh=request.args.get("fresh") == "true")' in admin


# ---------------------------------------------------------------- Documents: a project's folder deleted with its files
class FakeMayan:
    def __init__(self):
        self.tree = {1: [2, 3], 2: [4], 3: [], 4: []}
        self.docs = {1: [10], 2: [11, 12], 3: [], 4: [13]}
        self.deleted: list[str] = []

    def json(self, method, path, body=None):
        cid = int(path.split("/")[2])
        if "/documents/" in path:
            return {"results": [{"id": d} for d in self.docs[cid]], "next": None}
        if cid not in self.tree:
            err = mayan.MayanError("gone")
            err.http = 404
            raise err
        return {"id": cid, "children": [{"id": c, "label": f"c{c}"} for c in self.tree[cid]]}

    def request(self, method, path, **kw):
        self.deleted.append(path)


def test_delete_cabinet_takes_the_folders_under_it_and_their_files(monkeypatch):
    f = FakeMayan()
    monkeypatch.setattr(mayan, "_json", f.json)
    monkeypatch.setattr(mayan, "_request", f.request)
    monkeypatch.setattr(mayan, "_db_children", lambda parent: None)   # Mayan's database not readable: the API (D1160)
    assert mayan.delete_cabinet(1) == 4
    cabs = [p for p in f.deleted if p.startswith("/cabinets/")]
    assert cabs == ["/cabinets/4/", "/cabinets/2/", "/cabinets/3/", "/cabinets/1/"]     # children first
    assert "/documents/13/" in f.deleted and "/trashed_documents/13/" in f.deleted       # for good, not only to the trash
    assert mayan.delete_cabinet(99) == 0                                                  # already gone


def test_delete_cabinet_exists_and_is_called_without_a_guard():
    assert callable(mayan.delete_cabinet)
    for rel in ("services/api/eax/archive.py", "services/api/eax/testing/fixtures.py"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert 'hasattr(mayan, "delete_cabinet")' not in text and "mayan.delete_cabinet(" in text


def test_the_sweep_deletes_only_test_folders_whose_project_is_gone(monkeypatch):
    gone = []
    monkeypatch.setattr(mayan, "enabled", lambda: True)
    monkeypatch.setattr(mayan, "ping", lambda: True)
    monkeypatch.setattr(mayan, "cabinet", lambda label, parent=None: 1)
    monkeypatch.setattr(mayan, "cabinet_children", lambda cid: [
        {"id": 5, "label": "self_test_abc_3"}, {"id": 6, "label": "self_test_def_3"}, {"id": 7, "label": "Claims 2027"},
        {"id": 8, "label": "self_test_abc model from scratch"}])
    monkeypatch.setattr(mayan, "delete_cabinet", lambda cid: gone.append(cid) or 2)
    said = []
    n = fx.sweep_documents(said.append, project_names={"self_test_def_3", "Claims 2027"})
    assert n == 2 and gone == [5, 8] and "2 of 2" in said[0]


def test_a_template_copy_is_recorded_before_it_is_put_in_its_folder(monkeypatch):
    from eax import projects as pj
    order = []

    class Conn:
        def execute(self, *a, **k):
            order.append("recorded")

    @contextlib.contextmanager
    def factory():
        yield Conn()
    monkeypatch.setattr(pj, "_template_bytes", lambda t, kind: (b"x", "application/octet-stream"))
    monkeypatch.setattr(mayan, "upload", lambda name, content, ctype: order.append("uploaded") or {"id": 7})

    def slow(cabinet, doc):
        order.append("folder")
        raise mayan.MayanError("Documents (Mayan) cannot be reached: timed out")
    monkeypatch.setattr(mayan, "add_to_cabinet", slow)
    t = {"library": "TOGAF", "file_name": "a.docx", "name": "a", "kind": "file", "id": 1}
    try:
        pj._copy_template(factory, 1, t, 9, None, "Folder")
    except mayan.MayanError:
        pass
    assert order == ["uploaded", "recorded", "folder"]          # a timeout no longer makes it upload again next minute


# ---------------------------------------------------------------- the purge: the run's own names, and what is built on them
def test_ours_takes_both_ways_the_run_names_things():
    assert fx.ours("self_test_abc_1", "abc") and fx.ours("self_test_abc model from scratch", "abc")
    assert fx.ours("self_test_abc_as01_model", "abc")
    assert not fx.ours("self_test_abcd_1", "abc") and not fx.ours("Claims", "abc") and not fx.ours("self_test_abc_1", "")


class Rows:
    def __init__(self, rows):
        self.rows = rows

    def mappings(self):
        return self

    def all(self):
        return self.rows


class ModelsConn:
    """core.models: 70 the run's model; 71 derived from it by the run (not recorded); 72 someone's model copied from 71."""

    def __init__(self):
        self.models = {70: (None, None, "self_test_abc_1"), 71: (70, 70, "self_test_abc model derived"),
                       72: (None, 71, "Claims 2027")}
        self.unlinked = []

    def execute(self, sql, params):
        if "i" in params:                                   # the UPDATE that takes the link away
            self.unlinked.append(params["i"])
            par, src, n = self.models[params["i"]]
            ids = set(params["ids"])
            self.models[params["i"]] = (None if par in ids else par, None if src in ids else src, n)
            return Rows([])
        ids = set(params["ids"])
        return Rows([{"id": i, "g": str(i), "name": n} for i, (par, src, n) in self.models.items()
                     if i not in ids and (par in ids or src in ids)])


def test_what_the_run_built_on_its_models_goes_too_and_others_lose_only_the_link():
    c, notes = ModelsConn(), []
    more = fx._children_of_ours(c, [{"id": 70}], "abc", notes)
    assert [m["id"] for m in more] == [71]
    assert c.unlinked == [72] and "Claims 2027" in notes[0]


# ---------------------------------------------------------------- the older API writes: what needs the upload waits for it
def test_what_needs_the_upload_is_skipped_when_it_failed():
    w = aw.plan({"sid": "abc", "model": "m", "other_model": "o", "project": "p", "entity": "e"}, "abc")
    for what in ("the project's uploads", "the documents' zip (in the background)"):
        x = next(x for x in w if x["area"] == "project repository" and x["what"] == what)
        assert x.get("needs") == ["pupload"]
