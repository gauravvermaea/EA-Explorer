"""D1329: the clickable demo is EA Explorer's own screens (services/web/src) built with an API in the browser
(services/web/demo/api) and sample data made from the product's own seed (owner, 28 Dec 2026: "The UI looks very
different from product, i want the same as ea admin user"; "dont call it UI prototype"; "all clicks should work").

Checked here: the sample data is the seed's (the ArchiMate 4 metamodel, the Protea Insurance demo estate, EA Explorer's
project library) and seed.json is kept in step with make_seed.py; the boot loads every part of the demo's API; it signs in
as the EA Administrator (a Super Admin) with no Keycloak; a call the demo has no answer for says so instead of answering
nothing; the page opens from a file (a classic script, no module). What can be abused: a demo that keeps what people type
(it keeps nothing: no storage), or that sends anything anywhere (every /api call is answered in the browser; no password is
kept or shown by the demo's Keycloak page)."""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
DEMO = REPO / "services" / "web" / "demo"


def _make_seed():
    spec = importlib.util.spec_from_file_location("make_seed_d1329", DEMO / "make_seed.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["make_seed_d1329"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_the_sample_data_is_the_products_own_seed():
    s = _make_seed().seed()
    assert len(s["entity_types"]) == 49 and len(s["relationship_types"]) == 11
    assert len(s["entities"]) == 309 and len(s["relationships"]) == 604            # the Protea Insurance demo estate
    names = {e["name"] for e in s["entities"]}
    assert all(r[0] in names and r[2] in names for r in s["relationships"])
    lib = s["project_library"]
    assert len(lib["phases"]) == 13 and len(lib["steps"]) == 116 and len(lib["items"]) == 171 and len(lib["project_templates"]) == 19


def test_seed_json_is_kept_in_step_with_make_seed():
    kept = json.loads((DEMO / "seed.json").read_text(encoding="utf-8"))
    made = json.loads(json.dumps(_make_seed().seed(), ensure_ascii=False))
    for k in ("entity_types", "relationship_types", "entities", "relationships", "allowed", "pick_lists"):
        assert kept[k] == made[k], f"seed.json is out of step ({k}): run python services/web/demo/make_seed.py"


def test_the_boot_loads_every_part_of_the_api_and_the_keycloak_page():
    boot = (DEMO / "boot.js").read_text(encoding="utf-8")
    for f in sorted((DEMO / "api").glob("*.js")):
        if f.stem in ("server", "store"):
            continue
        assert f'import "./api/{f.name}";' in boot, f"{f.name} is not loaded"
    assert 'import "./keycloak.js";' in boot


def test_it_signs_in_as_the_super_admin_without_keycloak():
    stub = (DEMO / "stubs" / "keycloak.js").read_text(encoding="utf-8")
    assert "this.authenticated = true" in stub and "EA Administrator" in stub
    core = (DEMO / "api" / "core.js").read_text(encoding="utf-8")
    assert 'roles: p.roles' in core and 'permissions: PERMISSIONS' in core
    store = (DEMO / "api" / "store.js").read_text(encoding="utf-8")
    assert re.search(r'username: "admin", name: "EA Administrator".*roles: \["super-admin"\]', store)
    build = (DEMO / "build.mjs").read_text(encoding="utf-8")
    assert "keycloak-js" in build and "stubs/keycloak.js" in build


def test_the_master_demo_project_and_model_are_there():
    store = (DEMO / "api" / "store.js").read_text(encoding="utf-8")
    projects = (DEMO / "api" / "projects.js").read_text(encoding="utf-8")
    assert 'name: "Master Demo Model"' in store and 'name: "Master Demo Project"' in projects
    models = re.findall(r'model\(\{ name: "([^"]+)"', store)
    assert len([m for m in models if m not in ("Root", "ArchiMate 4")]) == 5        # 4-5 models, owner 28 Dec 2026
    assert len(re.findall(r'^const \w+ = project\(\{ name: "', projects, re.M)) == 3   # 2-3 projects


def test_a_call_with_no_answer_says_so_and_nothing_is_kept_or_sent():
    server = (DEMO / "api" / "server.js").read_text(encoding="utf-8")
    assert "This is not in the demo yet" in server and "ApiError(404" in server
    every = "".join(f.read_text(encoding="utf-8") for f in DEMO.rglob("*.js"))
    assert "localStorage" not in every and "sessionStorage" not in every
    boot = (DEMO / "boot.js").read_text(encoding="utf-8")
    assert 'u.pathname.includes("/api/")' in boot and "handle(method, path" in boot
    kc = (DEMO / "keycloak.js").read_text(encoding="utf-8")
    assert "p.password_set" in kc and "p.password =" not in kc                    # a reset marks it, never keeps it


def test_the_page_opens_from_a_file():
    html = (DEMO / "index.html").read_text(encoding="utf-8")
    assert '<script src="app.js"></script>' in html and 'type="module"' not in html
    build = (DEMO / "build.mjs").read_text(encoding="utf-8")
    assert 'format: "iife"' in build and "elk.bundled.js" in build                 # no worker: a file may not start one
