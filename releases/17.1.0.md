# EA Explorer 17.1.0

Release of 8 December 2026: **the tutorials**. Made on 8 Dec 2026.

## What is new

- **Tutorials**: learn EA Explorer by doing it, on the Protea Insurance sample data. 80 lessons in 14 paths:
  Foundation, ArchiMate in EA Explorer, Architect, Project lead and the TOGAF ADM, Portfolio and rationalisation,
  Technology, Business and strategy, Data, Risk and compliance, Model administrator, System administrator, Developer,
  Executive, and four Capstones.
- Each lesson is steps to read and follow, starting with Finding your way (how to search, get to a screen and get help),
  with its starting files to load from Excel and its answers to check your work against.
- Each path has a printed workbook (PDF).
- They are in the website's **Tutorials** section and inside EA Explorer, under **Documentation**. The lessons and their
  files are kept in their own repository, EA-Explorer-Tutorials (free to reuse under CC BY 4.0); this release's files
  are at its tag v17.1.0.
- `eax site pdfs --tutorials` prints the tutorials' workbooks alone.
- The self-test has a **Tutorials** suite: every tutorial file downloaded from the tutorials repository, every lesson's
  loads run in models of its own, every answer file read; the full test's summary page shows it on a card of its own.
- Nothing else changes: no new feature in the application, the database records the version only.

## Before you update

- A full EA Explorer upgrades from 17.0.2, backed up first (`eax upgrade`, the deploy page's Upgrade tile).
- EA Explorer Lite: download the install file again from the deploy page's EA Explorer Lite tile.

## Decisions

D1127 to D1131 (docs/decisions.md).
