"""D1007, continued (owner, 29 Nov 2026, 18:50 to 18:52: "are u testing all error messages in screens and api? If something
is missing"; "Please build the UI and api test cases"; "Please build as many tests as needed to check error messages";
"and anything else thats missing"). Every refusal the API writes by hand, every form's checks, every error code, the
screens' words and the pop-ups' and pages' messages, checked; the self-test's live checks are in negative.py (empty form,
wrong kind in the address), creation_check.py and ui_flows.py (refused on top, a greyed button says why)."""
from __future__ import annotations

import ast
import json
import re
import sys
import uuid
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

REPO = Path(__file__).resolve().parents[3]
API = REPO / "services/api/eax"
WEB = REPO / "services/web"


# ---------------------------------------------------------------- every refusal the API writes by hand
def _text(node) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        return "".join(v.value if isinstance(v, ast.Constant) else "{}" for v in node.values)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        a, b = _text(node.left), _text(node.right)
        return None if a is None or b is None else a + b
    return None


def refusals() -> list[tuple[str, int, str]]:
    """(file, line, words) of every EditError("...") and abort(code, message="...") in the API: the fixed words of an
    f-string with {} where a value goes."""
    out = []
    for f in sorted([*API.glob("*.py"), *API.glob("api/*.py")]):
        tree = ast.parse(f.read_text(encoding="utf-8"))
        for n in ast.walk(tree):
            if not isinstance(n, ast.Call):
                continue
            name = n.func.id if isinstance(n.func, ast.Name) else n.func.attr if isinstance(n.func, ast.Attribute) else ""
            msg = None
            if name in ("EditError", "_EditError") and n.args:
                msg = _text(n.args[0])
            elif name == "abort":
                msg = next((_text(k.value) for k in n.keywords if k.arg == "message"), None)
            if msg is not None:
                out.append((f.name if f.parent == API else f"api/{f.name}", n.lineno, msg))
    return out


# a refusal made only of the values it passes on (the step's label and the reason it was refused, said already)
PASSED_ON = {"{}: {}", "{} is not {}.", "{} in {}: {}"}
BARE = {"bad request", "invalid", "not allowed", "error", "forbidden", "not found", "refused", "failed", "unknown"}
CODE_WORDS = re.compile(r"Traceback|KeyError|ValueError|TypeError|AttributeError|NoneType|psycopg|sqlalchemy|\bstr\(|\bdict\b")


def problems_of(msg: str) -> list[str]:
    t = msg.strip()
    if t in PASSED_ON:
        return []
    words = t.replace("{}", "").strip(" .:")
    out = []
    if len(words) < 6:
        out.append("too short to say what to do")
    if words.lower() in BARE:
        out.append("a status alone")
    if CODE_WORDS.search(t):
        out.append("words from the code")
    if t and t[0].islower():
        out.append("starts with a parameter's name: begin with words (for example 'Check what was sent: ...')")
    return out


def test_there_are_many_refusals_to_check():
    assert len(refusals()) > 1000


def test_every_refusal_the_api_writes_says_what_to_do_in_words():
    bad = [f"{f}:{line}: {msg[:90]!r}: {', '.join(p)}" for f, line, msg in refusals() if (p := problems_of(msg))]
    assert not bad, "refusals a person cannot act on:\n" + "\n".join(bad[:60])


def test_the_rules_catch_what_they_should():
    assert problems_of("export") and problems_of("Invalid") and problems_of("KeyError: name") and problems_of("{}")
    assert problems_of("minutes is a whole number, 0 to 1440.")
    assert not problems_of("Check what was sent: minutes is a whole number, 0 to 1440.")
    assert not problems_of("Give the project a name.") and not problems_of("{}: {}")


def test_an_unknown_action_says_which_there_are():
    src = (API / "api/projects.py").read_text(encoding="utf-8")
    assert 'abort(404, message="export")' not in src
    assert "Not something done here: the one here is export." in src
    assert "Not something done here: it is one of accept, refuse, stop, resume or change." in (API / "pairing.py").read_text(encoding="utf-8")


