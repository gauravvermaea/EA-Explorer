"""D1144 (17.2.0; the images check of 9 Dec 2026: "0 of 14 images have a newer one published", draw.io and Superset
not listed, every published version "unknown"): a Dockerfile's FROM with a variable is filled from the build's args or
the ARG's default, so draw.io's and Superset's bases are looked at; and when docker buildx cannot say, the registry is
asked directly over HTTPS (a HEAD of the manifest, anonymously, with the token it asks for). Nothing is downloaded."""

from __future__ import annotations

import io
import json
import sys
import urllib.error
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from eaxcli import images as I  # noqa: E402

DIGEST = "sha256:" + "c" * 64


def test_draw_io_and_superset_bases_are_found():
    drawio = (REPO / "deploy" / "drawio" / "Dockerfile").read_text(encoding="utf-8")
    superset = (REPO / "deploy" / "superset" / "Dockerfile").read_text(encoding="utf-8")
    assert I.from_lines(drawio) == ["jgraph/drawio:32.6.10"]                       # the ARG's default
    assert I.from_lines(drawio, {"DRAWIO_IMAGE": "jgraph/drawio:32.7.0"}) == ["jgraph/drawio:32.7.0"]   # compose's args
    assert I.from_lines(superset, {"SUPERSET_IMAGE": "apache/superset:6.1.0"}) == ["apache/superset:6.1.0"]
    assert I.from_lines("FROM ${UNSET}\n") == []                                   # still a variable: left out


def test_compose_build_args_reach_the_dockerfile(tmp_path):
    (tmp_path / "d").mkdir()
    (tmp_path / "d" / "Dockerfile").write_text("ARG BASE=x:1\nFROM ${BASE}\n")
    config = {"services": {"drawio": {"build": {"context": "d", "args": {"BASE": "jgraph/drawio:32.6.10"}}},
                           "other": {"build": {"context": "d", "args": ["BASE=y:2"]}}}}
    refs = {i["ref"]: i["services"] for i in I.images_of(config, root=tmp_path)}
    assert refs == {"jgraph/drawio:32.6.10": ["drawio"], "y:2": ["other"]}


def test_references_are_read_as_registries_name_them():
    assert I.parse_ref("postgres:17-alpine") == ("registry-1.docker.io", "library/postgres", "17-alpine")
    assert I.parse_ref("jgraph/drawio:32.6.10") == ("registry-1.docker.io", "jgraph/drawio", "32.6.10")
    assert I.parse_ref("quay.io/keycloak/keycloak:26.0") == ("quay.io", "keycloak/keycloak", "26.0")
    assert I.parse_ref("ghcr.io/gauravvermaea/eaexplorer-api:17.2.0") == ("ghcr.io", "gauravvermaea/eaexplorer-api", "17.2.0")
    assert I.parse_ref("nginx") == ("registry-1.docker.io", "library/nginx", "latest")


class _Answer(io.BytesIO):
    def __init__(self, status: int, headers: dict, body: bytes = b""):
        super().__init__(body)
        self.status, self.headers = status, headers

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_the_registry_asked_with_the_token_it_wants():
    calls = []

    def opener(req, timeout=20):
        calls.append((req.get_method(), req.full_url, req.headers.get("Authorization", "")))
        if "auth.docker.io" in req.full_url:
            return _Answer(200, {}, json.dumps({"token": "t0k"}).encode())
        if req.headers.get("Authorization") == "Bearer t0k":
            return _Answer(200, {"Docker-Content-Digest": DIGEST})
        raise urllib.error.HTTPError(req.full_url, 401, "no", {
            "WWW-Authenticate": 'Bearer realm="https://auth.docker.io/token",service="registry.docker.io",'
                                'scope="repository:jgraph/drawio:pull"'}, None)
    assert I.registry_digest("jgraph/drawio:32.6.10", opener) == DIGEST
    assert calls[0][:2] == ("HEAD", "https://registry-1.docker.io/v2/jgraph/drawio/manifests/32.6.10")
    assert "scope=repository%3Ajgraph%2Fdrawio%3Apull" in calls[1][1] and calls[2][2] == "Bearer t0k"
    assert all(c[0] in ("HEAD", "GET") for c in calls)                             # nothing downloaded or changed


def test_buildx_first_then_the_registry_and_unknown_only_when_neither_says():
    no_buildx = lambda cmd: (1, "docker: 'buildx' is not a docker command")  # noqa: E731
    assert I.published("jgraph/drawio:32.6.10", no_buildx, lambda ref: DIGEST) == DIGEST
    assert I.published("jgraph/drawio:32.6.10", no_buildx) == ""                  # no fallback asked for: unknown

    def down(ref):
        raise OSError("no network")
    assert I.published("jgraph/drawio:32.6.10", no_buildx, down) == ""
    src = (REPO / "eaxcli" / "images.py").read_text(encoding="utf-8")
    assert "rows = check(images, findings, run, registry_digest)" in src and "the monthly image check" in src
