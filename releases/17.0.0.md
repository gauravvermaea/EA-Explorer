# EA Explorer 17.0.0

Release of 7 December 2026: **the videos**, and **operating models** in projects. Accepted by the owner on
7 Dec 2026.

## What is new

- **The videos**: an instructional video for each How do I page, told as a short story by the person who needs it
  (who they are, what they want and why, then the steps, the screen following each one), and the stories, Northwind
  Insurance modernising its claims among them. They are on the YouTube channel,
  [@ea-explorer-os](https://www.youtube.com/@ea-explorer-os), in sections and playlists; the website's Videos page
  points to it. The videos go up a few a day (YouTube's daily limit), so each page links its own video as it arrives.
- **Operating models** in projects (Business > Operating models): how a part of the organisation delivers its value
  promise, on one page: the triggers, the process lanes and the outputs, the teams, governance and its cadence,
  escalation, the measures, the risks and controls, and the suppliers, locations, information and systems along the
  foot. Every area is a list you add to. A current state, any number of transitions and a target state; compare two
  and the gaps show in orange, and the ones you choose become tasks. Export to PDF, PNG or PowerPoint, keep a state
  as a template for every project. The sample project has one: Protea's motor claims today and in 2028.
- **The website's addresses stay the same** from release to release (no version in them); each page still names the
  release it describes, and an old address with a version in it opens the same page.
- **EA Explorer's logo** on the browser tab and in the top bar (your organisation's own, from System admin >
  Branding, still takes its place), and on the website.
- **The Windows installers fit every screen**: they scale with the computer's display setting (125%, 150%) and can be
  resized or maximised, the full EA Explorer's and Lite's both.
- **Industry packs from GitHub**: new industry packs no longer need a new version of EA Explorer. A Library Admin or
  Super Admin presses **Check for packs** in the Model library (Industry packs from GitHub) at any time: EA Explorer's
  own repository's industry-packs folder is read, and any other GitHub repositories added as sources, as many as
  needed. Each pack shows as new, an update or installed; Install checks every file before keeping it and shows the
  pack as tiles in the library. A sample dummy pack is there to try it.
- **The upgrade test checks what a release brings**: after upgrading from the release before, it makes an operating
  model through the upgraded API and reads it back, so the code, the tests and the database are checked together.

## Good to know

- The operating models' How do I video and its picture on the website follow after this release.
- The three API checks of the self-test with no answer (16.5.0) are still open.
- **Release 18 follows**: more industry packs.

## Before you update

- A full EA Explorer upgrades from 16.5.0, backed up first (`eax upgrade`, the deploy page's Upgrade tile): the
  database gains the operating models' tables.
- EA Explorer Lite: download the install file again from the deploy page's EA Explorer Lite tile.

## Decisions

D1102 to D1118 (docs/decisions.md).
