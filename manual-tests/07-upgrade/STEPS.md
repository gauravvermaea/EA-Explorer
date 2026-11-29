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

**Should happen:** The release before installed beside this one, content made, upgraded to the candidate, checked, rolled back, checked, removed.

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

**Do:** Clean up: in C:\EA-Upgrade-Copy .\eax.cmd down, then delete the folder; start Docker's network and the views container again if a step left them stopped; docker ps shows only your installation's containers.

**Should happen:** Only your installation is left, running.