# ---------------------------------------------------------------- the error codes
def test_every_error_code_says_what_it_means_and_what_to_do():
    from eax import errors
    for e in errors.all_errors():
        for k in ("code", "title", "meaning", "cause", "to_do"):
            assert str(e.get(k) or "").strip(), (e.get("code"), k)
        assert re.fullmatch(r"EAX-[A-Z]+-\d{3}", e["code"]), e["code"]
    codes = [e["code"] for e in errors.all_errors()]
    assert len(codes) == len(set(codes))


def test_every_status_the_api_answers_has_its_code_and_what_to_do():
    from eax import errors
    used = set()
    for f in [*API.glob("*.py"), *API.glob("api/*.py")]:
        used |= {int(x) for x in re.findall(r"\babort\((\d{3})", f.read_text(encoding="utf-8"))}
        used |= {int(x) for x in re.findall(r"EditError\([^\n]*?,\s*(\d{3})\)", f.read_text(encoding="utf-8"))}
    assert used, "no statuses found"
    for s in sorted(used | {400, 401, 403, 404, 409, 422, 500, 502, 503, 504}):
        code = errors.for_status(s)
        assert errors.get(code) and errors.to_do(code), (s, code)


# ---------------------------------------------------------------- the same words on the screens and in the API
def test_the_screens_name_fields_as_the_api_does():
    from eax import friendly_errors as fe
    js = (WEB / "src/errorText.js").read_text(encoding="utf-8")
    block = js[js.index("const LABELS = {"):js.index("};", js.index("const LABELS = {"))]
    labels = dict(re.findall(r'(\w+): "([^"]*)"', block))
    assert labels == fe.LABELS
    kinds = js[js.index("const KINDS = {"):js.index("};", js.index("const KINDS = {"))]
    assert {(a or b): v for a, b, v in re.findall(r'(?:"([^"]+)"|(\w+)): "([^"]*)"', kinds)} == fe.KINDS


def test_no_screen_shows_a_status_alone():
    """Only auth.js and errorText.js turn an answer into words; no screen makes '422 UNPROCESSABLE ENTITY' itself."""
    for f in sorted((WEB / "src").rglob("*.js*")):
        if f.name in ("auth.js", "errorText.js"):
            continue
        assert "statusText" not in f.read_text(encoding="utf-8"), f.name


# ---------------------------------------------------------------- pop-ups and pages: on top, red pointer, why greyed
def test_a_page_shows_a_refused_save_on_top():
    ops = (WEB / "src/ModelOps.jsx").read_text(encoding="utf-8")
    page = ops[ops.index("export function PageProblems("):ops.index("function useWhyDisabled(")]
    assert 'className="ed-problem page-problem" role="alert"' in page and "openModals === 0" in page
    assert "[route]" in page                                      # another page: the message goes
    app = (WEB / "src/App.jsx").read_text(encoding="utf-8")
    assert 'import { CustomDialogs, PageProblems } from "./ModelOps";' in app
    assert app.index("<PageProblems route={route} />") > app.index("<main>")
    field = ops[ops.index("export function Field("):]
    assert "useSyncExternalStore(pageStore.subscribe, pageStore.get)" in field   # a page's fields are marked too


def test_a_greyed_main_button_says_why_in_words():
    ops = (WEB / "src/ModelOps.jsx").read_text(encoding="utf-8")
    why = ops[ops.index("function useWhyDisabled("):ops.index("export function problemFor(")]
    assert "MutationObserver" in why and 'getAttribute("title")' in why and "Fill in what is needed above to" in why
    assert '<p className="ed-why" role="status">{why}</p>' in ops
    css = (WEB / "src/styles.css").read_text(encoding="utf-8")
    assert ".ed-why {" in css and ".page-problem {" in css
    assert 'title={!d.name ? "Give the pairing a name first."' in (WEB / "src/Pairings.jsx").read_text(encoding="utf-8")


BUSY = re.compile(r'\s*!?!?\s*(busy|saving|working|running|loading|sending|b|pending)\s*')


