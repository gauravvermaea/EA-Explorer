# Handover

The state of the work, for whoever picks it up next: a person or another AI with only this repository (R5.16; owner,
13 Nov 2026: "what happens if I need another ai to work on this"). **Updated at the end of every working session.**
Read [AGENTS.md](../AGENTS.md) first, run `eax dev check`, then read this.

Last updated: 1 Jan 2027, 22:30. **19.6.1 released and closed** (D1392, D1397); the server's full test of it stopped at tutorial I-03 (D1396, fixed): run it again. Before that: 16:30, **19.6.1 accepted** (D1392): the server's full test of 1 Jan 2027 passed 5,602 of 5,874 (99.9%); the owner publishes it with documentation\release-19.6.1\publish-19.6.1.ps1 (one script, Lite included). See What was just done.

Earlier: 28 Dec 2026, 17:55. **Backups, restores and upgrades**: the full test of 27 Dec 2026 failed the upgrade, release pack and lifecycle tests (backup and restore and the release test passed); every cause has its fix in the code, checked on the laptop: D1317, D1319, D1320, D1321. The next clean full test proves them; work\tools\run-release-tests.ps1 runs only those tests (backup-restore first). D1331: SonarQube's 5 issues in the demo's code fixed. D1332: the 30-minute demo (youtu.be/N18JiQhTgUY) on the website, the GitHub page, the tutorials, the clickable demo and the videos site (its page made again: 16 demos and a Labs tab). Waiting: the owner's clean full test; then eax site build and the pushes. Later: tutorial videos with each book; the clickable demo's screens that do not work yet (owner, 17:47: "we will fix demo ui later").

Earlier: 28 Dec 2026, 16:40. **D1329, the clickable demo** (EA-Explorer-UI, beside this repository): EA Explorer's own screens built by services/web/demo/build.mjs with an API in the browser (services/web/demo/api) and sample data from the product's seed (make_seed.py into seed.json), signed in as the EA Administrator. Working: start page, Architecture Work, Model admin, Project admin, a model's content and commits, a project's pages and documents (the DMS), Users and roles with the Keycloak role mapping and a Keycloak page. Still to answer (docs/todo.md): reports, views, quality, metamodel editing, the repository pages, documentation, notifications, MCP and the System admin pages; they say "This is not in the demo yet". The rule in AGENTS.md: every new screen gets its demo data in the same piece of work, then work\build-demo.ps1 (Docker) and EA-Explorer-UI\push-demo.ps1. D1328's hand-made pages are replaced.

Earlier: 28 Dec 2026, 15:30. **D1327, a new tutorials path, I · Industry packs**, built and tested, not yet on the laptop when the full test of 14:30 was running: four tutorials on the HR starter pack (I-01 find and read it, I-02 open its reference model, I-03 upload a model package, I-04 make it yours and compare), their starting files (tools/tutorial_files.py: files/I-03/i-03-soetdoring-hr.zip, files/I-04/i-04-protea-people-capabilities.xlsx), a self-test of each (eax/testing/tutorials_packs.py; I-01 skipped when GitHub cannot be read; never installs a pack) and test_d1327; the catalogue now 15 paths, 88 tutorials. The owner pushes EA-Explorer-Tutorials and this repository together (work\push-industry-packs-tutorials.ps1), then runs eax site build. Still to run from before: publish-hr-pack.ps1, the GitHub history posting until 0 to post, close-milestones.ps1.

Earlier: 28 Dec 2026, 12:45. The full test of 27 Dec 2026 (19.6.0: self-test 99.76%, 5,466 of 5,479 counted) found the fixes D1306 to D1321, all written with tests: D1317 and D1318 (Windows file lock on current.json; eax update --to a version not offered exits 1), D1319 (the lifecycle and upgrade tests build this code's images as published, with the docs baked in; shipped_docs.root never crashes), D1320 (test commands get a closed input; eax init takes its default at the end of input), D1321 (on Windows eax upgrade and Jenkins never ran the update the helper prepared: eaxpy now runs work/updates/host-run.json; the upgrade test updates the published 19.5.0 and 19.6.0 with this code's updater, HOST_UPDATE_FROM 19.6.1; the migration check is a warning for a published release). Then: D1322 GitHub release pages made from releases/<version>.md (tools/release_pages.py, work/release-pages.ps1: drafts that copy a published page, "Release 18" and "Release 17.0.2", deleted only on DELETE; 16.5.0, a draft only, published); D1323 every full test run published under the release it ran against (no version cutoff); D1324 each tutorial's last-updated date (git) under its card on the website, no "newest" block; D1325 the memory split (EA Explorer, the test containers, all; peak and average of each, CPU too), the build (git commit count, commit, branch) kept in each run's summary, a headline (release and build in bold, % passed, tests, passed, failed; "not passed" on the website), shaded table rows, Print or save as PDF, and the full test's last step "publish the results" (eaxcli/publish_run.py: eax site build, then releases/tests and the site committed apart and pushed; never pushes the owner's own waiting commits; EAX_FULL_PUBLISH=0 leaves it out; only a real run, never a test, writes or publishes a report; it never changes the exit code). Pushed by update-everything.ps1 (D1306 to D1321, packs, tutorials M-07 and M-08 with PDFs). Waiting for the owner to run, in order: work/publish-now.ps1 (D1322 to D1325 and the website with the 27 Dec report), work/push-remaining.ps1 (D1300, D1304, D1305 code never pushed, the Logistics pack files), work/release-pages.ps1, work/log-to-github.ps1 --post until 0 to post (the history backfill stopped twice on GitHub errors, at about D597 and D784), work/close-milestones.ps1, work/remove-old-images.ps1 -TestLeftovers -Containers -All, then the clean full test with the name eaexplorer.home.arpa (hosts line; eax clean-restart; eax hostname set eaexplorer.home.arpa; eax restart; eax trust; eax test full). Note for whoever runs the tests here: pytest stops at collection errors unless --continue-on-collection-errors is given. Before that, 18 Dec 2026, 20:15: D1236: virus scanning with ClamAV, off by default (EAX_SERVICE_ANTIVIRUS), a warning on the upload screens while off, "Scanned by ClamAV" on scanned files, the self-test switches it on, refuses EICAR, marks a clean file and switches it off again; migration 0149 (core.file_scans); manual tests 11-29 and 11-30. The clamav image (about 300 MB) is pulled by eax up even while off (the container is made, stopped). D1235: four more kinds of security test (whose data: the no-role account tries every write on someone else's thing; malicious uploads; testssl.sh, Trivy's Dockerfile scan and the containers' settings in the attack test; Keycloak's realm against a policy and a real lockout) and a zip bomb in deliveries refused (sheets.check_zip). Warnings to decide: no Keycloak password policy, 30 wrong passwords allowed. Next asked (being built): ClamAV, off by default with a warning, turned on by the self-test to check an uploaded file, a "scanned by ClamAV" mark on the file screens, and a manual test. D1234: the full test keeps EA Explorer stopped across the release, upgrade, release pack and lifecycle tests and starts it once after the last; the backup cases and the DR drill run once, in the lifecycle test (L7, L8), unless --no-lifecycle. Not done (owner chose 1 and 2 only): the older upgrade paths only when migrations or upgrade code changed. D1233: the full test watches every container's memory and CPU (docker stats every 30 s) and its summary (page, Summary tab, console) shows the peak memory, the test container's peak and the peak and average CPU, for the run and each step. D1232: clean-restart-full-test runs the SonarQube scan after the clean and before EA Explorer starts (test full then reports it and does not scan again; eax clean-restart scans nothing; eax test full scans with the installation running, as before); code coverage on by default again (laptop and Lite templates and the laptop's work/eaxexplorer.env say EAX_COVERAGE=on), --no-coverage switches it off for one test. Next asked: the DR drill, upgrade and release pack tests never running two installations at once (being looked at). Before that, 18:45. D1231: the self-test's Chromium started afresh every 25 journeys; code coverage only with --coverage (eax test full --coverage, eax clean-restart-full-test --coverage, eax dev check --coverage); the laptop's own work/eaexplorer.env still says EAX_COVERAGE=on until the owner changes it to off. Before that, 16:00. The full test of 12:02 (run 6, still running at 15:40: 4,285 passed, 9 failed) put right in D1230 (documents' list cached, mount looks time-boxed, five journeys); the dev check's two failures (lint, the PDF test's limit) too. Before that, 11:40. Built since the full tests of 17 Dec, **in code, not yet rebuilt or run** (the owner runs a clean full test next): D1221 to D1224 (the 19 failures of run 20261217T193200Z: API scenarios, browser journeys, merge back of a child's relationships, Documents' checksum at check-in, the testbench's Hosting values, accepted image findings), D1225 (a date and time on every line of eax's output), D1226 (Sonar S3516), D1227 (the OCR warning says more), D1228 (Documents' processes on System Admin > Jobs; more processes and threads on a server, the laptop as it is), D1229 (the database's cache memory on its Containers page; 2 GB and 6 GB on a server, PostgreSQL's own on the laptop; the db container is made again once at the next eax up). 18 Dec morning: after a clean start the sample data showed down while it was still loading (the sample projects step says nothing for over 30 minutes on a laptop busy with a test); a fix that reports each sample project as it is made is offered, not built. Asked and answered, not built: no general content cache (D943, D1229); a cache of committed results keyed by version only where Release 20's performance measurement shows a slow repeated read.

Earlier: 16 Dec 2026, 10:15. Release 19.5.0 goes out with what is in the code now (owner, 10:05: "even if we have bugs we will fix them in next release"). Built since the full test of 15 Dec: the D1203 fixes; the first five batches of the 19.6 tests (D1204, D1206 to D1208, D1211: 47 journeys doing How do I pages on the screens, as the Super Admin; their pages stay "view" in howdoi_check.py until the owner has seen them pass); eax test full --failed / --new (D1209); manual test areas 13 How do I by hand and 14 Changes for everyone (D1210, 15 areas, 213 steps); the marketing website's pictures (D1205). Not built: batch 6 (about 20 project pages: the project wizards, base, scenarios, gaps into work packages and a migration plan, maturity, a project's repository, a document from a template, folders, links, compliance review, extend, a model package upload): in 19.6. The owner's order, from documentation\release-19.5\ (kept there because a clean restart deletes work\): 1-site.ps1 (the guides and the website), 2-checkin.ps1 (the dev check, then every repository pushed in batches), .\eax clean-restart --wait-all, 3-test-new.ps1 (the new and changed journeys, then eax test howdoi), 4-release.ps1 (publish: tag, images, Lite, deploy repository, the release as people get it), and last, on its own, .\eax clean-restart-full-test. When he says it is released: mark 19.5.0 accepted (README, the releases list, the decisions, test_d1066, claude/continuity.md) and 19.6 starts with batch 6.

