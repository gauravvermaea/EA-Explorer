"""The deploy repository and its page (Release 14.8, D973, D974, D977, D979): tools/deploy_repo.py makes it from this
repository; these check what it makes (the compose file without builds, the case templates, the files it copies and
never copies), how it writes (what it made before and no longer makes goes; LICENSE and .git are never touched), the
deploy page (its tiles and wizards), the basic install's two scripts, the eax wrapper, and eax images pull."""
from __future__ import annotations

import importlib.util
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
_spec = importlib.util.spec_from_file_location("deploy_repo", REPO / "tools" / "deploy_repo.py")
D = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(D)
TEMPLATES = REPO / "deploy" / "repo"
PLACEHOLDERS = {"{{VERSION}}", "{{CODE_REPO}}", "{{DEPLOY_REPO}}", "{{REGISTRY}}", "{{SETUP_GUIDES}}",   # the guides: D1028
                "{{THEMES_CSS}}", "{{THEMES}}", "{{VIDEOS}}"}                                        # D1169


class _Tags(yaml.SafeLoader):
    """Compose's own tags (!reset, !override) read as nothing."""


_Tags.add_multi_constructor("!", lambda loader, suffix, node: None)


def _bash_ok(text: str) -> tuple[bool, str]:
    r = subprocess.run(["bash", "-n"], input=text, capture_output=True, text=True, check=False)
    return r.returncode == 0, r.stderr


# ---------------------------------------------------------------- the compose file
def test_the_compose_file_builds_nothing_pulls_none_of_ours_and_mounts_nothing_baked():
    made = D.compose_for_deploy((REPO / "docker-compose.yml").read_text(encoding="utf-8"))
    assert not re.search(r"^\s*build:", made, re.M), "a build: section was left in"
    lines = made.splitlines()
    for i, line in enumerate(lines):
        m = re.match(r"^(\s*)image:\s*eaexplorer/(\w+):", line)
        if m and m.group(2) in D.OURS:
            assert lines[i + 1] == f"{m.group(1)}pull_policy: never", f"no pull_policy: never after {line.strip()}"
        assert not D.baked(line), f"a mount of what the images hold: {line.strip()}"
    services = yaml.load(made, _Tags)["services"]
    assert services, "the compose file has no services"
    for name, svc in services.items():
        assert "build" not in (svc or {}), name


def test_every_compose_file_the_deploy_repository_carries_parses_after_the_change():
    for f in [*sorted((REPO / "deploy" / "compose").rglob("*.yml")), REPO / "deploy" / "jenkins" / "docker-compose.jenkins.yml"]:
        made = D.compose_for_deploy(f.read_text(encoding="utf-8"))
        doc = yaml.load(made, _Tags) or {}
        for name, svc in (doc.get("services") or {}).items():
            assert "build" not in (svc or {}), f"{f.name}: {name}"


@pytest.mark.parametrize("line, is_baked", [
    ("      - ./docs:/data/docs/docs:ro", True),
    ("      - ./README.md:/data/docs/README.md:ro   # the guides", True),
    ("      - ./library/templates/ea-explorer:/data/ea-explorer-templates:ro", True),
    ("      - ./library/industry-packs:/data/industry-packs:ro", True),
    ("      - ./testbench/data:/testdata:ro", True),
    ("      - ./work:/eax-work:ro", False),
    ("      - ${EAX_BACKUP_DIR:-./work/backups}:/data/backups", False),
    ("      - eax-db:/var/lib/postgresql/data", False),
    ("    image: eaexplorer/api:${EAX_VERSION}", False),
])
def test_a_mount_of_what_the_images_hold_is_known(line, is_baked):
    assert D.baked(line) is is_baked


# ---------------------------------------------------------------- what is copied
@pytest.mark.parametrize("path, never", [
    ("library/templates/togaf/Phase A/TOGAF Template - Architecture Vision.docx", True),
    ("library/templates/togaf/Preliminary Phase/x.docx", True),
    ("library/templates/togaf/README.md", False),
    ("library/templates/togaf/.gitignore", False),
    ("documents/anything.pdf", True),
    ("eaxcli/main.py", False),
])
def test_the_open_groups_templates_and_office_files_are_never_copied(path, never):
    """Their licence forbids redistributing them (D977): even when git has them."""
    assert bool(D.NEVER.search(path)) is never


def test_the_case_templates_take_this_release_and_the_registry():
    out = D.template_for_deploy("EAX_KIND=server\nEAX_VERSION=dev\n", "14.8.0")
    assert "EAX_VERSION=14.8.0" in out and "EAX_VERSION=dev" not in out
    assert "EAX_IMAGES_FROM=registry" in out and f"EAX_IMAGES_REGISTRY={D.REGISTRY}" in out


