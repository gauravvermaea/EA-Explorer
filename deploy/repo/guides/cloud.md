# EA Explorer on AWS and Azure (native containers)

Release 14.10 (D991, D993, D995). EA Explorer runs in the cloud's own container service, with no server to look after:

| | AWS | Azure |
|---|---|---|
| The containers | ECS on Fargate (services and one-off tasks) | Azure Container Apps (apps and jobs) |
| The database | RDS for PostgreSQL 17 | Azure Database for PostgreSQL, flexible server 17 |
| The files | EFS (encrypted) | Azure Files (one share) |
| Passwords and keys | Secrets Manager | Key Vault |
| Your domain | Application Load Balancer, ACM certificate | the front door app's ingress, Azure's managed certificate |
| Logs | CloudWatch Logs | Log Analytics |
| The cloud's backups | AWS Backup: the database and the files, daily | the database's own backups; Azure Backup for the share, daily |

The containers are the same ones a laptop or a server runs, from the same images (GitHub's registry): the cloud's
description of them, `cloud/services.json`, is made from EA Explorer's `docker-compose.yml` by `tools/cloud_spec.py`,
and nothing of EA Explorer itself is changed for the cloud. One Terraform set for each cloud, driven by the same
description, lives in `cloud/terraform/aws` and `cloud/terraform/azure`; you never run Terraform by hand: `eax-cloud`
does, step by step.

**Not yet tested in a real account.** Release 14.10 is built; it is tested on real AWS and Azure accounts as R14.10.8.
Until then treat a deployment as a trial, in an account of its own.

## What you need on this computer

- Terraform 1.6 or later (`terraform version`).
- The cloud's command line, signed in: AWS CLI v2 (`aws configure` or `aws sso login`; `aws sts get-caller-identity`
  shows who you are), or Azure CLI 2.60 or later with the containerapp extension (`az login`,
  `az extension add --name containerapp`).
- git, and Python 3.10 or later (Windows: `.\eaxpy.ps1 help` once fetches its own into `work\tools`).
- A domain of yours where you can add DNS records.
- Rights to create, in AWS: VPC and its parts, ECS, RDS, EFS, Secrets Manager, ELB, ACM, CloudWatch Logs, Cloud Map,
  AWS Backup and IAM roles; in Azure: a resource group and everything in it (Contributor on the subscription, and the
  right to set Key Vault access policies).
- Our images public in GitHub's registry (the release's Publish images, then each package made public).

`./eax-cloud check --cloud aws` (or `azure`) checks the tools and the sign-in and changes nothing.

## Deploy

```bash
./eax-cloud deploy --cloud aws --domain eaexplorer.example.com --region eu-west-1
.\eax-cloud.ps1 deploy --cloud azure --domain eaexplorer.example.com --region southafricanorth   # Windows
```

Options: `--size small|medium|large` (each container's CPU and memory), `--version` (the release; default this deploy
repository's), `--no-jenkins`. The deploy page's **AWS and Azure** tile writes the same command for you.

What it does:

1. Terraform shows what it will make; you type YES. It makes the network, the database, the file share, the secret
   store (every password and key made there, letters and digits, 32 long) and the containers, not started yet.
2. The one-off jobs, in order: **loader** (this release's files from the deploy repository at its tag onto the share:
   the proxy's cloud template, the start scripts, Superset's files, the library), **dbprepare** (once: the logins and
   databases of `deploy/external-db/prepare.sql`, as for your own PostgreSQL, D750), **setup** (the certificate the
   front door starts with, Keycloak's realm, Superset's bundles, the allow lists).
3. The containers started, then **reports-init**.
4. Your domain: the DNS records it needs are printed (`./eax-cloud dns` prints them again):
   - AWS: a CNAME for each of `<domain>`, `reports.<domain>`, `docs.<domain>`, `jenkins.<domain>` to the load
     balancer, and the CNAMEs that prove the domain is yours for ACM's certificate;
   - Azure: a CNAME for each to the front door's (or Jenkins') app, and a TXT `asuid.<name>` for each.
   Add them, wait until they resolve, and run the same `deploy` again: it carries on, makes the certificate and the
   https listener (AWS) or binds each name with Azure's managed certificate, waits for EA Explorer to answer and runs
   the smoke test.
5. The first Super Admin's password, on screen only: `./eax-cloud secret --cloud aws show EAX_FIRST_ADMIN_PASSWORD`.

Running `deploy` again later brings the installation in line with `work/cloud/<cloud>/settings.env` (your own settings,
no password in it) and the options you give; it never changes the release (that is `upgrade`).

## How it fits together

- **The front door** (nginx, as on a server) sits behind the cloud's load balancer, which holds your domain's
  certificate and sends https traffic to the front door's plain listener on 8080 (the cloud copy of its template,
  `cloud/proxy/templates`, made by `tools/deploy_repo.py`: the cloud's DNS server instead of Docker's, each container's
  address a setting, a listener on 8080 beside each https one). The maintenance page works as on a server.