def opening_tags(src: str, name: str = "button"):
    """Each <button ...> opening tag, whole: a > inside {...} or a string (a condition, an arrow) is not its end."""
    i = 0
    while (i := src.find("<" + name, i)) >= 0:
        j, depth, q = i + len(name) + 1, 0, None
        while j < len(src):
            c = src[j]
            if q:
                if c == q:
                    q = None
            elif c in "\"'`":
                q = c
            elif c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
            elif c == ">" and depth == 0:
                break
            j += 1
        yield src[i:j + 1]
        i = j


def disabled_of(tag: str) -> str | None:
    k = tag.find("disabled={")
    if k < 0:
        return None
    i, depth, q = k + len("disabled={"), 1, None
    while depth and i < len(tag):
        c = tag[i]
        if q:
            if c == q:
                q = None
        elif c in "\"'`":
            q = c
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        i += 1
    return tag[k + len("disabled={"):i - 1]


def silent_buttons(src: str) -> int:
    """Main buttons (primary or danger) that can be greyed out for a reason other than waiting, with no title."""
    n = 0
    for tag in opening_tags(src):
        expr = disabled_of(tag)
        # className="primary", {`… primary`} or a choice {x ? "danger" : "primary"} (run 6, D1015: the choice was missed)
        if expr is None or not re.search(r'className=(\{?["`][^"`]*\b(primary|danger)\b|\{[^}]*["`](primary|danger)["`])', tag) \
                or BUSY.fullmatch(expr):
            continue
        n += "title=" not in tag
    return n


def test_every_greyed_main_button_says_why():
    """Owner, 29 Nov 2026, 20:50 to 20:52 ("why cant you do 1-4 now?"; "please do it and anything left, have test cases"):
    every main button that can be greyed out has a title saying why, which the pop-up also shows in words under it."""
    silent = []
    for f in sorted((WEB / "src").rglob("*.jsx")):
        n = silent_buttons(f.read_text(encoding="utf-8"))
        if n:
            silent.append(f"{f.name}: {n}")
    assert not silent, "a main button greyed out with no title to say why; add title=\"what is missing\":\n" + "\n".join(silent)


def test_no_reason_is_left_vague_where_the_condition_says_more():
    """A reason worked out from a condition reads as words, never a variable's name ("Choose the some first.")."""
    odd = []
    for f in sorted((WEB / "src").rglob("*.jsx")):
        for r in re.findall(r'"(Choose the [^"]+ first\.)"', f.read_text(encoding="utf-8")):
            if re.search(r"Choose the (some|all|may|can|cmp|pick|choice|waiting|risky allowed|name|code) first", r):
                odd.append(f"{f.name}: {r}")
    assert not odd, "\n".join(odd)


def test_the_count_of_greyed_buttons_is_found_the_same_way():
    assert silent_buttons('<button className="primary" disabled={!name} onClick={go}>Go</button>') == 1
    assert silent_buttons('<button className="primary" disabled={!name} title="Give it a name" onClick={go}>Go</button>') == 0
    assert silent_buttons('<button className="primary" disabled={busy} onClick={go}>Go</button>') == 0
    assert silent_buttons('<button disabled={!name} onClick={go}>Go</button>') == 0
    assert silent_buttons('<button className="primary" disabled={left > 0} onClick={go}>Go</button>') == 1
    assert silent_buttons('<button className="primary" disabled={left > 0} title={left > 0 ? "Decide each first." : ""}>Go</button>') == 0


# ---------------------------------------------------------------- every required field: the same words on its screen
SCREEN_FILLS = {"view_kind"}          # set by the screen itself, never typed: no label of its own


