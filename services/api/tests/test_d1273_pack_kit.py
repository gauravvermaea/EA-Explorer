"""D1273: an industry pack of your own, in a folder you choose and keep in your own Git (owner, 24 Dec 2026, 11:35: "just
ask them a folder location where a template will be setup and they can manage git themselves"; "Let them manage it with
there own git client, we just get them started"). eax packs start sets the folder up; eax packs build writes the sizes,
the SHA-256 and index.json and runs every check an installation makes, so what is pushed is what others can read.

What can be abused here: a path that leaves the pack, a comma, a file too large, content marked not for AI use, a model
that is not a model package or that takes a built-in reference model's name, an existing pack overwritten: each tested
below. Nothing is sent anywhere and no credential is asked for."""
from __future__ import annotations

import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

import pytest

from eax import pack_kit as K
from eax import pack_sources
from eax.metamodel_edit import EditError

REPO = Path(__file__).resolve().parents[3]
MODEL = REPO / "industry-packs" / "electricity-starter-pack" / "files" / "Electricity reference model.zip"


def _start(tmp_path: Path) -> Path:
    K.kit(tmp_path, name="Water utilities", industry="Water", company="Rivermoor Water", publisher="An expert")
    return tmp_path


def _add(root: Path, path: str, data: bytes, kind: str, title: str = "A file") -> None:
    (root / "water-utilities" / path).parent.mkdir(parents=True, exist_ok=True)
    (root / "water-utilities" / path).write_bytes(data)
    pj = root / "water-utilities" / "pack.json"
    m = json.loads(pj.read_text(encoding="utf-8"))
    m["files"].append({"path": path, "kind": kind, "title": title})
    pj.write_text(json.dumps(m), encoding="utf-8")


def test_start_sets_up_a_pack_repository_ready_for_their_own_git(tmp_path):
    root = _start(tmp_path)
    for f in (".gitattributes", "HOW-TO-MAKE-A-PACK.md", "README.md", "index.json", "water-utilities/pack.json",
              "water-utilities/files/read-me-first.md"):
        assert (root / f).is_file(), f
    assert "* -text" in (root / ".gitattributes").read_text()
    m = json.loads((root / "water-utilities" / "pack.json").read_text())
    assert m["id"] == "water-utilities" and m["version"] == "1.0.0" and m["files"][0]["kind"] == "readme"
    assert m["files"][0]["sha256"] == hashlib.sha256((root / "water-utilities/files/read-me-first.md").read_bytes()).hexdigest()
    assert json.loads((root / "index.json").read_text())["packs"][0]["id"] == "water-utilities"
    assert b"\r\n" not in (root / "water-utilities" / "pack.json").read_bytes()          # LF, as Git keeps it
    guide = (root / "HOW-TO-MAKE-A-PACK.md").read_text()
    assert "your own client" in guide and "never sees your credentials" in guide and "TOGAF templates" in guide
    assert K.build(root) == ([], [])                                                     # a fresh pack is right


def test_start_never_overwrites_a_pack_and_checks_its_id(tmp_path):
    root = _start(tmp_path)
    before = (root / "water-utilities" / "pack.json").read_bytes()
    with pytest.raises(EditError, match="already there"):
        K.kit(root, name="Water utilities", industry="Water")
    assert (root / "water-utilities" / "pack.json").read_bytes() == before
    with pytest.raises(EditError, match="small letters"):
        K.kit(root, name="X", industry="Water", pid="Bad Id!")
    K.kit(root, name="Gas networks", industry="Gas")                                     # a second pack beside it
    assert [p["id"] for p in json.loads((root / "index.json").read_text())["packs"]] == ["gas-networks", "water-utilities"]
    assert K.pack_id("  2 Water & Waste!  ") == "water-waste"


def test_build_writes_what_installations_check_and_they_accept_it(tmp_path):
    root = _start(tmp_path)
    _add(root, "files/the book.pdf", b"%PDF-1.4 a book about water", "book", "The book")
    _add(root, "files/Water reference model - Rivermoor Water.zip", MODEL.read_bytes(), "model", "The reference model")
    stale, wrong = K.build(root, write=False)                                            # --check: only says
    assert root / "water-utilities" / "pack.json" in stale and wrong == []
    stale, wrong = K.build(root)
    assert wrong == [] and K.build(root, write=False) == ([], [])
    m = json.loads((root / "water-utilities" / "pack.json").read_text())
    clean = pack_sources.check_manifest(m, "water-utilities")                            # what an installation checks
    for f in clean["files"]:
        data = (root / "water-utilities" / f["path"]).read_bytes()
        assert f["size"] == len(data) and f["sha256"] == hashlib.sha256(data).hexdigest()


