---
title: Install from a release pack
summary: Install EA Explorer on a machine with no internet, from a release pack made elsewhere.
group: Running it
roles: system-admin
screen: #/admin/updates
---

## Why do this

A machine with no internet cannot download EA Explorer or its images. A release pack brings everything with it, so the installation is the same as anywhere else, with nothing fetched. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** EA Explorer runs on the machine, installed from the pack.

> **Before you start** Docker must already be installed on the machine (Docker Desktop on Windows; Docker Engine with
> the compose plugin on Linux). You need the release pack, copied whole, and an empty folder for EA Explorer.

## Steps

1. Copy the release pack to the machine, for example `D:\packs\eax-release-19.5.0`.
2. Windows, in PowerShell: `powershell -ExecutionPolicy Bypass -File D:\packs\eax-release-19.5.0\install.ps1 -To C:\EA-Explorer`.
3. Linux: `bash /srv/packs/eax-release-19.5.0/install.sh --to /opt/ea-explorer server`.
4. It checks every file of the pack, copies the release's files into the folder, loads every image into Docker, makes the settings (every password strong and random) and starts EA Explorer.
5. Save the admin passwords it shows in your password manager.

With EA Explorer already on the machine, `eax release-pack install D:\packs\eax-release-19.5.0 --to C:\EA-Explorer` does the same.

## Check it worked

The address it shows opens EA Explorer, and **System Admin › Updates** shows the pack's release as installed. Run the smoke test (`eax test smoke`).

## If something goes wrong

- **Docker is not running**: start it (Docker Desktop: wait for Engine running), then run the script again.
- **The folder is not empty**: choose a new folder; to move an existing installation up, use Upgrade from a release pack.
- **A file is missing or damaged**: copy the pack again.

## Related

- [Make a release pack](make-a-release-pack.md)
- [Upgrade from a release pack](upgrade-from-a-release-pack.md)
