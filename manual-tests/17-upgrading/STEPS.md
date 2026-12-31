# 17 Upgrading

A test installation of the release before the newest upgraded to the newest, the safe way (eax upgrade, D982): a DR pack first, the DR check, the upgrade, the test after, then the way back from the DR pack. Do it on a machine of its own, or with your own installation stopped (.\eax stop in it), as the two use the same ports. Folder 17-upgrading: the test model.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 17-01

**Do:** Set up: git clone --branch v<the release before the newest> https://github.com/gauravvermaea/EA-Explorer-Deploy.git C:\EA-Upgrade-17; in it .\eax.cmd init laptop, .\eax.cmd images pull, .\eax.cmd up --wait-all; sign in as the Super Admin (.\eax.cmd logins --admins).

**Should happen:** The release before runs; the top left shows its version.

## 17-02

**Do:** Set up: Model Admin › New model 'Protea Claims (17 upgrade)', ArchiMate 4 metamodel. Open it › Import and export › Upload 17-upgrading\protea-claims-model.zip; accept the upload and commit it with the note 'test data'.

**Test data:** 17-upgrading\protea-claims-model.zip

**Should happen:** The preview shows 32 entities (7 applications, 3 nodes, 4 capabilities, 4 processes, 3 roles, 4 data objects, 6 work packages, 1 plateau) and 34 relationships, no problem rows; after the commit the model holds them and its change log has the commit.

## 17-03

**Do:** .\eax.cmd update --status, then .\eax.cmd dr-pack D:\dr-packs\before-17

**Should happen:** update --status shows the installed release and the next one; the DR pack is made and checked (PACK.sha256 in it).

## 17-04

**Do:** .\eax.cmd upgrade (type YES)

**Should happen:** First the DR check: a full backup, a copy restored beside the installation (C:\EA-Upgrade-17-upgrade-dr), its smoke test passing, the installation started again; then the update to the next release (a backup first, the maintenance page, its database scripts); then the smoke test on the upgraded installation. The report: work\tests\upgrade-<time>\report.md.

## 17-05

**Do:** Sign in again. Open the model 'Protea Claims (17 upgrade)'; System Admin › Tools › Updates.

**Should happen:** The top left shows the new version; the model holds the same 32 entities and 34 relationships; Updates lists the upgrade in its history.

## 17-06

**Do:** .\eax.cmd upgrade --from 1.0.0

**Should happen:** Refused before anything is done: the installation reports another version.

## 17-07

**Do:** .\eax.cmd upgrade again, when no newer release is published.

**Should happen:** 'nothing to upgrade to': nothing changes.

## 17-08

**Do:** The way back from the DR pack: .\eax.cmd stop in C:\EA-Upgrade-17, then powershell -ExecutionPolicy Bypass -File C:\EA-Upgrade-17\dr\eax-dr.ps1 -Pack D:\dr-packs\before-17 -Install C:\EA-Upgrade-17-back -Project eaexplorer-upgrade-17-back

**Should happen:** It checks the pack, builds EA Explorer from the pack's own code, restores and compares every table and file with the pack; C:\EA-Upgrade-17-back runs the release before with the model as it was (.\eax.cmd drill info there shows the version).

## 17-09

**Do:** Follow tutorial S-05 (Upgrade and roll back) from its first step on C:\EA-Upgrade-17, as a new reader would; note every step whose words do not match what happens.

**Should happen:** Every step of S-05 can be done as written; each mismatch is noted with the step's number.

## 17-10

**Do:** Clean up: in C:\EA-Upgrade-17-back .\eax.cmd down and docker compose -p eaexplorer-upgrade-17-back down -v, then delete the folder; in C:\EA-Upgrade-17 .\eax.cmd cleanup --all --yes, then delete it and C:\EA-Upgrade-17-upgrade-dr if left; delete D:\dr-packs\before-17; start your own installation again (.\eax up) if you stopped it.

**Should happen:** docker ps shows only your own installation's containers; no C:\EA-Upgrade-17* folder or DR pack is left.
