# 09 Deploy page

The deploy repository's page: https://gauravvermaea.github.io/EA-Explorer-Deploy/ (or index.html opened from the deploy repository's folder).

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 09-01

**Do:** Open the page.

**Should happen:** The newest release at the top; the tiles: Basic install, Advanced install, Backup and restore, Disaster recovery, Upgrade, AWS and Azure, Commands, Jenkins, Docker console, Books and guides, Test.

## 09-02

**Do:** Basic install for Windows: download ea-explorer-basic.cmd on a machine without EA Explorer and double-click it.

**Should happen:** Docker checked or installed, EA Explorer started at https://localhost, the passwords shown, the browser opened.

## 09-03

**Do:** Advanced install: pick an older release (14.8.0 or later) and a remote server over SSH.

**Should happen:** The script clones the chosen tag; releases before 14.8.0 are not offered.

## 09-04

**Do:** AWS and Azure tile: each task (deploy, dns, status, test, backup, upgrade, teardown) for each cloud, on Windows and Linux.

**Should happen:** A script that gets the deploy repository at the release's tag and runs ./eax-cloud with the right options; no password in it.

## 09-05

**Do:** Every other tile once: read the script it writes.

**Should happen:** No password in any script; the plan matches what you asked.
