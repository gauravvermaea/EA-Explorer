"""D1163 (owner, 12 Dec 2026, 09:45-09:46: "give me detailed steps of what all is needed 1. Mapping host names to A or
C-Name 2. commands 3. And ceritificate commands", "put this in a new pdf for configure the DNS guide or something",
"including for dr host name", "We will test this by etc file ... we will generate our own certs"): the setup guide
"Host names, DNS and DR", made like every other (docs/guides/dns.md, the Setup page, eax setup dns, Jenkins, the
printed guides)."""

from __future__ import annotations

from pathlib import Path

from eaxcli import setup as S

REPO = Path(__file__).resolve().parents[3]


def _said() -> str:
    return " ".join(s[1] for s in S.BY_ID["dns"]["steps"])


def test_the_dns_guide_is_one_of_the_guides_with_its_written_copy():
    g = next(x for x in S.listing() if x["id"] == "dns")
    assert g["title"] == "Host names, DNS and DR" and g["doc"] == "docs/guides/dns.md"
    assert (REPO / "docs/guides/dns.md").read_text(encoding="utf-8") == S.markdown("dns")
    assert "[Host names, DNS and DR](dns.md)" in (REPO / "docs/guides/README.md").read_text(encoding="utf-8")


def test_it_covers_the_records_the_hosts_file_the_certificates_and_the_dr_name():
    said = _said()
    for words in ("an A record for <HOSTNAME>", "CNAME", "reports.<HOSTNAME>", "docs.<HOSTNAME>", "hosts file",
                  r"C:\Windows\System32\drivers\etc\hosts", "ipconfig /flushdns", "nslookup <HOSTNAME>",
                  "-addext \"subjectAltName=DNS:<HOSTNAME>,DNS:reports.<HOSTNAME>,DNS:docs.<HOSTNAME>\"",
                  "openssl req -x509", "-extfile san.txt", "Import-Certificate -FilePath ca.crt",
                  "<DR_HOSTNAME>", "<DR_IP>", "Switching to DR and back"):
        assert words in said, words
    commands = [s[2] for s in S.BY_ID["dns"]["steps"] if s[2]]
    assert commands == ["hostname set <HOSTNAME>", "restart", "hostname",
                        "certs front install --cert <CERT_FILE> --key <KEY_FILE> --chain <CHAIN_FILE>", "certs front"]


def test_its_examples_are_documentation_addresses_only():
    assert S.PARAMS["IP"][1].startswith("203.0.113.") and S.PARAMS["DR_IP"][1].startswith("198.51.100.")
    assert S.PARAMS["DR_HOSTNAME"][1].endswith(".example.org")


def test_a_command_written_as_code_keeps_its_values_as_typed():
    out = S._marked("Open <HOSTNAME>: `ping <HOSTNAME>` answers from <IP>.")
    assert out == "Open `<HOSTNAME>`: `ping <HOSTNAME>` answers from `<IP>`."


def test_the_values_fill_the_code_too():
    filled = S.fill("`nslookup docs.<HOSTNAME>` answers <IP>", {"HOSTNAME": "ea-explorer.test", "IP": "127.0.0.1"})
    assert filled == "`nslookup docs.ea-explorer.test` answers 127.0.0.1"


def test_the_deploy_page_links_it_from_advanced_install_and_disaster_recovery():
    page = (REPO / "services/web/public/deploy/deploy.js").read_text(encoding="utf-8")
    for tile in ("advanced", "dr"):
        line = next(x for x in page.splitlines() if x.lstrip().startswith(f'{{ id: "{tile}", guides: ['))
        assert '"dns"' in line, tile
