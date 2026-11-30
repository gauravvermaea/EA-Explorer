"""D1021 (owner, 30 Nov 2026, 17:19): the sample backup schedules start off ("Switch them off"), and eax dev check makes
the estate diagrams and the website again first ("Yes, make them in dev check")."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eaxcli import dev_cli  # noqa: E402


def test_dev_check_makes_the_website_and_the_estate_diagrams_first():
    steps = dev_cli.makers("py", local_yaml=True)
    assert [t for t, _c, _w in steps] == ["estate diagrams", "website", "deploy page"]
    assert steps[0][1] == ["py", "tools/build_estate_diagrams.py"] and steps[1][1] == ["py", "tools/build_website.py"]
    assert steps[2][1] == ["py", "tools/deploy_repo.py", "--web"]                  # D1028


def test_without_pyyaml_the_estate_diagrams_are_made_in_the_test_runner():
    steps = dev_cli.makers("py", local_yaml=False, compose_args=lambda a: ["docker", "compose", *a])
    title, cmd, _ = steps[0]
    assert title == "estate diagrams" and cmd[:2] == ["docker", "compose"] and "../../tools/build_estate_diagrams.py" in cmd
    assert "testrunner" in cmd and "--rm" in cmd


def test_with_neither_only_the_website_is_made():
    assert [t for t, _c, _w in dev_cli.makers("py", local_yaml=False)] == ["website", "deploy page"]
