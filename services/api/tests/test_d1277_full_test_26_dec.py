"""D1277: what the full test of 26 Dec 2026 found, put right (16 failures). Each fix is tested here; SR-22's view on a
real PostgreSQL in test_d1276_impact_analysis_faster.py, the releases read locally in test_d1275_....

What can be abused here, each tested: a model taken out of the working database while its copy is still being written
(refused); an uploaded package read twice, the second time empty (read from its start); the maintenance page served
without the security headers the rest of the site has; a long file answer cut so a check misses what it holds.
"""

from __future__ import annotations

import io
import json
import re
from pathlib import Path

import pytest

API = Path(__file__).resolve().parents[1]
EAX = API / "eax"
ROOT = API.parents[1]


def _read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


# ---------------------------------------------------------------- AS-146: a file answer kept whole
def test_a_long_file_answer_is_kept_whole(monkeypatch):
    from eax.testing import api_writes as W
    big = "<model>" + "x" * 50_000 + "<entities/></model>"

    class R:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return big.encode()
    monkeypatch.setattr(W.httpopen, "urlopen", lambda req, timeout=60: R())
    status, answer = W.call("http://x", "GET", "/api/v1/models/m/package?format=xml", "t")
    assert status == 200 and "<entities" in answer and len(answer) == len(big)
    assert W.TEXT_KEPT >= 8_000_000


# ---------------------------------------------------------------- AS-142, AS-173, AS-175: the scenarios as the product is
def test_the_ea_capability_answer_points_to_what_holds_it():
    s = _read(EAX / "testing" / "api_scenarios.py")
    i = s.index('st("answer it", "post", "/api/v1/projects/{proj}/key-questions/{kq}/answer"')
    assert '"links": [{"url": "#/projects"' in s[i:i + 500]


def test_the_reference_scenarios_expect_the_folders_the_upload_keeps():
    s = _read(EAX / "testing" / "api_scenarios.py")
    assert "quote(f + '/Self-test data books/Specification')" in s and "quote(f + '/Self-test data books/Guides')" in s
    assert '("Self-test data other/Regulations/Self-test data notes.md", "reference/folder-notes.md")' in s
    from eax import reference_library as RL
    # a folder upload drops the chosen folder's own name, so Regulations stays a folder inside it
    assert RL.folder_files(["Self-test data other/Regulations/Self-test data notes.md"], [b"x"]) == [
        ("Regulations", "Self-test data notes.md", b"x")]
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("Self-test data books/Specification/Self-test data specification.md", "x")
    assert RL.zip_files(buf.getvalue())[0][0] == "Self-test data books/Specification"     # a zip keeps its top folder


# ---------------------------------------------------------------- the journeys
def _journey(name: str) -> list[dict]:
    from eax.testing import ui_flows as U
    return next(j for j in U.JOURNEYS if j["name"].startswith(name))["steps"]


def test_the_ea_capability_journey_fills_basics_before_key_questions_and_links_its_answer():
    steps = _journey("EA capability project: its twelve")
    regs = [s.get("click_re", "") for s in steps]
    basics = next(i for i, r in enumerate(regs) if "Basics" in r)
    keyq = next(i for i, r in enumerate(regs) if "Key" in r and "questions" in r)
    assert basics < keyq
    i = next(i for i, s in enumerate(steps) if s.get("click") == "Answer it")
    assert steps[i - 2] == {"click": "+ a link", "within": ".kq-answer-form"} and steps[i - 1]["fill"] == "Link 1"


def test_the_quality_journey_looks_for_the_rule_in_the_rules_only():
    steps = _journey("quality: measured")
    gone = next(s for s in steps if s.get("expect_not") == "self_test_{sid} quality rule")
    assert gone["within"] == ".q-settings table"


def test_the_entity_history_journey_opens_the_entitys_own_details_tab():
    steps = _journey("entity history: changed, rolled back")
    d = next(s for s in steps if s.get("click") == "Details")
    assert d["within"] == ".entity-card [role=tablist]"
    jsx = _read(ROOT / "services" / "web" / "src" / "ModelViews.jsx")
    assert '<div className="tabs sub" role="tablist">' in jsx and 'className="entity-card"' in jsx


def test_the_model_copies_journey_waits_for_the_copy_before_archiving():
    steps = _journey("model copies: a separate copy")
    wait = next(i for i, s in enumerate(steps) if s.get("expect_not") == "Copying the content from")
    archive = next(i for i, s in enumerate(steps) if s.get("open", "").endswith("wizard=archive"))
    assert wait < archive and steps[wait]["timeout"] >= 300000
    assert "Copying the content from" in _read(ROOT / "services" / "web" / "src" / "ModelOps.jsx")