def test_the_plan_never_holds_a_togaf_template_a_build_or_a_placeholder():
    if not (REPO / ".git").exists() or not shutil.which("git"):
        pytest.skip("needs git and this repository's .git (the test runner works on a copy without it)")
    files = D.plan()
    for rel, data in files.items():
        assert not D.NEVER.search(rel), rel
        if rel.endswith((".md", ".html", ".sh", ".cmd", ".yml")) or rel == "eax":
            text = data.decode("utf-8")
            assert not (PLACEHOLDERS & set(re.findall(r"\{\{[A-Z_]+\}\}", text))), f"a placeholder left in {rel}"
    assert "MANIFEST.txt" in files and "index.html" in files and "downloads/ea-explorer-basic.cmd" in files
    assert b"\r\n" in files["downloads/ea-explorer-basic.cmd"], "the .cmd must have Windows line ends"


# ---------------------------------------------------------------- how it writes
def test_writing_adds_changes_and_removes_only_what_it_made(tmp_path):
    (tmp_path / ".git").mkdir()
    (tmp_path / "LICENSE").write_text("the licence")
    (tmp_path / "old.md").write_text("made before")
    (tmp_path / "kept.md").write_text("same")
    (tmp_path / "MANIFEST.txt").write_text("# made\nabc  old.md\nabc  kept.md\n")
    changed = D.write(tmp_path, {"kept.md": b"same", "new.sh": b"echo\n", "MANIFEST.txt": b"# new\n"})
    assert "added    new.sh" in changed and "removed  old.md" in changed
    assert not any("kept.md" in c for c in changed), "an unchanged file was written again"
    assert not (tmp_path / "old.md").exists() and (tmp_path / "LICENSE").read_text() == "the licence"
    assert (tmp_path / ".git").is_dir()


def test_check_changes_nothing(tmp_path):
    (tmp_path / "a.md").write_text("before")
    changed = D.write(tmp_path, {"a.md": b"after", "b.md": b"new"}, check=True)
    assert changed == ["changed  a.md", "added    b.md"]
    assert (tmp_path / "a.md").read_text() == "before" and not (tmp_path / "b.md").exists()


def test_it_refuses_this_repository_or_a_folder_inside_it(capsys):
    assert D.main(["--to", str(REPO)]) == 2
    assert D.main(["--to", str(REPO / "work" / "deploy")]) == 2
    assert "another folder" in capsys.readouterr().out


def test_it_refuses_a_folder_that_is_not_a_git_repository(tmp_path):
    assert D.main(["--to", str(tmp_path)]) == 2


# ---------------------------------------------------------------- the templates
def test_every_placeholder_in_the_templates_is_one_the_tool_fills():
    for f in TEMPLATES.rglob("*"):
        if f.is_file() and f.suffix in (".md", ".html", ".sh", ".cmd", ".yml", "") and f.name != ".nojekyll":
            found = set(re.findall(r"\{\{[A-Z_]+\}\}", f.read_text(encoding="utf-8", errors="replace")))
            assert found <= PLACEHOLDERS, f"{f.relative_to(REPO)}: {found - PLACEHOLDERS}"


def test_the_deploy_page_has_its_tiles_and_each_opens_a_wizard_there_is():
    page = (TEMPLATES / "index.html").read_text(encoding="utf-8")
    tiles = re.findall(r'\{ id: "(\w+)",(?: guides: \[[^\]]*\],)? title: "([^"]+)"[^\n]*tabs: \[([^\]]*)\]', page)   # D1028
    titles = [t for _i, t, _tabs in tiles]
    for want in ("Basic install", "Advanced install", "Backup and restore", "Disaster recovery", "Commands", "Jenkins",
                 "Docker console", "Books and guides", "Test an installation", "Upgrade"):
        assert want in titles, f"no tile {want}"
    tabs = set(re.findall(r'\{ group: "[^"]+", id: "(\w+)"', page))
    for _i, title, opens in tiles:
        for t in re.findall(r'"(\w+)"', opens):
            assert t in tabs, f"the tile {title} opens {t}, which is not a wizard"
    assert "printed-guides" in page and "#to=" in page, "the books point at the newest guides"



def test_the_deploy_page_offers_the_releases_from_14_8_0_and_the_next_upgrade():
    """D986: the newest release shown, an install picks one from 14.8.0 on, the Upgrade wizard names the next."""
    page = (TEMPLATES / "index.html").read_text(encoding="utf-8")
    assert 'const FLOOR = "14.8.0"' in page and "api.github.com/repos/" in page and "loadReleases();" in page
    assert 'id="latest"' in page and "The newest release" in page
    assert '"--branch ${q("v" + pickedVersion())}' not in page and 'clone --quiet --branch ${q("v" + pickedVersion())}' in page
    assert "function nextAfter" in page and "upgrade --from" in page
    assert "refs/heads/main" not in page.split("async function basicDownload", 1)[0].split("const RAW", 1)[-1]
    for name in ("ea-explorer-basic.sh", "ea-explorer-basic.cmd"):
        text = (TEMPLATES / "downloads" / name).read_text(encoding="utf-8")
        assert "refs/tags/v{{VERSION}}" in text, f"{name} takes its own release"


