# Deploying EA Explorer {{VERSION}}

> **Giving eax a command.** eax runs in its own container. From EA Explorer's folder, log into it first:
> `./eax shell` (the prompt says `eax:`; `exit` leaves), then type the commands below, as `eax <command>`.
> One command without logging in: `./eax <command>`. On Windows, eax's container does not run yet: in PowerShell in
> the folder, `.\eax.cmd <command>` instead.

The deploy page (https://gauravvermaea.github.io/EA-Explorer-Deploy/) writes a script for your case. This guide says
what the script does, so you can also do it by hand.

## What a machine needs

| | Laptop | Server |
|---|---|---|
| Docker with Compose (`docker compose version`) | Docker Desktop (Windows, macOS) or Docker Engine (Linux) | Docker Engine; your user in the `docker` group |
| Memory | 8 GB or more | 16 GB or more |
| Disk | 20 GB free | 50 GB or more (data and backups) |
| Ports | 80 and 443 free (or others, set in the settings) | 443 (and 80 to redirect) |
| Internet, the first time | the images from GitHub's registry; eax's Python (or use `./eax`, the container) | the same |

## By hand, on this machine

```bash
git clone {{DEPLOY_REPO}}.git ea-explorer && cd ea-explorer
./eax shell                # log into eax's container (this machine needs only Docker); the prompt says eax:
eax init laptop            # or server: the settings, every password made strong and random
eax images pull            # this release's images, from {{REGISTRY}}<image>
eax up --wait-all          # start, and wait until everything answers
eax logins --admins        # the admin and break-glass passwords, on the screen only
exit                       # out of the container; EA Explorer keeps running
```

Windows (PowerShell, Docker Desktop): eax's container does not run on Windows yet, so the same commands as
`.\eax.cmd init laptop`, `.\eax.cmd images pull` and so on, in the folder.

## The settings

`work/eaexplorer.env` holds every setting and every password (readable by its owner only; never commit it, never
send it). The ones a deployment usually changes:

| Setting | What |
|---|---|
| `EAX_HOSTNAME` | the address people use (a server) |
| `EAX_HTTP_PORT`, `EAX_HTTPS_PORT` | the front door's ports |
| `EAX_DATA_ROOT` | one folder for every data folder (a mount point) |
| `EAX_BACKUP_DIR` | where backups go: a local disk, a network share or a cloud file share mounted on the machine |
| `EAX_IMPORT_DIR`, `EAX_EXPORT_DIR`, `EAX_PACKS_DIR` | the import, export and extra packs folders |
| An existing or managed PostgreSQL (AWS RDS, Azure Database for PostgreSQL) | your DBA runs `deploy/external-db/prepare.sql` once (`eax setup external-db --dba` shows the command), then `eax setup external-db --host <server> [--port 5432]` tests it and saves it; [backups-and-dr.md](backups-and-dr.md) says what changes for backups |
| `EAX_IMAGES_REGISTRY` | where the images come from (`{{REGISTRY}}` by default; Docker Hub later) |

After a change: `eax restart`.

## The TOGAF templates (optional, once)

The Open Group's TOGAF template deliverables are not part of EA Explorer: their licence does not allow them to be
shared, so each organisation loads its own copy.

1. Download *The TOGAF Standard, 10th Edition: Template Deliverables* (publication I094):
   <https://publications.opengroup.org/i094>
2. Sign in as a Super Admin, open **Administration > Project library** and press **Upload the TOGAF zip**. Choose the
   zip exactly as you downloaded it; each template is stored unchanged.

Never commit the files or put them in a shared folder. EA Explorer's own templates are ready without them.

## Upgrading to the next release

One release at a time, from 14.8.0 on: three releases behind is three upgrades (D982). The deploy page's **Upgrade**
tile writes the command for you and names the next release; or, in EA Explorer's folder (Linux and macOS: in eax's
container, `./eax shell` first; Windows: `.\eax.cmd`):

```bash
eax upgrade --from {{VERSION}} --dr-test smoke --test smoke
```

It checks the version you give against what the installation reports, then: the DR check (a backup, a DR copy restored
beside the installation and tested, the installation started again), the upgrade to the next published release (its
own backup, the maintenance page, the release's files from this repository at its tag, its images pulled, its database
scripts), and the test you chose on the upgraded installation. If the upgrade fails it asks: roll back or leave it. If
the test after it fails, the upgrade stays and the findings are reported. `--dr-test full` or `--test full` for the
full test (hours). Don't `git pull` this repository by hand to update: the upgrade moves it to the release's tag.

## When something fails

`eax status` (what runs), `eax diag` (one file with everything a person helping you needs, passwords masked),
`eax logs <service>`. Problems: {{CODE_REPO}}/issues
