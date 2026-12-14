# EA Explorer 19.0.1

Release of 14 December 2026: **the Lab put right, opened from this release, and the quick test**. Made on 14 Dec 2026.

## What is new

- **The Lab opens from this release**: Launch the Lab now opens the deploy repository's `lab` branch, which each release
  moves to its own tag, so the Lab always runs a published release, never work in progress (D1191).
- **The Lab starts reliably**: EA Explorer starts in the background whatever the browser editor does, with each part's
  memory limited and Docker below the editor's priority (D1177 to D1179, D1184); Documents has the memory it needs
  (D1182); a codespace made from an older prebuild still runs this release's scripts (D1188); the images come from a
  prebuild, so a new Lab is ready in about 10 minutes.
- **No maintenance page in the Lab**: while it starts, the Lab says *Starting* and turns into EA Explorer by itself
  (D1186, D1189); its tab opens when EA Explorer answers (D1183).
- **The quick test**: `eax test quick` and a **Quick test** card between Smoke and Full on the Self-test page: every API
  endpoint as every role, every page and journey, the database, the job queue and MCP, stopped at 15 minutes (D1190).
- EA Explorer Lite no longer waits 15 minutes for a sign-in service it does not run (D1176).
- The website: the guide videos on every page they belong to, the Lab's page with what you will see, and every
  published link checked by `eax site links` (D1173, D1180, D1187).

## Before you update

- A full EA Explorer upgrades from 19.0.0, backed up first (`eax upgrade`, the deploy page's Upgrade tile). Nothing in
  the database changes but the version.
- EA Explorer Lite: download the install file again from the deploy page's EA Explorer Lite tile.

## Decisions

D1174 to D1191 (docs/decisions.md).
