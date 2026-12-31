# 18 Backing up

Every way of taking a backup, checked: from the screen, the command line and Jenkins; the whole installation, every model, one model, one project, the logs and a DR pack; on a schedule; one stopped. Folder 18-backing-up: the test model.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 18-01

**Do:** Set up: Model Admin › New model 'Protea Claims (18 backup)', ArchiMate 4 metamodel. Open it › Import and export › Upload 18-backing-up\protea-claims-model.zip; accept the upload and commit it with the note 'test data'.

**Test data:** 18-backing-up\protea-claims-model.zip

**Should happen:** The preview shows 32 entities (7 applications, 3 nodes, 4 capabilities, 4 processes, 3 roles, 4 data objects, 6 work packages, 1 plateau) and 34 relationships, no problem rows; after the commit the model holds them and its change log has the commit.

## 18-02

**Do:** System Admin › Backups and recovery › Backups › Back up now.

**Should happen:** It runs in the background; the list shows it when it is done, with its size and status ok; the maintenance page was up while it ran.

## 18-03

**Do:** .\eax backup manual-18, then .\eax backups manual-18

**Should happen:** The backup is taken (into work\backups\infrastructure) and listed with its tag manual-18 and status ok.

## 18-04

**Do:** .\eax check-backup manual-18

**Should happen:** Every file opened and its fingerprint checked; it ends with 0 and changes nothing.

## 18-05

**Do:** .\eax app-backup manual-18-app --models "Protea Claims (18 backup)"; note the Run: line it ends with; then .\eax check-backup <that run>

**Should happen:** Each file is read back and checked as it is written; the last lines name the run; check-backup ends with 0.

## 18-06

**Do:** Open the model 'Protea Claims (18 backup)' › Backups › Back up now, with a note. Pin it, then Unpin it. Then .\eax model-backup "Protea Claims (18 backup)" manual-18

**Should happen:** The model's backup is listed with the note; a pinned backup cannot be deleted; model-backup ends with the File, its SHA-256 and the command that restores it.

## 18-07

**Do:** Start a project 'Protea (18 backup)' with the model; .\eax project-backup "Protea (18 backup)" manual-18

**Should happen:** The project's backup is written and checked; the last lines name the file and the command that restores it.

## 18-08

**Do:** .\eax logs backup manual-18

**Should happen:** The kept container logs and eax's own logs are zipped into work\backups\logs.

## 18-09

**Do:** .\eax dr-pack D:\dr-packs\manual-18

**Should happen:** The folder holds backup\, eaexplorer.env, VERSION.txt, code\ (with CODE.sha256), fingerprint.json, the dr folder, RESTORE.txt and PACK.sha256, checked. It holds every password: keep it safe.

## 18-10

**Do:** .\eax schedule add "Backup (18)" --once <today, 10 minutes from now, YYYY-MM-DDTHH:MM> -- backup scheduled-18; after that time .\eax backups scheduled-18 and System Admin › Tools › Command centre › History.

**Should happen:** At the time the backup runs by itself; it is listed with the tag scheduled-18; the History shows the run.

## 18-11

**Do:** On the Backups tab, a kind's Change...: set its time and how many to keep; Save. Put them back as they were.

**Should happen:** The schedule shows the new time and count; afterwards it is as before.

## 18-12

**Do:** Jenkins (.\eax jenkins up, sign in): admin tasks › Backup and DR › backup-now with TAG jenkins-18, Build; then backups, Build.

**Should happen:** The run passes; its Console Output is what eax backup prints; backups lists jenkins-18.

## 18-13

**Do:** Stop one: .\eax backup stopped-18 and, while it runs, in a second window .\eax stop-backup

**Should happen:** The backup stops and its partial files are deleted; the maintenance page goes away; .\eax backups stopped-18 lists nothing; EA Explorer opens.

## 18-14

**Do:** Follow the part 'A backup, checked' of tutorial S-04 as a new reader would; note every step whose words do not match what happens.

**Should happen:** Every step can be done as written; each mismatch is noted with the step's number.

## 18-15

**Do:** Clean up: on System Admin › Backups and recovery › Backups delete each backup made here (manual-18, manual-18-app, jenkins-18, scheduled-18 and the one from Back up now), unpinning first; .\eax schedule remove <Backup (18)'s id> if still listed; delete D:\dr-packs\manual-18 and the logs zip manual-18; Model Admin › 'Protea Claims (18 backup)' › Delete... (type its name; a package of it is saved first); the project 'Protea (18 backup)' › About › Back up and restore › Move to the archive.

**Should happen:** No '(18 ...)' model or project and no backup or schedule made here is left; Model Admin and Projects are as you noted in 00 Setup.
