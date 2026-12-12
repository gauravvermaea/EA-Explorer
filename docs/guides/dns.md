# Host names, DNS and DR

The name people open EA Explorer at, its DNS records or a hosts file to try it, the certificate for it (your organisation's or your own for a test), and the DR site's name.

On screen: System Admin > Tools > Setup > Setup guides > Host names, DNS and DR (the deploy page, the same as the deploy repository's: https://gauravvermaea.github.io/EA-Explorer-Deploy/), where you fill in your values and get every command ready to copy. On the machine: `eax setup dns` with `--set KEY=VALUE` for each value. In Jenkins: the `setup` pipeline with `dns`.

## Your values

| Value | What it is | For example |
|---|---|---|
| `<HOSTNAME>` | The name people open EA Explorer at | `ea.example.org` |
| `<IP>` | The address of the machine EA Explorer runs on | `203.0.113.10` |
| `<CERT_FILE>` | The certificate file (PEM) | `C:/certs/ea.crt` |
| `<KEY_FILE>` | Its private key file (PEM, no password) | `C:/certs/ea.key` |
| `<CHAIN_FILE>` | The chain file (the issuers' certificates) (may be left out) | `C:/certs/chain.crt` |
| `<DR_IP>` | The DR site's address | `198.51.100.20` |
| `<DR_HOSTNAME>` | A name of the DR site's own, to try it before it takes over | `dr.ea.example.org` |

## Steps

### 1. The names

People open `<HOSTNAME>`; Reports is at reports.`<HOSTNAME>` and Documents at docs.`<HOSTNAME>`, so all three need to reach this machine (`<IP>`) and all three go on the certificate. A server's name has dots in it (localhost is for a laptop only): with localhost, signing in sends people's browsers to their own computer. For a test, a name ending in .test is never a real one (for example ea-explorer.test).

### 2. DNS records

At your DNS provider: an A record for `<HOSTNAME>` pointing at `<IP>`; reports.`<HOSTNAME>` and docs.`<HOSTNAME>` as CNAME records pointing at `<HOSTNAME>` (or A records pointing at `<IP>`). A name with nothing in front (example.org) can only have an A record. A short TTL (300 seconds) moves people quickly when the DR site takes over. Check from any computer: `nslookup <HOSTNAME>`, `nslookup reports.<HOSTNAME>` and `nslookup docs.<HOSTNAME>` each answer `<IP>`.

### 3. Or a hosts file, to try it first

No DNS needed: on each computer that opens EA Explorer, one line in its hosts file, `<IP> <HOSTNAME> reports.<HOSTNAME> docs.<HOSTNAME>` (127.0.0.1 on the machine EA Explorer runs on). Windows: Notepad run as administrator, C:\Windows\System32\drivers\etc\hosts, then `ipconfig /flushdns`. Linux and macOS: /etc/hosts, with sudo. `ping <HOSTNAME>` answers from `<IP>`. Take the line out once DNS has the records.

### 4. The firewall

443 (HTTPS) open to the people who use it, and 80 (it only sends them on to HTTPS); everything else closed, Jenkins' 8088 too.

### 5. The name in EA Explorer

Written to the config file as EAX_HOSTNAME (a dated copy of the file first).

Windows (PowerShell):

```
.\eax hostname set <HOSTNAME>
```

Linux or macOS:

```
./eax.sh hostname set <HOSTNAME>
```

### 6. Restart

The name is used from the restart: sign-in, the links to Reports and Documents, the front door.

Windows (PowerShell):

```
.\eax restart
```

Linux or macOS:

```
./eax.sh restart
```

### 7. Its addresses

The three addresses people open.

Windows (PowerShell):

```
.\eax hostname
```

Linux or macOS:

```
./eax.sh hostname
```

### 8. A certificate: your organisation's

Make the private key and the request on this machine (OpenSSL comes with Git for Windows), send only the request (ea.csr) to your organisation or a certificate provider, and keep ea.key to yourself: `openssl req -new -newkey rsa:2048 -nodes -keyout ea.key -out ea.csr -subj "/CN=<HOSTNAME>" -addext "subjectAltName=DNS:<HOSTNAME>,DNS:reports.<HOSTNAME>,DNS:docs.<HOSTNAME>"`. You get back the certificate and the chain (the issuers' certificates). The Real certificates guide says more.

### 9. Or your own, for a test

A test authority of your own, then a certificate for the three names signed by it; in PowerShell, in a folder of its own: `openssl req -x509 -newkey rsa:2048 -nodes -days 825 -keyout ca.key -out ca.crt -subj "/CN=EA Explorer test authority"`, then `openssl req -new -newkey rsa:2048 -nodes -keyout ea.key -out ea.csr -subj "/CN=<HOSTNAME>"`, then `Set-Content san.txt "subjectAltName=DNS:<HOSTNAME>,DNS:reports.<HOSTNAME>,DNS:docs.<HOSTNAME>"` and `Add-Content san.txt "extendedKeyUsage=serverAuth"`, then `openssl x509 -req -in ea.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 397 -extfile san.txt -out ea.crt`. The certificate is ea.crt, its key ea.key, the chain ca.crt. Each computer that opens it trusts the authority once: `Import-Certificate -FilePath ca.crt -CertStoreLocation Cert:\CurrentUser\Root` (Windows asks you to confirm; Firefox has its own list: Settings > Certificates > Import). ca.key signs anything for those computers: keep it safe and delete it when the test is over.

### 10. Put it in

Checked against the name first, then used at once: no restart, nobody signed out, the one before kept. Or upload it on System Admin > Secrets > Front door certificate.

Windows (PowerShell):

```
.\eax certs front install --cert <CERT_FILE> --key <KEY_FILE> --chain <CHAIN_FILE>
```

Linux or macOS:

```
./eax.sh certs front install --cert <CERT_FILE> --key <KEY_FILE> --chain <CHAIN_FILE>
```

### 11. Check it

The names it covers (all three), who issued it and until when. certs front undo puts the one before back.

Windows (PowerShell):

```
.\eax certs front
```

Linux or macOS:

```
./eax.sh certs front
```

### 12. Open it

From another computer: https://`<HOSTNAME>` opens with no warning; signing in stays on `<HOSTNAME>`; Reports and Documents open from the menu on reports.`<HOSTNAME>` and docs.`<HOSTNAME>`.

### 13. The DR site: the same name

On the DR site (`<DR_IP>`), the same name and the same certificate: there, eax hostname set `<HOSTNAME>`, eax restart and the certificate put in as above. Nothing in DNS points at it until it takes over, so people never reach it by mistake.

### 14. Trying the DR site under a name of its own

To open the DR site before it takes over: `<DR_HOSTNAME>`, reports.`<DR_HOSTNAME>` and docs.`<DR_HOSTNAME>` pointing at `<DR_IP>` (DNS records, or a hosts file line as above), a certificate covering those three, and on the DR site eax hostname set `<DR_HOSTNAME>`, then eax restart. Before it takes over, give it the real name back: eax hostname set `<HOSTNAME>`, eax restart, and the real name's certificate.

### 15. Taking over

Point `<HOSTNAME>` at the DR site: its A record changed to `<DR_IP>` (reports and docs follow, being CNAMEs), or with hosts files the address in the line changed on each computer. People's bookmarks keep working; they sign in again. The rest (stopping the pairing, the checks): the Switching to DR and back guide.

### 16. Back to the primary

The A record back to `<IP>` once the primary has everything again (Switching to DR and back).