def test_the_deploy_page_never_puts_a_password_in_a_script():
    page = (TEMPLATES / "index.html").read_text(encoding="utf-8")
    assert "read -r -s" in page                        # what a script needs, it asks for when it runs
    assert not re.search(r"(?i)(PASSWORD|TOKEN)=\$\{A\.", page), "a typed password written into a script"


def test_the_deploy_page_script_is_valid_javascript():
    node = shutil.which("node")
    if not node:
        pytest.skip("node is not here")
    page = (TEMPLATES / "index.html").read_text(encoding="utf-8")
    js = page.split("<script>", 1)[1].split("</script>", 1)[0]
    for p in PLACEHOLDERS:
        js = js.replace(p, "x")
    r = subprocess.run([node, "--check", "-"], input=js, capture_output=True, text=True, check=False)
    assert r.returncode == 0, r.stderr


# ---------------------------------------------------------------- the basic install
def test_the_windows_basic_install_is_a_double_clickable_cmd():
    raw = (TEMPLATES / "downloads" / "ea-explorer-basic.cmd").read_bytes()
    assert raw.isascii(), "cmd.exe reads the first lines: no byte-order mark, nothing but ASCII"
    text = raw.decode().replace("\r\n", "\n")
    head = text.splitlines()[:6]
    assert head[0].startswith("<# :") and "exit /b" in head and head[5] == "#>", head
    assert "powershell" in head[3] and "ReadAllText('%~f0')" in head[3] and "/silent" in head[2]
    for step in ("Docker Desktop", "images pull --missing", "up --wait-all", "test smoke", "logins --admins", "test full"):
        assert step in text, step
    assert "SystemColors" in text, "Windows' own colours"
    assert "eaexplorer-basic" in text and "compose-project" in text, "a Docker project of its own"
    assert "Another EA Explorer is running" in text, "it stops when another one holds the ports"


def test_the_linux_and_macos_basic_install_is_valid_bash_and_does_every_step():
    text = (TEMPLATES / "downloads" / "ea-explorer-basic.sh").read_text(encoding="utf-8")
    ok, why = _bash_ok(text)
    assert ok, why
    for step in ("get.docker.com", "init laptop --password", "images pull --missing", "up --wait-all", "test smoke",
                 "./eax logins", "test full"):
        assert step in text, step
    assert "echo eaexplorer-basic > work/compose-project" in text and "another EA Explorer is running" in text


def test_the_eax_wrapper_and_its_container_are_valid_bash():
    for f in (TEMPLATES / "eax", TEMPLATES / "install.sh", REPO / "deploy" / "eax" / "entrypoint.sh", REPO / "deploy" / "eax" / "eax"):
        ok, why = _bash_ok(f.read_text(encoding="utf-8"))
        assert ok, f"{f.name}: {why}"
    assert "{{REGISTRY}}eax:" in (TEMPLATES / "eax").read_text(encoding="utf-8")
    assert re.search(r"^USER ", (REPO / "deploy" / "eax" / "Dockerfile").read_text(encoding="utf-8"), re.M), "a user of its own"


# ---------------------------------------------------------------- eax images pull
def test_pull_takes_each_image_from_the_registry_and_names_it_as_the_code_knows_it(monkeypatch):
    from eaxcli import images
    monkeypatch.setattr(images, "registry", lambda: "ghcr.io/x/eaexplorer-")
    monkeypatch.setattr(images, "say", lambda *a, **k: None)
    ran = []

    def run(cmd):
        ran.append(cmd)
        return (0, "") if cmd[:3] != ["docker", "image", "inspect"] else ((0, "") if "web" in cmd[3] else (1, "no such image"))
    assert images.pull("14.8.0", ["api", "web"], run, only_missing=True) == []
    assert ["docker", "pull", "--quiet", "ghcr.io/x/eaexplorer-api:14.8.0"] in ran
    assert ["docker", "tag", "ghcr.io/x/eaexplorer-api:14.8.0", "eaexplorer/api:14.8.0"] in ran
    assert not any(c[:2] == ["docker", "pull"] and "web" in c[-1] for c in ran), "one already here was pulled again"


def test_a_pull_that_fails_says_which_and_why(monkeypatch):
    from eaxcli import images
    monkeypatch.setattr(images, "registry", lambda: "ghcr.io/x/eaexplorer-")
    monkeypatch.setattr(images, "say", lambda *a, **k: None)
    failed = images.pull("14.8.0", ["api"], lambda cmd: (1, "denied: not found") if cmd[1] == "pull" else (0, ""))
    assert failed == ["ghcr.io/x/eaexplorer-api:14.8.0: denied: not found"]
