# Common commands

The commands used most often, ready to copy. Run them in PowerShell from your EA Explorer folder (on Linux and macOS,
`./eax` instead of `.\eax`). In the examples, `C:\EA-Explorer` is that folder and `ea-explorer.com` your site's name:
use your own. Every step in detail: the setup guides (`docs/guides/` here, `guides/setup/` in the deploy repository, or
System admin > Tools > Setup), above all [Host names, DNS and DR](docs/guides/dns.md).

## The maintenance page: its status, and clearing it

```powershell
.\eax maintenance status
.\eax maintenance clear
```

`clear` takes away the maintenance page, a restore marked as under way and the pause on background jobs. It refuses
while a backup or restore is running. While `eax up` runs on an installation that is already running, the page is shown
on purpose and goes by itself when it ends.

## Restart and test

| Command | What it does |
|---|---|
| `.\eax up --wait-all` | Starts EA Explorer, or builds and starts it again with the latest code. Keeps the data. |
| `.\eax restart` | Restarts what is running. Keeps the data. |
| `.\eax clean-restart` | **Deletes everything** (data, settings, passwords), then installs afresh. Does not ask. |
| `.\eax clean-restart-full-test` | **Deletes everything**, installs afresh, waits until it is up, then runs the full test. Does not ask. |

To stop without deleting anything: `.\eax stop`.

## A DR copy, made but not left running

```powershell
.\dr\eax-drill.ps1 -Install C:\EA-Explorer -Dr C:\EA-DR\site1 -Temp C:\EA-DR\temp -ThenBack
```

It backs up this installation, builds the copy in `C:\EA-DR\site1` from that backup, checks people can sign in to it,
then stops the copy (kept) and starts this installation again. The copy starts for a short while: that is how it is
checked. A copy that never starts: `.\eax dr-pack <folder>`.

## A name of its own for the DR site

In the DR copy's folder:

```powershell
cd C:\EA-DR\site1
.\eax hostname set dr.localhost
.\eax restart
```

A name is `localhost` or has dots in it (`localhost-dr` is refused). Browsers send every `*.localhost` name to this
computer.

## Pointing a domain at EA Explorer (DNS)

For a site called `ea-explorer.com` on a server at, say, 203.0.113.10, at your DNS provider:

| Name | Record | Points to |
|---|---|---|
| `ea-explorer.com` | A | `203.0.113.10` |
| `reports.ea-explorer.com` | CNAME (or A) | `ea-explorer.com` (or `203.0.113.10`) |
| `docs.ea-explorer.com` | CNAME (or A) | `ea-explorer.com` (or `203.0.113.10`) |

Then, on the server:

```powershell
.\eax hostname set ea-explorer.com
.\eax restart
.\eax hostname
```

Open 443 (and 80, which only sends people on to HTTPS) on the server's firewall.

## Certificates: from a provider

One certificate listing `ea-explorer.com`, `reports.ea-explorer.com` and `docs.ea-explorer.com` (or a wildcard
`*.ea-explorer.com` plus `ea-explorer.com`), from your organisation or a provider; a free one such as Let's Encrypt
will do. The key and the request to send them (OpenSSL comes with Git for Windows); send only `ea.csr`, keep `ea.key`:

```powershell
openssl req -new -newkey rsa:2048 -nodes -keyout ea.key -out ea.csr -subj "/CN=ea-explorer.com" -addext "subjectAltName=DNS:ea-explorer.com,DNS:reports.ea-explorer.com,DNS:docs.ea-explorer.com"
```

Put in what comes back, and check it:

```powershell
cd C:\EA-Explorer
.\eax certs front install --cert ea.crt --key ea.key --chain chain.pem
.\eax certs front show
```

`.\eax certs front undo` puts the one before back.

## Testing on one computer: a hosts file and your own certificates

**The hosts file.** Notepad as administrator, `C:\Windows\System32\drivers\etc\hosts`, these two lines, then
`ipconfig /flushdns`:

```text
127.0.0.1 ea-explorer.test reports.ea-explorer.test docs.ea-explorer.test
127.0.0.1 dr.ea-explorer.test reports.dr.ea-explorer.test docs.dr.ea-explorer.test
```

**Your own test authority, and one certificate for all six names:**

```powershell
mkdir C:\EA-Certs-Test; cd C:\EA-Certs-Test
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -keyout ca.key -out ca.crt -subj "/CN=EA Explorer test authority"
openssl req -new -newkey rsa:2048 -nodes -keyout ea.key -out ea.csr -subj "/CN=ea-explorer.test"
Set-Content san.txt "subjectAltName=DNS:ea-explorer.test,DNS:reports.ea-explorer.test,DNS:docs.ea-explorer.test,DNS:dr.ea-explorer.test,DNS:reports.dr.ea-explorer.test,DNS:docs.dr.ea-explorer.test"
Add-Content san.txt "extendedKeyUsage=serverAuth"
openssl x509 -req -in ea.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 397 -extfile san.txt -out ea.crt
Import-Certificate -FilePath ca.crt -CertStoreLocation Cert:\CurrentUser\Root
```

Windows asks you to confirm the last line. Delete `ca.key` when the test is over: it can make certificates this
computer trusts.

**This installation on the test name, with the certificate:**

```powershell
cd C:\EA-Explorer
.\eax hostname set ea-explorer.test
.\eax restart
.\eax certs front install --cert C:\EA-Certs-Test\ea.crt --key C:\EA-Certs-Test\ea.key --chain C:\EA-Certs-Test\ca.crt
.\eax certs front show
```

Open https://ea-explorer.test.

**The DR copy on its own test name**, after the drill above. Both use the same ports, so this installation is stopped
first:

```powershell
cd C:\EA-Explorer
.\eax stop
cd C:\EA-DR\site1
.\eax hostname set dr.ea-explorer.test
.\eax up --wait-all
.\eax certs front install --cert C:\EA-Certs-Test\ea.crt --key C:\EA-Certs-Test\ea.key --chain C:\EA-Certs-Test\ca.crt
```

Open https://dr.ea-explorer.test. When you are done, take the two lines out of the hosts file.