Earlier: 15 Dec 2026, 12:50. The dev check of 12:28 failed on tests not kept in step with the code: fixed (D1200). Every repository has a CLAUDE.md hand-over (EA-Explorer-Tutorials, EA-Explorer-Videos; the deploy repository's comes from deploy/repo/CLAUDE.md); claude/continuity.md has the hand-over of 15 Dec 2026, 12:50. Before that, 12:15. **19.6 is the remaining tests** (owner 11:47): the How do I pages still only opened, the workflows and the deeper areas (docs/todo.md). Before that, 12:10. Since 11:40 (all in 19.5, no 19.6): `eax test full --detach` / `eax test status` (eaxcli/detach.py); the manual tests on the website and area 12 Workflows; every How do I page as the Super Admin; ten more journeys (docs/todo.md). Before that: 11:40. **D1200**: the upgrade test goes back from a DR pack, never eax rollback; the DR check before each Windows bootstrap; the release test now fails when the installer would not pull an image the smoke test needs (the cause of the upgrade failures of 15 Dec 2026, a product bug the tests hid); L5 strict; every How do I page at least opened on its own screen (190 opened, 42 by journeys, 44 elsewhere, 15 by hand; /api/docs the one left); tutorials S-01, S-04, S-05 written again (EA-Explorer-Tutorials); manual tests 07 with the lifecycle and the DR pack by hand; the videos workbook has the new How do I rows. eax rollback stays in the product (owner: no code removed before the test). **The owner runs** `work\prepare-19.5.ps1` (it makes the videos, PDFs and website, runs the dev check and pushes all three repositories, then proves nothing is left), then `eax test full` at night, then publishes 19.5.0. Before that: 15 Dec 2026, 10:40. **19.5.0 built in code, not yet run** (D1196 to D1198): release packs (`eax release-pack`, `eax upgrade --pack`, `eax test release-pack`), eax update on Windows in its own window (eaxcli/hostupdate.py; releases before 19.5.0 use `--bootstrap`), the test runner pulled on a release installation (the full test of 15 Dec 2026: every upgrade route failed at the old release's smoke test), `eax test lifecycle` (backups, restores, DR and upgrades end to end, eax commands only, rolled back from a DR pack), the upgrade test also from 18, and the dev check's eleven failures and SonarQube's four. **To be run by the owner**: `eax site pdfs`, the dev check, `eax test full` (now hours longer: the release pack and lifecycle tests), then publish 19.5.0. Next: 19.6 (the How do I test and workflow tests, docs/todo.md), then 20 (role-wise demos).

