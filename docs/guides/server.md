# A server

EA Explorer for a team, on a Linux server with Docker.

On screen: System Admin > Tools > Setup > Setup guides > A server (the deploy page, the same as the deploy repository's: https://gauravvermaea.github.io/EA-Explorer-Deploy/), where you fill in your values and get every command ready to copy. On the machine: `eax setup server` with `--set KEY=VALUE` for each value. In Jenkins: the `setup` pipeline with `server`.

## Your values

| Value | What it is | For example |
|---|---|---|
| `<HOSTNAME>` | The name people open EA Explorer at | `ea.example.org` |
| `<CERT_FILE>` | The certificate file (PEM) | `C:/certs/ea.crt` |
| `<KEY_FILE>` | Its private key file (PEM, no password) | `C:/certs/ea.key` |

## Steps

### 1. Docker runs

Docker Engine and the compose plugin on the server.

Windows (PowerShell):

```
.\eax check
```

Linux or macOS:

```
./eax.sh check
```

### 2. The config file

Server mode: strong passwords made; certificates chosen by default; the name people open (`<HOSTNAME>`), with DNS records for it, reports.`<HOSTNAME>` and docs.`<HOSTNAME>`.

Windows (PowerShell):

```
.\eax init server --certificate --hostname <HOSTNAME>
```

Linux or macOS:

```
./eax.sh init server --certificate --hostname <HOSTNAME>
```

### 3. The organisation's certificate

Covering `<HOSTNAME>`, reports.`<HOSTNAME>` and docs.`<HOSTNAME>`, from files on this machine: checked, then used at once (or upload it on System Admin > Secrets after the start; guide: certificates).

Windows (PowerShell):

```
.\eax certs front install --cert <CERT_FILE> --key <KEY_FILE>
```

Linux or macOS:

```
./eax.sh certs front install --cert <CERT_FILE> --key <KEY_FILE>
```

### 4. Start

The core, then the rest.

Windows (PowerShell):

```
.\eax up --wait-all
```

Linux or macOS:

```
./eax.sh up --wait-all
```

### 5. Backups

The nightly backup and where it goes (guide: backups).

Windows (PowerShell):

```
.\eax backups
```

Linux or macOS:

```
./eax.sh backups
```

### 6. Who may reach the backups

On Linux the backup, import and export folders belong to EA Explorer's API and one group, **eax-operators**, and nobody
else (mode 2770; D1371, D1372). The people in that group may read, copy and replace the backups by hand; every other
account on the computer may not. People signed in to EA Explorer in the browser never reach these folders: they use
System Admin > Backups, and the API does the work.

Set it up once, at the server's terminal, before the first `./eax.sh init` or `up` (D1373):

```
cd ~/EA-Explorer
./eax.sh setup-groups
```

It asks for your sudo password, makes the group, puts you in it and sets EA Explorer's folders right. You do not need
to log in again. From then on `./eax.sh up`, `restart` and the clean restarts never ask for a password, so they run in
the background (`nohup` too). Until setup-groups has been run they stop at once and say to run it. Run it again if a
start ever says a folder is not yours.

To let someone else operate EA Explorer here (an IT administrator, a colleague who takes the backups off the computer):

```
sudo usermod -aG eax-operators <their user>
```

They log in again. `./eax.sh up` says at its end who is in the group. Another group (a share's, or an SFTP account's for
the imports): EAX_SHARED_GID=<its number> in work/eaexplorer.env, then `./eax.sh up`. EAX_OPERATORS_GROUP names a group
of another name. On Windows and macOS, Docker Desktop does not keep these owners: nothing to do.

### 7. Check it

The full test, once.

Windows (PowerShell):

```
.\eax test full
```

Linux or macOS:

```
./eax.sh test full
```
