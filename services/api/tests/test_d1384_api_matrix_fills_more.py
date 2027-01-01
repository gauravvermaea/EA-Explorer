"""D1384: the API matrix calls more endpoints (owner, 1 Jan 2027, 11:32: "Yes please make data for everything to
increase coverage"). The self-test of 1 Jan 2027 skipped 97 API checks as having nothing to call them with. Round one:
a path parameter that takes a word is called with one (its schema's enum, or WORDS from the route's own code); an id
listed deeper in the list one level up is found there; an id listed elsewhere is found where LOOKUPS says; and what is
still skipped says what was read, so the next round knows what test data to make."""

import json

from eax.testing import api_matrix as am


def _spec(paths):
    return {"security": [{"bearerAuth": []}], "paths": paths}


def _rows(spec, ids, call, monkeypatch):
    monkeypatch.setattr(am, "call", call)
    rows = []
    am.run("http://x", spec, {"super-admin": "S", "no-role": "N"}, ids, None,
           lambda name, outcome, detail, ms, **kw: rows.append((name, outcome, detail)), workers=1)
    return rows


def test_an_enum_in_the_spec_fills_its_parameter():
    spec = _spec({"/api/v1/admin/logs/web/{what}": {"get": {"parameters": [
        {"in": "path", "name": "what", "schema": {"type": "string", "enum": ["files", "csv", "zip"]}}]}}})
    (ep,) = am.endpoints(spec)
    assert ep["words"] == {"what": "files"} and am.words_for(ep) == {"what": "files"}


def test_words_fill_a_get_only():
    get = {"path": "/api/v1/repository/measures/{what}", "method": "get", "words": {}}
    post = {**get, "method": "post"}
    assert am.words_for(get) == {"what": "completion"} and am.words_for(post) == {}
    for path, words in am.WORDS.items():
        assert all("{" + k + "}" in path for k in words), path


def test_words_make_the_call(monkeypatch):
    asked = []

    def call(base, method, path, token=None, timeout=60, size=1500):
        asked.append(path)
        return (401, "") if token is None else (200, "{}")
    rows = _rows(_spec({"/api/v1/repository/measures/{what}": {"get": {}}}), {}, call, monkeypatch)
    assert "/api/v1/repository/measures/completion" in asked
    assert not any(o == "skipped" for _n, o, _d in rows)


def test_an_id_deeper_in_the_list_one_level_up():
    def call(base, method, path, token=None, timeout=60, size=1500):
        if path == "/api/v1/projects/P1/documents":
            return 200, json.dumps({"phases": [{"name": "A", "classes": [{"name": "c", "documents": [{"doc": "D9"}]}]}]})
        return 404, ""
    got = am.discover("http://x", "/api/v1/projects/{project}/documents/{doc}", {"project": "P1"}, "S", {}, call=call)
    assert got["doc"] == "D9"


def test_an_id_found_where_lookups_say():
    def call(base, method, path, token=None, timeout=60, size=1500):
        if path == "/api/v1/models/M1/metamodel":
            return 200, json.dumps({"model": {"id": "M1"}, "domains": [{"id": "dom", "entity_types": [
                {"id": "T1", "code": "ApplicationComponent", "name": "Application Component"}]}]})
        return 404, ""
    cache: dict = {}
    got = am.discover("http://x", "/api/v1/models/{model_id}/entity-types/{type_id}", {"model": "M1"}, "S", cache, call=call)
    assert got["type_id"] == "T1"                          # the entity type's, not the model's or the domain's id
    got = am.discover("http://x", "/api/v1/models/{model_id}/forms/{entity_type}", {"model": "M1"}, "S", cache, call=call)
    assert got["entity_type"] == "ApplicationComponent"


def test_what_is_still_skipped_says_what_was_read():
    def call(base, method, path, token=None, timeout=60, size=1500):
        if path == "/api/v1/models/M1/discovery-sources":
            return 200, json.dumps({"sources": []})
        return 404, ""
    why: dict = {}
    am.discover("http://x", "/api/v1/discovery-sources/{source_id}", {"model": "M1"}, "S", {}, call=call, why=why)
    assert why["source_id"] == "/api/v1/discovery-sources: 404; /api/v1/models/M1/discovery-sources: none in it (sources)"


def test_deep_reads_only_the_named_list():
    data = {"model": {"id": "M"}, "domains": [{"id": "D", "entity_types": [{"id": "T"}]}]}
    assert am._deep(data, ("id",), "entity_types") == "T"
    assert am._deep(data, ("id",)) == "M"
    assert am._deep({"a": [{"b": 1}]}, ("c",)) is None


def test_a_lookup_for_one_path_only():
    """The same name means something else elsewhere: a theme's slug for its style sheet, a font's for the font (D1386)."""
    def call(base, method, path, token=None, timeout=60, size=1500):
        if path == "/api/v1/branding":
            return 200, json.dumps({"themes": [{"slug": "corporate"}], "fonts": [{"slug": "inter"}]})
        return 404, ""
    cache: dict = {}
    assert am.discover("http://x", "/api/v1/branding/themes/{slug}.css", {}, "S", cache, call=call)["slug"] == "corporate"
    assert am.discover("http://x", "/api/v1/branding/fonts/{slug}", {}, "S", cache, call=call)["slug"] == "inter"
