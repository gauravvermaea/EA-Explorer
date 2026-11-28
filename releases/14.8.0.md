# EA Explorer 14.8.0: Releases 14.6, 14.7 and 14.8

Three releases in one version (built 27 and 28 Nov 2026; **accepted 28 Nov 2026**, the owner: "Lets accept 14.6, 7
and 8"): ArchiMate's domain inside the database too, with each item's ArchiMate version (14.6); Monte Carlo simulation
(14.7); and EA Explorer published as ready-made images with a repository of its own for deploying it (14.8).

**Before updating: a breaking change.** 14.6 names ArchiMate's "layer" "domain" inside the database from its first
migration on, so an installation of 14.5 or earlier is not upgraded in place: take a backup (`eax backup
before-14.8.0`), then `eax clean-restart --wait-all`, then restore your content from an application backup (`eax
restore-app <run>`) and run `eax test smoke`. Migration 0128 records the version only.

## 14.6: the domain inside, standard versions, backups checked

- **Domain everywhere**: the tables, columns, report functions and code say domain, as the screens always did (D941,
  D964).
- **Which ArchiMate version each item belongs to**: domains, element types, relationship types and allowed
  relationships each carry their ArchiMate version (4.0 for now), copied with a model and carried in a model package
  (D965, D969). The New model form asks which ArchiMate version (4.0 only for now, D966).
- **Every backup checked by its fingerprint**: each file's SHA-256 written with it, checked after it is made and before
  any restore; `eax check-backup [latest|all|<run>|<file>]` checks any backup and changes nothing (D968).
- **One model or one project from the command line**: `eax model-backup`, `eax project-backup`, `eax
  restore-project`, and `eax app-backup --models <names> --projects <names>` (D970).
- **Tested**: `eax test backup-cases`, every model and project backup and restore case by case through the commands,
  compared by fingerprint, scheduled backups too, in every full test (D971); the OData feed checked against the
  database (D972).

## 14.7: Monte Carlo simulation

Ranges instead of single numbers, run 10,000 times by EA Explorer (D957 to D962): how likely the roadmap is by a date
and which work packages are most often on the critical path; an option's net value over the years and the chance it is
positive; the year's risk losses from the risk register, before and after controls; and the chance each scenario
option is the best. In a project's Monte Carlo tab and its report, and as MCP tools your own AI can call; the same seed
gives the same answer.

## 14.8: published images and a deploy repository

- **Our own images published** to GitHub's registry (ghcr.io/gauravvermaea/eaexplorer-<image>), for Intel/AMD and
  ARM, by GitHub Actions: api, web, backup, library, views, ops, drawio, superset, jenkins, testrunner and eax;
  PostgreSQL, Keycloak, Valkey, nginx, Mayan and the rest used as their makers publish them, each version pinned
  ([docs/images.md](../docs/images.md): what is ours and what we changed, D973).
- **[EA-Explorer-Deploy](https://github.com/gauravvermaea/EA-Explorer-Deploy)**: only how to run EA Explorer (no
  source), made from this repository by `tools/deploy_repo.py`; its compose files only pull, and compose files for
  advanced users are there too (D973, D978).
- **[The deploy page](https://gauravvermaea.github.io/EA-Explorer-Deploy/)**: tiles, each a wizard that writes a script
  for your case: Basic install (no questions: one file for Windows, double-clicked, and one for Linux and macOS),
  Advanced install (a server, mount points, the database), Backup and restore, Disaster recovery, Commands, Jenkins, a
  Docker console, Books and guides, and testing an installation. No script holds a password (D974, D977, D979).
- **eax in its own container**: in the deploy repository eax runs in its container on Linux and macOS (`./eax shell`
  logs into it); `eax logins --admins` and `eax logins` show the passwords on the screen only, never in a log, and the
  audit log keeps who looked (D975, D976, D981).
- **`eax test release`**, in every full test after the DR drill: the release images built as GitHub Actions builds
  them, the deploy repository made beside this folder, the basic install run there silently with its smoke test, then
  everything removed and this installation started again (D980).

## Still to run (the owner)

The backup and restore cases, the UI and reports suites and the dev check again after a clean restart, `eax test
release`, the images published once and made public, and the basic install on Windows and Linux (docs/todo.md).