@pytest.mark.parametrize("path, data, kind, want", [
    ("files/a, b.pdf", b"%PDF-1.4 x", "book", "not allowed"),
    ("files/restricted.md", b"NOT FOR AI USE\nthe rest", "template", "not for AI use"),
    ("../outside.md", b"x", "template", ""),
    ("files/not-a-model.zip", b"not a zip", "model", "not a model package"),
    ("files/missing.pdf", None, "book", "not there"),
])
def test_build_refuses_what_an_installation_would(tmp_path, path, data, kind, want):
    root = _start(tmp_path)
    if data is not None and not path.startswith(".."):
        _add(root, path, data, kind)
    else:
        pj = root / "water-utilities" / "pack.json"
        m = json.loads(pj.read_text())
        m["files"].append({"path": path, "kind": kind, "title": "x"})
        pj.write_text(json.dumps(m))
        if data is not None:
            (root / "outside.md").write_bytes(data)
    _, wrong = K.build(root)
    assert wrong and all(w.startswith("water-utilities: ") for w in wrong)
    assert want in " ".join(wrong)


def test_a_model_may_not_take_a_built_in_reference_models_name(tmp_path):
    with zipfile.ZipFile(io.BytesIO(MODEL.read_bytes())) as z:
        members = {n: z.read(n) for n in z.namelist()}
    man = json.loads(members["manifest.json"])
    man["model"]["name"] = "Banking reference model"
    members["manifest.json"] = json.dumps(man).encode()
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        for n, b in members.items():
            z.writestr(n, b)
    root = _start(tmp_path)
    _add(root, "files/model.zip", out.getvalue(), "model")
    _, wrong = K.build(root)
    assert any("a reference model EA Explorer already has" in w for w in wrong)
    assert "banking reference model" in K.builtin_model_names()


def test_too_large_and_no_gitattributes_are_said(tmp_path, monkeypatch):
    root = _start(tmp_path)
    monkeypatch.setattr(pack_sources, "MAX_FILE", 10)
    _add(root, "files/big.pdf", b"%PDF-1.4 more than ten bytes", "book")
    (root / ".gitattributes").unlink()
    _, wrong = K.build(root)
    assert any(w.startswith("water-utilities: ") and "MB" in w for w in wrong)
    assert any(w.startswith(".gitattributes is missing") for w in wrong)


def test_the_command_lines_say_what_they_did(tmp_path, capsys):
    assert K.main(["start", str(tmp_path), "--name", "Water utilities", "--industry", "Water"]) == 0
    assert "Pack started" in capsys.readouterr().out
    assert K.main(["start", str(tmp_path), "--name", "Water utilities", "--industry", "Water"]) == 1
    assert "Not started" in capsys.readouterr().out
    assert K.main(["build", str(tmp_path)]) == 0
    assert "Every pack is right" in capsys.readouterr().out
    (tmp_path / "water-utilities" / "files" / "read-me-first.md").write_text("changed")
    assert K.main(["build", str(tmp_path), "--check"]) == 1                              # out of date, nothing written
    assert K.main(["build", str(tmp_path)]) == 0


def test_eax_packs_start_and_build_run_it_in_the_setup_container(tmp_path, monkeypatch):
    sys.path.insert(0, str(REPO))
    from eaxcli import packs
    calls = []
    import subprocess

    class R:
        returncode = 0
    monkeypatch.setattr(subprocess, "run", lambda args, **kw: calls.append(args) or R())
    import eaxcli.core
    monkeypatch.setattr(eaxcli.core, "compose_args", lambda a: ["docker", "compose", *a])
    folder = tmp_path / "new"
    assert packs.main(["start", str(folder), "--name", "Water", "--industry", "Water"]) == 0
    assert folder.is_dir()
    args = calls[-1]
    assert ["-v", f"{folder.resolve()}:/pack", "setup"] == args[args.index("-v"):args.index("-v") + 3]
    assert args[-6:] == ["start", "/pack", "--name", "Water", "--industry", "Water"] and "eax.pack_kit" in args
    assert packs.main(["build", str(folder), "--check"]) == 0 and calls[-1][-3:] == ["build", "/pack", "--check"]
    from eaxcli.core import Failure
    with pytest.raises(Failure, match="No folder"):
        packs.main(["build", str(tmp_path / "nowhere")])
    with pytest.raises(Failure, match="Which folder"):
        packs.main(["start"])
    help_txt = (REPO / "eaxcli" / "help.txt").read_text(encoding="utf-8")
    assert "|start <folder>|build <folder> [--check]]" in help_txt and "$ {eax} packs build" in help_txt
