# EA Explorer 16.0.0

Release of 3 December 2026: **EA Explorer Lite**, EA Explorer for one person on their own Windows desktop. Accepted by
the owner on 3 Dec 2026 after the release candidates 16.0.0-rc.1 and 16.0.0-rc.2 were installed and tried as a user
would.

## What is new

- **EA Explorer Lite**: for an independent consultant or a lone architect. It answers on this computer only
  (`https://localhost/`), asks for no sign-in, runs without Keycloak and with fewer, smaller parts, and needs 8 GB of
  memory. Models, projects, views, the library, reports (Superset), documents (Mayan), Monte Carlo and your own AI
  work as in the full EA Explorer, and it starts with the same sample models and projects as a laptop.
- **Frozen, not hidden**: what Lite does not offer (people and access, other sites, disaster recovery, the self-test,
  surveys, webhooks, calendar subscriptions and a few more) stays in its place, greyed out, saying "Not available in
  Lite".
- **The tray app**: an icon in the system tray to open, start and stop Lite, back it up now or every day to a folder
  you choose (a OneDrive, Google Drive or Dropbox folder takes it off the computer; the last 10 kept), restore it, and
  check it works.
- **The Lite install**: on the deploy page's EA Explorer Lite tile, one file to run. It finds or installs Docker
  Desktop, makes Lite's settings (every password strong and random, never shown), starts it, and puts the tray app in
  the Start menu.
- **A project on GitHub** (Lite): a project, its models and its documents kept in a GitHub repository of its own as
  small JSON files (100 rows to a file; a document over 40 MB in parts). Push whenever you like, get it back, or bring
  it onto another computer; your GitHub user name and token are asked for each time and never kept.
- **Your own theme** in your profile on Lite.
- **The images for Intel/AMD only**: EA Explorer's own images are published for linux/amd64 from this release (no ARM),
  so a release is built in a fraction of the time.

## Put right while it was tried

- The Lite install stopped before it began (a PowerShell variable in a message); the deploy page offered 15.0.0 on the
  Lite tile, which has no Lite, and now offers releases from 16.0.0 on; it always fetches a fresh install file.
- Lite's settings no longer carry the laptop's development password; its start no longer waits 15 minutes for a
  Keycloak it does not have; Documents on Lite is told how long a session lasts (it stopped at its start).

## Good to know

- **Windows only for now.** Lite on Linux and macOS may come later.
- **EA Explorer Lite and the full EA Explorer are not run on one computer at the same time**: stop one before
  starting the other (both use port 443).
- **Release 16.5 follows**: the owner tests everything, the full EA Explorer and Lite, and what it finds is put right;
  Lite's own documentation (How do I pages and the help) comes with it.

## Before you update

- A full EA Explorer upgrades from 15.0.0 one release at a time, backed up first (`eax upgrade`, the deploy page's
  Upgrade tile). Nothing changes for it but what is listed above.
- Lite is a new installation: the deploy page, EA Explorer Lite, Download for Windows.

## Decisions

D1078 to D1095 (docs/decisions.md).
