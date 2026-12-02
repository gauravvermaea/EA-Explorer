---
title: Backups, restores and disaster recovery
summary: What is backed up, the kinds of restore from one model to everything, and how a DR site keeps you running.
group: Backups and recovery
roles: system-admin, model-admin, project-admin
---

## Why it matters

The repository holds years of an organisation's thinking. Losing it, or a part of it, costs far more than the effort
of protecting it. A backup that has never been restored is a hope, not a backup; so EA Explorer restores its own
backups to check them.

## The layers

- **Tags and history** put back one model, or one entity, without any backup at all ([[go-back-to-a-tag]]).
- **Backups** of the databases, files and settings, on a schedule, pinned when they matter ([[set-a-backup-schedule]]).
- **Restores** from one model or project up to everything; a backup of now is always taken first
  ([[restore-a-backup]]).
- **A DR pack and a DR site**: everything needed to rebuild elsewhere, and a second site kept up to date that can take
  over ([[make-a-dr-pack]], [[set-up-a-dr-site]]).

## An example

A Model Admin commits a load that overwrites the owners of 300 applications with the wrong column. No backup
is needed: she opens the model's **Tags**, compares the tag taken before the load with now, and goes back to it. A
month later a disk fails on the server: IT restores last night's infrastructure backup, and the restore itself takes a
backup of the failed state first in case anything there is needed. Once a quarter IT runs a restore drill, so both
kinds of recovery are known to work before they are needed.

## Mistakes to avoid

- **Never restoring a backup.** A backup not tested is a hope; schedule the drill.
- **Restoring everything to fix one model.** Tags and one-model restores are quicker and touch nothing else.
- **Keeping the DR pack on the same machine.** It must be somewhere the failure cannot reach.

## Read next

- [[take-and-check-a-backup]]
- [[run-a-restore-drill]]
