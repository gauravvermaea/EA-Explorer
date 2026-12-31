# 15 Offline install pack

Making a release pack on a machine with internet, carrying it to a machine with none and installing EA Explorer from it, nothing downloaded (eax release-pack, D1196). Needs two machines: A with internet and an EA Explorer folder, B with Docker installed, its network then switched off, and 30 GB free. No test data: the pack is the data.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 15-01

**Do:** Set up: on A note the newest published release (.\eax update --status). On B install Docker (Docker Desktop on Windows, Docker Engine and its compose plugin on Linux), check docker info answers, then switch B's network off (unplug it, Wi-Fi off).

**Should happen:** You know the version the pack will hold; on B docker info answers and nothing on the internet can be reached.

## 15-02

**Do:** On A: .\eax release-pack make latest --out D:\packs

**Should happen:** D:\packs\eax-release-<version> holds PACK.json, SHA256SUMS, files\, images\ (one .tar per image), install.ps1, install.sh and README.md (and tools\windows when made on Windows); several GB; it ends saying it is made.

## 15-03

**Do:** .\eax release-pack check D:\packs\eax-release-<version>

**Should happen:** 'The release pack of <version> is whole: N images, made <when> on <machine>'.

## 15-04

**Do:** Copy the pack to D:\packs-damaged, add one space at the end of its README.md, then .\eax release-pack check D:\packs-damaged\eax-release-<version>; delete D:\packs-damaged afterwards.

**Should happen:** Refused, naming README.md as changed; nothing else happens.

## 15-05

**Do:** Copy D:\packs\eax-release-<version> to B (a USB disk). On B, network off: Windows: powershell -ExecutionPolicy Bypass -File <the pack>\install.ps1 -To C:\EA-Offline. Linux: bash <the pack>/install.sh --to /opt/ea-offline server.

**Should happen:** Each step said as it goes: the pack checked (every file against its checksum), the files, the images loaded into Docker, the settings, EA Explorer started (several minutes), then the address and the admin logins on the screen. Nothing is downloaded.

## 15-06

**Do:** On B open the address it printed and sign in as the Super Admin with the password it showed. In the install folder: .\eax.cmd status (Linux: ./eax status).

**Should happen:** The top left shows the pack's version and build; every container is running; status lists no problem.

## 15-07

**Do:** On B run the pack's install again into the same folder (-To C:\EA-Offline, or --to /opt/ea-offline).

**Should happen:** Refused at once: the folder is not empty, choose a new folder. The installation there is untouched.

## 15-08

**Do:** On A: .\eax release-pack make latest --with-tests --out D:\packs-tests. Copy it to B, install it into C:\EA-Offline-tests (stop C:\EA-Offline first: .\eax.cmd stop there), then in C:\EA-Offline-tests: .\eax.cmd test smoke.

**Should happen:** The pack also holds the test runner and the test-only images; the smoke test runs with the network off and passes.

## 15-09

**Do:** Upgrade from a pack: on A make the pack of the release before the newest (.\eax release-pack make <that version> --out D:\packs) and install it on B into C:\EA-Offline-old; then in C:\EA-Offline-old: .\eax.cmd upgrade --pack <the newest release's pack> (type YES).

**Should happen:** The pack is checked and must be the next release after the installed one; its images are loaded; the DR check, the upgrade and the smoke test run with nothing downloaded; the top left then shows the newest version. A pack that is not the next release is refused.

## 15-10

**Do:** Clean up: in each folder made on B (C:\EA-Offline, C:\EA-Offline-tests, C:\EA-Offline-old) .\eax.cmd cleanup --all --yes, then delete the folder; delete the packs on A and B and the USB copy; switch B's network on again. If B is not kept for EA Explorer, remove the loaded images (docker images lists them; docker rmi each).

**Should happen:** No EA Explorer container or folder is left on B (docker ps -a shows none); the packs are gone; B is on the network again.
