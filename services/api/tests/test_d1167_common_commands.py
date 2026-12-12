"""D1167 (owner, 12 Dec 2026, 19:08: "in the root directory of deploy and core app put these as a link common commands
and point it to a md file with this informaton"): COMMON-COMMANDS.md at the top of this repository and of the deploy
repository (deploy/repo/, copied there by tools/deploy_repo.py), each linked from its README."""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
CODE = REPO / "COMMON-COMMANDS.md"
DEPLOY = REPO / "deploy" / "repo" / "COMMON-COMMANDS.md"


def test_both_readmes_link_their_common_commands():
    assert "[COMMON-COMMANDS.md](COMMON-COMMANDS.md)" in (REPO / "README.md").read_text(encoding="utf-8")
    assert "[COMMON-COMMANDS.md](COMMON-COMMANDS.md)" in (REPO / "deploy/repo/README.md").read_text(encoding="utf-8")


def test_they_hold_what_the_owner_asked_for():
    for page in (CODE, DEPLOY):
        text = page.read_text(encoding="utf-8")
        for words in (".\\eax maintenance status", ".\\eax maintenance clear", "clean-restart-full-test", ".\\eax restart",
                      ".\\eax up --wait-all", "-ThenBack", ".\\eax hostname set dr.localhost", "reports.ea-explorer.com",
                      "docs.ea-explorer.com", ".\\eax hostname set ea-explorer.com", "Let's Encrypt",
                      "subjectAltName=DNS:ea-explorer.com", ".\\eax certs front install", ".\\eax certs front show",
                      "127.0.0.1 ea-explorer.test", "127.0.0.1 dr.ea-explorer.test", "Import-Certificate",
                      ".\\eax hostname set dr.ea-explorer.test"):
            assert words in text, (page.name, words)
        assert "**Deletes everything**" in text                     # clean-restart's warning
        assert "gaura" not in text                                  # no one's own folders in a public page


def test_each_links_the_dns_guide_where_it_lives():
    assert "(docs/guides/dns.md)" in CODE.read_text(encoding="utf-8") and (REPO / "docs/guides/dns.md").is_file()
    assert "(guides/setup/dns.md)" in DEPLOY.read_text(encoding="utf-8")   # setup_guide_files() puts it there
    assert "{{" not in DEPLOY.read_text(encoding="utf-8")
