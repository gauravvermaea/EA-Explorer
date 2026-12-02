# EA Explorer 15.0.0: the pictures and the documentation

Accepted on 2 Dec 2026 (the owner: "I want to ideally close R15 today"). Release 15 brings all of EA Explorer's
documentation up to the product as it is now: every picture is taken again, every printed guide has its own version,
the website's pages are rewritten to one standard, every report explains how to read it, and four new books join the
printed guides. **Nothing changes in how EA Explorer works.** It upgrades in place from 14.10.1 with `eax upgrade`;
migration 0133 runs with it and records the version.

## At a glance

| | Before | Now |
| --- | --- | --- |
| Printed guides | 26, overwritten on each build | **33**, each with its own version, only the newest kept |
| Books | none | **4**: the project types guide, scenario planning and Monte Carlo, discovery, and the Architect's Bible in four parts |
| How do I pages | steps only | **283**, each with what is on its screen; the 9 developer pages worked through end to end |
| Report pages | what the report shows | **154**, each saying how to read it, what good looks like and what to do about it |
| Website pages | short, uneven | **76** concept, guide, integration, platform and role pages rewritten to one standard |
| Pictures | from earlier builds | **every one taken again** on this build, none skipped or blank |
| Screen help | 214 tooltips that only repeated their field | rewritten to say what each field and button is for |
| GitHub home page | 388 lines, every release listed | **about 95 lines**: what it does, how to start it, the key commands, where to learn it |

## What you will notice

### Every picture taken again (R16.1, D1063)

- `eax site shots` takes every How do I page's picture again on the build you run.
- It waits for the sample data (`--wait-samples`, 5 minutes by default) or says plainly that it is not loaded, instead
  of taking pictures of empty screens.
- It never keeps a picture of a page still loading: it waits until nothing on the screen says it is working.
- It ends with how many pictures were taken, skipped and failed, and fails unless every one was taken.
- `--only "a,b"` takes some pages again; a name that is no How do I page stops it with what was wrong.

### Every guide with its own version (R15.1, D1067)

- Each printed guide carries its own version: "Version 2, 2 Dec 2026, for EA Explorer 15.0.0" on its cover, in every
  page's footer and in About this guide, which lists the chapters that changed in that version.