Earlier: 30 Nov 2026, 17:45. **Built in code, not yet rebuilt or run**: the API scenarios, a suite of their own, `api-scenario` (D1019, D1022): 102 scenarios (49 positive, 53 negative) in services/api/eax/testing/api_scenarios.py, each the calls one screen makes in order, each making and removing its own data (what the API cannot delete is recorded as the run's test data, "kept"), the data read back and checked field by field, each refusal's status and words checked and nothing saved; documented in docs/api-scenarios.md, made by `python -m eax.testing.api_scenarios`; part of the full test, `eax test api-scenario`; the settings transfer ones only with --risky. The older API writes check their data the same way (71 more checks, D1019). Run 7's four API failures fixed (D1020): the coverage report kept two minutes; mayan.delete_cabinet made (it never existed, so every test project's folders and template copies stayed in Documents and Mayan slowed until it timed out), each run deletes the folders earlier runs left, for up to two minutes; template copies recorded before they go in their folder; the purge takes the create checks' "self_test_<run> ..." names and what the run built on its models (run 6's data was left by a foreign key). The owner's answers (D1021): the sample backup schedules start off; eax dev check makes the estate diagrams and the website first; the security findings, SonarQube's and the test keys stay as they are. Manual tests name no laptop folder (D1018). Next: a clean rebuild (api, ops, web, the test runner), then `.\eax test full` (the first run also clears Documents of earlier test folders); read the api-scenario results: a scenario that fails on a field name read back is a test to correct, a refusal with other words is discussed first. Before that, 07:30. **Run 6 (the night of 29 Nov)**: the nightly backup schedule broke the full test at 03:30 (D1014, fixed); the new pop-up sweep found real faults, fixed with the dev check's (D1015). Next: a clean rebuild, then `.\eax clean-restart-full-test`; run `python tools/build_estate_diagrams.py` and `python tools/build_website.py` first (the estate pages and the website are stale). Before that: **D1010, built in code, not yet rebuilt or run**: a screen journey for every pop-up: the self-test's pop-up sweep (eax/testing/ui_popups.py) opens every pop-up of every page after the page sweep, one result line each (title, fields with words, a greyed button's reason, pressed empty: the message on top and a red pointer, help, Escape closes), with every write answered by the test so nothing is saved; popups.json lists the 184 pop-ups of the code, its last line counts how many were opened; every pop-up of the code has a line of its own, icon-only buttons are found by their names, and it runs again as report-viewer (a save offered there is a warning). Before that, the same evening. **D1009, built in code, not yet rebuilt or run**: every greyed main button has a reason (181 titled from their conditions, shown under the button in a pop-up; a test fails on any without one); a refused save marks its fields on any form (markDom: the project wizard too); every required API field has its words on a screen. 75 screen files changed (titles only, besides ModelOps, Users, Versions). Before that, 19:40. **D1008, built in code, not yet rebuilt or run**: every error message tested (test_d1008_every_error_message.py: every hand-written refusal's words, the error codes, the screens' and API's labels, every form sent empty, a wrong kind in the address); a full page's refused save on top (PageProblems), a greyed button saying why (Modal); the self-test's negative tests add empty forms and wrong kinds in the address, its journeys a taken name, a bad pairing key and a greyed button. 48 refusals reworded keeping their words. Manual tests: 151 steps. Before that, 19:00. **D1007, built in code, not yet rebuilt or run**: plain error messages from the API (eax/friendly_errors.py) and the screens (src/errorText.js), shown on top of the pop-up with a red pointer at each field (ModelOps.jsx Modal and Field); New model says what is missing; the self-test makes models and projects from scratch, from the library and derived, through the API (testing/creation_check.py) and the screens (ui_flows.py), and fails a refusal with no words (negative.py); a run's screen-made models and projects are removed at its end (fixtures.adopt_named). The plan to the end of development is D1005 and D1006 (docs/build-phases.md, the Order row): Release 15 (pictures, documents, books and the website), R24 the final publish, Release 20 the videos ending with R20.9. Manual tests: 149 steps. Before that, 18:15. **Site pairing, finished for testing (D999 to D1003), built in code, not yet rebuilt or run by the owner**: risky tests and full site replication as their own suites and tabs on the Test runs page, the risky box on the Full test (D999; `eax test replication`, services/api/eax/testing/replication.py); `eax sync-demo out|in|clean` (D1000, docs/sync-demo.md, manual steps 02-18 to 02-20, the Full site replication tab's demo); pairing with localhost from a container (D1001, `reach()`); the New model 422 fixed (`CreateIn.icon`); Site pairings › Open (see and change a pairing), Copy with feedback, and What is sent with models, projects and the organisation each on a tab with its own filter (D1002); DR sync sends uncommitted changes, kept as their author's own on the DR copy, content sync still committed work only (D1003). Manual tests: 143 steps (02-21 to 02-24 new). Next: the owner rebuilds api, web and ops (clean), runs `git rm -r manual-tests/data` and commits, then tonight's tests (docs/todo.md). Before that, 15:00. **D998**: each manual test area stands on its own (its own data in its folder, Set up steps that load it into a model or project named for the area, one Clean up step at its end; the shared manual-tests/data folder is gone, 135 steps), and `eax test site-mirror` uses a model of its own (made, sent, deleted, committed back from the batch, checked, deleted) and makes EAX_REMOTE_SECRET_KEY when the config file has none. Before that, 12:30. **Also in 14.10.0 (D997)**: the manual test pack (manual-tests/, 12 areas; Self-test › Manual tests records the results; migration 0130 now adds tests.manual_results and 14.10.0 was frozen again), `eax sync-sim` and `eax test site-mirror` (in eax test full). Before that, 10:15: **Release 14.10 accepted as 14.10.0 (D996)**, with 14.9.0 inside it: version.toml 14.10.0, migration 0130, releases/14.10.0.md, frozen in released.json. This evening the owner runs the tests (docs/todo.md) on 14.10.0, then `python tools/release.py commands 14.10.0`. Before that, 10:00: **Release 14.10 built (D995), not yet run in a cloud**: deployment scripts only, no change to EA Explorer itself: `tools/cloud_spec.py` makes `deploy/repo/cloud/services.json` from docker-compose.yml (a test keeps them in step); `deploy/repo/cloud/terraform/aws` and `/azure`; `./eax-cloud` (deploy/repo/cloud/eax_cloud.py) runs Terraform and the one-off jobs (loader, dbprepare, setup, reports-init, selftest, app-backup); the front door's cloud template is made by tools/deploy_repo.py; `eax test smoke|full --url` (eaxcli/remote_test.py; without --url nothing changed); the deploy page's AWS and Azure tile; deploy/repo/guides/cloud.md; tests/test_r14_10_cloud.py. Next: the owner's dev check and commit, the deploy repository regenerated, then R14.10.8 in real accounts (docs/todo.md). Release 23 added: the discovery book (D994). Earlier the same morning: **Release 22 accepted as 14.9.0 (08:07, D989)**: version.toml 14.9.0, migration 0129, releases/14.9.0.md, README and capabilities, 14.9.0 frozen in released.json. Published as 14.9.0 only: v14.8.0 is never tagged; v14.9.0 holds 14.6 to 14.8 and 22 (D989). After the owner's tests: `python tools/release.py commands 14.9.0` (it prints the deploy repository's steps too). **Release 22 started (D982)**: upgrades from 14.8.0 on, one release at a time, each release with its own database scripts; released migrations frozen in services/api/migrations/released.json (14.8.0 is the floor), checked by test_d982 and `tools/release.py check`; a new release runs `python tools/release.py freeze <version>` when accepted, before tagging. Also built (D985): `eax upgrade --from <v> --dr-test smoke|full --test smoke|full` (the DR check, the update to the next release only, the final test; asks ROLLBACK or LEAVE on a failure), one release at a time in releases.plan and the updater, an installation from the deploy repository upgraded by pulling the release's images, dr/eax-drill --strict and --full-after, `eax test upgrade` (a step of the full test, skipped until a candidate v<version>-rc.N is published and the deploy repository tagged the same) and the deploy page's Upgrade tile. Release 21 closed (D983); Release 19's book covers Monte Carlo (D984). **These must be in v14.8.0** (the installed release's code runs its upgrade). Not yet run anywhere: the owner's dev check and full test. Still in Release 22: R22.3, R22.4, R22.6 to R22.9, R22.11, R22.13, R22.14 (the package and the seed and settings merge), R22.15 (--backup-to), R22.17. Before that: 28 Nov 2026, night. **14.6, 14.7 and 14.8 accepted by the owner (22:38).** Still to run (docs/todo.md,
Release 14.8): the website build, a clean restart, `eax test backup-cases`, `eax test ui`, `eax test reports`, `eax dev
check`, then `eax test release` (D980, new: the release as people get it); Publish images (GitHub Actions, run by hand),
the 11 packages made public, `eax test release --published`. Two repositories now: this one (code, docs, books, website,
images) and EA-Explorer-Deploy (how to run it: made by `python tools/deploy_repo.py --to ../EA-Explorer-Deploy`; never
edit it by hand). Files in .github cannot be written by the AI's tools: it puts them in work/to-github/ for the owner.
Earlier: 28 Nov 2026, morning. **To be run by the owner: `.\eax clean-restart --wait-all`, then `.\eax test full`** (a clean restart is needed: the layer is now the domain everywhere, D964, a breaking change with no migration). Built and not yet run: Release 14.6 (the layer renamed domain, D964; which version of a standard each metamodel item belongs to, D965; the ArchiMate version on the New model form, ArchiMate 4.0 only for now, and seven checks of the versions in the full test, D966); every backup file checked by its fingerprint after it is made and before it is restored, and eax check-backup (D968); the standard versions in model packages (D969); eax model-backup, project-backup, restore-project and app-backup --models/--projects (D970); eax test backup-cases, model and project backups and restores case by case, scheduled ones too, now in eax test full after backup-restore (D971); the OData feed checked against the database in the API suite (D972) and Release 14.7 (Monte Carlo, D956 to D963). The owner tests 14.6 and 14.7 later; meanwhile 14.8 starts (D973, D974): 14.8.1 our ten images published and the deploy repository (the owner makes the repository and the Docker Hub account, and connects the folder), 14.8.2 the deploy wizard website for laptops and servers, 14.8.3 for AWS, Azure and DigitalOcean. Before that, 27 Nov 2026, afternoon: **Release 14.5 is accepted and closed, 14.5.0** (D955): the full tests' bugs
fixed (D931 to D954), coverage over 85% (API 87.3%, screens 93.4%, jobs 85.9%), the DR drill passed (10 minutes to
recover); the full test runs again at night (the owner). The GitHub home page (README.md) and capabilities.md now say 14.5.0, and `tools/release.py check` and a dev check test fail when a release leaves them behind (D956). Next: Release 14.6 (domain from the start: **built 27 Nov 2026, D959, D964**, a breaking change, no renaming migration; everyone makes a clean restart; to accept: the full test, fix, release), Release 14.7 (Monte Carlo: **built 27 Nov 2026, D962**, migration 0127, the project's Monte Carlo tab, nine MCP tools; tested with 14.6 in the night's full test), Release 14.8 (a separate repository for deploying: a docker compose file and the deploy guides, D961; this repository is not moved). Before that: **Release 14 is accepted and closed, 14.0.0** (D922): stabilisation; after a clean restart the dev check (2,646 passed), backup and restore, SonarQube (nothing to fix), the security gate (none failing) and the DR drill (9 minutes to recover) pass, and the self-test passes but for one known check, every report opens (R14.5.19). Releases 9 to 13 accepted earlier (13.0.0, D900; 12.0.0 closed as unstable, D897). The order now: **14.5** (coverage, journeys for every screen, then the reports made fast), **22** (upgrading a running installation, D913 to D919), **21** (deploy), **15** to **20** (documents, pictures and website, the books, the videos with the Videos page R20.1, D920).
command-line option documented (accepted), **14** stabilisation (the bugs, R14.n, were R12.n), **15** the documents, **16** every picture and the website (D873), the books **17**
(project types), **18** (the Architect's Bible, D861, D862) and **19** (scenario planning), **20** the videos. Until Release 16 no
documentation for users changes (D850). Push after each change (D853).

**Release 9, to be run by the owner in one go (22 Nov 2026: "build all these I will test eevrything in one go")**:
`.\eax clean-restart` (docker-compose.yml, the api, web and ops images changed), `.\eax jenkins up`, `.\eax test
jenkins` (R9.13), `.\eax test commands` (R9.14), `.\eax images` (R9.12), the hand checks of R9.7 in
docs/manual-tests.md, the themes (R9.5: System admin > Branding, then My look), an MCP client asking docs_search
(R9.3), and last `.\eax test full` (R9.10: the DR drill is now its last step; hours). What fails goes to Release 14.
Known before the run: R14.18 (four Jenkins pipelines that can never run, found by eax test jenkins).

**Pick up here (25 Nov 2026, Release 14.5 under way):**
- The measures are set (D926): the API (eax/api/) to 90%, the screens to 90%, both warnings under the bar; background
  jobs shown on their own; what one installation cannot test is left out and listed. The full summary page has a
  "Not covered yet" card. Baseline (run 10, 11:25): API 78.6% (80.0% with the self-test's controls out), jobs 50.4%,
  screens 49 of 215.
- Run 12 (25 Nov 2026, 13:42): API 83.3%, jobs 53.7%, screens 77.3%; its failures fixed in the testing code (D926).
  Open: the key questions tab lists none after "Key question added." (a likely product bug, to discuss once the next run
  says whether the server or the screen holds it back); the menu bar journey's "Wizards" once (a menu left open).
  The app's Summary screen and coverage pictures now show the API, the jobs and the screens (web: needs `eax up`).
- Everything built (the owner tests it in one go): the API's writes in api_writes.project_workspace
  (the project's 12 areas) and api_writes.platform_writes (models, tags, compare, backups, drafts, jobs, admin,
  alerting, SQL window, role mappings, people, the self-test's reads); the journeys in ui_flows.PROJECT_JOURNEYS (12)
  and ui_flows.AREA_JOURNEYS (6, one an area, about 115 screens). Next: the owner runs
  `.\eax test full --detailed --suite api --suite ui --suite jobs`; the failures are read (testing code may be fixed;
  a bug in the product is discussed first); then the figures against the bars, from the "Not covered yet" card.
- Batch 3 built (25 Nov 2026, after run 12; D926): api_writes.model_extras, project_extras and admin_extras (12 more
  areas); 14 more routes left out with why; the area journeys cut into parts of four screens (ui_flows.in_parts);
  an overall coverage ring (the API and the screens counted equally) over the two. Tests: test_r14_5_8, test_r14_5_9.
- The risky suite built (D927): `.\eax test full --risky` adds api_writes.risky_writes and ui_flows.RISKY_JOURNEYS;
  their routes (run.RISKY_RUNS) and the restores page count only in such a run. Never a restart, the installation
  down, the secrets or a full restore. Not yet run by the owner.
- Batch 4 built (D928): unit tests with stand-ins for every background task, every job of the job runner (the nightly and
  weekly ones too), `eax jobs` and the task functions (test_r14_5_11 to 14); the self-test starts more background tasks
  through the API and follows them (api_writes.job_starters, test_r14_5_15). Not yet run by the owner.
- Run 13 (25 Nov 2026, 16:48) stopped by the owner during the journeys (he needed the laptop). Its API part: 3 failures:
  the logs read needs a day (fixed: a kept day found first); the project's documents' zip and the merge plan from the
  child model failed in the background (both passed or failed differently in run 12; the runner now writes the task's
  own message, so the next run says why). Two more journeys for the screens no journey opened in run 12 (admin security,
  deploy plan, maturity, service-desk catalogue; a project's analysis, charter, home and other documents).
- Run 14 (25 Nov 2026, 18:30): API 83.9%, screens 83.9% (177 of 211), jobs 84.8%. The API was restarted at 16:43 by an
  out-of-memory change log export (a product bug, fixed: it streams, D929), which failed most of the 50 and the negative
  tests; the testing code's own failures fixed (D929). Next: the owner rebuilds (`.\eax up`) and runs the full test again.
- Run 15 (25 Nov 2026, 22:09): API 86.6%, screens 86.7% (183 of 211), jobs 85.2%; no restart. A package with data
  failed (KeyError 'metamodel_versions'; fixed, D930); Documents was still starting (the run now waits for it). Open
  to discuss: the key questions tab does not show a question just added.
- Run 16 (26 Nov 2026, 04:26): API 86.8%, screens 87.7% (185 of 211), jobs 85.6%; 8 failed. Key questions and principles
  passed (not a bug: Documents was starting in run 15). Fixed (D931): the package without data (dev check), and the
  testing code's load 202, upload wait, library placeholder, charter as Super Admin, the wizard's address. More cases:
  database upkeep plans, sizing reads, this run read, a service desk request, the metamodel spec, six screens only read.
  Open: the organisation tab showed no form for the Architect (passed in run 15); the next failure says what the page
  showed. Next: the owner rebuilds (`.\eax up`) and runs the full test again.
- Documents showed its administrator's password on its sign-in page (Mayan's first-start notice): the API now deletes
  the notice when it reads Documents' token, and the security suite fails if a password is on the page (D932). The owner
  may rotate that password. After the full run: create some documents from the application and test them (owner, 08:26).
- Run 17 (D933): API none failed; API 87.3%, screens 86.7%. Nine project tabs failed in one twelve-minute window when
  the API was not answering (memory: 10.3 GB of 11.6 GB, swap full); reports timed out. A failure now says how fast the
  API answered. To decide with the owner: Docker's memory, or fewer suites in one run.
- D934: the coverage target is 85% (API, screens, overall); no more coverage work: fix bugs, then the release is accepted.
  Fixed: Keycloak test users left behind (sign-in ran out). Reports (D936): the test's browser stalled, not Reports;
  a page that never opens fails one dashboard, a fresh page every 10; the rolled-out import line is skipped, not warned.
- Run 18 (D939): fixed the DR-01 dependencies function (x.layer, migration 0124) and the logs files 500 (a file
  compressed while listed); testing code: choices waited for, script errors say their page. Open: the project page slow
  to open under the full run (12 to 25 s); "s.map is not a function" on a project tab (the next run says which).
- D940: run 18 hung on a call from the reports' browser page (now given up after 60 s); "layer" checked: only the
  internal names (core.layers, layer_id) are left, by D391; DR-01's function says domain (0124).
- D942: a stall watchdog in the runner: 15 minutes with no check or log line records "stalled at <step>" and closes the
  test browsers so the run goes on; 15 more and the run ends as an error, closed cleanly. Reaches the runner after `eax up`.
- D943: run 19 (run 18's failures again): 3 project journeys failed, the project page 35 s on "Loading..." and its
  Library tab after it. The API had two workers of one request each; now 8 threads a worker (EAX_API_THREADS). Needs
  `eax up`, then the failed checks again. Still open: "s.map is not a function" (the charter journey, not in run 19).
- D944: a repeat opens only the report dashboards it repeats (run 19 opened all of them as two people, about 90 minutes,
  to record six); a full run is unchanged.
- D945: Stop is seen at the next check (every 10 s at most), not only at the next log line; Stopped is no longer
  an Exception a suite swallows.
- Run 20 (run 18's failures again, 26 Nov 2026, 19:06): 26 passed, 9 failed. D946: the 6 reports failed on Superset's old
  DR-01 dataset ("layer AS domain"): Reports' import now overwrites a dashboard's datasets (every dashboard imported again
  once). D947: the 3 project journeys still fail with the API answering at once, so D943 was not the cause; a failed step
  now says what the database was busy with.
- Run 21 (run 18's failures again, 19:28): the 6 reports pass (one a warning, 61 s on a first open after the re-import).
  D949: the project page's goals query read the whole repository (guid::text), the cause of the 3 project journeys. D948:
  the logs files list read 5,000 file sizes each time (503 after 40 s).
- Run 22 (19:03 UTC): 9 of the 11 pass. D950: the project report's CSV handed objects to downloadCsv ("s.map is not a
  function"), the last two. Next: `eax up`, `eax test failed 22`; then clean-restart and the full run. To do: `eax test`
  waits while `eax up` still starts things in the background; the reports test's Superset user is not deleted (422).
- Full test 1 (26-27 Nov, after the clean restart): self-test 6: 3,629 passed, 3 failed (security gate: libzstd1, D951;
  DR-01 as super-admin and a stall: the reports browser froze after two hours, the watchdog D942 closed it and the run
  went on); dev check: 4 tests of this release's own changes (mended, D951); backup and restore test ok; SonarQube ok;
  DR drill FAILED: in the DR copy the swap of superset met a session of Reports, still starting; restore.sh now
  shuts a database to new sessions before its swap (D952). Next: commit, `eax up`, `eax drill`.
- D953: eax console has Test this installation (smoke, full, full --risky, failed again); its prompt names them.
- Full test 2 (27 Nov, started 08:05): dev check passed; self-test so far one failure, DR-01 as super-admin, the
  browser frozen by DR-02's matrix of everything (D954: DR-02 opens with one row type and one column type).
- Release 14.7 proposed (Monte Carlo simulation): docs/release-14.7-monte-carlo.md, to discuss with the owner before
  anything is built; rows R14.7.1 to R14.7.6 in build-phases.md marked "to discuss".
  Coverage: API 87.3%, screens 93.4%, jobs 85.9%.

**Earlier (25 Nov 2026, Release 14 closed):**
- Next is Release 14.5. Start with the coverage bar, to be discussed with the owner (R14.5.1, R14.5.2); then the use cases in
  the browser (R14.5.3) and the journeys for the 180 screens no journey uses (R14.5.7 to R14.5.18, docs/release-14.5-journeys.md);
  after the coverage work, the reports (R14.5.19: the queries measured and made fast, the check made lighter; the test browser
  reached 6.6 GB and the host paged).
- Open small items: the repeat run's progress counter leaves out what a repeat adds ("26 of about 26" while two checks wait);
  the PDF test reads whole 600 KB documents (to shorten); the drill's leftovers on the owner's laptop (remove-copy, delete-backup).
- Until Release 22: never clean-restart a server (it deletes every database without asking; R22.13).

**Earlier (kept for the record):**
**Pick up here (the owner's full test of 21 Nov 2026, 16:24 to about 20:20, after a clean restart):**
- Dev check: 2,288 passed, 3 failed, then pytest-cov INTERNALERROR (two coverage measurers; fixed, R14.7): the 3
  failures were not named and no unit coverage saved. Next: the owner runs `.\eax dev check` again (no rebuild).
- Self-test run 6 (work/tests/20261121T142504Z): 2,797 passed, 5 failed, 28 warnings, 89 skipped. Failed: 4 in reports
  (VP-25 and VP-15 not loaded in 60 s, DR-03 no chart, "every report opens" page crashed), probably memory: the
  installation peaked at 11.1 GB on an 11.6 GB Docker host with swap full (memory.md); and the security gate.
- Security gate: 182 high or critical. 21 by design or false matches accepted in writing by the owner (D835,
  security_accepted.json, until 21 May 2027, each kept to its file). The other 161 are package updates for R14.4:
  Superset 151 (124 in linux-libc-dev, the kernel headers, to remove from the image; pyasn1, urllib3, jaraco.context),
  web 7 (nginx 1.30.7, libxml2), ops 2 (Go libraries in the Docker CLI), backup 1 (libxml2).
- Attack test: all five scanners at their newest, every attack and forged token refused; ZAP full 2 medium,
  Schemathesis 317 medium (no 5xx), Nuclei 9 low, Semgrep 113 high and 86 medium, Gitleaks 7 high.
- Backup and restore: passed in 40.1 min (restore 6.3 min).
- SonarQube did not finish: the clean restart lost work/tests/sonar/admin, the test reset SonarQube and the log stops
  while preparing it; so no summary page either (it is written at the very end). Next: `.\eax test sonar`.
- Code coverage: 57.7% of 56,584 lines from the self-test alone (api 75.7%, seed 72.8%, core 52.2%), not joined with
  the unit tests; coverage.json keeps the lines run file by file, so it can be joined with the next dev check's
  unit-coverage.json without another full test. Biggest gaps: projects.py, model_ops.py, pairing.py, quality.py,
  project_backup.py, project_work.py, metamodel_edit.py.
- Built today, to take effect at the next clean restart: R14.6 (no test container left running) and the D835
  acceptances (in the api image). Then: fix the 3 unit failures and the 4 report failures (Release 14).
**The owner moves to the next release with these bugs open (21 Nov 2026, 20:34: "no more testing I will move to next
release"; D836)**, every one in Release 12 of docs/build-phases.md: R12.1 (why the morning's full test stopped, part
done), R14.2 (two slow reports, the Architect's project page), R14.3 (jobs deferred twice), R14.4 (the 161 package
updates), R14.5 (coverage to 90%), R14.8 (3 unit tests), R14.9 (4 reports), R14.10 (SonarQube after a clean restart),
R14.11 (certs switch's remembered choice), R14.12 (28 warnings), R14.13 (today's work not yet run on the owner's
installation), R14.14 (dms and reports-init shown with a problem; D837), R14.15 (the final coverage figure on screen), R14.16 (two SonarQube scans at once), R14.17 (every SonarQube issue, from Release 8; D839). Before calling anything fixed: a test that fails without it, and the owner's run that shows it.
Working notes: docs/session-log.md.

## How the owner works

The working rules, written once (AGENTS.md has them in full):

- **Write code only.** The owner runs Docker, installs software and runs git; never install or run things for him.
  Commit or push only when he asks; give him the git commands.
- **Discuss before building, one question at a time.** Build only what was asked; bugs before features.
- **A test for every fix** (D599): it fails without the fix and passes with it.
- **Say which rebuild a change needs** (`eax up`, or a clean rebuild for new migrations, realm or config changes).
- **`eax.ps1`, `eax.sh`, `eaxcli/` and `eaxcli/help.txt` in step** (D331); `eax.ps1` and `help.txt` ASCII only;
  help summaries at most 102 characters.
- **Never name another EA platform or vendor** (D114); keep "Meridian"; no copyrighted text; documents marked
  "NOT FOR AI USE OR AUTOMATED PROCESSING" are not read.
- **No logic in the database** (D248): tables and rows in migrations only.
- **Definition of done** (D550): tests, current documents (decisions, capabilities, help, release notes), no file over
  50 MB.
- **The key vault (OpenBao) stays switched off** until the owner gives its details.

## What was just done

1 Jan 2027, 16:30 (D1381 to D1392): **19.6.1 accepted** after the server's full test (5,602 of 5,874, 99.9%). Written today: D1381 to D1383 (in that run), D1384 to D1388 (the API matrix fills more, test trends on the website, seed data, the screens' gaps, the backup waits for Documents), D1389 (the application backup carries the reference library), D1390 (root's files in work/ handed back: the ops helper every minute, every Command centre run as it ends, the clean commands before the permissions check), D1391 (the site mirror's stand-in quiet on closed connections), D1392 (version 19.6.1, migration 0161, notes, front pages). **The owner runs** `documentation\release-19.6.1\publish-19.6.1.ps1` (one script: check-in, guides, website, dev check, tag, images, Lite, deploy repository). Then the next full test on the server, the first with D1384 to D1391 and the first on Linux with the upgrade from 19.6.0 and the lifecycle test.

23 Dec 2026, 10:30 (D1270): **all of the offered list done.** 19.6.0's notes now carry D1267 to D1269. The books upload has API scenarios AS-173 to AS-176 (176 in all), manual test 11-31 and a How do I page. Tutorials P-13 and S-08 (82 now), C-04 brought up to date, a How do I page for trade-offs and three new cards on the marketing site. The demos have their YouTube text (videos\demos\youtube.md, with chapters), and the uploader finds them. **Five new starter packs** are in industry-packs/ (Manufacturing, Mining and Resources, Retail, Telecommunications, Oil Gas and Liquid Fuels). **Publish first, then test** (owner, 11:17): `documentation\release-19.6\publish-19.6.ps1` now copies the books in (add-books.ps1), builds the site and pushes EA-Enterpise, the tutorials, the marketing site (EX-Explorer-Web), deploy and videos; then `.\eax clean-restart-full-test`. Before the tests, on its own if not published: `documentation\industry-packs\add-books.ps1` (it copies the five books in and writes the packs' sizes and SHA-256), and `python tools/build_website.py` (the site says 19.5.0 until rebuilt; 1-site.ps1 of the release does it too).

23 Dec 2026, 09:40 (D1269): **TOGAF and ArchiMate books, and other reference material, uploaded as a zip or a folder** (Reference library: ⬆ TOGAF books, ⬆ ArchiMate books, ⬆ Other reference material, ⬆ Guides; POST /api/v1/reference-library/collections/<c>). The books are licensed copies: kept in the installation, tagged Licensed copy, not for AI unless the licence allows. A folder over 80 MB is sent in parts (the front door takes 100 MB). Needs a clean rebuild of api and web. (D1268): **the demos are stories now** (videos\demos.py, the cast of seven at Protea) and fifteen of them (20.11 to 20.15 new: the EA capability practice, projects at every stage, trade-offs end to end, XML, security); the EA capability sample holds its twelve key questions (a clean restart reseeds it). Run `.\videos\make-demos.ps1 -ScriptsOnly` to read them.

23 Dec 2026, 08:30 (D1267): **19.6 batch 7 written: the report screens on known data**, AS-148 to AS-172 (172 scenarios now). Run them with `eax test api-scenario` (or the full test). The heat map's cleared-value fix (drawn_views.heat_map) is in the code: it needs the rebuild. Then the Release 20 demos' scripts, written in videos\ (git-ignored): demos.py, make_demos.py, make-demos.ps1 (`-ScriptsOnly` first, to read them in videos\demos\demo-scripts.md), tests\test_demos.py; see videos\README.md and claude/continuity.md (their lengths against the plan are open with the owner).

23 Dec 2026, 07:30 (D1266): **19.6.0 made, to publish before its full test** (owner: "write the script for pushing next release"; 19.6.0, tag now, fix in next). version.toml, migration 0155 (the version only), releases/19.6.0.md, the front pages. **The owner runs** `documentation\release-19.6\publish-19.6.ps1` (carry on with `-From checkin` or `-From release -ReleaseFrom N`), then, on its own, `.\eax clean-restart-full-test`. When he says it is released: mark 19.6.0 released in releases/README.md; the full test's failures go into the next release.

22 Dec 2026, 14:30 (D1265): **The Electricity starter pack added as a pack from GitHub** (owner: "Electricity pack has come, please use it. This needs to be added to distributions" / "in the github"). industry-packs/electricity-starter-pack: read me, the book PDF, Electricity_TOGAF_Metamodel.xlsx (from the pack's backup zip) and "Electricity reference model.zip" (228 elements, 168 relationships) made by the new tools/industry_pack_model.py. No release and no rebuild: after the push, Model library › Industry packs from GitHub › Check for packs shows it. **To do by hand**: copy the book PDF into files/ (it would not come across), run `python tools/industry_packs_index.py` (sizes, SHA-256, index.json), then the dev check and commit. The library/ folder and seed/industries.py are unchanged.

22 Dec 2026, 12:00 (D1255, D1264): **Releases 19.7, 19.8 and 19.9 built** (owner, 11:56: "Can you build 19.7,19.8 and 19.9 now and write them + tests for them. I will fix everything in one go"; "Ensure they have positive negetive, api and other kinds of tests"). **19.7** (roles, D1247) was already in the repository: nothing more. **19.8** (XML exchange, D1255) written on top of D1262 and D1263: migration 0154, eax/xml_exchange.py, eax/exchange_formats/, ExchangeFormats.jsx, the model download and upload; its help entries, How do I pages; tests: test_d1255 (19), AS-146 and AS-147, XML_JOURNEYS, test data testbench/data/xml. **19.9** (security, D1264): every query built from code reviewed (sql_reviewed.json, sql_review.py: the unit tests fail on a new one); the report designer's values checked harder; SQL injection tried for real in the attack suite (eax/testing/injection.py); a database check that eax_app cannot drop or change tables; bandit's kinds (suppress for except-pass, SHA-1 not for security, a default timeout, defusedxml in the runner); Permissions-Policy, COOP and CORP at the proxy; test_d1264 (34). **Not done, they need the next full test's reports**: Schemathesis (352) and Gitleaks (34). **To run**: a clean rebuild (lxml, new tables, the proxy's headers), then the full test; read its security part (the new injection check and database check) and the screen journeys (the new headers). The API scenarios are now 147 (81 positive, 66 negative).

22 Dec 2026, 09:20 (D1263): **architecture trade-offs in each project**. Owner, 08:34: a trade-off screen per project, one or more per project (the question, criteria, options with pros and cons, what each supports and satisfies with direct links to the asks, key questions, requirements and principles, what is selected, notes, why, who signed off); 08:49: what each selected option is taken for and what the final selection meets and does not; 08:54: "build it and ensure there are scenario and UI tests". Designed first as a canvas the owner approved. Built: a Trade-offs tab in the Architecture group (Tradeoffs.jsx, trade-offs.css), eax/tradeoffs.py, eax/api/tradeoffs.py, migration 0153_tradeoffs, the sample (eax/seed/sample_tradeoffs.py, four in Protea Claims Transformation 2028); sign-off through the Governance log as an Architecture Decision Record with the project's signers and quorum. Tests: test_d1263_tradeoffs, AS-144 and AS-145, TRADEOFF_JOURNEYS, a story scene in part 6 (106 scenes). **To run**: `.\eax up` (new tables, a new screen, the sample made at start), then `.\eax test full --no-dev-check --journey "project trade-off"` and the API scenarios. **A video on architecture trade-offs is part of Release 20** (owner, 09:10); the LinkedIn carousel made today is its outline. **The held D1255 (XML exchange) now takes migration 0154.** Not built: MCP tools for trade-offs (to offer).

21 Dec 2026, 21:30 (D1262): **the EA capability kind of project suggests its key questions**. Owner: "In the project type to establish EA capability add this: if it's to support strategy, portfolio, projects or solutions; items from the capability model; type of team; success measures" (answered: key questions only, warn only, this kind of project only). Twelve questions in its template, prefilled in the wizard's Key questions step (marked suggested); each keeps the suggestion's key (proj.key_questions.template_key, migration 0152); the project home warns while one is not accepted. Tests: unit (test_d1262), API scenarios AS-142 and AS-143, a journey (EA_CAPABILITY_JOURNEYS) and story part 8 "Northwind sets up its EA capability" (Wrap-up is part 9). The Leader's Guide PDF the owner gave is marked "not for AI use or automated processing": not used; the wording is our own. **The held D1255 (XML exchange) takes migration 0153 now.**

13 Dec 2026, 19:00 (D1175 to D1179): **the Lab came up once** (ideal-happiness: all green, 26 min with the 15-min Lite wait put right in D1176, 5.6 of 16 GB used, about 9 GB of storage). Fixed since: the front door's templates as files (D1175), the Lite wait (D1176, eax itself, so Lite laptops gain too), Docker below the editor's priority (D1177), Documents 3 GB and the editor not watching work/ (D1178), and EA Explorer starting in the background with a starting page, whatever the editor does (D1179). The browser editor kept reconnecting even when idle: likely the owner's browser (an extension); the Lab no longer depends on it. To do: publish (copy work\release-19.0.0\devcontainer.json into deploy\repo\.devcontainer\lab, commit, push, deploy_repo, push the deploy repository), `eax site build` and push for lab.html, then a fresh codespace from the website; the TOGAF templates message to hide in the Lab; Lite's 2 GB for Documents to look at; a 19.0.1 to carry D1176 to Lite.

13 Dec 2026, 18:00 (D1174): **19.0.0 published; the first Lab did not start**: the codespace stuck at "Setting up codespace" (editor and terminal unanswering, 9 GB pulled), then stopped; no log could be read (no SSH server). Changed: prepared while it is made, EA Explorer started in a visible terminal when the editor connects, with its memory; sshd added. To do: the owner reruns `work\release-19.0.0.ps1 -From 11` and launches a fresh Lab; the terminal shows where it stops. The Lab is about 9 GB: near a free account's 15 GB-months if kept, so the notice's "delete it" matters; a smaller Lab or auto-delete to consider.

13 Dec 2026, 13:00 (D1171, D1173): **Release 19 built in code, not yet run**: the Lab (EA Explorer Lite with EAX_LAB=on in a GitHub Codespace from the deploy repository's .devcontainer/lab; refused at the source with EAX-LAB-001, greyed on screen; Launch the Lab on the website and deploy page with its notice page lab.html; each tutorial says whether it works in the Lab; setup guide The Lab, How do I Try EA Explorer in the Lab). To do by the owner: `.\eax site build`, `python tools\deploy_repo.py --to ..\EA-Explorer-Deploy` and push both (the deploy repository gains .devcontainer/lab and lab/), then open a codespace from the Launch link and measure it (R19.1); what breaks comes back. Never tried in a real codespace: the front door's chain behind the forwarded ports, Superset and Mayan there, and the first start's time. Also new: `.\eax site links` checks every link of the published website and deploy page (`--local` the site built here), its report in work/tests.

13 Dec 2026, 11:45 (D1170): **Release 19 defined: the Lab**, EA Explorer to try in the browser on a GitHub Codespace, built on Lite (docs/build-phases.md R19.0 to R19.9; docs/todo.md). Not built until the owner says; first, where the codespace lives, then R19.1's measurements.

13 Dec 2026, 11:30 (D1169): the website plays the published videos in its own pages (home, roles, features, concepts, printed guides, Questions, How do I, Videos) and has the application's themes in its top bar. Each day: fill in the URLs in videos/EA Explorer YouTube videos.xlsx, `.\eax site build` (it also updates the running EA Explorer's /site/ and /deploy/), then commit and push; the deploy page on github.io changes with `python tools\deploy_repo.py --to ..\EA-Explorer-Deploy` and a push there. Waiting for the owner: keep How do I and drop Questions (proposed).

13 Dec 2026, 09:00: **18.0.1 is accepted** (the owner, after the full test of 12-13 Dec: only the three Reports checks during the backup and the dev check's PDF test, both D1168, and the DR drill out of memory on the laptop, left until the move to a server). Published with work/release-18.0.1.ps1 (restored to work/). Next: EA Explorer moves to a real server.

13 Dec 2026 (D1168): the three Reports failures of the 12 Dec full test (VP-19, VP-18, VP-17 as the Report Viewer, "no chart answered") were the nightly backup's maintenance page (503 from the front door for six minutes from 01:00), not missing data; the Reports check now waits it out and opens the dashboard again. The dev check's "tests: exit 139" was the all-documents PDF test running past its time limit on decisions.md; it now uses each document's first 1500 lines.

12 Dec 2026, 19:20 (D1167): COMMON-COMMANDS.md at the top of both repositories, linked from both READMEs; it reaches the deploy repository with the next deploy_repo.py run (the 18.0.1 script's step 9).

12 Dec 2026, 15:40 (D1166): 18.0.1 prepared (the DNS chapter in the Install guide and Site pairing guide). The owner publishes it with .\work\release-18.0.1.ps1, which does every step and ends with this installation on 18.0.1.

12 Dec 2026, 15:25 (D1165): the DNS guide was in no printed guide (my mistake in D1163); now in 03 Install and 13 Site pairing. Installations get it with the next release's web image.

12 Dec 2026, 15:15: the owner accepted 18.0.0 (Release 18), published with work\release-18.0.0.ps1. Open: the release test has not passed on the final code (both runs today ran out of memory on the laptop: "Not enough memory resources are available"; free memory first, or cap Docker with .wslconfig).

12 Dec 2026, 14:30 (D1164): the release test failed again at the basic install's smoke test: the rest after the core was never started because docker compose's service list came back empty once; now asked again, and said plainly if it stays empty. The menu fix passed.

12 Dec 2026, 10:30 (D1163): the setup guide "Host names, DNS and DR" (DNS records, a hosts file, the hostname, your own or your organisation's certificate, the DR name). The owner tests it with a hosts file and his own certificates; .\eax site pdfs prints it.

12 Dec 2026, 10:00 (D1162): the full test of 12 Dec had five failures: the menu bar (a click shut a sub-menu the hover had opened), a SonarQube regex, the site mirror (its test project still being built), the dev check (my D1160), and A-08 (D1161). All fixed. They can be checked without a clean restart: .\eax rebuild web, then the single suites.

12 Dec 2026, 00:45 (D1161): tutorial A-08 timed out on the Loads tab: A-02's Forget it moved the page on after A-08 had opened the upload tab. The screens' doer now waits for Forget it to finish and opens the upload tab again when needed.

11 Dec 2026, 18:10 (D1160): the full test stopped at 17:34 had two live failures and the dev check four; all fixed: Documents' folders are found in Mayan's own database (its API sent the whole folder tree each time and timed out), the documentation list reads only the start of each document, and the four checks my own D1152/D1154/D1157 changes broke. Working rule for whoever continues: lint from services/api, and before committing run every existing test that imports a changed module, fetched current from the device (the sandbox copy is stale). Next: .\eax clean-restart, then .\eax test full, from a new PowerShell window.

11 Dec 2026, 15:30 (D1159): the release test's basic install failed ("Not every image could be pulled"): the clean restart had left EAX_BUILD_PULL=1 in the PowerShell window; now removed, and never handed to the install. The owner: the next full test from a new PowerShell window.

11 Dec 2026, 15:20 (D1158): `eax test full` now ends with Set 1 (tests by kind, with a total), Set 2 (code coverage, with a total) and failures.md (what failed, with its logs) beside the summary page.

11 Dec 2026, 13:40 (D1156, D1157): the backup cases' run showed Stopped while running (no heartbeat: now kept), and the backup and restore test's S7 failed because D1145 stopped Documents' background during the test's own quiet, so its document was never stored (the test now keeps Documents running). The owner: `eax site pdfs`, the clean restart, the full test.

11 Dec 2026, 13:15 (D1155): every upgrade is a release through `eax upgrade`, never one container; the "Upgrades and rollbacks" setup guide rewritten to it (the website page, the deploy page, Jenkins). A new major PostgreSQL version waits for the release that needs it (docs/todo.md). The owner: `eax site pdfs` (the printed guide changed), then the clean restart and the full test.

11 Dec 2026, 12:10 (D1154): the full test of the night finished with only the two tutorials failures (D1153); the backup and restore test that followed failed S1 for the Architect again: the search asked for the person's models on every row; it now asks once. The owner: clean restart and the full test again.

11 Dec 2026, 07:30 (D1153): the full test of the night (after a Docker Hub timeout at 22:16 and a second start): the dev check green, the tutorials 139 passed and 2 failed (X-03's mapping read too early; A-08 timed out on a screen without saying where): the doer waits for the mapping, and a failed step now says which, where and what the screen said, with a picture. The owner: clean restart and the full test again.

10 Dec 2026, 21:20 (D1152): the second full test: GET /api/v1/admin/coverage had no answer for super-admin and it-admin; the report now answers at once and is made in the background. The owner: clean restart and the full test again.

10 Dec 2026, 19:40 (D1151): **the full test stopped after the dev check, put right**: lint (test_d1138 imports), the backup tests (the Documents step of the quiet never fails now), test_d1127 (the A-02 date mistake). Owner: `eax site pdfs` (three guides changed), then the clean restart and the full test again.

10 Dec 2026, afternoon (D1142 to D1148): **what 17.1.1 left open, fixed in code, not yet run.** The outside findings (draw.io's CVE-2026-136270, the ops image's docker:29-cli CVE-2026-17106 and CVE-2026-78661) accepted until 2027-01-05 and looked at every month (D1142); SonarQube's 3 (D1143); `eax images check` sees draw.io and Superset, asking the registry itself when buildx cannot (D1144); Documents' background stopped in the quiet (D1145, the drill's 6 documents); ANALYZE after a restore and S1's one retry (D1146); the site sync's weak spots (D1147: a batch not all taken is failed and tried again, in order); every screen a lesson names checked (D1148). The owner: clean restart (api, ops, backup, web and the test runner changed), then the full test. Made as Release 18, 18.0.0 (D1149 at 14:32 as 17.2.0, renamed at 14:37, D1150): version 18.0.0, migration 0143_release_18_0_0, releases/18.0.0.md, the front pages; once the full test is green the owner publishes it with `.\work\release-18.0.0.ps1` (publishes only; -Restart, -Test when wanted). Still to discuss one at a time: Jenkins in the cloud with no agent, the Azure health checks, AWS and Azure in real accounts, the story video.

10 Dec 2026 (D1141): **17.1.1 accepted.** Open for the next release: the DR drill's 6 missing documents, backup-restore's S1 sign-in time-out, SonarQube's 3 (python:S8786), `eax images check` missing draw.io and Superset, the site sync's weak spots (a batch committed with an item failed, a failed batch not holding the next ones back), and D1137 to D1140.

9 Dec 2026 (D1140): **the images check monthly** (r9images, 05:23 on the 1st; an installation on the old three-monthly time moved to it). Needs the ops image rebuilt (clean restart). The owner sets his "EA Explorer version review" scheduled task to monthly and on (Claude could not). Written, not run.

9 Dec 2026 (D1139): **draw.io stays on its named release, 32.6.10**: the full test's one failure (the security gate, CVE-2026-136270 in draw.io's glibc) is left failing on purpose until jgraph publishes a named release with the fix; then the pin is raised to it. No package upgrade, never `latest`, not accepted. Open: `eax images check` leaves out draw.io and Superset and read no published version.

9 Dec 2026 (D1138): **the tutorials done on the screens**, always, filmed or not (filming only adds the video); no browser: every load fails and says why, never the API instead. In a full test their actions count in the screens' coverage. tutorials_film.py, tutorials_check.py, run.py, ui_journeys.py, help.txt, TutorialsTab.jsx; tests/test_d1138_tutorials_on_screens.py. Written, not run; needs the test runner and web images rebuilt (`eax clean-restart`). The tutorials suite is slower now (a browser each run).

9 Dec 2026, 08:05 (D1137): the full run's tutorials suite: 139 of 141; A-02 and M-04's pick-list mistakes are only warnings in EA Explorer, so those rows' mistakes are now dates that are not dates (tutorial_files.py, the two lessons, A-02's answers, in EA-Explorer-Tutorials; the N files' Read me says domain). The owner pushes the tutorials repository (the release script does).

9 Dec 2026, 07:55 (D1136): the full test's AS-111 (the sample industry pack's install, 500): its model's own root metamodel, a draft, was published without a request, which the database refuses; now asked for, then approved. A failed scenario step now shows the server's message. In 17.1.1. Written, not run.

9 Dec 2026, 05:20 (D1135): **17.1.1 made**: the Tutorials tab (D1133) and the full test put right (D1134), the four older SonarQube findings fixed, migrations 0141 and 0142, notes releases/17.1.1.md; work/release-17.1.1.ps1 publishes it. Written, not run. The owner: clean restart, full test, then the script.

9 Dec 2026, 04:50 (D1134): **the full test put right.** The self-test never ran: the database did not take the `tutorials` suite (migration 0141 now does; 17.1.0 as published has the same fault, so 17.1.1). The dev check's other failures from D1131 and D1133 fixed; SonarQube no longer scans the ignored folders. Owner: `eax site pdfs` (four guides), move away C:\Users\gaura\Github\EA-Enterpise-release-test, clean restart, full test again. Older SonarQube findings (fullreport.py:120, build_website.py:479, OperatingModels.jsx:58, :70) not yet fixed.

8 Dec 2026, 22:40 (D1133): **the Tutorials tab**: the tutorials are a self-test suite of their own (`eax test tutorials`, `--film` to film), in every full test, run from System admin > Self-test > Tutorials ("Film it" off by default), its runs, checks by tutorial and videos shown there. New: eax/testing/tutorials_film.py, web TutorialsTab.jsx, GET /api/v1/admin/tests/<run>/tutorials, tests/test_d1133_tutorials_tab.py. Written, not run; needs a rebuild of the api, ops, web and test runner images (`eax clean-restart`). The owner runs the full test next.

8 Dec 2026, 21:40 (D1132): **17.1.0 accepted**, published in full by work/release-17.1.0.ps1 (now publishing only; -Restart and -Test when wanted). The owner runs the full test later (the Tutorials card). Open for 17.2.0: a Tutorials tab on the Self-test page; filming in EA Explorer's screens or in videos/eax-videos (D1060), not yet answered.

8 Dec 2026, 22:30 (D1131): **the Tutorials suite** in the self-test (services/api/eax/testing/tutorials_check.py, tests/test_d1131_tutorials_check.py): every tutorial file downloaded from EA-Explorer-Tutorials, every lesson's loads run in models of the run's own, every answer file read; run in every full test, a Tutorials card on its summary page (eaxcli/fullreport.py, run_summary.tutorials). Written, not run. In 17.1.0.

8 Dec 2026, 22:15 (D1130): **17.1.0 made**: the tutorials in a release. version.toml 17.1.0, migration 0140, notes releases/17.1.0.md. The owner runs work/release-17.1.0.ps1 (tutorials pushed and tagged v17.1.0, workbooks printed, website built, freeze, check, tag, Publish images, the Lite exe, the deploy repository, the published-release test), then publishes the GitHub release with the Lite exe by hand.

8 Dec 2026, 22:00 (D1129): **Tutorials, phases 3 to 10 built** (the owner asked for all of them at once): 73 more lessons, so all 80 are written, and 85 more files from tools/tutorial_files.py, all in EA-Explorer-Tutorials. The owner pushes the tutorials repository (lessons and catalogue together; the .xlsx, .zip and .http files in batches), runs eax site pdfs --tutorials (14 workbooks) and eax site build, and reviews the set. Next: his review of all 80 (phase 10's review); then the in-app copy with the next release.

8 Dec 2026, 21:00 (D1128): **Tutorials, phase 2 of 10 (Foundation) built**: lessons F-01 to F-07 and their files (protea-starter.xlsx and the F-04 to F-07 question and answer files, made by tools/tutorial_files.py from the sample estate) in EA-Explorer-Tutorials; the Foundation workbook is printed by eax site pdfs (build_manuals.py --tutorials). Phase 1 accepted. The owner pushes the tutorials repository, runs eax site pdfs (the workbook) and eax site build, and pushes both. Next: phase 3, ArchiMate in EA Explorer, once he accepts phase 2.

8 Dec 2026, 20:30 (D1127): **Tutorials, phase 1 of 10 (the overall structure) built**: EA-Explorer-Tutorials holds catalogue.json (14 paths, 80 tutorials), its README, the CC BY 4.0 licence and how a lesson is written; tools/tutorials.py and build_website.py add the Tutorials section (no lesson is written yet, so every tutorial is listed, none linked); links from the README, CONTRIBUTING, the home page, the top bar and the deploy page; test_d1127. The owner pushes the tutorials repository, runs eax site build, and pushes the site. Next: phase 2, Foundation (F-01 to F-07), once he accepts phase 1.

8 Dec 2026, 16:20 (D1126): **17.0.2 accepted**, published in full (the GitHub release with the Lite exe; the deploy page shows it as the newest). The owner is done for now: he builds industry packs on the side and uploads the videos; linking them from the website comes later.

8 Dec 2026, 15:15 (D1125): claude/continuity.md, a note for the next Claude on any account (how the owner works, the security rules, how a release is done, where the work stands), checked in; CLAUDE.md points to it. Keep it current with this file.

8 Dec 2026, 09:00 (D1124): **17.0.2 made**: the documentation release. The six How do I pages on deliveries and loads point at their own screen; version.toml 17.0.2, migration 0139, notes releases/17.0.2.md. The owner runs work/release-17.0.2.ps1: it restarts, takes every picture again, prints the guides again, freezes and checks 17.0.2, builds the website, commits and pushes in batches, tags v17.0.2, waits for Publish images, builds the Lite tray app to attach, tags the deploy repository and runs the published-release test.

8 Dec 2026, 08:20 (D1123): Releases 18, 18.5 and 19 removed from the plan; next is the training by role (R30). The owner uploads the videos and keeps their links in the Excel; when all are up, each page is linked to its own.

8 Dec 2026, 07:50 (D1122): **17.0.1 accepted.** Releases 18 (industry packs: a folder and a push now, no release), 19 (the final publish: every release does it) and 20 (training: the website, unless certificates live in EA Explorer) wait on the owner's word to change the plan.

8 Dec 2026, 07:30 (D1121): the sample pack's install (AS-111's 500): every model seen in the check for one there already, the try under the root undone before the next, short waits, database refusals and model errors said in words. If AS-111 fails again, its message now says why.

7 Dec 2026, 23:55 (D1120): the run's findings put right: AS-111 waits for the install, the dev check's 14 (operating-models.css replaces OperatingModels.css: delete the old one with git rm), and the six guides to print again with eax site pdfs.

7 Dec 2026, 19:00 (D1119): **17.0.1 made**: an industry pack's model goes in the library when the pack is installed from GitHub (eax/pack_sources.py), the sample pack 1.1.0 with its model, API scenarios AS-111 and AS-112 in the full test, version.toml 17.0.1 and migration 0138. The owner: push (the sample pack 1.1.0 must be on GitHub before the full test), clean restart, the full test, then the release steps for 17.0.1; anything the testing round finds is fixed into 17.0.1 first.

7 Dec 2026, 18:40 (D1118): **industry packs from GitHub** (in 17.0.0): industry-packs/ with sample-dummy-industry-pack; the Model library's Industry packs from GitHub (sources, Check for packs, Install, Update, Remove); eax/pack_sources.py, tools/industry_packs_index.py; tests test_d1118_industry_packs_from_github.py. To try it after the push: Model library, Check for packs, Install the sample dummy pack.

7 Dec 2026, 18:00 (D1116, D1117): **Release 17 accepted as 17.0.0**: version.toml, migration 0137_release_17_0_0, releases/17.0.0.md, README, capabilities, releases/README, build-phases R31; the installers now fit every screen (D1116). The owner: freeze, website build, commit (PDFs in batches), tag, Publish images, the Lite tray app attached, the deploy repository, eax test release --published; later the clean restart, the operating model's video and picture. Next: Release 18, the industry packs (the owner asks for packs read from a GitHub address, no new build for each: to be agreed).

7 Dec 2026, 16:45 (D1115): a sample operating model (Motor claims operation, Today and 2028) in Protea Claims Transformation 2028 (sample), loaded at start-up after the journeys; design-an-operating-model's do: compare "Today" for the picture and the video. Tests: test_d1115_sample_operating_model.py, test_r7_1 (the compare verb), videos/tests/test_make_all.py. Seen after the rebuild and restart, then the How do I video and eax site shots for its picture.

7 Dec 2026, 13:40 (D1114): EA Explorer's mark on the browser tab and in the top bar (the application: services/web/index.html, public/ icons, branding.jsx; the website: docs/site/assets icons, tools/build_website.py), the organisation's branding still replacing it; the website's #to= links now in assets/site.js (the CSP). Tests: test_d1114_the_logo_and_icon.py. Comes with Release 17: the web image changes.

7 Dec 2026, 12:55 (D1113): the website's addresses no longer carry the release number: one copy in services/web/public/site/, a 404.html sends old /<version>/ addresses to the same page, and the app, MCP links and video descriptions use the plain addresses. Tests: test_d1113_website_without_versions.py and the website tests updated. Then: .\eax site build, commit services/web/public/site with git add -A (the old 16.5.0 folder goes), publish the site.

7 Dec 2026, 12:40 (D1112): the website points to the YouTube channel and its sections, final as it is (docs/site/videos.md, the Questions page's video line in tools/build_website.py); the uploads (40+ days at YouTube's daily limit) carry on after Release 17 is accepted. Then: .\eax site build.

6 Dec 2026, 12:15 (D1111): Release 20 added to the plan: training videos and lesson plans by role, with certificates, done with Marketing (R30 in build-phases.md; what it holds to be settled with the owner first). The How do I videos are being made again by the owner (.\videos\make-all.ps1 -Kind how-do-i).

6 Dec 2026, 11:40 (D1110): the How do I narration rewritten in the stories' style (videos/make_all.py: a person who needs the task, why first, then "we open ..." for each step); the Northwind film remade with its scenes synced to the recording and long actions sped up, and published. To remake the How do I videos: .\videos\make-all.ps1 -Kind how-do-i (every one is made again: their words changed).

6 Dec 2026, 10:10 (D1109): **operating models built** (Release 17 work, not yet rebuilt or run): a project tab Operating models beside the canvas and the journeys; states (current, transitions, target) edited on the picture, every area a list people add to; gaps in orange made tasks; PDF, PNG and PowerPoint; templates; migration 0136 (four proj tables). New: services/api/eax/operating_models.py, routes in eax/api/projects.py, services/web/src/OperatingModels.jsx and .css, docs/site/how-do-i/design-an-operating-model.md, tests/test_d1109_operating_models.py; docs/api-scenarios.md and docs/story.md made again (AS-109, AS-110; the story opens the tab). To try it: a clean rebuild (`.\eax clean-restart`), then a project's Business › Operating models. Also: a UI journey for it (ui_flows), and eax test upgrade now checks what the release brings after upgrading from 16.5.0 (the database at the newest migration; an operating model made, used and removed there; FEATURES in eax/testing/backup_restore.py). Next (owner, 10:06 and 10:08): the How do I narration and steps in the story's style (the goal first, then what is done and why), then the videos made again.

6 Dec 2026, 09:30 (D1108): the Northwind film's narration rewritten (videos/story_script.py: the team introduced, why each part matters, 23 scenes left out) and the 13 "EA Explorer at work" stories rewritten as people with goals (videos/stories.py); voice af_heart. Remake: .\videos\make-all.ps1 -Kind other -Film (the story from the newest film and the 13 stories).

6 Dec 2026, 08:50 (D1107): the YouTube channel planned (sections Overview, The Story, EA Explorer at work, Guides, How do I); R20.11 added: set up and clean up the channel before publishing; channel\ folder (not checked in) holds the plan; guide videos mapped (videos\guides\guides.json). Publishing held, apart from The Story.

6 Dec 2026, 08:00 (D1105, D1106): the upgrade test removes its earlier folder fully (read-only files too) and takes an earlier test's leftover .git as its own; eax test sonar shows SonarQube's logs and starts it afresh once when it is not ready; Lite uses the main documentation and videos (R27.12 closed). Open: the three API checks with no answer (causes found, not changed).

6 Dec 2026, 07:40 (D1104): the Northwind story's video: .\videos\eax-videos\film-story.ps1 (films the story test), then .\videos\make-all.ps1 -Film -Only 14-northwind-insurance-modernises-claims puts it in videos\other with the stories, for publish-videos.ps1.

5 Dec 2026, 17:40 (D1103): videos/publish-videos.ps1: after uploading the .mp4 files by hand in YouTube Studio, it sets each video's details, puts it in its group's playlist and writes docs/site/videos.json, resumable (videos/publish-state.json); the website and the app's documentation show "Watch the video on YouTube" on each How do I page and the playlists on the Videos page (tools/build_website.py). Then .\eax site build and push.

5 Dec 2026, 17:10 (D1102): the videos stay signed in through a long run (videos/make_all.py: the session checked before each video and renewed every 20 minutes; a scene on the sign-in page fails, never kept). The owner remakes the bad videos with make-all.ps1 -Force (or -Only).

5 Dec 2026, 15:00 (D1101): Release 16.5 accepted as 16.5.0: version.toml, migration 0135_release_16_5_0, releases/16.5.0.md, README, capabilities, releases/README, build-phases R29; the owner freezes, tags, publishes images and the GitHub release, regenerates the deploy repo and pushes the website; then Lite is tested fresh from 16.5.0. Open: the 3 API no-answer checks, SonarQube, the upgrade test's leftover folder (fix waiting for the owner), Lite documentation (R27.12).

5 Dec 2026, 07:15 (D1100): the seven dev-check failures of 5 Dec put right (wizard journeys' keys, test_d954 for DR-01, the DR-01 help page, test_d936 for the retry in a new page); the three API "no answer" checks are left as they are.

4 Dec 2026, 16:40 (D1099): DR-01 opens with one model and one of its entities chosen (its Model filter offered nothing, and its entity list of every entity held the page as the Super Admin).

4 Dec 2026, 16:05 (D1098): every Model admin and Project admin wizard is now a self-test journey that finds the run's model or project in "Run it on"; the pickers say when their list could not be read.

4 Dec 2026, 15:45 (D1097): the full test of 4 Dec: the dev check passed whole; four failures, all Documents overloaded (27,399 OCR jobs queued with OCR off: the switch-off missed EA Explorer's own document type, made after it on a fresh Documents; fixed) and DR-01 (tried again in a new page). "Fully loaded" is a status (the header's All up), and the full test waits for it however long it takes. To check: draw.io not answering during the run (likely the same load).

4 Dec 2026, 08:30 (D1096): **the full test of 3 Dec put right** (Release 16.5): 21 of its 29 failures came from the Lite work, 8 did not; every one fixed in code or a test, not run (D1073). The owner: tag the deploy repository v15.0.0 (the upgrade test), `eax site pdfs --only 03-install`, push, then the dev check and the upgrade test again.

3 Dec 2026, 17:55 (D1095): **Release 16 accepted** (EA Explorer Lite) as 16.0.0: releases/16.0.0.md, README.md, docs/capabilities.md and releases/README.md written; the owner freezes the database scripts, tags v16.0.0, makes the GitHub release with EA-Explorer-Lite.exe, and tags the deploy repository. **Release 16.5 next**: he tests everything (the full EA Explorer with a clean restart and the full test, and Lite fresh from the deploy page); Lite's documentation (R27.12) goes with it. Open for 16.5: the sample projects do not appear on Lite (16.0.0 installed fresh, 18:04; to look at after the owner's full test); the tray's Start launching Docker Desktop (asked, no answer yet); the CI checks failing before Lite.

3 Dec 2026, 09:30 (D1085): **GitHub for Lite built** (R27.14; code and tests, not run). A Lite project goes to its own GitHub repository as small JSON files (services/api/eax/project_git.py, api/lite_git.py, services/web/src/LiteGit.jsx; tests test_d1085_lite_git.py). The owner's steps to try it: a release candidate 16.0.0-rc.2 (tag, deploy repo, the tray app attached), then on Lite a project's About tab, Back up and restore, GitHub. Still open: R27.12 (Lite's documentation). 11:45 (D1086): Lite is Windows only for now: its guide shows Windows commands only, ./eax.sh init lite refuses. 15:35 (D1087): Publish images can build Intel/AMD alone ("Only these images": intel); rc.2 is published, its images being made that way. 15:45 (D1088): the Lite tile offered 15.0.0; it now offers 16.0.0 as a release candidate. 15:50 (D1089): the Lite install failed to load ($cv: in a message); fixed. 16:10 (D1090): Lite's setup refused the laptop's development password as the MCP token; the template now leaves it empty. 16:35 (D1091): no ARM images from 16.0.0: the tagged release builds Intel/AMD only. 16:40 (D1092): Lite's start no longer waits 15 minutes for Keycloak. 16:55 (D1093): Documents on Lite needs maximum_session_length in its sign-in arguments. 17:20 (D1094): Lite loads the laptop's sample data (not its test runs or test users' roles).

3 Dec 2026, 07:45 (D1084): **Lite built except its documentation** (R27.1 to R27.13 but R27.12; code and tests, not run). The owner's steps when he wants to try it: push; build the tray app (.\lite\tray\build-tray.ps1) and attach lite\dist\EA Explorer Lite.exe to the release as EA-Explorer-Lite.exe; on a machine without the full EA Explorer running, `.\eax init lite` then `.\eax up --wait-all` (or the deploy page's Lite install). R27.8 done as one process each for library and views, not folded into the API (D1084).

3 Dec 2026, 07:15 (D1083): Lite's open items settled: nobody signs in to Mayan (R27.4 closed); Docker Desktop found, linked or downloaded from docker.com by the installer; Lite and full not run together; backup from the tray to a chosen folder, last 10 kept (R27.13). Building on: R27.6 frozen screens and R27.7 the theme in the profile.

3 Dec 2026, 07:30 (D1082): **Lite is being built** (R27.1 to R27.12). Done in code, not run: R27.1 deployment kind (`eax init lite`, eaexplorer.lite.env, docker-compose.lite.yml, EAX_HTTPS_BIND and EAX_MTLS_BIND), R27.2 no sign-in (api/lite_session.py, auth.py, web auth.js), R27.3 Superset remote user (superset_config.py, the proxy's X-EAX-Remote-User map), R27.5 health and start-up without Keycloak. Next: R27.6 frozen screens. Open: R27.4 Mayan without a password.

3 Dec 2026, 06:50 (D1081): **new order: 16 Lite (being built now), 17 the videos (being made now, 192 of 289 at 06:46), 18 the industry packs, 18.5 the full and final testing, 19 the final publish.** Backing up to GitHub dropped; its replacement waits for the owner (advised: a backup to a folder he chooses, which a cloud drive can sync).

3 Dec 2026, 06:30: D1080 reverted at the owner's word: the laptop template is back to its earlier workers (API, library and views at their defaults; Documents two web workers).

2 Dec 2026, 23:10 (D1080): the laptop template runs one API worker (12 threads), one library and views worker (6 threads) and one Documents web worker; taken at the next clean restart. Lite (R27) is now fully specified: localhost only, no sign-in, a deployment mode of its own (Lite, single user), and the list of screens it hides (nothing removed; webhooks and calendar subscriptions still open). Built in code, not run (D1073).

2 Dec 2026, 22:55 (D1079): the order to the end is now **16 the videos, 17 the industry packs, 18 EA Explorer Lite, 19 backing up to GitHub** (n to m: a repository holds one or more models and projects, a model or project goes to one or more repositories; R28), **19.5 the full and final testing, 20 the final publish**. Nothing built.

2 Dec 2026, 22:50 (D1078): **Release 19 is EA Explorer Lite** (R27), after the final publish: one admin user, Mayan, Superset and the databases kept and trimmed, the heavy parts out, run from a system tray app; to be planned from `docker stats --no-stream` on the owner's installation. Nothing built.

2 Dec 2026, 22:40 (D1077): **Release 17.5 is the full and final testing** (R26), between the industry packs (Release 17) and the final publish (Release 18): the owner runs every test on a clean restart, what they find is put right, and Release 18 is built only when he accepts it. Also tonight: the videos remade with a lively female voice (af_heart for How do I, af_bella for the stories), context before the steps and a closing line on EA Explorer (owner, 22:10 and 22:11); the owner turns off the schedules and backups while they are made.

2 Dec 2026, 21:40 (D1076): **Release 17 is now more industry packs** (mining, electricity, oil and gas, public sector, logistics, finance and HR; the owner supplies every file; story R25), between the videos (Release 16) and the final publish, now **Release 18**. Recorded in releases/README.md, decisions and build-phases; nothing built yet. Also: two monthly scheduled checks (the 1st, from 1 Jan 2027) report on the ArchiMate 4 exchange format and on Archi supporting ArchiMate 4 (for export and import, and Archi as a thick client).

2 Dec 2026, 20:45: Release 15 accepted by the owner as 15.0.0 (tagged v15.0.0, the deploy repository at the same tag). The videos use only the data already there (owner, 19:47): the demo estate (Protea Insurance) and its sample project; the Northwind story, which makes its own data, is not filmed. Next: a clean restart, then videos\make-all.ps1 overnight (it carries on where it stopped); then Release 16: the owner looks at a few videos and chooses the YouTube uploader or loading them by hand, and the website links each video from its How do I page (R20.9); then Release 17, the industry packs, and Release 18, the final publish, after the owner's full round of tests.

2 Dec 2026, 16:00 (D1070): Release 15 content complete as 15.0.0. run-all printed the 26 guides and the website (its dev check's two failures fixed); the four books are written and listed as guides 27 to 33 (docs/manuals/new; the Bible in four parts with the screens in its chapters); `eax site pdfs` printed them. The owner pushes with documentation\push-in-batches.txt (from write-batches.ps1), then each PDF on its own, then tags v15.0.0. R15.4 then done too (D1071, 16:30 onwards): every website page to the bar, the screen help's empty tooltips, Part 4 of the Bible with its screens. Nothing of Release 15 is left open. Next (D1075): Release 16, the videos (was 20: videos\make-all.ps1 makes them, videos\upload-youtube.ps1 uploads them), then Release 17, the final publish (was R24).

2 Dec 2026, 15:30 (D1069): Release 15 closing as 15.0.0. Everything is in documentation\ (git-ignored): the How do I pages
("On this screen" from the help catalogue; nine developer pages worked through), the 154 report pages with
eax/report_reading.py and the new tools\build_report_pages.py, the install and operations chapters from deploy/repo, the Features
page, docs/mcp.md without the token, version 15.0.0 with migration 0133 and its notes. The owner runs
documentation\run-all.ps1; the books are next.

2 Dec 2026, 13:40: R15.1 built, not yet run (D1067): tools/guide_versions.py, build_manuals.py and build_website.py give
each guide its own version (docs/manuals/versions.json); eax site pdfs prints only what changed, as EA-Explorer-<id>-v<n>.pdf,
and ends with one git push per guide; the website keeps only the current release's folder. tests/test_r15_1_guide_versions.py.
The next eax site build (shots run one at its end) writes the Guide pages' first versions and removes the older site folders.

2 Dec 2026, 13:10: the dev check's three failures put right: two older tests still expected what D1046 and D1048 changed
(AS-102 searches for the first administrator; each deliverable now waits for "Repository: ready", green too), and
docs/api-scenarios.md made again from the code.

2 Dec 2026, 12:30: Release 15 started. R16.1 built, not yet rebuilt or run (D1063): eax site shots waits for the samples
or takes none, never keeps a page still loading, ends with taken, skipped and failed. Added R15.2 to R15.4 (D1065): How do
I pages in detail with developer cases, every report saying how to read it, documentation better everywhere. PDFs pushed one
at a time (D1064). Release 15 is tagged once, at the end (D1066). README, AGENTS.md and docs/index.md brought up to date.

2 Dec 2026, 12:11 (D1062): the rest of Release 22 is no release of its own; its upgrade stories are done in every release
that builds new features. Next is Release 15.

1 Dec 2026, evening (D1052): the story's wait for its repository no longer trips the stall watch.

1 Dec 2026, evening (D1050): the plan's statuses tidied: R14 and Release 22's open stories, In progress and Next.

1 Dec 2026, evening (D1049): Send for approval on the Sign-off tab says "Sent for approval", as Phases does.

1 Dec 2026, evening (D1048): the story waits for the project's repository to be built before adding its document.

1 Dec 2026, afternoon (D1047): OCR switched on records the document count at once and stops asking when switched off.

1 Dec 2026, afternoon (D1046): run 9 (failed 6 again): settings read fresh after a save (two API workers),
the story's failures always recorded in a repeat, part 7 waits for its document, AS-02 and AS-102 corrected.

1 Dec 2026, afternoon (D1045): the summary table has each step's start, end and time, and the run's in the Total row.

1 Dec 2026, afternoon (D1044): eax test ocr, the OCR suite on its own (--restart for the start case); the packs
job no longer puts the config file's OCR value back every 10 minutes.

1 Dec 2026, afternoon (D1043): the summary starts with one line a step, N failed of M (the story and API scenarios
too).

1 Dec 2026, afternoon (D1042): the full test's summary has a card each for the backup cases, site mirror, commands,
release and upgrade tests.

1 Dec 2026, afternoon (D1041): the full test runs the site's own tests first (dev check, self-test, SonarQube, site
mirror, commands), then backup and restore, the cases, the DR drill, the release and upgrade tests.

1 Dec 2026, afternoon (D1040): a step of the release, upgrade, backup-cases or commands test that runs out of time
is a warning, not a failure.

1 Dec 2026, late morning (D1039): the full test's remaining findings. The release test stops a hung command with
everything it started; six SonarQube findings fixed in code; the http and terraform ones accepted in the owner's
words (20); the 2 in eax test --url --insecure accepted too. The backup-case failures were all fixed before; the DR drill passed.

1 Dec 2026, morning (D1038): the backup cases give a scheduled backup five minutes to start and 45 to finish.

1 Dec 2026, morning (D1037): the backup cases compare projects without their documents (they can be loaded again); the
wait of D1034 taken out.

1 Dec 2026, morning (D1036): only the newest story's pictures and video are kept; the older runs' are removed when a
story ends.

1 Dec 2026, morning (D1035): OCR is EAX_DOCUMENTS_OCR in the config file (off on a laptop, on elsewhere), applied at
every start before the packs load (the documents already there asked to be read once), and the header's start-up list
shows OCR with its percent and the documents and pages.

1 Dec 2026, morning (D1034): the backup cases wait for their project's repository to be built before fingerprinting it
(C8 compared a half-built project with a fully built restore).

1 Dec 2026, morning (D1033): an application backup goes on after one model's, project's or the organisation part's
database error (each in a savepoint); the backup cases' C1, C2 and C6 failed from it.

1 Dec 2026, morning (D1032): a change to an entity added but not committed yet is no longer a commit clash (the backup
cases' C0 in the full test).

1 Dec 2026, morning (D1031): the story's backup and restore moved to the very end of the work (the last four scenes of
part 8).

1 Dec 2026, morning (D1030): run 6's 24 failures and the dev check's six put right (scenarios on paths the API
does not have, answers expected wrongly, four product bugs: a relationship read before its commit, a nameless common
analysis, OCR and the sign-in check never queued, Setup asking GitHub). A unit test now checks every scenario's path
against the API's routes. To run only those again: eax test failed 6.

30 Nov 2026, night (D1029): the end-to-end tests described for everyone (docs/end-to-end-tests.md, in both
Documentation menus) and each with its own Self-test tab: Story shows the plan with no run, and the new API scenarios
tab lists every scenario with how it went in a run. Both were already in every full test; a test now holds them there.

30 Nov 2026, night (D1028): System admin > Tools > Setup is the deploy page itself (tools/deploy_repo.py --web makes
services/web/public/deploy/), with a new Setup guides tile and every kind of work linking its guides; the deploy
repository gets the same page and guides/setup/ at its next write.

30 Nov 2026, late evening (D1027): run 7's and the dev check's remaining bugs fixed (help catalogue, purge parent
links, Reports' clean-up stall, Monte Carlo rows wiped, the derived-model journey, wrong-kind query values, the memory
watch); the list is in decisions.md.

30 Nov 2026, evening (D1026): the story, one connected story through the screens in the owner's order
(services/api/eax/testing/story.py, docs/story.md): 8 parts, 96 scenes, every screen opened once or left out with why,
admin screens only looked at; part of the full test (suite `story`, `eax test story`); System admin › Self-test › Story
plays it, with its pictures, captions zip and video for the app's video. Migration 0131 lets the tests database take
api-scenario, story, risky and replication. Not run yet: its first run is the next step (docs/todo.md).
Release 6 closed as 6.7.0 (D774). Release 7, the documentation, closed as 7.0.0 (D786; migration 0108; releases/7.0.0.md):
the website (tools/build_website.py, docs/site; served at /site/<version>, D776 to D779), 281 How do I pages each with the
picture of its screen (`eax site shots`, eax/testing/site_shots.py; a page's `do:` line opens a tab, a link, a card or a
dialog first, D781), and the 24 printed guides (docs/manuals/manuals.json, tools/build_manuals.py, `eax site pdfs`; the PDFs
in documents/, on the website under Printed guides and in EA Explorer under Documentation › Printed guides, D783 to D785).
Release 7.9 (error codes) was added as the next release (D782).

## Done in Release 7.9 (closed as 7.9.0, D791)

Error codes (D787). One list, services/api/eax/errors.json (60 codes,
EAX-AREA-NNN, each with meaning, cause and what to do; eax/errors.py reads it):
- **The API**: every error answer has `error_code` and `to_do` beside `message`, and the header X-EAX-Error-Code (an
  after-request step in eax/app.py; the guards and handlers that know the problem set their own code).
- **The logs**: the line about an error answer, and the server-error line, carry `error_code` (eax/logging_setup.py).
- **System Admin › Health and › Alerts**: each check not up and each open alert shows its code and what to do
  (health.check_all, alerts.overview; the alert's notification and email name the code).
- **The screens**: an error message ends with its code in brackets (auth.js apiFetch).
- **`eax status`**: after the containers and disks, every problem with its code and what to do (eaxcli/problems.py;
  inside the api container `python -m eax.errors`); `eax status problems` the problems only. eax.ps1 and eax.sh call
  eaxpy for it (D331).
- **The error guide**: tools/error_guide.py writes docs/site/guides/error-codes.md from the list (`eax site build` does
  it each time); it is a Guide on the website and the last chapter of printed guide 21 (Troubleshooting).
- **`eax errors <code>`** explains a code; **Jenkins** › eax-admin › Status and error codes gives the environment's
  status, the problems and a code's meaning (D789). On-screen help, two How do I pages, guide 21 and the Jenkins guide
  describe them.
- Test: services/api/tests/test_r7_9_error_codes.py. A new code goes in errors.json, then `python tools/error_guide.py`.

## In progress

The owner's full test, evening of 9 Dec 2026, after `eax clean-restart`: what was built since 17.1.1 was made, all already in it. D1136: API scenario AS-111 (the sample industry pack installs) passes. D1137: the Tutorials card, 141 of 141 once the tutorials repository is pushed. D1138: the tutorials' loads done on the screens (each row's detail; no "through the API"), and the "coverage: the screens used by the journeys" figure counting the import, load and Changes screens. Their unit tests (test_d1136_pack_model_root_published.py, test_d1138_tutorials_on_screens.py) run in `eax dev check`, not the full test. A run with --film adds a video each chain.

Release 14.10.1 accepted on 2 Dec 2026 (D1061): what the full tests of 29 Nov to 1 Dec 2026 found, put right
(D998 to D1058), published as v14.10.1. Still to run on it: `eax test backup-cases` (D1058's fix) and the clean
`eax test full` (with OCR, D1057); what they find is fixed in 14.10.x. One question open: whether Add a document
waits by itself while a project's repository is built (D1048).

Release 20.10 started early at the owner's word (2 Dec 2026): the story's narrated video. Everything for the videos is
in videos/ (git-ignored, D1059): make-pilot.ps1 (the 30-second pilot, made and liked), eax-videos\film-story.ps1 (the
story filmed once by a frozen copy of the story test, D1060) and make-story.ps1 (the narrated video). EA Explorer's
code is as it was: the only repo change is `videos/` in .gitignore.

## Next

In order (D1005, D1006, D1062, D1069): the four books (R17, R18, R19, R23); then Release 15, pictures first, then the documents, the four books, the printed
guides and the website on GitHub Pages (Release 16 merged into it); R24, the final publish to both repositories;
Release 20, the videos, last: development closes after R20.9. The rest of Release 22 (R22.2 to R22.4, R22.6 to R22.9,
R22.11, R22.13 to R22.17) is no release of its own (D1062): done in every release that builds new features.

## Open questions

- None open. (R9.3's question was answered: the documents are mounted into the api container, read-only.)

## The laptop and GitHub

- The owner's repository: `C:\Users\gaura\Github\EA-Enterpise`, branch `main` (the work); releases on `rc` and
  `release` with tags (docs/release-process.md).
- Changes are copied to the laptop when it is linked, then the owner commits and pushes.
- Everything to Release 7 is on the laptop (18 Nov 2026). This session worked through the Claude app with the folder
  connected (files only, no command line): the owner runs every eax command.

## The trial (R5.16)

To check this handover works: give a fresh assistant only this repository and a small task (for example "add a help
entry for a new button and its test"); it should read AGENTS.md and this file, run `eax dev check`, make the change
with its test, and say which rebuild it needs. Whatever it got wrong is a gap to fix in these documents.

## Where things are

[architecture.md](architecture.md) (how it is built), [functional-description.md](functional-description.md) (what it
does, and where), [decisions.md](decisions.md), [build-phases.md](build-phases.md), [todo.md](todo.md),
`releases/<version>.md`.