def test_every_field_the_api_requires_has_its_words_on_a_screen():
    """So a refusal that names a field points at it (D1009): each required field's label as the API says it (Name,
    Global role, Stored in) is a label, an aria-label or a data-field on a screen."""
    from eax import friendly_errors as fe
    req = set()
    for f in API.glob("api/*.py"):
        req |= set(re.findall(r"^\s+(\w+)\s*=\s*fields\.\w+\([^\n]*required=True", f.read_text(encoding="utf-8"), re.M))
    assert len(req) > 20
    web = " ".join(f.read_text(encoding="utf-8") for f in (WEB / "src").rglob("*.jsx")).lower()
    missing = [f"{r} ({fe.label([r])})" for r in sorted(req - SCREEN_FILLS)
               if not re.search(r'(label=["{`]?|aria-label=["{`]?|>\s*|"\s*)' + re.escape(fe.label([r]).lower()), web)
               and f'data-field="{r}"' not in web]
    assert not missing, "fields a refusal would name that no screen calls by those words:\n" + "\n".join(missing)


def test_a_refusal_points_at_fields_that_are_not_fields():
    """The project wizard's own labels and any <label> are marked from a refused save too, by data-field, the label's
    first words or the control's aria-label (markDom), in pop-ups and on pages."""
    ops = (WEB / "src/ModelOps.jsx").read_text(encoding="utf-8")
    dom = ops[ops.index("export function markDom("):ops.index("// why a pop-up's main button cannot be pressed")]
    assert "[data-field=" in dom and "startsWith(want)" in dom and 'getAttribute("aria-label")' in dom
    assert 'hit.classList.add("bad-field")' in dom and 'addEventListener("input", off, true)' in dom
    assert "useEffect(() => markDom(dlg.current, shown?.fields), [shown]);" in ops
    assert 'markDom(document.querySelector("main"), v.message ? v.fields : [])' in ops
    assert ".bad-field > input" in (WEB / "src/styles.css").read_text(encoding="utf-8")
    assert 'data-field="store_in"' in (WEB / "src/Versions.jsx").read_text(encoding="utf-8")
    assert 'aria-label="Global role">' in (WEB / "src/Users.jsx").read_text(encoding="utf-8")


# ---------------------------------------------------------------- the self-test's live checks
SPEC = {"paths": {
    "/api/v1/things": {"post": {"requestBody": {"content": {"application/json": {"schema": {
        "type": "object", "required": ["name", "every_minutes"], "properties": {"name": {"type": "string"}}}}}}},
        "get": {"parameters": [{"in": "query", "name": "limit", "schema": {"type": "integer"}}]}},
    "/api/v1/things/{thing_id}/delete": {"post": {"requestBody": {"content": {"application/json": {"schema": {
        "type": "object", "required": ["confirm"]}}}}}},
}}


def test_the_self_test_sends_an_empty_form_and_a_wrong_kind_in_the_address():
    from eax.testing import negative
    jobs = negative.checks(SPEC, {"thing_id": "t1"})
    kinds = {(k, m, p) for k, m, p, *_ in jobs}
    assert ("empty form", "post", "/api/v1/things") in kinds
    assert ("wrong kind in the address", "get", "/api/v1/things?limit=not-a-number") in kinds
    assert not any("/delete" in p for _k, _m, p, *_ in jobs)          # never sent anything: it could not be undone
    assert negative.WANT[("post", "/api/v1/things")] == ["name", "every_minutes"]


def test_an_empty_form_must_be_refused_naming_each_field():
    from eax.testing import negative
    good = '{"message": "Please check these: Name is needed: fill it in; Every (minutes) is needed: fill it in.", "code": 422}'
    assert negative.names_fields(good, ["name", "every_minutes"])[0] == "passed"
    bad = '{"message": "Name is needed: fill it in.", "code": 422}'
    out, why = negative.names_fields(bad, ["name", "every_minutes"])
    assert out == "failed" and "Every (minutes)" in why
    assert negative.names_fields("", ["name"])[0] == "passed"            # not JSON: not judged here
    assert negative.judge(200, "wrong kind in the address")[0] == "warning"
    assert negative.judge(500, "wrong kind in the address")[0] == "failed"
    assert negative.judge(422, "empty form", '{"code": 422, "status": "Unprocessable Entity"}')[0] == "failed"