# ---------------------------------------------------------------- the product
def test_a_model_still_being_copied_is_not_archived(monkeypatch):
    from eax import archive
    from eax.metamodel_edit import EditError

    class U:
        username, roles = "sa", ("super-admin",)
    m = {"name": "Copy", "kind": "project", "id": "g", "copy_state": "copying"}
    monkeypatch.setattr(archive, "_is_super", lambda u: True)      # the rule under test is the copy's
    with pytest.raises(EditError, match="still being copied") as e:
        archive._may_move(None, U(), m, "archived")
    assert e.value.status == 409
    archive._may_move(None, U(), {**m, "copy_state": ""}, "archived")        # done: it may move


def test_an_upload_read_by_the_route_is_handed_to_the_task_whole(monkeypatch):
    pytest.importorskip("flask_smorest")
    from eax.api import tasks as T

    class F:
        filename, mimetype = "m.xml", "application/xml"

        def __init__(self):
            self.stream = io.BytesIO(b"<model/>")

        def read(self, n=-1):
            return self.stream.read(n)
    f = F()
    f.read()                                                         # the route read it first (packages/import)
    monkeypatch.setattr(T, "request", type("Rq", (), {"files": {"file": f}})())
    assert T.upload() == ("m.xml", "application/xml", b"<model/>")


def test_the_upload_reads_from_the_start_in_the_code():
    s = _read(EAX / "api" / "tasks.py")
    i = s.index("def upload(")
    assert "f.stream.seek(0)" in s[i:i + 900] and s.index("f.stream.seek(0)", i) < s.index("data = f.read(limit + 1)", i)


def test_the_maintenance_page_has_the_sites_security_headers():
    conf = _read(ROOT / "deploy" / "proxy" / "templates" / "default.conf.template")
    places = [ln for ln in conf.splitlines() if "location = /eax-maintenance.html" in ln]
    assert len(places) == 4
    for ln in places:
        for h in ("Referrer-Policy strict-origin-when-cross-origin", "X-Frame-Options SAMEORIGIN", "Permissions-Policy",
                  "Cross-Origin-Opener-Policy", "Cross-Origin-Resource-Policy", "X-Content-Type-Options nosniff"):
            assert h in ln, h


def test_the_story_waits_out_a_short_maintenance(monkeypatch):
    from eax.testing import story as S
    monkeypatch.setattr(S.time, "sleep", lambda s: None)

    class Loc:
        def __init__(self, n):
            self.n = n

        def count(self):
            return self.n

    class Page:
        def __init__(self, shown):
            self.shown = shown

        def locator(self, sel):
            return Loc(1 if self.shown and "Under maintenance" in sel else 0)

    class UF:
        def __init__(self, answers):
            self.answers = list(answers)

        def _api_answers(self, page):
            return self.answers.pop(0) if self.answers else " · the API answered its health check with HTTP 503"
    cls = next(c for c in vars(S).values() if isinstance(c, type) and hasattr(c, "wait_out_maintenance"))
    p = cls.__new__(cls)
    p.state, p.page = {}, Page(True)
    p.uf = UF([" · the API answered its health check with HTTP 503", " · the API answered its health check in 0.1 s"])
    assert p.wait_out_maintenance(seconds=60) is True
    p.page = Page(False)
    assert p.wait_out_maintenance(seconds=60) is False                       # not under maintenance: a real failure
    p.page, p.uf = Page(True), UF([])
    monkeypatch.setattr(S.time, "time", iter(range(0, 10_000, 30)).__next__)
    assert p.wait_out_maintenance(seconds=60) is False                       # still under maintenance: a failure


def test_an_upload_not_served_yet_is_a_warning_not_a_failure(monkeypatch):
    from eax.testing import upload_attacks as A
    seen = []

    def ask(base, method, path, token, files=None):
        if method == "POST":
            return 201, {}, json.dumps({"uploads": [{"id": "u1"}]}).encode()
        return 409, {"content-type": "application/json"}, b'{"message": "Documents is still storing this file"}'
    monkeypatch.setattr(A, "ask", ask)
    monkeypatch.setattr(A, "when_stored", lambda base, path, token: ask(base, "GET", path, token))
    A.project_uploads("http://x", "t", "p", lambda name, outcome, why, ms: seen.append((outcome, why)))
    assert [o for o, _w in seen] == ["warning", "warning"] and "not served yet (409" in seen[0][1]
    assert A.STORING_WAIT == 300


def test_the_python_advisories_are_fixed_or_accepted_with_a_reason():
    for req in (API / "requirements.txt", ROOT / "services" / "library" / "requirements.txt"):
        assert re.search(r"^pypdf>=7\.2\.0,<8 ", _read(req), re.M), req
    acc = json.loads(_read(EAX / "testing" / "security_accepted.json"))["accepted"]
    pil = next(a for a in acc if a["id"] == "GHSA-rr9w-vmjp-9cg9")
    assert pil["until"] <= "2027-03-31" and "ImageMath" in pil["reason"]
    for p in EAX.rglob("*.py"):
        assert "ImageMath" not in _read(p) or p.name == "security_accepted.json", p     # never used

