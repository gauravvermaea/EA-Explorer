# 03 DR

The restore drill, the DR pack and a recovery on a new machine (Release 5.6, D980, Release 22). Folder 03-dr: the test model, so the recovered copy has known content to compare.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 03-01

**Do:** Set up: Model Admin › New model 'Protea Claims (03 DR)', ArchiMate 4 metamodel. Open it › Import and export › Upload 03-dr\protea-claims-model.zip; accept the upload and commit it with the note 'test data'.

**Test data:** 03-dr\protea-claims-model.zip

**Should happen:** The preview shows 32 entities (7 applications, 3 nodes, 4 capabilities, 4 processes, 3 roles, 4 data objects, 6 work packages, 1 plateau) and 34 relationships, no problem rows; after the commit the model holds them and its change log has the commit.

## 03-02

**Do:** .\dr\eax-drill.ps1 -Install C:\Users\gaura\Github\EA-Enterpise -Dr C:\EA-DR -Temp C:\EA-DR-Temp -SmokeAfter -Strict -ThenBack

**Should happen:** A backup; the installation stopped; the copy in C:\EA-DR restored, signed in to, compared and smoke-tested; the installation started again. Report with the time to recover (about 10 minutes).

## 03-03

**Do:** The same with -FullAfter instead of -SmokeAfter (hours).

**Should happen:** The full test passes on the DR copy; a failure fails the drill.

## 03-04

**Do:** Make a failure on purpose: stop the DR copy's api container while the smoke test runs.

**Should happen:** With -Strict the drill fails and says so; your installation is still started again.

## 03-05

**Do:** System Admin › Backups and restores › Disaster recovery: run the drill from the screen.

**Should happen:** The same report on the screen and in work\tests.

## 03-06

**Do:** .\eax dr-pack C:\EA-DR-Pack

**Should happen:** A DR pack: a backup, the settings, the folder and the DR tool, with checksums and a fingerprint.

## 03-07

**Do:** Deploy page › Disaster recovery › Recover from DR: make the script for a 'new machine' folder C:\EA-Recovered and run it with the pack.

**Test data:** C:\EA-DR-Pack

**Should happen:** The pack checked, the same release installed, everything restored and compared with the fingerprint, then the smoke test.

## 03-08

**Do:** Open the recovered copy: the model 'Protea Claims (03 DR)' is there with 32 entities and 34 relationships; sign in with the same people.

**Should happen:** The same content and people.

## 03-09

**Do:** Clean up: stop the recovered copy (.\eax.cmd down in C:\EA-Recovered); delete C:\EA-DR, C:\EA-DR-Temp and C:\EA-Recovered; delete C:\EA-DR-Pack (it holds every password) unless you keep it somewhere safe; on your installation Model Admin › 'Protea Claims (03 DR)' › Delete... (type its name; a package of it is saved first).

**Should happen:** Only the installation is left, without the test model.
