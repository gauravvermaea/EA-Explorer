# Testing EA Explorer

How EA Explorer is tested, all of it: the code's own tests, the **self-test** inside a running installation, and the
**test bench** outside it. Decisions D522 to D525, D529, D575 to D582.

## Testing, simply (R2.0.1, D592, D593)

Two choices, from the screen or the command line, nothing else to pick:

| | From the screen | From the command line | What it tests |
| --- | --- | --- | --- |
| **Smoke test** | System Admin › Tools › Self-test › **Start the smoke test** | `eax test` | every role signs in, every main area answers, every page opens, the key journeys work once (a few minutes) |
| **Quick test** (D1190) | System Admin › Tools › Self-test › **Start the quick test** | `eax test quick` | the API, UI, database, jobs and MCP suites, stopped at 15 minutes: more than the smoke test, far less than the full test; a run stopped at its limit is not finished, so it does not pass |
| **Full test** | System Admin › Tools › Self-test › **Start the full test** | `eax test full` | every API endpoint as every role (allowed and refused), the database, security, then every page and every journey in a headless browser |
| **Upgrade test** (D1194, D1195) | the command line only (the Self-test page's Upgrade test card gives the commands) | `eax test upgrade`; `eax test upgrade --from 18.0.0` | the last published releases installed from GitHub in a folder of their own, given content and fingerprints, and upgraded to this code (main) straight and one release at a time, the smoke test and the checks after each step; `--from` goes from the release you choose through every release after it. The report and the Summary say which release went to which. Part of `eax test full` |
| **Release packs** (D1196) | the command line only | `eax release-pack make <version>`, `check`, `install`, `eax upgrade --pack`; the test: `eax test release-pack` | a release whole in one folder (files and every image), then installed and upgraded with no internet: see Before a release, below. The test is part of `eax test full` |
| **How do I test** (D1199) | the command line (the browser suite runs it in the full test) | `eax test howdoi` | every How do I page: done on the screens by a journey or its own steps, its screen opened, or said how it is tested (another suite, by hand, not yet); the last line is the coverage list's count |
| **Lifecycle test** (D1198) | the command line only | `eax test lifecycle`; `eax test lifecycle --from 19.0.2` | backups, restores, DR and upgrades end to end on an installation made as a site makes it, with eax commands only: installed, its DR pack, upgraded to this code, rolled back from the DR pack, the old release's backup on the new code, a full backup and restore, the backup cases, the DR drill, an update that cannot happen. Each scenario a result of its own. Part of `eax test full` |
| **Delete test results** | Self-test › History › a run's Delete, or Delete all test results... (and Keep test results N days) | `eax test delete 12`, `eax test delete all`, `eax test delete --older-than 30` | each run's test data, results and screenshots, report, log and videos, for good; old runs also go by themselves after the days set (default 30) (D610) |
| **Keep only the summaries** | Self-test › History › a run's Keep summary only, or Delete the detailed files, keep the summaries...; Self-test › Summary › Keep the summary only...; Command centre › Schedules › Scheduled upkeep (Clean up now, or every night) | `eax test prune 12`, `eax test prune full-3`, `eax test prune all`, `eax test prune --older-than 14` | only the detailed files: reports, logs, videos, scanners' reports and screenshots, and the SonarQube, backup and restore and dev check results run by themselves; each run's counts, results and summary stay, and each full test's summary page (D825) |
| **The full test's summary** | Self-test › **Summary** (a card a step; Download the summary page) | `eax test summary`, `eax test summary full-3`; the page is `work/tests/full-<time>/index.html` | each step of the last `eax test full`: the dev check, the code coverage of our code as a ring, the self-test, the security gate, the attack test, the backup and restore test and SonarQube (D825) |
| **The backup checks** | Self-test › Detailed › Backups (the last part of Full) | `eax test backup` | an infrastructure and an application backup, each restored into a scratch copy and counted, then removed; nothing live is touched (D608). Until they pass, the Backups page shows the commands instead of its buttons |
| **The backup and restore test** | the command line only | `eax test backup-restore` (or `eax test restore`; the end of `eax test full` from the command line; it asks nothing) | synchronous, one command after another from eax itself: a backup B1; a project and models with content of every kind; a backup B2; B1 restored (all of it gone), B1 again (the same), B2 restored (all of it back), every database's rows and every file's checksum compared; then sign-in, search, new work, the jobs and the documents; random backup names, all removed when it passes; report in work/tests/backup-restore-<time>/ (R5.6-B1, D711; replaced R3.8) |
| **The restore drill (DR rehearsal)** | the command line only (not tested on the Self-test page) | `.\dr\eax-drill -Install <this folder> -Dr <new folder> -Temp <folder>` (`./dr/eax-drill.sh --install ... --dr ... --temp ...`) | the installation backed up and shut down; a copy built in a new folder from its own code (no GitHub) with eax-dr under its own Docker name, restored, every table and file compared, the smoke test; then the DR copy removed from Docker, both folders deleted and the installation started again; report in `work/tests/drill-<time>/` (R5.6-B2) |
| **A DR pack and a rebuild** | the command line only | `eax dr-pack <folder>`, then on the other machine `.\eax-dr -Pack .. -Install <folder>` | the real recovery: the pack holds the backup, the version, the env file and the code; eax-dr rebuilds and compares with the pack's fingerprint (docs/backup-disaster-recovery.md) |
| **The API harness** | Self-test › API harness | `eax test api GET /api/v1/models --as architect` | one call to any endpoint as yourself or a test role (reads anywhere, writes into test data only), its answer and a curl line; saved cases run by every self-test (R3.16, D662) |
| **Negative tests** | part of the Full test (API) | `eax test full` | every write sent bad JSON and a list instead of an object, every read an id that is not there, long names inside the test data: refused, never a server error (R3.9, D663) |
| **Code coverage** | Self-test › a run: the gauge, areas, trend and negative tests | the line at the end of `eax test` | the API's lines run against the goal of 90% (EAX_COVERAGE_GOAL); a warning under it, a failure if an area falls by more than 2 points (R3.9, R3.10, D664) |
| **Watch a run** | Self-test › a run going on › **Watch** (Stop the run there too) | `eax test watch [run] [--log]`, `eax test stop [run]` | the step now and what it checks, each check as it is recorded, each failure with its reason, the counts and the log, live (R3.2, D666) |
| **Run the failed ones again** | Self-test › History (or a run's results) › **Run the failed ones again** (tick *and the warnings* for those too) | `eax test failed` (the last finished run) or `eax test failed 12 --warnings` | only the checks that failed in that run, as the same roles, in fresh test data; the report shows each check then and now, and the earlier run is marked followed up when all pass (D605). A full run is still what counts for a release |
| **Delete the test data** | Self-test › Test data › **Delete all test data** (or choose items) | `eax test clean` | removes every run's test data for good (type DELETE); the reports stay |

Each run ends with a **functional health** (Healthy, Degraded or Not healthy, from its critical and non-critical checks), a ring chart in the report and on the page, and a summary at the end of `eax test`: counts per suite and every failure by name (D604). Each run: does not depend on the sample data or the industry packs, so it can start as soon as EA Explorer is up (D595); removes the test data earlier runs left (a run stopped by an error is closed first); starts a **test container**
of its own; makes the models, project and test accounts it needs (`self_test_<id>_<n>`); tests only inside them; writes
the report (History, and `work/tests/<run>/report.html`); and removes the container. Nothing else changes. Runs started
on the screen and from the command line are the same and show in the same History.

**Not tested on the Self-test page: backups, disaster recovery and upgrades.** The smoke and full tests started on the screen
never take a full backup, restore one or rebuild EA Explorer: those stop EA Explorer, so they are run by hand from the
command line, each asking nothing: `eax test backup-restore`, `dr/eax-drill`, `eax dr-pack` with `dr/eax-dr`, and
`eax test upgrade` (the rows above). The Self-test page says so and lists the commands. When to use a backup and when DR:
docs/backup-disaster-recovery.md.

What only the command line does: `eax test --reset-survival --confirm <name>` (a real reset that deletes all data, to
check settings survive it) and the older detailed options (`--suite`, `--role`, `--area`, `--journey`, `--pages-only`),
kept for scripts and CI but no longer shown.

## Before a release: what is tested, and in what order (14 Dec 2026)

How 19.0.2 was tested, and every release after it is (owner, 14 Dec 2026: "Lets first test the entire application
before we publish it"; "last 2 releases and whatever is on main branch"):

1. **Check the code in to main first**, so what is tested is what GitHub has: the upgrade test names it
   `main (<version>, <commit>)` and warns when the folder differs from GitHub's main or has changes not checked in.
2. **During the day: the quick test** (`eax test quick`, under 15 minutes) after each change, and the smoke test.
3. **Overnight: a clean rebuild and the full test in one command**, with the backup schedule switched off first so a
   backup cannot start in the middle (`eax schedule list`, `eax schedule off <id>`; on again afterwards). Either
   `eax clean-restart-full-test` (it deletes the data and starts fresh), or `eax clean-restart --wait-all`, then
   switch off any backup schedule the fresh start made (System Admin, and `eax schedule list`), then `eax test full`.
   The full test runs the dev check, the self-test, the security gate, the attack test, the backup and restore test,
   SonarQube, the release test, the **upgrade test** (the last two published releases installed from GitHub and
   upgraded to this code (main), straight and one release at a time; also from 19.0.0, the first of 19, straight, D1253), the
   **release pack test** and the **lifecycle test** (D1198). Its Summary (Self-test › Summary, and
   `eax test summary`) has the table **The upgrades proved: to main (version, commit), from …**, one row per start.
4. **The Lab, from the release**: launch it from the website (Launch the Lab), wait for the first start (15 to 20
   minutes), check EA Explorer opens (from the Ports tab, port 8000, if no tab opens by itself), stop it and open it
   again (a few minutes), then delete the codespace.
5. **Release packs**, on a machine with internet: `eax release-pack make <version> --out <folder>`, then
   `eax release-pack check <pack>`; on a machine with no internet (or the network cable out): the pack's install script
   into an empty folder, and `eax upgrade --pack <pack>` on an installation one release behind.
6. **Then publish** with the release script; after it, `eax test release --published` checks the release as people
   get it, and `eax upgrade` on an installation one release behind upgrades over the internet.

Any other release, any time: `eax test upgrade --from <version>` proves every release from that one up to main.

## Every kind of test

| What | What it covers | How to run it | Who runs it | Where the results go |
| --- | --- | --- | --- | --- |
| **Unit and API tests** (pytest, `services/api/tests`) | the API's code, permissions, migrations' SQL, the eax command's help in every form, the test bench's own code and data | `cd services/api && pytest -q` (lint: `ruff check .`) | developers; CI on every change | the terminal; CI's log |
| **draw.io plugin tests** (`deploy/drawio/tests`) | every message between EA Explorer and the draw.io plugin: stencil, placing, binding, lines | `node deploy/drawio/tests/tests.cjs` (Playwright); CI checks the plugin's syntax | developers | the terminal, screenshots in that folder |
| **Help catalogue and documentation tests** (`test_help_catalogue.py`, `test_documentation.py`, `test_eax_help.py`) | every page, tab, field and button has on-screen help; every document is in Documentation; the eax help is the same in all four forms | with pytest; `python3 tools/help_inventory.py --missing` lists what has no help | developers; CI | the terminal |
| **Self-test, from the browser** | the running installation from inside: smoke or detailed (API, UI, database, security), every page, journeys | System admin › Self-test | Super Admins, IT Admins | Self-test › History, the HTML and Excel report, MCP `test_results` |
| **Self-test, from the command line** | the same | `eax test`, `eax test --detailed` … (below) | admins; CI | the same, and the exit code |
| **Test bench, CI only since R2.0.1** ([testbench.md](testbench.md)) | the same checks from another machine, as people reach it, in Chromium, Firefox, WebKit and Edge | `eax testbench --target https://<host> --i-own-this` | admins, testers; CI | `testbench/reports/<time>`: report.html, report.json, junit.xml; also Self-test › History |
| **Install test** | the deploy wizard installs a working EA Explorer | `eax testbench install --answers <file> …` | CI nightly; before a release | the test bench's report |
| **Upgrade test** | an update keeps the data, moves the version and the database migration | `eax testbench upgrade --from <tag> --to <tag> …` | CI nightly (from the previous tag); before a release | the test bench's report |
| **Cross-browser** | every page and journey in each browser | `eax testbench … --browsers all` | CI nightly; testers | the test bench's report, by browser |
| **Load test** | response times (p50, p95, p99), errors and throughput under N people | `eax testbench load --users 50 --minutes 5` (k6) | CI nightly (short); before a big roll-out | the test bench's report; thresholds in `testbench/thresholds.json` |
| **Security scans** | headers and cookies, the front door, pip-audit, OWASP ZAP baseline, Trivy on the images | the self-test's security suite, or `eax testbench --suite security` | admins; CI | the reports' security section |
| **Attack test** (R8.2) | the security suite, then tools that try to break EA Explorer, each brought up to date first: an OWASP ZAP full scan, API fuzzing (Schemathesis), Nuclei on every container's ports, Semgrep and Gitleaks on the source | `eax test attack`, and in `eax test full` from the command line (an hour or more; a laptop, or an installation with `EAX_ATTACK_ALLOWED=yes`; `--no-attack` leaves it out) | admins, before a release | the run's report; each tool's own report in its folder; [the security and performance testing guide](site/guides/test-security-and-performance.md) |
| **SonarQube scan** (Release 8) | bugs, vulnerabilities, hotspots and code smells in the whole repository | `eax test sonar`; `eax sonar open` to look at the last results | developers | `work/tests/sonar-<time>/report.md` |
| **Benchmark** (R5.18) | the test model filled, every read timed, then k6 with many people at once, against the last release | `eax test performance [--size S] [--users N] [--minutes M]` | admins; CI nightly | the run's report; Self-test › Performance |
| **Reset-survival** | settings in `persist/` outlive a real reset (DELETES ALL DATA) | `eax test --reset-survival --confirm <name>`, or the test bench's `--reset-survival` | Super Admins, on a laptop or a test installation | Self-test page; `persist/test-results/` |

### CI: what runs when

| When | What |
| --- | --- |
| every push and pull request | API lint and tests (with the test bench's own tests), the web build, the compose files and images, the plugin's and the k6 script's syntax, the test data as built, and the test bench's **API and UI suites** against EA Explorer started on the runner |
| nightly (02:17) | the test bench: a clean **install** with the deploy wizard, **every browser**, a short **load** test, and an **upgrade** from the previous tag |
| a version tag | the release check and the GitHub release with its notes |

The rest of this page is the self-test in detail. The test bench has its own page: [testbench.md](testbench.md).

## The self-test (inside)

The self-test checks a running installation from the inside. It is for **Super Admins and IT Admins**, on
**System admin, Self-test** or with `eax test`. Decisions D522 to D525 and D529; build notes in
[phase-36.1.md](phase-36.1.md).

## How it stays safe

Each run gets an id (the first 12 characters of a guid) and makes its own **fixtures**:

| Fixture | What |
| --- | --- |
| `self_test_<id>_1` | a model from ArchiMate 4 with a few capabilities, application components and relationships |
| `self_test_<id>_2` | a child model of `_1` |
| `self_test_<id>_3` | a project that uses `_1` |
| `svc-self-test-<id>-<role>` | a test account per role, with a token valid for one day (revoked when the run ends) |

Every fixture is recorded in `tests.test_fixtures` with its run. The tests change only these; standard screens and other
models are only read. Runs can be repeated as often as you like: new ids, new fixtures. Fixtures are hidden from model
lists (tick **Show self-test runs** to see them), from quality measures and from KPIs. Usage figures and backups still
count them until they are purged.

## The test runner

Self-tests run in a container image of their own, the **test runner** (the API's code, Chromium for the browser tests
and the security scanners; about **1.5 GB**). **Nothing to build by hand** (owner, 11 Nov 2026, D584):

- **Every test prepares it first**: Start on **System admin, Self-test** and `eax test` (any suite) run
  `docker compose --profile test build testrunner` before the run. Docker's layer cache makes that a few seconds when
  the image is current; it is rebuilt when the code or the version changed (the image is tagged with the version, so an
  older version's runner is never used). The first time takes 5 to 15 minutes and needs the internet; the page and the
  console say "Preparing the test runner...", then the run starts by itself.
- **Built in the background after every start or update** (on by default: `testrunner_auto_build` in
  `persist/settings.json`; the box is under Advanced on the Self-test page), so a test right after `eax up` or
  `eax clean-restart` does not wait. It takes about 1.5 GB of disk.
- **Advanced › Rebuild the test runner** on the page (`eax test --build`) is there for the rare case it is wanted on
  its own; its steps and log show live, with Retry.

## Running a test

On **Run**, choose:

- **Smoke test**: every role signs in, every main area answers, **every page opens** (as Super Admin) and the three key
  journeys work once (model content, quality and duplicates, the project's iteration). 2 to 5 minutes.
- **Detailed tests**: tick API, UI, Database and Security. UI runs **headless on the server**, or tick
  **Watch it in this browser** to see it in a frame on this page with a step list (keep the tab open).
- **Pages only**: just the page sweep. **Journeys**: tick some to run only those (none ticked: every journey).
- **Role** and **Area** narrow either kind.

Under the options, **The same from the command line** shows the exact `eax test` command for what you picked, as you
pick it; choose how you type eax (`.\eax`, `./eax.sh`, `.\eaxpy`, `./eaxpy.sh`) and press **Copy**. The folded
**From the command line** section lists every option of `eax test` and its examples, read from the command-line help, so
it is always the same as `eax help test` (D578). Each run in **History** shows the command it equals.

### Every page (D575)

The page sweep opens every top-level page of EA Explorer on the run's own model and project, then every group, tab and
sub-tab each page shows (the navigation registry and the tab bars), and nothing of anyone else's. Each page must render
(no script error, no server error from the API, not "not found"), show a heading, and open help on F1. The report says
**pages opened N of N**. The break-glass sign-in, the heartbeat and the SQL window are skipped, with the reason.

### Journeys (D576)

Journeys click, type and save like a person, only inside the run's `self_test_<id>_n` fixtures: model content (create
an Application Component in a form, find it, its changes and history), quality and duplicates (find the seeded pair and
merge it), the project (Transition Planning, the frozen phase, back to Full cycle, the iteration history), help and
documentation (F1 and the documentation search), admin (an admins-only banner and a schedule, made and removed; the
real banner and schedules are put back afterwards), the drawn view (headless only, as draw.io's editor is on its own
origin: drop, bind, create through the pop-up, draw a line, name it with a key:value, undo, save, reopen), import (upload
testbench/data's good delivery, accept, undo), survey (make, send, answer as the run's architect, Excel) and child merge
(send self_test_<id>_2, accept as the parent's Model Admin, refresh). Each runs as every role allowed, then once as a role
that may not, who must find the button missing or disabled (D583). The smoke test runs the first three, once.

**Start** shows how long it should take and asks you to confirm. Then you see live counts, the current step and the
failures as they come, with **Stop**. Tests always start at once; there is no scheduling. A run whose test runner was restarted or removed (an `eax up` while it ran) closes itself as stopped within a few minutes, or at once on **Stop**: whoever runs a run touches `.alive` in its folder every 20 seconds, and a running run without one for 3 minutes is no longer being run (R2.64, D656).

## Results and the report

The report starts with the **coverage**: pages opened N of N, journeys, endpoints refused without a sign-in, reads
as every role, writes by area, database and security checks, each as passed out of run (D577).

**History** lists every run. **Results** shows each check with its outcome and the reason; for an API failure, *What was
asked and what came back* shows the request and the response; for a UI failure, a screenshot (and the video in the run's
files). Filter by outcome and suite. **Download report (HTML)** and **Excel** give the whole run; the report stays after
the fixtures are purged, marked "fixtures removed". Your language model can read the latest failures through MCP
(`test_results`).

## Cleaning up

Nothing is deleted automatically. On **Test fixtures**, filter by run, tick fixtures or use **All of this run** or
**All runs**, then **Delete selected** and type **DELETE**. This **cannot be undone**: the models with everything in them
(entities, relationships, values, history, tags, measurements, uncommitted changes, drawn views), the projects with
their documents, and the test accounts and credentials are removed for good. Only fixtures the self-test recorded are
touched. It runs as a task with progress and a log in **Tasks**, and the change log keeps the run and the clean-up.

## From the command line

```
eax test                     the smoke test (the default)
eax test --smoke             the same
eax test --detailed          every suite
eax test --suite api,db      chosen suites (implies --detailed)
eax test --role architect    one role;   --area models   one area
eax test --pages-only        only the page sweep (every page, group, tab and sub-tab)
eax test --journey duplicates   one journey by part of its name (repeat for more)
eax test --status            the run going now
eax test --last              the last run's results
eax test --report [run] [--xlsx]   save the report
eax test --fixtures [run]    list fixtures
eax test --clean <run|all> [--yes]   purge fixtures (asks you to type DELETE without --yes)
eax test --build             optional: only (re)build the test runner image (every test does this first)
eax test full                the dev check, the self-test with the attack test, the backup and restore test, SonarQube
                             (everything but the benchmark; --no-dev-check, --no-attack, --no-sonar leave one out; D823)
eax test security            the security suite alone (part of full)
eax test attack              the attack test: the security suite and the tools that try to break EA Explorer (R8.2)
eax test performance         the benchmark (never part of full)
eax test sonar               the SonarQube scan of the repository
```

`eax test` shows progress as it goes and exits non-zero when anything failed, so CI can use it (`--ci`).

## What each suite checks

| Suite | Checks |
| --- | --- |
| API | every endpoint in the OpenAPI description as every test role and with no role: allowed where it should be, refused where not, another model's content refused; **writes** area by area inside the fixtures (content, relationships, metamodel, surveys, the run's own token, a merge request) and the same writes refused to a role without the right (D577) |
| UI | every page opens, renders, has a heading and F1 help; journeys that click, type and save, per role allowed and refused (Playwright, Chromium; or watched in your browser) |
| Database | read-only: primary keys, the history guard on and every current version in the history, values stored as their attribute's type, pick-list values on their list, relationship attribute values within their mapping, drawn views bound only to their own model's entities, persist/ JSON valid, fixtures named after their run, indexes on foreign keys (a warning) |
| Security | headers and cookies, the front door refusing unsigned calls, pip-audit, the code and secrets scans, the attacks EA Explorer was reviewed against and forged or tampered tokens (R8.2), an OWASP ZAP baseline scan and a signed-in ZAP scan of the API, Trivy on our images; since D1235 also **whose data** (before every write on something of a model, a project or a person, the same call by the account with no role must be refused), **malicious uploads** (XXE and billion-laughs workbooks, a zip bomb, climbing file names, SVGs that run or load, HTML in a project's uploads, a logo, font or theme that runs) and **sign-in** (Keycloak's realm against a policy, and a test account really locked after too many wrong passwords) |
| Attack (on demand, R8.2) | the security suite, then an OWASP ZAP full scan, Schemathesis fuzzing the API as the run's Architect in its own test data (reads; writes only on the run's own things; never DELETE, admin, backup or download paths), Nuclei on every container's ports, Semgrep and Gitleaks on the source; each tool pulled at its newest first and its version in `attack-tools.json`; a high or critical finding not accepted in writing fails it; since D1235 also testssl.sh on the front door's TLS, Trivy's configuration scan of the Dockerfiles and the running containers' own settings (privileged, the host's network, the Docker socket, capabilities, open ports, root) |

## Settings survive a reset (D561)

`eax test --reset-survival --confirm <installation name>`, or the Self-test page's opt-in tick **"Includes a full
reset: deletes all data"** (Super Admins only, the same strong confirm as clean-restart). It writes a marker schedule
(off) and a banner marker (admins only, off) named `self_test_<run>` into `persist/`, runs a **real `eax
clean-restart`** (every database and the work folder are deleted; a safety backup is taken first), waits for EA
Explorer to answer again, checks that the markers and every other file in `persist/` survived byte for byte, and
removes the markers. The result is kept in `persist/test-results/<run>.json` and `.log`, so the reset cannot delete
it, and is listed on the Self-test page. It is never part of the smoke run or the default detailed run.

The same sequence runs in the normal test suite on a temporary folder (`tests/test_persist_schedules.py`): the real
cleanup code path, then init, then reading `persist/` as the operations helper does at start-up.

## The same tests from outside

The test bench runs these same checks (the same code, the same names and filters) from another machine, in any
browser, and adds install, upgrade and load tests: [testbench.md](testbench.md). Its data files (`testbench/data`) are
the self-test's too: the test runner reads them at `/testdata`.

While a test runs (D609, D610): normal users wait ("Environment test in progress"), admins see only the Self-test page, and the page and the command line show how many checks are left.