- **Names**: every container finds the others by its compose name. AWS: a private DNS namespace `eax.internal` and the
  network's search domain, so `api:8000` and `api.eax.internal:8000` both work. Azure: each app at its name and port
  inside the environment; a port belongs to one app there, so Keycloak is at 8180, draw.io at 8280 and Documents at
  8300 (eax-cloud writes those addresses into the settings that name them; the containers listen as before).
- **The database** is reached at `db:5432` through the same relay as `EAX_COMPOSE_EXTRA=external-db`: every service,
  backup and restore sees what it sees on a server with its own PostgreSQL.
- **Passwords**: the cloud's secret store holds them; before each container starts, a small first container writes
  the ones it needs into `/run/secrets`, as Docker's secrets are on a server (R6-F1). None is in a setting, a log or
  a script. The ones you set yourself (`./eax-cloud secret --cloud aws set EAX_SMTP_PASSWORD`, typed, not shown) are
  kept apart, so Terraform never puts the old one back; deploy again for the containers to read them.
- **Terraform's state** holds the passwords too. It is in `work/cloud/<cloud>/terraform.tfstate`, readable by you
  only. Keep that folder safe and backed up, or move the state to your own backend (an S3 bucket with encryption and
  locking, or an Azure storage container): change `backend "local"` in the cloud's `main.tf`.

## Test it

```bash
./eax-cloud test --cloud aws --smoke     # or --full
./eax test smoke --url https://eaexplorer.example.com   # only the checks over the address, from anywhere
```

`eax-cloud test` runs the checks from this computer over the address (the certificate, the API, the screens, the
sign-in, the library and the views; full adds http to https, the security headers, draw.io, Reports, Documents and
the version), then the **self-test inside the cloud**: the test runner as a one-off job with the api's settings, where
the database is (it cannot be reached from outside). Its report is printed and saved in
`work/tests/cloud-<cloud>-<level>-<time>/`. The full self-test in the cloud leaves out what needs Docker on the machine:
the attack test (ZAP), the image scan (Trivy), the benchmark and SonarQube.

## Back up and restore

- **The cloud's own**: AWS Backup takes the database and the files every night (35 days by default); Azure keeps the
  database's backups (35 days) and Azure Backup the share. Restore them in the cloud's console.
- **EA Explorer's own**: `./eax-cloud backup --cloud aws` takes a database snapshot and runs EA Explorer's application
  backup (every model and project with its documents, checked) onto the share's `backups/` folder. A restore from it
  is done in the application (System Admin › Backups) as on a server.

## Upgrade

```bash
./eax-cloud upgrade --cloud aws --dr-test smoke --test smoke
```

One release at a time, as everywhere (D982): the next published release after the installed one. The DR check is the
test you choose before anything changes; then a database snapshot, the maintenance page, the new release's images and
files, its setup and database scripts (run by the API as it starts), the maintenance page off, and the test you chose
after. If the upgrade fails it asks **ROLLBACK** or **LEAVE**: a rollback puts the previous release's images and files
back and the database as it was, on a new server beside the upgraded one (AWS: from the snapshot; Azure: to the time
just before), the relay pointed at it; remove the upgraded one in the console once you are sure. If the test after the
upgrade fails, the upgrade stays (D986) and the findings are reported.

## Other commands

`./eax-cloud status`, `./eax-cloud logs --cloud aws api` (the last 30 minutes of a service's log),
`./eax-cloud secret --cloud aws show NAME`, and `./eax-cloud teardown --cloud aws`, which removes everything after you
type the domain (AWS keeps the database's final snapshot and the backup vault's recovery points; a secret's name can be
used again after 7 days).

## What is different from a server

- The operations helper (it needs Docker) does not run: the console's restart, update and self-test buttons, and the
  Health page's container list, are not there; `eax-cloud` does their work from your computer.
- Machine access with client certificates (port 9443) is not offered.
- The IP allow lists see the load balancer's address, not the person's; narrow who may reach the front door with
  `allowed_cidrs` in the cloud's `variables.tf` instead.
- On Azure, the Health page shows Sign-in, Diagrams and Entry point as down although they work: its checks name the
  compose ports, which Azure gives other numbers (to be looked at in R14.10.8).
- Jenkins runs at `jenkins.<domain>` and signs in; its pipelines call the eax agent on a machine, which is not in the
  cloud: run `eax-cloud` from your computer instead, or point `EAX_AGENT_URL` at an agent you run.
- Third-party images (nginx, PostgreSQL's tools, Keycloak, Mayan, Valkey) come from Docker Hub and quay.io through the
  network's NAT; Docker Hub limits anonymous pulls.

## Costs

Everything runs all the time, one copy each: about 15 small containers, a database, a file share, a load balancer
(AWS) and a NAT gateway (AWS). A small installation costs in the order of a few hundred US dollars a month in either
cloud; use the clouds' price calculators with the sizes in `cloud/services.json` and `variables.tf`.
