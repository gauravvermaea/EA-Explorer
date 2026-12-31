# 19 Restoring from backup

Putting things back from a backup, each way: one model as a new model or over itself, a project, every database, everything, and a DR copy from a DR pack, then the restore drill. The restores of the whole installation undo everything done since the backup: do them on a test installation or when nobody else is working. Folder 19-restoring: the test model.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 19-01

**Do:** Set up: Model Admin › New model 'Protea Claims (19 restore)', ArchiMate 4 metamodel. Open it › Import and export › Upload 19-restoring\protea-claims-model.zip; accept the upload and commit it with the note 'test data'.

**Test data:** 19-restoring\protea-claims-model.zip

**Should happen:** The preview shows 32 entities (7 applications, 3 nodes, 4 capabilities, 4 processes, 3 roles, 4 data objects, 6 work packages, 1 plateau) and 34 relationships, no problem rows; after the commit the model holds them and its change log has the commit.

## 19-02

**Do:** Set up: start a project 'Protea (19 restore)' with the model. Then .\eax backup before-19, .\eax app-backup before-19-app --models "Protea Claims (19 restore)" (note its Run: line), .\eax project-backup "Protea (19 restore)" before-19 (note its File: line) and .\eax dr-pack D:\dr-packs\before-19

**Should happen:** Each is made and checked; you have the run, the project's backup file and the DR pack.

## 19-03

**Do:** In the model add an application 'Restore (19)' and commit it; in the project add a stakeholder 'Stakeholder (19)'.

**Should happen:** Both are saved: the things a restore should take away.

## 19-04

**Do:** System Admin › Backups and recovery › Backups: in the application backup before-19-app, the model's Restore...: as a new model 'Protea Claims (19 restored)'.

**Should happen:** A new model with 32 entities and 34 relationships and no 'Restore (19)'; the original model is untouched.

## 19-05

**Do:** .\eax restore-model <the run> <the model's file in it> --over --yes (.\eax check-backup <the run> lists the files)

**Should happen:** The model is backed up first, then put back over itself: 'Restore (19)' is gone and it holds 32 entities again.

## 19-06

**Do:** .\eax restore-project "Protea (19 restore)" <the project's backup file> --new "Protea (19 restored)" (type RESTORE)

**Should happen:** A new project 'Protea (19 restored)' with new ids, its models and documents, and no 'Stakeholder (19)'.

## 19-07

**Do:** Add an application 'After backup (19)' to the model and commit it. Then .\eax restore before-19 --what db (type RESTORE).

**Should happen:** A backup of the state now is taken first; everyone sees the lock page until it has finished; then 'After backup (19)' is gone. .\eax restores lists the restore, done; .\eax restore-log <its id> shows its whole log; System Admin › Backups and recovery › Restores shows it too.

## 19-08

**Do:** Undo that restore: .\eax backups lists the backup the restore took first, just before it; .\eax restore <that backup's name> --what db (type RESTORE).

**Should happen:** 'After backup (19)' is back: a restore can itself be undone.

## 19-09

**Do:** From the screen: System Admin › Backups and recovery › Backups › before-19 › Restore...: full; type RESTORE.

**Should happen:** The lock page for everyone, the restore followed on the Restores tab, then EA Explorer as it was at the backup: the projects 'Protea (19 restored)' and the model 'Protea Claims (19 restored)' made since are gone.

## 19-10

**Do:** .\eax restore no-such-backup-19

**Should happen:** Refused in words: no such backup; nothing changes.

## 19-11

**Do:** A DR copy from the DR pack on this machine: powershell -ExecutionPolicy Bypass -File dr\eax-dr.ps1 -Pack D:\dr-packs\before-19 -Install C:\EA-19-dr -Project eaexplorer-19-dr

**Should happen:** It checks the pack, builds EA Explorer from the pack's code, restores, and compares every table and file with the pack; C:\EA-19-dr runs with the content of the backup.

## 19-12

**Do:** The restore drill, in this installation's folder: powershell -ExecutionPolicy Bypass -File dr\eax-drill.ps1 -Install $PWD -Dr C:\EA-19-drill -Temp C:\EA-19-drill-temp -SmokeAfter -Strict -ThenBack

**Should happen:** A backup, a copy built beside the installation, restored, signed in to, every table and file compared, the smoke test on the copy, then this installation started again; its report in work\tests\drill-<time> says how long recovery took.

## 19-13

**Do:** Follow the parts 'A restore' and 'A DR pack and a drill' of tutorial S-04 as a new reader would; note every step whose words do not match what happens.

**Should happen:** Every step can be done as written; each mismatch is noted with the step's number.

## 19-14

**Do:** Clean up: in C:\EA-19-dr .\eax.cmd down and docker compose -p eaexplorer-19-dr down -v, then delete it, C:\EA-19-drill and C:\EA-19-drill-temp; delete D:\dr-packs\before-19; on the Backups page delete before-19, before-19-app and the backups the restores took first; Model Admin › 'Protea Claims (19 restored)' › Delete... (type its name; a package of it is saved first); Model Admin › 'Protea Claims (19 restore)' › Delete... (type its name; a package of it is saved first); the project 'Protea (19 restored)' › About › Back up and restore › Move to the archive; the project 'Protea (19 restore)' › About › Back up and restore › Move to the archive.

**Should happen:** No '(19 ...)' model, project, backup, folder or container is left; Model Admin and Projects are as you noted in 00 Setup.