def test_the_self_test_journeys_check_refusals_on_screen():
    from eax.testing import ui_flows
    js = {j["name"]: j for j in ui_flows.JOURNEYS}
    taken = js["a taken model name refused on top: said in words, with a red box"]["steps"]
    assert {"fill": "Name", "value": "{model_name}"} in taken and {"expect_sel": ".ed-problem"} in taken
    assert {"expect": "already exists"} in taken and {"expect_not": "UNPROCESSABLE"} in taken
    key = js["a pairing key that is not one refused on top: said in words"]["steps"]
    assert {"fill": "Pairing key", "value": "not-a-key"} in key and {"expect": "not a pairing key"} in key
    grey = js["a greyed button says why: Pair with no name"]["steps"]
    assert {"expect_sel": ".ed-why"} in grey and {"expect": "Give the pairing a name first."} in grey
    keys = [ui_flows.key(j) for j in ui_flows.JOURNEYS]
    assert len(keys) == len(set(keys))


# ---------------------------------------------------------------- the API itself: every form, empty
def _app(monkeypatch):
    pytest.importorskip("flask_smorest")
    from eax import auth
    from eax.app import create_app
    user = auth.User(username="t", roles=["super-admin"])
    monkeypatch.setattr(auth, "current_user", lambda: user)
    return create_app(testing=True)


def _resolve(spec: dict, sch: dict) -> dict:
    for _ in range(5):
        ref = sch.get("$ref")
        if not ref:
            break
        node = spec
        for part in ref.lstrip("#/").split("/"):
            node = node.get(part, {})
        sch = node
    return sch


def test_every_form_refuses_an_empty_one_naming_its_fields(monkeypatch):
    """Every endpoint whose form has required fields, sent {}: its checks refuse it before anything is done (no
    database here), and the message names each required field the way the screens do."""
    from eax import friendly_errors as fe
    c = _app(monkeypatch).test_client()
    spec = c.get("/api/openapi.json").get_json()
    assert spec and spec.get("paths"), "the API reference did not open"
    checked, bad = 0, []
    for path, ops in spec["paths"].items():
        for method, op in ops.items():
            if method not in ("post", "put", "patch"):
                continue
            sch = _resolve(spec, ((op.get("requestBody") or {}).get("content") or {}).get("application/json", {}).get("schema") or {})
            required = [r for r in sch.get("required") or [] if isinstance(r, str)]
            if not required:
                continue
            url = re.sub(r"\{([^}]+)\}", lambda m: "1" if "int" in m.group(1) else str(uuid.UUID(int=0xdead)), path)
            r = getattr(c, method)(url, json={})
            if r.status_code != 422:
                continue                                        # refused earlier (the person's role, the database): fine
            checked += 1
            body = r.get_json() or {}
            msg = body.get("message") or ""
            missing = [fe.label([x]) for x in required if fe.label([x]).lower() not in msg.lower()]
            if missing or not body.get("fields") or next(iter(json.loads(r.get_data(as_text=True)))) != "message":
                bad.append(f"{method.upper()} {path}: {msg[:120]!r} (does not name {missing})")
    assert checked >= 5, f"only {checked} forms answered 422 to an empty form"
    assert not bad, "\n".join(bad[:40])


def test_a_read_with_a_wrong_kind_in_its_address_says_so(monkeypatch):
    c = _app(monkeypatch).test_client()
    spec = c.get("/api/openapi.json").get_json()
    checked, bad = 0, []
    for path, ops in spec["paths"].items():
        op = ops.get("get")
        if not op or "{" in path:
            continue
        for prm in op.get("parameters") or []:
            if prm.get("in") == "query" and (prm.get("schema") or {}).get("type") in ("integer", "number", "boolean"):
                r = c.get(f"{path}?{prm['name']}=not-a-value")
                if r.status_code in (400, 422):
                    checked += 1
                    msg = (r.get_json() or {}).get("message") or ""
                    if not msg or "(in the address)" not in msg and r.status_code == 422:
                        bad.append(f"GET {path}?{prm['name']}: {msg[:120]!r}")
                break                                           # a 500 here is the missing database: the self-test judges those
    assert not bad, "\n".join(bad[:40])
