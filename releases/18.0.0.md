# EA Explorer 18.0.0 (Release 18)

Release of 10 December 2026: **what 17.1.1 left open, put right**. Made on 10 Dec 2026.

## What is new

- **The tutorials are done on the screens**: every run of the tutorials suite does its loads on the screens (the
  Download and upload screen, Map the columns, Add, the Changes tab's Commit all), filmed or not, so it counts in the
  screens' coverage; what the screens did is still checked through the API (D1138).
- **The images check every month**, on the 1st, and it now sees every image: draw.io's and Superset's bases too, and the
  version published now, asked from the registry itself when Docker cannot say. Nothing is downloaded (D1140, D1144).
- **Findings in images EA Explorer does not build** (draw.io's, and the Docker command line in the operations helper)
  are accepted a month at a time and looked at in the monthly check: a fixed image is taken, never a package upgrade on
  top (D1139, D1142).
- **A new setup guide, Host names, DNS and DR**: the name people open EA Explorer at, its DNS records (or a hosts file
  to try it), the certificate (your organisation's, or your own for a test) and the DR site's name, with every command
  ready to copy; on the Setup page, the deploy page and in print (D1163).
- **Upgrades and rollbacks, rewritten**: one release at a time with `eax upgrade`, a DR copy tested first, never one
  container on its own; a new major PostgreSQL version is planned for, not yet needed (D1155).
- **The full test ends with two tables** (every kind of test: run, passed, failed, skipped; code coverage), with a
  totals line, and a failures file with the logs of each failure (D1158).

## Put right

- **The drill counted 6 documents fewer after the restore**: Documents went on emptying its trash while the backup was
  taken. Its own background work now stops while a backup, the backup and restore test, the drill or a DR pack runs, and
  starts again at the end; its web pages stay up (D1145).
- **The first sign-in after a restore could time out**: a restored database now has its statistics made before it goes
  live, and the test tries an account's first call once more, 30 seconds later, only when there was no answer (D1146).
- **Site sync**: a batch with an item that cannot be taken is failed, no longer committed with that item left out. It is
  tried again (3 times at once, then every 15 minutes) and the batches after it wait, so older content never goes over
  newer; Discard lets the next one go, and Site 1 sends a discarded batch's items again (D1147). Commit reads
  **Try again** on a failed batch.
- Every screen a lesson names is checked against the screens (D1148).
- **Uploading a file to a project could fail with "server error"** once the industry packs and sample data were in:
  finding a project's folder in Documents asked for the whole folder tree. Folders are now found with one query (D1160).
- **Search could time out for an Architect** in a large repository: the rights are now checked once per search, not
  once per row (D1154).
- **The documentation list and the code coverage page answer at once** (D1152, D1160).
- **System Admin > Tools**: a menu item with a sub-menu no longer closes when it is clicked after the mouse opened it
  (D1162).
- **Starting EA Explorer** says plainly when Reports, Documents and the rest could not be started, instead of saying
  everything was started (D1164); `eax clean-restart` no longer leaves a "fetch every image" setting behind in the
  window (D1159).
- **Tests**: runs started from the command line no longer show as Stopped; the backup test keeps Documents working for
  its own uploads; the tutorials wait for the screens before going on (D1153, D1156, D1157, D1161).
- SonarQube's last findings put right (D1143, D1162).

## Before you update

- A full EA Explorer upgrades from 17.1.1, backed up first (`eax upgrade`, the deploy page's Upgrade tile).
- EA Explorer Lite: download the install file again from the deploy page's EA Explorer Lite tile.

## Decisions

D1138 to D1164 (docs/decisions.md).
