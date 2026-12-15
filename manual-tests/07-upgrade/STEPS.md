# 07 Upgrade

Upgrading a running installation one release at a time (Release 22, 14.9.0). Only possible once two releases from 14.8.0 on are published. No test data: eax test upgrade makes its own content and removes it.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 07-01

**Do:** .\eax upgrade --from 14.5.0

**Should happen:** Refused: the installation reports another version, and 14.5.0 is below 14.8.0.

## 07-02

**Do:** .\eax upgrade --from <the installed version>

**Should happen:** With nothing newer published: 'nothing to upgrade to'.

## 07-03

**Do:** .\eax update

**Should happen:** Offers only the next release (none yet).

## 07-04

**Do:** When a release candidate after 14.10.0 is published: .\eax test upgrade

**Should happen:** The release before installed beside this one, content made, its DR pack made, upgraded to the candidate, checked, back from the DR pack into a new folder (the release before, the content the same), removed. eax rollback is never used (D1200).

## 07-05

**Do:** Then on a copy (a second installation, as 02 Site mirror step 5 makes one, in C:\EA-Upgrade-Copy): .\eax upgrade --from 14.10.0 --dr-test smoke --test smoke

**Should happen:** The DR check first, then the upgrade and its database scripts, then the smoke test; the report in work\tests\upgrade-<time>.

## 07-06

**Do:** Make the upgrade fail on purpose (stop Docker's network during the image pull).

**Should happen:** It asks ROLLBACK or LEAVE; ROLLBACK puts the release before back.

## 07-07

**Do:** Make the test after the upgrade fail (stop the views container first).

**Should happen:** The upgrade stays: never rolled back for a failed test; the findings are reported.

## 07-08

**Do:** Deploy page › Upgrade tile with 14.9.0 typed as the installed release.

**Should happen:** It names the next release; 14.5.0 is refused.

## 07-09

**Do:** .\eax test lifecycle (hours; after .\eax test full, or alone)

**Should happen:** L1 to L10 each a result of its own, all passed: the newest release installed beside this one (C:\...\<this folder>-lifecycle), its DR pack and a backup, upgraded to this code, back from the DR pack into a new folder (version and content as before), the old release's backup restored on this code, a full backup and restore, the backup cases C0 to C15 there, the DR drill there, an impossible update refused; everything removed and this installation started again. The report: work\tests\lifecycle-<time>\report.md.

## 07-10

**Do:** .\eax test lifecycle --from <an older published release, e.g. 19.0.1>

**Should happen:** The same scenarios from that release; the report names it.

## 07-11

**Do:** .\eax test release-pack

**Should happen:** The newest release's pack made and checked (a file changed on purpose is found), installed with nothing downloaded beside this one, its smoke test; the report in work\tests\release-pack-test-<time>.

## 07-12

**Do:** The way back by hand (D1200: work is done with the DR pack, not rollback). On the copy in C:\EA-Upgrade-Copy: .\eax dr-pack D:\dr-packs\before-upgrade, then .\eax upgrade (YES).

**Should happen:** The pack made and checked (PACK.sha256 in it); the upgrade to the next release with its DR check and smoke test.

## 07-13

**Do:** Then: .\eax.cmd stop in C:\EA-Upgrade-Copy, and powershell -ExecutionPolicy Bypass -File C:\EA-Upgrade-Copy\dr\eax-dr.ps1 -Pack D:\dr-packs\before-upgrade -Install C:\EA-Upgrade-Back -Project eaexplorer-upgrade-back

**Should happen:** It checks the pack, builds EA Explorer from the pack's code, restores and compares every table and file with the pack; C:\EA-Upgrade-Back runs the release before, with the content as it was when the pack was made (.\eax.cmd drill info there shows the version).

## 07-14

**Do:** Clean up: in C:\EA-Upgrade-Back .\eax.cmd down, docker compose -p eaexplorer-upgrade-back down -v, then delete C:\EA-Upgrade-Back and D:\dr-packs\before-upgrade; in C:\EA-Upgrade-Copy .\eax.cmd down, then delete the folder; start Docker's network and the views container again if a step left them stopped; docker ps shows only your installation's containers.

**Should happen:** Only your installation is left, running.
