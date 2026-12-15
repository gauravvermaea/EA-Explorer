---
title: Make a release pack
summary: Put a whole release, its files and every image, in one folder, to install or upgrade where there is no internet.
group: Running it
roles: system-admin
screen: #/admin/updates
---

## Why do this

Some machines cannot reach the internet: a secure network, a site with no outside access. A release pack carries a whole release there: its files, every image it runs and a checksum for each file, so nothing has to be downloaded on the other side. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** One folder holds the release, checked, ready to copy across.

> **Before you start** You need a machine with EA Explorer, Docker and internet, and several GB of free disk. Make
> the pack on Windows if it will be installed on Windows with no internet: it then also holds eax's own tools.

## Steps

1. Choose the release: the one to install, or the next one after the release the other machine runs (**System Admin › Updates** shows the releases published).
2. On the machine with internet: `eax release-pack make 19.5.0 --out D:\packs` (or `latest` for the newest release).
3. It copies the release's files from GitHub, pulls every image (EA Explorer's own and the others it runs: PostgreSQL, Keycloak, Valkey, nginx, Mayan), saves each image as a file and writes a checksum for every file.
4. Copy the whole folder, `eax-release-19.5.0`, to the other machine: a USB drive or a share.

## Check it worked

`eax release-pack check D:\packs\eax-release-19.5.0` says the pack is whole, how many images it holds and where it was made. Run it again after copying, on the other machine.

## If something goes wrong

- **Not a published release**: only a published release can be packed; check the version, or use `latest`.
- **A pull failed**: the machine cannot reach GitHub's registry; check the internet connection and try again in an empty folder.
- **Damaged after copying**: the check names each file that is missing or changed: copy the pack again.

## Related

- [Install from a release pack](install-from-a-release-pack.md)
- [Upgrade from a release pack](upgrade-from-a-release-pack.md)
