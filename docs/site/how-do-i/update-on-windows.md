---
title: Update on Windows
summary: Update a Windows installation to the next release, in PowerShell, and update one made before 19.5.0.
group: Running it
roles: system-admin
screen: #/admin/updates
---

## Why do this

On Windows the update runs in the PowerShell window that asked for it, not in a container, because Docker on Windows cannot give a container your Windows folders the way the update needs them. Releases before 19.5.0 could not update on Windows at all; this is how to move them on. See [[running-the-installation]].

The installation is built to look after itself as far as it can, and to ask before anything risky. These tasks are the decisions it leaves to you: what to run, when, and how far to trust a change.

**In TOGAF terms:** Outside the method: this keeps the tool that holds the Architecture Repository running. See [[ea-explorer-and-togaf]].

**The goal:** The installation is on the next release, with a full backup taken first.

> **Before you start** You need PowerShell in the installation's folder, and a DR pack made first (`eax dr-pack D:\dr`):
> if anything goes wrong, you go back from it.

## Steps

1. In PowerShell, in the installation's folder: `.\eax upgrade` (the DR check, the update, the smoke test) or `.\eax update` (the update alone).
2. The operations helper checks the release, then the update runs in the same window: a full backup, the maintenance page, the release, its database scripts, the check. Keep the window open.
3. **From 19.0.2 or older**: that release's `eax update` stops on Windows. Use 19.5.0's updater instead, as its release notes show: `git fetch --depth 1 origin tag v19.5.0`, `git archive -o work\next\eaxcli.tar v19.5.0 eaxcli`, `tar -xf work\next\eaxcli.tar -C work\next`, then `.\work\tools\uv.exe run --no-project --python 3.12 work\next\eaxcli\hostupdate.py --bootstrap --to 19.5.0 --root $PWD`.

## Check it worked

`.\eax update --status` shows the new version installed and no update failed or running; `.\eax test smoke` passes.

## If something goes wrong

- **The window was closed during the update**: `.\eax update --status` says where it stopped; `.\eax update --retry` runs that step again.
- **It failed and you want to go back**: restore the DR pack you made first (`dr\eax-dr -Pack <pack> -Install <new folder>`).
- **Refused from the web**: on Windows updates are started from PowerShell, not from System Admin › Updates.

## Related

- [Update to a new release](update-to-a-new-release.md)
- [Make a DR pack](make-a-dr-pack.md)
- [Upgrade from a release pack](upgrade-from-a-release-pack.md)
