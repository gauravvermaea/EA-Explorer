# EA Explorer 19.5.0

Release of 15 December 2026: **install and upgrade with no internet, updates on Windows, and backups, restores, DR and
upgrades tested end to end**. Made on 15 Dec 2026.

## What is new

- **Release packs** (D1196): `eax release-pack make <version>` puts a published release whole in one folder (its files,
  every image it runs, eax's Windows tools, a checksum for every file). `eax release-pack install <pack> --to <folder>`,
  or the pack's own `install.ps1` / `install.sh`, installs it with nothing downloaded; `eax upgrade --pack <pack>`
  upgrades to it the same way. The setup guide *Release packs*, and How do I pages for each.
- **eax update on Windows** (D1197): the update now runs in the PowerShell window that asked for it (`eax update`,
  `--retry` and `eax rollback`), with the same backup, steps and log. Before, it stopped at once on Windows.
- **The smoke test on a release installation** (D1197): `eax test` now pulls the test runner on an installation made
  from the deploy repository, and the basic installer pulls it when the smoke test is asked for (`/test`). Before, the
  installer said *READY, but the smoke test failed* at once.
- **The lifecycle test** (D1198): `eax test lifecycle`, part of `eax test full`: the newest release installed as a site
  installs it, its DR pack, upgraded to this release, rolled back from the DR pack into a new folder, the old release's
  backup on the new release, a full backup and restore, the backup cases, the DR drill and an update that cannot
  happen, with eax commands only.
- **The release pack test** (D1196): `eax test release-pack`, part of `eax test full`.
- **The upgrade test** now also goes from the newest 18 to the latest, and pulls each older release's test runner first.
- **Roles** (Release 19.7, tested with this release; D1247): the global role User is now called **Architect** (the
  same rights; the Keycloak role eax-architect gives it too, beside eax-user). A new project role, **Project Manager**,
  runs a project's plan, milestones and status, phases and steps, tasks and sprints, risks, stakeholders, organisation,
  calendar, governance log, charter, people and sign-off, with no model or architecture content: they read the models
  and change none, give or take away only Project Manager, Architect and Stakeholder, and never change their own roles.
  The laptop's test user user_project_manager is Project Manager of the sample and demo projects.
- **Put right** from the full test of 15 Dec 2026: a project kept on GitHub (EA Explorer Lite) comes back byte for byte
  with the model backups inside it; four SonarQube findings; five functions said what they are for.

## Before you update

- A full EA Explorer upgrades from 19.0.2, backed up first (`eax upgrade`, the deploy page's Upgrade tile). The
  database gains the virus scans' table (D1236) and the Project Manager role (D1247), besides the version.
- **On Windows, from 19.0.2 or older**: that release's `eax update` cannot run the updater on Windows, so update with
  this release's updater, in PowerShell (your installation's folder for C:\EA-Explorer):

  ```powershell
  cd C:\EA-Explorer
  git fetch --depth 1 origin tag v19.5.0
  New-Item -ItemType Directory -Force work\next | Out-Null
  git archive -o work\next\eaxcli.tar v19.5.0 eaxcli
  tar -xf work\next\eaxcli.tar -C work\next
  $env:UV_PYTHON_INSTALL_DIR = "$PWD\work\tools\python"
  .\work\tools\uv.exe run --no-project --python 3.12 work\next\eaxcli\hostupdate.py --bootstrap --to 19.5.0 --root $PWD
  ```

  It takes the same full backup and runs the same steps as `eax update`; its log is in work\updates.

  From 19.5.0 on, `eax update` and `eax upgrade` work on Windows as on Linux.
- EA Explorer Lite: download it again from this release's page or the deploy page's EA Explorer Lite tile.

## Decisions

D1196 to D1198, D1236 and D1247 (docs/decisions.md).
