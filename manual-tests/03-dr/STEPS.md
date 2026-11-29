# 03 DR

The restore drill, the DR pack and a recovery on a new machine (Release 5.6, D980, Release 22).

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 03-01

**Do:** .\dr\eax-drill.ps1 -Install C:\Users\gaura\Github\EA-Enterpise -Dr C:\EA-DR -Temp C:\EA-DR-Temp -SmokeAfter -Strict -ThenBack

**Should happen:** A backup; the installation stopped; the copy in C:\EA-DR restored, signed in to, compared and smoke-tested; the installation started again. Report with the time to recover (about 10 minutes).

## 03-02

**Do:** The same with -FullAfter instead of -SmokeAfter (hours).

**Should happen:** The full test passes on the DR copy; a failure fails the drill.

## 03-03

**Do:** Make a failure on purpose: stop the DR copy's api container while the smoke test runs.

**Should happen:** With -Strict the drill fails and says so; your installation is still started again.

## 03-04

**Do:** System Admin › Backups and restores › Disaster recovery: run the drill from the screen.

**Should happen:** The same report on the screen and in work\tests.

## 03-05

**Do:** .\eax dr-pack C:\EA-DR-Pack

**Should happen:** A DR pack: a backup, the settings, the folder and the DR tool, with checksums and a fingerprint.

## 03-06

**Do:** Deploy page › Disaster recovery › Recover from DR: make the script for a 'new machine' folder C:\EA-Recovered and run it with the pack.

**Test data:** C:\EA-DR-Pack

**Should happen:** The pack checked, the same release installed, everything restored and compared with the fingerprint, then the smoke test.

## 03-07

**Do:** Open the recovered copy: the model 'Protea Claims (test)' and the project are there; sign in with the same people.

**Should happen:** The same content and people.

## 03-08

**Do:** Clean up: stop the recovered copy, delete C:\EA-DR, C:\EA-DR-Temp, C:\EA-Recovered; keep or delete the pack (it holds every password).

**Should happen:** Only the installation is left.
