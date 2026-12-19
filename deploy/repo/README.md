> **Managed installation and services:** EA Explorer installed on your servers or your cloud, or hosted for you, and looked after.
> **[Contact for Managed Service and Hosting options](https://www.linkedin.com/in/gaurav-verma-2b8b141b/)**

# EA Explorer: deploy it

**EA Explorer {{VERSION}}** is an open-source enterprise architecture repository: models, projects, documents,
reports and an AI assistant (MCP), in Docker. This repository holds **only how to run it**: no source code. Everything
here is made from the code repository's release, and the images are published from there.

| | |
|---|---|
| **Run it** (you are here) | {{DEPLOY_REPO}} |
| **The deploy page**: answer a few questions, get your own script (this repository's website, [index.html](index.html)) | https://gauravvermaea.github.io/EA-Explorer-Deploy/ |
| **The setup guides**: every job step by step, your values filled into each command (a laptop, a server, backups, restores, DR, upgrades, moving, security, a forgotten password or certificate, your own database, certificates, Jenkins, database checks); on the deploy page's Setup guides tile, in [guides/setup/](guides/setup/), and the same page inside EA Explorer (System admin > Tools > Setup) | https://gauravvermaea.github.io/EA-Explorer-Deploy/ |
| **Common commands**: every eax command with examples, and the recipes for a DR copy, DNS and certificates, one PDF | https://github.com/gauravvermaea/EA-Explorer/blob/main/COMMON-COMMANDS.pdf |
| **The code**: source, issues, contributing, the full documentation | {{CODE_REPO}} |
| **The website**: how to use it, the books, every guide | https://gauravvermaea.github.io/EA-Explorer/ |
| **The install and operations guides**, with chapters on deploying from this repository, the cloud, backups, DR and upgrades: linked here, kept in one place (D1068) | https://gauravvermaea.github.io/EA-Explorer/{{VERSION}}/printed-guides/index.html |
| **The images** | GitHub's registry: `{{REGISTRY}}<image>:{{VERSION}}` ([which images, and what we changed](guides/images.md)) |

**Just trying it on this computer?** Download the basic install and run it, no questions:
[for Windows](https://gauravvermaea.github.io/EA-Explorer-Deploy/downloads/ea-explorer-basic.cmd) (double-click it) or
[for Linux or macOS](https://gauravvermaea.github.io/EA-Explorer-Deploy/downloads/ea-explorer-basic.sh) (`bash ea-explorer-basic.sh`).
It installs Docker if it is missing, starts EA Explorer at https://localhost, shows the passwords and opens your browser.

## Three ways to deploy

1. **The deploy page** (most people): it asks where (this machine, or a remote server over SSH), from
   where, the operating system, mount points, the database (in the containers, or an existing or managed PostgreSQL)
   and what to switch on, then writes a script for your case. Tabs for testing, backups, DR and restoring do the same.
2. **This machine, straight away** (Linux or macOS):

   ```bash
   git clone {{DEPLOY_REPO}}.git ea-explorer && cd ea-explorer
   ./install.sh laptop          # or: ./install.sh server
   ```
   Windows (Docker Desktop, PowerShell): `.\eax.cmd init laptop`, then `.\eax.cmd images pull`, then
   `.\eax.cmd up --wait-all` ([guides/deploy.md](guides/deploy.md)).
3. **Plain Docker Compose**, for advanced users: the folders in [compose/](compose/), one for each way of running it.
4. **AWS or Azure as native containers** (ECS on Fargate, Azure Container Apps; no servers): `./eax-cloud deploy --cloud aws
   --domain eaexplorer.example.com` from this computer with Terraform and the cloud's command line, or the deploy page's
   AWS and Azure tile ([guides/cloud.md](guides/cloud.md)).

## After it is up

eax runs in its own container. Log into it from EA Explorer's folder: `./eax shell` (the prompt says `eax:`; `exit`
leaves), then the commands below. Windows: `.\eax.cmd <command>` in PowerShell, as eax's container does not run there yet.

| | |
|---|---|
| The admin passwords | `eax logins --admins` (Super Admin, Keycloak, break-glass, Jenkins); every login: `eax logins` |
| Test it | `eax test smoke` (minutes), `eax test full` (everything, with backups and DR; hours) |
| Test it from anywhere, over its address | `eax test smoke --url https://<its address>` (or `full`); in the cloud `./eax-cloud test --cloud aws` |
| Jenkins (to run everything from a browser) | `eax jenkins up` ([guides/jenkins.md](guides/jenkins.md)) |
| Backups, DR, restores | [guides/backups-and-dr.md](guides/backups-and-dr.md) |
| Upgrade to the next release | `eax upgrade --from <your version>`: the DR check, the upgrade, a test after; one release at a time from 14.8.0 (or the deploy page's Upgrade tile; [guides/deploy.md](guides/deploy.md#upgrading-to-the-next-release)) |
| Every command | `eax help` |
| How to use EA Explorer, the books and every guide | the website: https://gauravvermaea.github.io/EA-Explorer/ |
| Log into eax's container (Linux, macOS) | `./eax shell`; one command without logging in: `./eax <command>` |

**The TOGAF templates** are loaded by each organisation from its own copy: download them from
<https://publications.opengroup.org/i094>, then **Administration > Project library > Upload the TOGAF zip**
([guides/deploy.md](guides/deploy.md#the-togaf-templates-optional-once)).

## The latest release

[releases/LATEST.md](releases/LATEST.md). Every release: {{CODE_REPO}}/tree/main/releases

## Licence

AGPL-3.0, as the code. Problems and ideas: {{CODE_REPO}}/issues
