# EA Explorer 17.1.1

Release of 9 December 2026: **the Tutorials tab, and the full test put right**. Made on 9 Dec 2026.

## What is new

- **System admin > Self-test > Tutorials**: runs the tutorials suite on its own and shows each run's checks by
  tutorial. Every tutorial's files are downloaded from the tutorials repository, every lesson's loads are done in models
  of the run's own, and every answer file is read.
- **Filmed, only when asked**: tick **Film it** on the tab, or `eax test tutorials --film`. The loads are then done on
  the screens in a browser, and each group of tutorials is a video you can play and download on the tab. A full test
  never films.
- `eax test tutorials` runs the suite from the command line; it is part of every full test.

## Put right

- **17.1.0's full test could not record the tutorials suite**: the database did not take it, so the self-test stopped
  at the start. Migration 0141 lets it.
- **Installing an industry pack from GitHub answered a server error** when its model needed a metamodel of its own:
  that metamodel is now asked for and approved, as a Library Admin does, and the pack installs.
- Two tutorials (A-02 and M-04) planted a mistake EA Explorer only warns about; their files now hold mistakes the load
  refuses, as the lessons say, and A-02 explains the difference.
- When an API scenario fails, the self-test's report now says what the server said.
- The tutorials' downloads go through EA Explorer's safe web-address opener (http and https only).
- SonarQube no longer reads folders that are not EA Explorer's code (the Lite build, the video tools, the
  documentation working copy), and four regular expressions and the operating models' form were tidied as it asked.

## Before you update

- A full EA Explorer upgrades from 17.1.0, backed up first (`eax upgrade`, the deploy page's Upgrade tile).
- EA Explorer Lite: download the install file again from the deploy page's EA Explorer Lite tile.

## Decisions

D1133 to D1137 (docs/decisions.md).
