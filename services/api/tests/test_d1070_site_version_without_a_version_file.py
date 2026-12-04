"""The website's version when it is built from a copied folder (D1070): a folder with its own services/api/version.toml
gives that version; one without falls back to this copy of the code's own, so a test's copied site still builds."""
import importlib.util
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("build_website_d1070", REPO / "tools" / "build_website.py")
W = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = W                     # its dataclasses look themselves up there (D1096: it did not load)
spec.loader.exec_module(W)


def own_version():
    """The version in this copy of the code."""
    return re.search(r'^version\s*=\s*"([^"]+)"', (REPO / "services/api/version.toml").read_text(encoding="utf-8"), re.M).group(1)


def test_a_folder_with_its_own_version_file_gives_its_version(tmp_path, monkeypatch):
    """A copied folder that has services/api/version.toml: the site describes that version."""
    (tmp_path / "services/api").mkdir(parents=True)
    (tmp_path / "services/api/version.toml").write_text('version = "99.1.2"\n', encoding="utf-8")
    monkeypatch.setattr(W, "ROOT", tmp_path)
    assert W.version() == "99.1.2"


def test_a_folder_without_one_falls_back_to_this_code(tmp_path, monkeypatch):
    """A copied folder with no version.toml (as the website tests make): no error, this code's own version."""
    monkeypatch.setattr(W, "ROOT", tmp_path)
    assert W.version() == own_version()


def test_a_version_file_without_a_version_gives_dev(tmp_path, monkeypatch):
    """A version.toml that names no version: dev, never an error."""
    (tmp_path / "services/api").mkdir(parents=True)
    (tmp_path / "services/api/version.toml").write_text("# nothing here\n", encoding="utf-8")
    monkeypatch.setattr(W, "ROOT", tmp_path)
    assert W.version() == "dev"