- A guide is printed again only when its content changed (`eax site pdfs`; `--all` prints every one).
- The file names carry the version (`EA-Explorer-09-architects-v2.pdf`) and only the newest is kept, in `documents\`
  and on the website; `documents\README.md` and the website's Printed guides list each with its version and date.
- The website keeps only the folder of the current release.

### Four books (R17, R18, R19, R23, D1070)

Printed as guides 27 to 33 and on the website:

- **27. The project types guide.** All 19 kinds of project (from a transformation to agile sprints, risk and security,
  data governance and the EA capability), each with what it is for, when to choose it and when not, its models and
  their roles, its phases and views, who it starts with and how it ends; a decision tree for choosing; government
  organisations and the Government Reference Model.
- **28. Scenario planning and Monte Carlo with your AI.** The nine-step scenario planning study and its four templates,
  the games and how to read their results, scenarios of the model compared and scored, and Monte Carlo studies of
  roadmaps, business cases, risks and options, with how to read P80, the S-curve and the tornado honestly. Worked
  through on the Protea build or buy sample.
- **29. Discovery with your AI.** Import sources (OData feeds, pushes with the Python kit, documents read by AI,
  folders), a run step by step, and enterprise discovery projects run by your own AI: sign-ins tested then forgotten,
  NOT FOR AI respected, Found in, every run tagged, every finding reviewed.
- **30 to 33. The Architect's Bible**, in four parts:
  - *In a project*: setting a project up, then each phase of the TOGAF ADM and Requirements Management taught in our
    own words, then done on screen;
  - *In a model*: finding and changing content, committing, the metamodel, views and drawing, versions and tags,
    quality, reports, bringing data in and out;
  - *The library, reference models and your AI*;
  - *Worked examples*: Fynbos Mutual's digital transformation from the first click to sign-off, then Ridgeview City
    Council and Karoo Re where they differ.

  Every chapter is followed by its screens: the How do I pages with their pictures and every field and button.

### How do I pages say what is on the screen (R15.2, D1065)

- Each of the 283 pages lists its screen, tabs, pop-ups, buttons and fields with what each does, from the same help the
  screens show.
- The nine developer pages are worked through end to end, in curl and Python, with the sign-in and permission each
  call needs, every refusal and what to do, paging and limits: getting a token or API key, calling the REST API,
  receiving webhooks and checking their signature, service accounts, revoking a token, connecting your AI assistant,
  Power BI and Excel on the OData feed, and pushing data with Python.

### Every report says how to read it (R15.3, D1065)

All 154 report and view pages name their dashboard's charts and columns, and say what good looks like, what to watch
for, what to do about it, the data the report needs and what it cannot tell you.

### Every website page to the same standard (R15.4, D1071)

- **20 concept pages**: each with an example on the sample data (Protea Insurance, Fynbos Mutual) and the mistakes to
  avoid.
- **23 guide pages**: each with why to do it, the steps, how to check it worked, what can go wrong and an example.
- **11 integration and 9 platform pages**: each with a worked example (curl, Python or the commands) and what can go
  wrong.
- **8 role pages**: each pointing to the books for that role.
- No paragraph repeated across pages; the kinds of project page lists all 19 kinds; the front page's counts current
  (33 guides, 58 standard views, 19 kinds of project).
- The **screen help**: 214 tooltips that only repeated their field ("The date.", "Why.") rewritten to say what each
  is for.

### Installing from the deploy project (R15.5, D1068)

- The install guide (03) has chapters on deploying from **EA-Explorer-Deploy**: the deploy page, its script, the
  ready-made compose files, and the cloud (AWS and Azure).
- The day-to-day operations guide (05) covers backups, DR, testing and passwords with the deploy project.
- The deploy project's README links to these guides on the EA Explorer website; it carries no copy.

### A Features page (R16.3)

The website lists everything EA Explorer does, area by area, made from `docs/capabilities.md`.

### A smaller GitHub home page (D1074)

- `README.md` now says what EA Explorer is and does, how to get it running (the deploy repository, GitHub Releases,
  or three commands on a laptop), the important commands, and where to learn it.
- Every release in short is in `releases/README.md`.
- Running EA Explorer yourself in full is in `docs/running-on-a-laptop.md`.
- The previous README is kept whole as the detailed summary: `docs/readme-in-full/README.md`.

### Smaller things

- `docs/mcp.md` shows `<your token>` instead of a development token.
- The website builds from a copied folder that has no `version.toml` (it uses the code's own version).
- `tools/release.py` adds `releases/README.md` to a release's commit.

## Before you update

- **The printed guides have new file names** (`EA-Explorer-<id>-v<version>.pdf`). A link to an old file name finds
  nothing; link to the website's Printed guides page instead.
- **The website's old release folder is removed**; `/site/index.html` points to the current one.
- **The GitHub home page is shorter.** Anything you linked to on it (the quick start, the backup commands, the
  releases table) is now in `docs/running-on-a-laptop.md`, `releases/README.md` or `docs/readme-in-full/README.md`.

## How to get it

- **An installation**: `eax upgrade` (or the deploy page's Upgrade tile), from 14.10.1.
- **A laptop from this repository**: `.\eax up --wait-all` keeps your data; `.\eax clean-restart --wait-all` starts
  from nothing.
- **The website**: published from `main` to GitHub Pages.

## Decisions in this release

| Decision | What was decided |
| --- | --- |
| D1062 | The upgrade work (Release 22) is done in every release that builds new features, not as a release of its own |
| D1063 | Every picture taken again, none skipped or blank, waiting for the sample data |
| D1064 | Changes pushed to git in small batches; each printed guide (PDF) on its own |
| D1065 | The documentation better everywhere: How do I pages in detail, every report explained, install and run with the deploy project |
| D1066 | No separate tags or releases for parts of Release 15: one tag at the end |
| D1067 | Each guide has its own version; only the newest is kept |
| D1068 | The deploy project's chapters in the install and operations guides, linked from the deploy project, never copied |
| D1069 | Release 15 accepted as 15.0.0 |
| D1070 | The four books written and printed as guides 27 to 33; the Bible's screens in its chapters, not an appendix |
| D1071 | Every website page and the screen help to the same standard, and kept so |
| D1072 | Release 20's videos: two folders, a folder and a text file for each video, uploaded to YouTube by a script |
| D1073 | No more test runs before a release: EA Explorer ships with what it has |
| D1074 | The GitHub home page made small, about what EA Explorer does; the releases and the details moved |
| D1075 | The videos (Release 16) before the final publish (Release 17); the releases numbered in order, with no gaps |

## Known

- The How do I pages other than the developer ones keep their steps as they were, with their screen's help added
  (the owner: they do not need the developer pages' depth).
- Seven How do I pages have no numbered steps (the developer reference pages); they get no video in Release 20.
- No tests were run for this release (D1073). The tests written with it (the books, the website pages, the screen help,
  the front pages, the website's version) are in the repository and run the next time a test run is chosen.

## Next

- **Release 16: the videos** (was Release 20). One command makes them all (`videos\make-all.ps1`): an instructional
  video for each How do I page and the stories, each in a folder of its own with its text file; another uploads them to
  the YouTube channel (`videos\upload-youtube.ps1`); then the website links each page to its video.
- **Release 17: the final publish**, to both repositories (was Release 24).

The releases are numbered in the order they are built, with no gaps (D1075).
