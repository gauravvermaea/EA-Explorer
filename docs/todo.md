# To do

Open items that are not part of a build phase yet, or are waiting on a test or a decision.
Tick an item (`[x]`) when it is done; remove it at the next tidy-up.

## Tutorials asked for (owner, 27 Dec 2026, 15:32: "Please make the said tutorials and make test cases for them. Please give me command to put them as feature requests to github")

- [ ] **Release 19.10: tutorial videos with each book, made and published before Release 20** (owner, 28 Dec 2026, 17:39: "Tutorial videos ... proper tutorial videos with each book"; "we will build them later"; 18:29: "make a release before 20 to prepare tutorial videos and publishing them"; D1333): planned as R40 in docs/build-phases.md; its open questions settled with the owner first (a video per tutorial or per path, the voice and length, the printed guides too or not).
- [x] **The 30-minute demo on every website** (owner, 28 Dec 2026, 17:38): the website, the GitHub page, the tutorials, the clickable demo and the videos site (D1332). The owner runs eax site build and pushes; the videos site's index.html and make-page.py are pushed in EA-Explorer-Videos.
- [x] **Fix: the reports suite stalled for 15 minutes on two dashboards, and a third answered 503** (the full test of 28 Dec 2026: DR-02 and the Application architect dashboard as the Super Admin, the runner at 3,663 MB, the laptop paging; the Data steward dashboard's charts answered 503 and a chart's code did not load): each dashboard is watched as it opens, Chromium closed at once above 3,000 MB or after 10 minutes and the dashboard opened once more; a busy answer asked again after 15 seconds, up to 3 times (D1345).
- [x] **Fix: the model copies journey still found the copy after its delete (step 51)** (the full test of 28 Dec 2026; with it the How do I pages bring-a-model-back-from-the-archive and delete-a-model and the How do I coverage line): the copy lives on, removed with the run's test data (owner, 29 Dec 2026, 07:34); the delete is done and checked on the split model; a check that a text is gone now says where it still shows (D1345).
- [x] **Fix: the same sync batch arriving twice at once was answered with an error, not "duplicate"** (the site mirror test of 29 Dec 2026: batches 1 and 2 sent twice, by the test's resend and the minute job): sending twice is allowed, taking twice never; the receiver answers the database's refusal as "duplicate", with no lock (owner, 07:49, 07:51), and a new check sends one batch twice at once (D1345).
- [x] **Fix: the OCR test's page was asked to be read before Documents had made its pages** (the OCR test of 29 Dec 2026, O7: not read in 15 minutes, nothing waiting): asked once its pages exist, and once more after 5 minutes when still not read (D1345).
- [x] **Fix: SonarQube's 5 issues in the clickable demo** (owner, 28 Dec 2026, 17:36) (D1331).
- [ ] **Tutorial M-07: Enter data in the grid** (Model administrator path): add rows, paste a block of rows from Excel, edit values in place, filter, undo, save and commit; with its starting file and a test that does it on the screens.
- [ ] **Tutorial M-08: Your own type on a drawing** (Model administrator path): a type of your own allowed to relate to a built-in one, its entities on a drawn view in draw.io with a line between them, saved and committed; with a test that does it on the screens.
- [x] **Fix: the reports suite stalled on one dashboard and lost the rest of its browser checks** (owner, 27 Dec 2026, 21:16: "yes please look into it"): the full test of 27 Dec stalled after DR-02 with the test runner at 5.46 GB; the stall watch closed the browsers and every later browser check of the suite ended. Each page's JavaScript held to 1.5 GB, each dashboard named in the step as it opens, a browser closed under a dashboard fails that one only (D1314).
- [ ] **The full test reaches EA Explorer at its real name: eaexplorer.home.arpa** (owner, 27 Dec 2026, 21:22: "next test onwards we will check DNS. I will call the application eaexplorer.localdomain.com. I will map this in hosts file"; 21:26, chosen: eaexplorer.home.arpa (localdomain.com is a public domain someone owns), and all four checks): before the test, on the laptop, the name, reports. and docs. of it resolve to this machine; HTTPS at the three names answers with a certificate covering them; signing in through Keycloak comes back to the same name; the browser journeys open https://eaexplorer.home.arpa instead of the inside address. Built (D1315): the full test's "name check" step; ticked once a full test passes it at the new name.
- [x] **The application's memory and the test containers' apart in every table** (owner, 28 Dec 2026, 11:55: "report should clearly call out in the table the application memory and test container memory"): Application memory, Test containers' memory and All containers, each its own peak (D1325).
- [x] **Fix: the full tests of 28 Dec 2026** (owner, 16:54: "check logs and let me know how test is going"): SonarQube's 3 issues (release_pages, github_log) that stopped the 14:30 run; the dev check's 4 of 16:56: a test run's website page without the search index, YouTube link and a working Print button; two test faults on Windows; the guide 10-industry-expert to print again (D1330).
- [ ] **The clickable demo: every screen answered** (owner, 28 Dec 2026: "all clicks should work"; D1329): the main screens work on the demo's data; still to answer in services/web/demo/api: reports (catalogue, designer, dashboards), views and drawn views, quality, metamodel editing, the repository and content framework pages, documentation, notifications and requests, surveys and maturity, MCP, and the System admin pages (health, jobs, backups, settings). Each shows "This is not in the demo yet" until then.
- [x] **A clickable UI prototype, and a demo for every new UI function** (owner, 28 Dec 2026, 15:36: "Build a clickable UI prototype with sample data"; "Moving forward I want all new UI functions to have clicable demos"): EA-Explorer-UI, opened by double-clicking index.html: three projects, five models, the Master Demo Project and Master Demo Model filled in, twelve demos; the rule in AGENTS.md (D1328). The owner pushes it with push-prototype.ps1.
- [x] **Tutorials for an industry pack, as a card of their own** (owner, 28 Dec 2026: "Make a tutorial out of this, how one can work with a library pack, read it upload the metamodel and work with it"; "This i think should be a new card"; "make all sample data etc"): I · Industry packs, four tutorials on the HR starter pack (find and read it, open its reference model, upload a model package, make it yours and compare), with their starting files and a self-test of each (D1327). The owner pushes EA-Explorer-Tutorials and this repository together, then runs eax site build.
- [x] **The HR starter pack published** (owner, 28 Dec 2026, 14:50: "A new pack for HR is created please read it and publish it in github"): the people function, cross-industry, with Soetdoring Group's workbook and reference model (228 entities, 168 relationships); the book and the index by tools/industry_packs_books.py on the laptop (D1326).
- [x] **The reports easier to read, printed or saved as a PDF** (owner, 28 Dec 2026, 12:04 to 12:05: "alternating colors", "EA explorer memory along with test continer memory", "average memory for each type along with peak", "On top ... percentage, number of tests total, number passed and number failed", "release and build number", "this is bold", "allow to print and download as pdf"): every table shaded a row in turn; peak and average for EA Explorer, the test containers, all and CPU; the headline at the top; Print or save as PDF (D1325).
- [x] **Every full test publishes its results, with its build number** (owner, 28 Dec 2026, 11:55: "As a part of eax full test add a step to publish the results with build number, details etc."): the last step, "publish the results": site build, the report and the site committed apart and pushed; the build (commit count, commit, branch) on the summary and the website (D1325).
- [x] **When each tutorial was last updated, under its card** (owner, 28 Dec 2026, 11:43: "I dont like this newest tutorial on top, disturbs flow for people, can we have a date under each card showing when it was last updated"): each tutorial "Updated <date>", each path card "Last updated <date>", from git (D1324).
- [x] **Every full test run on the website, under the release it ran against** (owner, 28 Dec 2026, 11:17: "A test can run against any release. We put in the release number in the test. For a release we can run a test multiple times. On multiple days"): Releases › Test reports showed none, as only runs after 19.6.0 were published; now every run with a release number, each its own page (D1323).
- [x] **Fix: the GitHub release pages did not show the release notes** (owner, 28 Dec 2026, 11:08: "the release notes for each release are not the best please make a script to fix this"): commit messages or a file path as their text, three kinds of title, 17.0.1 as Latest, no page after it; tools/release_pages.py makes each page from releases/<version>.md with its logged bugs and features (D1322).
- [x] **Fix: on Windows, eax upgrade never ran the update it asked for** (owner, 28 Dec 2026, 08:14: "Fix everything"): the full test of 27 Dec, upgrade test: 19.5.0 -> 19.6.0 "ok in 0 minutes", still 19.5.0, on every path; eax upgrade goes through eaxpy, which never ran work/updates/host-run.json (only eax.ps1 did). Now eaxpy runs it; the published 19.5.0 and 19.6.0 are upgraded with this code's updater in the test; the migration check is a warning for a published release (D1321).
- [x] **Fix: the release pack test stopped at eax init's question** (owner, 28 Dec 2026, 08:09: "more stuff has failed"): the full test of 27 Dec, release pack test, step 4: "EOFError" at "Choose 1 or 2", as Windows passes NUL as a keyboard; the tests give a closed pipe and eax init takes its default (D1320).
- [x] **Fix: the lifecycle test's smoke test found the documentation answering 500** (owner, 28 Dec 2026, 08:09): the full test of 27 Dec, lifecycle L3: 22 failed, /documentation and /admin/tests 500, as this code's images were built with compose build and run without the documentation mounts; now built as published, and the documentation list never crashes (D1319).
- [x] **Fix: an upgrade stopped by "Access is denied" on its own state file** (owner, 28 Dec 2026, 06:31: "yes please fix everything"): the full test of 27 Dec, upgrade test: both paths from 19.0.1 stopped at 19.0.1 -> 19.5.0 with "[WinError 5] Access is denied: ...\work\updates\current.tmp -> ...\current.json"; the rename is tried again for a few seconds (D1317).
- [x] **Fix: eax update asked for a version not offered ended as a success** (owner, 28 Dec 2026, 06:31): the full test of 27 Dec, upgrade test 19.5.0 -> 19.6.0: "the upgrade to 19.6.0" passed in 0 minutes with nothing updated, as eax update found nothing newer and ended 0; now it says the version is not offered and ends as not done (D1318).
- [x] **Finance starter pack into the core industry packs** (owner, 27 Dec 2026, 21:17: "added a new industry pack on finance"; "please add it to the list"): the new "Finance starter pack" folder in Industry Specific Guidance, added to GitHub as a core pack like the four of D1299 (book, workbook, readme), with its tests. Done (D1316): the material as it is (owner, 21:58: "use the material as is").
- [x] **Fix: DR-04 Dependency counts and hot spots too slow to load** (owner, 27 Dec 2026, 19:36: "FAILED reports: DR-04 Dependency counts and hot spots as super-admin: not loaded after 120 seconds"): rpt.dr_fan counted each entity's dependencies with two sub-queries per entity, each reading every relationship of every model again; counted once now (D1313).
- [x] **Today's fixes logged in GitHub as defects** (owner, 27 Dec 2026, 19:32: "ensure these are logged into github as defects"): D1307, D1308, D1310 and D1311 and their items begin "Fix:", read as bugs (D1312).
- [x] **Fix: no red banner for ClamAV switched off** (owner, 27 Dec 2026, 19:29: "clam av shows red banner, when its off. I had asked to fix this"): "Not working: Container clamav has stopped; Container clamav is unhealthy" came from the container watch's alerts, which D1292 did not cover; a container switched off in the config file is no longer an alert (D1311).
- [x] **Fix: reports: an answer the browser could not keep is not a failed report** (owner, 27 Dec 2026, 19:27: "FAILED reports: GR-02 Gaps by domain and type as super-admin: HTTP 0: ... Protocol error (Network.getResponseBody): No resource with given identifier found" x5): Chromium had let go of the charts' answers before the test read them. The dashboard is opened once more; an answer still not readable whose status was 200 is counted, said in the detail, not failed (D1310).
- [x] **Reports: Chromium started again more often** (owner, 27 Dec 2026, 19:22: "reports take a lot of memory ensure that browser is restarted"): the full test of 27 Dec held the test runner at up to 2.8 GB in the reports suite with Chromium started again every 10 dashboards; now every 5, and at once whenever the runner holds more than 1.5 GB (D1309).
- [x] **Fix: reports: a chart that cannot be drawn is caught, and SR-06 draws two-way flows** (owner, 27 Dec 2026, 19:15: "Did this report pass? If so how do we know other reports dont have such issues?"; 19:16: "Yes fix them all"): SR-06's "Data flows between applications" showed "Data error ... Sankey is a DAG, the original data has cycle!" and the reports suite would still have passed it, as it reads only what Superset answers. (1) every dashboard's page is read for Superset's error boxes after its charts answer; (2) SR-06's flows drawn as a network; (3) the run's own data holds a two-way flow and one to itself (D1308).
- [x] **Fix: the "model copies" journey picks the right model in a wizard** (owner, 27 Dec 2026, 18:18: "isnt this fixed"; "fix it"): the full test of 27 Dec, step 47, "Delete the model" stayed disabled because the wizard was run on "<copy> metamodel". D1289's exact match never matched, as each choice ends with the model's kind (D1307).
- [x] **How do I pages with a video: real tests** (owner, 27 Dec 2026, 17:40: "meke new tests"): the 37 pages with a video that were only opened are done by their batch's journey on the screens (D1306).
- [x] **The Demos tab: a Run button** (owner, 27 Dec 2026, 16:16: "why demo run tab doesnt have a button to run it?"): ▶ Run the demos, the demos suite alone (D1304).
- [x] **API response times on the test summary and the published reports** (owner, 27 Dec 2026, 16:26: "Yes add api response time to card"): typical, average, 95% and slowest per call, by method, the slowest endpoints (D1305).

## Releases 19.5, 19.6 and 20 (the plan of 14 and 15 Dec 2026; the Claude project's release plan)

- [ ] **The order from here (owner, 28 Dec 2026, 21:17: "Move every release forward to accomodate this stabalization release"; "Keep numbers, order only"; D1339)**: 19.6.1 stabilisation (R49) → 19.6.2 the certificate test and the XML exchange tests (R50) → 19.9 security fixes → 19.10 tutorial videos (R40) → 19.11 the "Your AI" tutorials (R51, D1343) → 20 the YouTube set-up → 21 the platform and connectors → 22 to 29 the collaboration releases (R41 to R48). The numbers stay; each comes after the stabilisation. Marketing runs beside them (D1337).

- [x] 19.5.0 built (D1196 to D1198): release packs and their tests and How do I pages; eax update on Windows (in its window); the test runner on a release installation; the lifecycle test; the upgrade test also from 18; the full test's bugs of 15 Dec 2026.
- [x] D1200: the upgrade test goes back from a DR pack (no eax rollback in any test); the DR check before a Windows bootstrap; the release test sees an image the installer would not pull; L5 strict; every How do I page opened on its screen (only /api/docs left); tutorials S-01, S-04, S-05 for 19.5; manual tests 07 with the lifecycle and DR pack way back; the videos workbook's rows for the seven new How do I pages.
- [ ] The owner, in order (owner, 15 Dec 2026, 10:55): 1. `work\prepare-19.5.ps1` (videos, PDFs, website, dev check, everything pushed, nothing left); 2. at night `eax test full`; 3. when it passes, publish 19.5.0. Upload the new How do I videos to YouTube at your own speed and put their links in the workbook.
- [ ] Not changed now (owner 10:56: no code removed before the test): eax rollback stays in the product; people work with the DR pack.
- [x] All in 19.5 (owner, 11:34: "there is no 19.6 everything in 19.5"): `eax test full --detach` and `eax test status`; the manual tests on the website (docs/site/platform/manual-tests.md, made by tools/manual_tests.py) and area 12 Workflows (merge, flowing down with a clash, two people, gap analysis, document versions, governance); every How do I page run as the Super Admin; new journeys: compare, project uploads, service desk, requests, change log, settings export, database integrity, sizing, an entity deleted.
- [ ] **19.6: the remaining tests** (owner, 15 Dec 2026, 11:47: "Make R19.6 and we will do the remaining tests in them"): every How do I page marked view in howdoi_check.py (about 180) done on the screens as a journey, written from its JSX, as the Super Admin, and the API docs page; workflow tests and the complex scenarios (merges and deliveries with conflicts, flow-down, collisions); report correctness on known data; governance, dispensations and risks with several people; the manual area 12 Workflows automated where it can be; the deeper areas (permissions, calculations, resilience, integrations, look and access, scale, security); a Linux server with Jenkins. **Done**: How do I pages (batches 1 to 6, D1204 to D1212), complex workflows (D1213), governance stories (D1214), every Superset report on a fixed data set (D1218), canvases and documents (D1219), security kinds (D1235), EA Explorer's own report screens on known data (batch 7, D1267). **Left, needing a server**: a Linux server with Jenkins; scale.
  How (owner, 16 Dec 2026, 06:52: "Lets do them in batches of 25 in the next release"): about 200 to 250 new tests, written 25 at a time, area by area; each batch checked by the owner running only that batch (eax test ui --journey ..., eax test howdoi) before the next is written; the full test once at the end. The count to start from (the full test of 15 Dec 2026): 292 How do I pages, 46 done on the screens, 175 only opened, 44 by another suite or command, 15 by hand, 3 not yet. Also: Viewpoints.jsx, which no screen shows (D1203), taken out.
- [ ] After 19.5.0 is published: the release pack test's step 5 (upgrade from a pack) runs for real; the upgrade test from 19.0.x on Windows uses the bootstrap until then.
- [x] 19.6 part 1 (D1199): `eax test howdoi` and the coverage list (every page's entry, a unit test keeps them all listed); the viewpoints and industry packs journeys. Since D1200 every page is at least opened on its screen; the pages' tasks still to be done on the screens are those marked view.
- [ ] 19.6 (19.6 and 19.7 merged; owner: "Do what is needed"): the rest: `eax test howdoi` (each How do I page done on the screens); a coverage list; workflow tests in every area; merges, deliveries with conflicts, gap and compare, versions, parent model changes flowing down; two users making the same change; reports checked on known data; the Business Model Canvas, operating models, documents and versions, custom documents, viewpoints (new, reused objects, name collisions, connectors, copy then change); governance, dispensations and risks as stories with several people; installing, resilience, integrations, content, look and access, scale, security; fetching the external industry packs from GitHub in the screen tests (owner, 15 Dec 2026, 09:52); `eax test full --detach` and `eax test status`; a Linux server with Jenkins.
- [x] **Product bug (D1221; fixed in D1223: while Documents works out the checksum, the stored file is read and compared), the full test of 17 Dec 2026):** a check-in of the same file as the newest version is refused only when Documents has stored that version already; checked in while it is still storing, the same file is taken as a new version (and the check-out ends with it). Refuse while Documents is still storing (its newest file has no checksum yet, or it holds fewer files than the versions counted): "Documents is still storing version N: check in again in a moment."
- [ ] **Offered, waiting for the owner (18 Dec 2026):** the sample data's slow step (the sample projects, one per template) says how far it has got ("Sample projects: 6 of 14") so a slow load stays amber and only a stopped one turns red; this morning it showed down after 30 minutes while it was still loading.
- [ ] **Release 20, measured first (D1229; owner, 18 Dec 2026, 11:14 to 11:18, "a full cache for content into the product as an architecture decision"):** the performance test (k6) on a large model with many readers; only a view, report or impact graph found slow and opened again and again gets a cache of committed results, keyed by the model's version, in PostgreSQL, permissions checked on every read. No general content cache.
- [ ] 19.8: the connectors (the connector hub, below: its own repository, hosting, set-up page and jobs filling EA Explorer through the API).
- [ ] **Releases 22 to 29, the collaboration releases, one feature each, after Release 21** (owner, 28 Dec 2026, 21:07: "white board is important"; "Ok make a new release post 21 for each of these items. One release per feature"; D1336; docs/build-phases.md R41 to R48): 22 Whiteboard (Excalidraw), 23 Wiki for the organisation and each project (Docmost), 24 Lessons learned shared back (our own), 25 Office documents in the browser (ONLYOFFICE or Collabora), 26 Chat channels (Zulip), 27 Meetings (Jitsi Meet), 28 The video platform (MediaCMS, D1335), 29 Email (Stalwart). Each: ours, their own (Miro, Confluence, Microsoft 365, Slack, Teams, Zoom, YouTube, their mail server) or none; a space per project. Each designed with the owner first, as the connectors were.
- [ ] **The industry pack studio, after 19.6.0 is published** (owner, 23 Dec 2026, 11:23 to 11:28: "There should be a whole new menu for industry experts. They setup a git repo... Once done it syncs up to github and the model can be used by others"): a new Industry packs menu for Industry Modellers and Super Admins. (1) Pack repositories: add one or more GitHub repositories the expert already made (public or private, a fine-grained token kept as a secret), and Set up writes the structure. (2) Pack editor: upload the read me, book, workbook, metamodel Excel, the model (Excel converted, our package, or a library model), decks and templates; checked; previewed. (3) Templates to download. (4) Sync to GitHub: sizes, SHA-256 and index written, the change shown, committed and pushed. Design: the Claude project's claude/ea-explorer-industry-pack-studio-design.md. Open questions: GitHub only or more; a token or a GitHub App; an approval before sync; our packs moved to EA-Explorer-Industry-Packs through it.
- [ ] Industry packs in a repository of their own (EA-Explorer-Industry-Packs: the folder moved, the default pack source pointed at it), later (owner, 23 Dec 2026, 11:23: "for now main repo, we will add additional repo later"). For now they stay in industry-packs/ of the main repository.
- [x] D1270: 19.6.0 notes with D1267 to D1269; AS-173 to AS-176 and manual 11-31; the demos' YouTube text; five starter packs (books copied in by documentation\industry-packs\add-books.ps1); How do I page; LinkedIn post. Also tutorials P-13 and S-08, C-04, the trade-offs How do I page, three marketing site cards.
- [x] D1271 (24 Dec 2026): the database reads new certificates and revocation lists by itself (a watcher in db-start.sh; the list valid as long as the authority; eax certs reload); the certificates renew by themselves every night (r6certs on); a stuck start says the cause, the log line and the commands (eaxcli/stuck.py, in eax.ps1, eax.sh and eaxcli). Also the CI fixes of 23 Dec 2026 and the release script's Run-Git.
- [x] D1272 (24 Dec 2026): the demos rock solid: every scene looked at before and while it is filmed; a demo with a problem on a screen is not made (videos\demos\problems.md); make-demos.ps1 -Check, run by make-videos.ps1 first.
- [x] D1273 (24 Dec 2026): eax packs start / build, a pack of your own in your own Git; the Lite upload tried three times; Viewpoints.jsx out.
- [x] D1277 (26 Dec 2026): the 16 failures of the full test of 26 Dec 2026 put right: the upload read twice, a model archived while being copied, the maintenance page's headers, SR-22 (D1276), pypdf 7.2.0 (Pillow's ImageMath advisory accepted until 28 Feb 2027, no fix released), and nine tests that were wrong. To see: the next full test.
- [x] D1275 (26 Dec 2026): the upgrade, release pack and lifecycle tests read the published releases from the local code and deploy repositories (tagged in both), clone the deploy files from the local one, and point an older release's updater at a local mirror of GitHub's list; nothing from GitHub's API. To see: the three run in the next full test.
- [x] D1274 (25 Dec 2026): the repository database owned by the installer's login (eax_migrator), the application's login (eax_app) reading and changing rows only: handed over at each start by python -m eax.db_owner settle, the migrations, the job queue and the change log made as the owner, migration 0156 (the bypass for the API's login, the history guard's DELETE flag). To see in the next full test: the D1264 check and the new tried check ("the application's login is refused changing tables and the owner is not (tried)") pass; the upgrade path: eax test upgrade --from 19.6.0 (this code's images, a 19.6.0 database handed over); nothing refused for eax_app in the logs ("permission denied", "must be owner").
- [ ] The owner: `git rm services/web/src/Viewpoints.jsx`; `git update-index --chmod=+x eax.sh eax-deploy.sh eaxpy.sh` (the CI test bench); in .github/workflows/*.yml actions/checkout@v4 -> @v5 and actions/setup-node@v4 -> @v5 (the Node 20 warning).
- [ ] The owner: after the commit, `.\eax restart` (the database starts with its watcher), then `.\eax certs` (every certificate current) and System Admin > Schedules (Renew the certificates that are due: on).
- [x] Release 20 demos told as stories, fifteen of them, 20.2 the longest (D1268); the TOGAF and ArchiMate books and other reference material as a zip or a folder (D1269).
- [ ] 20: the whole YouTube set-up (owner, 15 Dec 2026, 12:04: "20 is entirer youtube setup"): the channel and its playlists; every video uploaded (the How do I videos, the guides, EA Explorer at work, the overviews, the Lab) with its title, description, captions and playlist from the videos workbook; the website and the deploy page linked to each; the role-wise demos (Admin, Architect, PM, Model Admin, others; about 45 minutes each, on the screens; playlist "Role-wise demos").
- [ ] **20.16 to 20.18: upload the new videos to YouTube** (owner, 24 Dec 2026, 13:39: "add an element in R 20, that we also need to upload the new videos to Youtube"): the 11 How do I videos and the 15 demos made on 24 Dec 2026 (make-videos.ps1), uploaded in YouTube Studio with their file names as titles, then `.\videos\publish-videos.ps1`, `.\eax site build` and the website pushed, `-Public` after a look; then the 216 made earlier and not uploaded (the workbook's Still to do tab); the 7 AI How do I pages: a story video or none (owner to decide).
- [ ] **20.19: the demos on both websites, once every video is uploaded** (owner, 27 Dec 2026, 10:18: "This can only be done when all the videos are uploaded"). The marketing website (https://gauravvermaea.github.io/EA-Explorer-Web/): on the main page, the 30-minute demo next to the 2-minute video and the Story; after Brochures, a Demos page with all the demos. At the bottom of its main page, in "Everything in one place", the 30-minute demo linked beside "EA Explorer in two minutes" and "The story" (owner, 27 Dec 2026, 14:13: "at the bottom where we have videos, once the demo is loaded we will have to link it"). The documentation website (https://gauravvermaea.github.io/EA-Explorer/): on the main page, the 1-hour demo between Northwind and Lab; on the Videos page, the 1-hour demo between Northwind and Lab; before Overview, another collapsible area, Demos, with all the demos; on the Your role tab, each role's demos on that role's own page; and further, the demos mapped wherever else they fit. Embedded on the sites' own pages, not sent to YouTube (the site stays static). Tests.

## Release 19: the Lab (D1170, docs/build-phases.md R19.0 to R19.9)

- [ ] To settle with the owner, one at a time: where the Lab's codespace lives (proposed: the deploy repository); the machine size (from R19.1's measurements); which screens beyond the ten cuts are frozen; the notice's words.
- [x] R19.2 to R19.7 built (D1171); R19.8 marked by a rule; R19.9 the How do I and setup guide.
- [ ] The owner: site build, deploy repository made and pushed, a codespace opened from Launch the Lab: R19.1's measurements (time to first start, memory, the 4-core hours) and what breaks there.
- [ ] R19.8: run the tutorials against a Lab and correct the list (tools/tutorials.py LAB_NOT).
- [ ] R19.9: the Install guide's chapter, the help for the banner, release 19.0.0 (version, notes); images published only when all of it is done (owner, 11:13).
- [ ] `eax site links` (D1173): run it after each publish.

### Part of the final publish of the Lab (owner, 14 Dec 2026, 11:43: "when we are finally done we want this to be build from Release 19 or 20 or whatever is latest not main"; "Add this to part of final publish")

- [ ] The Lab built from the newest release, not main, starting with Release 19 itself (owner, 14 Dec 2026, 11:46: "when we do relase 19, ensure it stops picking from main and picks from R19"): part of finishing Release 19, not later. To propose first: work/lab-publish.ps1 (or the release script) moves a `lab` branch of EA-Explorer-Deploy to the newest release tag; the prebuild is set on that branch, and Launch the Lab's link opens it (codespaces.new/.../tree/lab); the D1188 `git pull` then pulls that branch, not main. Images by that release's version, never `latest`. Tests.
- [ ] The guide videos for machines with no YouTube (owner, 14 Dec 2026, 11:43: "When we are done with all the vidoes we will also publish them to a github for those users who want to put them on to the DMS, this will be if the users do not have internet access to Youtube from there machines"): when every video is done. To propose first: which repository, and how they are held (GitHub refuses files over 100 MB in a repository, so likely a release's assets, up to 2 GB each); a list matching videos.json; how a user loads them into Documents (DMS), and the website's link to them. Tests.

## Connectors: the backlog, in Release 19.8 (owner, 15 Dec 2026, 12:01: "Connectors are in R 19.8"; 12 Dec 2026, 20:39 to 20:43: an external review said "the platform doesnt come with out of box connectors"; "Make a list of all external platfomrms we want to connect with"; "based on these make a connector list add open source tools and CMDB we should connect to as well")

Nothing is built yet; this is the list to choose from, one connector at a time, each proposed first. Compared with Orbus
(ServiceNow, Jira, Azure DevOps, AWS, Power BI, Power Automate and Microsoft 365, Flexera and Eracent IT-Pedia,
ManageEngine; OrbusInfinity Flow with 150+ building blocks, a REST API, webhooks) and SAP LeanIX (ServiceNow with CSDM,
Jira, SAP Signavio, Collibra, Apptio, Lucidchart, Confluence, OData, SAP Cloud ALM; SaaS discovery through Entra ID,
Defender for Cloud Apps, Okta, Netskope, Zscaler, WalkMe). Already in EA Explorer: the REST API, Excel and CSV loads with
remembered mapping, the MCP server, site sync; the ArchiMate exchange format is coming.

Where they live (owner, 12 Dec 2026, 20:50: "I wan this not to be part of a core code but extenral system", "it runs in
its own space", "it can live in its own seperate repository"): a connector hub of its own, in its own repository and
hosting, outside EA Explorer's code: (1) its own page, (2) the connectors configured there, (3) its own jobs run them and
populate EA Explorer over the API. EA Explorer only gains what the hub needs from the API (to be designed with it). Each
connector's "Free install to build and test against" is in the table the owner has (ea-explorer-connectors-table.md).

How every connector is built: it fetches, then the existing load (mapping, preview, commit) does the rest; a schedule,
where each element came from (system and time), and a rule for when the source and the model disagree. Tested against
recorded answers in the normal test run, a stand-in server for paging and errors, and a monthly live check against a
free sandbox; a pilot client's read-only test account before it is called done.

P1 = first; P2 = once P1 is proven; P3 = later. OSS = open source.

**Service management and CMDBs**

| Connector | Kind | Brings in | ArchiMate | P | To build and test |
|---|---|---|---|---|---|
| ServiceNow CMDB (to CSDM) | Commercial | Applications, application services, servers, databases, dependencies | Application, Technology | P1 | Free personal developer instance |
| BMC Helix CMDB | Commercial | The same, for BMC clients | Application, Technology | P2 | Client access |
| Jira Service Management Assets | Commercial | Assets and their links | Application, Technology | P2 | Atlassian free plan (to check) |
| ManageEngine ServiceDesk Plus / AssetExplorer | Commercial | Assets, software | Technology | P3 | Trial (to check) |
| Ivanti Neurons for ITSM | Commercial | CMDB items | Application, Technology | P3 | Client access |
| Freshservice / Device42 | Commercial | CMDB, discovered dependencies | Application, Technology | P3 | Trial (to check) |
| Lansweeper | Commercial | Discovered hardware and software | Technology | P3 | Trial (to check) |
| iTop (Combodo) | OSS | CMDB: applications, servers, links | Application, Technology | P2 | Docker, local |
| GLPI | OSS | Assets, software, contracts | Technology | P2 | Docker, local |
| i-doit (open edition) | OSS | CMDB objects and relations | Application, Technology | P3 | Docker, local |
| NetBox | OSS | Sites, racks, devices, networks (source of truth) | Technology, Physical | P2 | Docker, local |
| Snipe-IT | OSS | Hardware and licence assets | Technology | P3 | Docker, local |
| Ralph (Allegro) | OSS | Data centre assets, CMDB | Technology, Physical | P3 | Docker, local |

**Projects and portfolio**

| Connector | Kind | Brings in | ArchiMate | P | To build and test |
|---|---|---|---|---|---|
| Jira Software | Commercial | Projects, epics, owners, status | Implementation (work packages) | P1 | Free plan, 10 users |
| Azure DevOps Boards | Commercial | Projects, epics, features | Implementation | P1 | Free for 5 users |
| ServiceNow SPM | Commercial | Portfolio, programmes, projects | Implementation, Strategy | P2 | Developer instance (to check) |
| Planview / Broadcom Clarity | Commercial | Portfolio, budgets | Implementation, Strategy | P3 | Client access |
| Microsoft Project / Planner | Commercial | Plans, tasks | Implementation | P3 | Microsoft 365 |
| OpenProject | OSS | Projects, work packages, phases | Implementation | P2 | Docker, local |
| Redmine | OSS | Projects, issues | Implementation | P3 | Docker, local |
| Taiga | OSS | Agile projects, epics | Implementation | P3 | Docker, local |

**Identity and the applications people use**

| Connector | Kind | Brings in | ArchiMate | P | To build and test |
|---|---|---|---|---|---|
| Microsoft Entra ID | Commercial | Registered applications, owners, groups | Application, Business (actors) | P1 | Free Azure account |
| Microsoft Defender for Cloud Apps | Commercial | SaaS in use | Application | P2 | Client or partner access |
| Okta | Commercial | Applications, owners | Application, Business | P2 | Developer account (to check) |
| Keycloak | OSS | Clients (applications), realms, groups | Application, Business | P2 | Already inside EA Explorer |
| OpenLDAP / FreeIPA | OSS | People, groups, organisation units | Business (actors, roles) | P3 | Docker, local |

**Cloud, infrastructure and run time**

| Connector | Kind | Brings in | ArchiMate | P | To build and test |
|---|---|---|---|---|---|
| Microsoft Azure | Commercial | Subscriptions, resources, tags | Technology | P1 | Own account |
| AWS | Commercial | Accounts, resources, tags | Technology | P1 | Own account |
| Google Cloud | Commercial | Projects, resources | Technology | P2 | Free tier |
| VMware vCenter | Commercial | Hosts, virtual machines | Technology | P3 | Client access |
| Kubernetes | OSS | Clusters, namespaces, workloads | Technology | P2 | Local (Docker Desktop, kind) |
| Terraform / OpenTofu state | OSS (OpenTofu) | What the infrastructure code built | Technology | P2 | Local files |
| Ansible inventory / AWX | OSS | Hosts and groups | Technology | P3 | Local files |
| Zabbix | OSS | Monitored hosts and services | Technology | P3 | Docker, local |
| OpenTelemetry / Jaeger | OSS | Which service calls which, at run time | Application (flows) | P3 | Docker, local |
| Dynatrace / Datadog | Commercial | Run-time topology | Application, Technology | P3 | Trial (to check) |

**Lifecycle, risk and cost**

| Connector | Kind | Brings in | ArchiMate | P | To build and test |
|---|---|---|---|---|---|
| endoflife.date | OSS (open data) | End-of-life dates of products and versions | Properties on technology | P1 | Public API, free |
| OWASP Dependency-Track / CycloneDX SBOMs | OSS | Components, versions, known vulnerabilities | Application, Technology | P2 | Docker, local |
| Flexera / Eracent IT-Pedia | Commercial | Product lifecycle and licence data | Properties on technology | P2 | Client access (Orbus has both) |
| Apptio / cloud cost (Azure Cost Management, AWS Cost Explorer) | Commercial | Cost per application | Properties | P3 | Own cloud accounts for cost |
| ServiceNow GRC / Archer | Commercial | Risks, controls, policies | Motivation (constraints, assessments) | P3 | Client access |

**Processes and data**

| Connector | Kind | Brings in | ArchiMate | P | To build and test |
|---|---|---|---|---|---|
| BPMN files (Signavio, ARIS, Bizagi, Camunda, bpmn.io) | Standard | Processes and their steps | Business | P2 | Free modellers export BPMN |
| SAP Signavio (live) | Commercial | Processes, owners | Business | P3 | Trial (to check) |
| Camunda 7 (community) | OSS | Deployed process definitions | Business | P3 | Docker, local |
| Collibra | Commercial | Glossary, data domains, owners | Information, Business | P3 | Client access |
| Microsoft Purview | Commercial | Data assets, classifications | Information (data objects) | P2 | Azure account |
| OpenMetadata / DataHub / Apache Atlas | OSS | Data assets, lineage, owners | Information | P2 | Docker, local |

**Code, APIs and other architecture tools**

| Connector | Kind | Brings in | ArchiMate | P | To build and test |
|---|---|---|---|---|---|
| ArchiMate exchange format (Archi, Sparx, BiZZdesign, iServer) | Standard | Whole models in and out | All | P1 | Archi (OSS) |
| Structurizr DSL (C4) | OSS | Software systems, containers, relations | Application | P3 | Local files |
| GitHub / GitLab | Commercial / OSS | Repositories as components, owners | Application | P2 | Free plans |
| Backstage | OSS | Service catalogue: components, APIs, owners | Application | P2 | Docker, local |
| API gateways (Azure APIM, Kong, Apigee) | Commercial / OSS (Kong) | APIs, their consumers | Application (interfaces) | P3 | Kong locally; Azure |
| OpenAPI files | Standard | An API's operations | Application (interfaces, services) | P2 | Local files |

**Getting the model out, and telling people**

| Connector | Kind | Does | P | To build and test |
|---|---|---|---|---|
| Webhooks | Built in | Calls another system when something changes | P1 | Local |
| Power BI (OData feed) | Commercial | Reports in the tool reporting teams already use | P2 | Power BI Desktop, free |
| Microsoft Power Automate | Commercial | Approvals and alerts in Teams, Outlook, SharePoint | P2 | Microsoft 365 |
| Confluence / SharePoint | Commercial | Reports and elements shown inside pages | P3 | Free plans (to check) |
| Microsoft Teams / Slack / Mattermost (OSS) | Mixed | Notices: approvals, changes, unaligned work | P3 | Free plans |

Left out on purpose: the APIs of other EA tools (LeanIX, Ardoq); the ArchiMate exchange format covers moving models.
Excel and CSV are already loaded.

## When a release needs a new major PostgreSQL version (D1155; owner, 11 Dec 2026: "Everything should be via an upgrade. But thats not something we need to worry right now, only when a new major DB comes along"; "and we cant test it. DB upgrade wont happen in isolation")

- Not now. That release's own `eax upgrade` moves the data: a full backup; the old volume kept; the new PostgreSQL on a new volume; every database restored from the backup; the release's scripts; the nothing-lost comparison; the test chosen; `eax rollback` back to the old volume. Tested as that release's upgrade (`eax test upgrade`), never alone.

## Release 14.10.1 (D1061)

- [ ] Publish it: `python tools/release.py freeze 14.10.1`, `.\eax site build`, then the git commands of `python tools/release.py commands 14.10.1` (the deploy repository too).
- [ ] On it: `eax test backup-cases` (D1058), then the clean `eax test full` (with OCR); what fails is fixed in 14.10.x.

## Release 15: closing as 15.0.0 (D1069)

- [ ] Run `.\documentation\run-all.ps1` (copy in, freeze, site check, shots, pdfs, one dev check), then push `documentation\push-in-batches.txt` in order, then each guide on its own with the commands it printed.
- The website publishes itself: .github/workflows/static.yml on every push to main (R16.4). documentation\github\site.yml is not needed.
- [ ] Tag v15.0.0 once everything is pushed (D1066).
- Next: the four books (R17, R18, R19, R23).

### Before (kept for the record)

- [ ] R16.1 built (D1063): rebuild the test runner and run `.\eax site shots` once the samples show in the lists; every picture taken on one build, the summary 0 skipped and 0 failed.
- [x] R15.1 built (D1067): the guide versions; `eax site pdfs` prints only what changed and ends with one push per guide (D1064). `eax site build` now removes the older site/<version> folders (commit their deletion).
- [ ] R15, R15.2 to R15.4: every document read against the product and made better (D1065): the How do I pages in detail and the developer cases worked through, every report saying how to read it, install and run with the deployment as it is now (R15.5), with chapters for the deploy project; the deploy website links to the guides, never a copy (D1068).
- [ ] R16.2 the printed guides, the books (R17, R18, R19, R23), R16.3 the Features page, R16.4 the website on GitHub Pages.
- No tag or version for a part: one tag when the whole of Release 15 is accepted (D1066).

## The story's narrated video (D1059, D1060)

- [ ] Delete services/api/tests/test_d1060_story_film.py: the tests of the --film option, taken out (D1060).
- [x] `.\videos\eax-videos\film-story.ps1`, then `.\videos\make-story.ps1`: made videos\out\story.mp4 (2 Dec 2026).
- [ ] The made video is not good enough to publish (owner, 2 Dec 2026, 12:12). Next: made by hand, or from a script the owner writes (the words and what is shown).

## Tonight, after the work of 30 Nov 2026 (D1018 to D1022)

- [ ] D1030: after a clean rebuild, eax test failed 6: the 24 checks of run 6 again (the story, the API scenarios, Setup, OCR).
- [ ] D1030: gitleaks flags services/api/migrations/released.json (sha256 file hashes): accept with the owner's words, or not.
- [ ] D1029: after the rebuild of api and web, Documentation › End-to-end tests opens for any signed-in person; System admin › Self-test › Story shows The plan, and the API scenarios tab shows the latest full run's outcome for each scenario.

- [ ] D1028: after the rebuild of web, System admin > Tools > Setup shows the deploy page; try a Setup guide (values fill the commands) and a tile's Guides links. At the next release, `python tools/deploy_repo.py --to ..\EA-Explorer-Deploy` brings the same page and guides/setup/ to the deploy repository.
- [ ] D1027's fixes after the rebuild: `.\eax dev check` passes (the help catalogue); in the next full run the Monte Carlo journey and "new model derived" pass, the clean-up removes the earlier runs' models, and Reports' test users go without a 15-minute wait.
- [ ] The story (D1026): a clean rebuild of api, web and the test runner, then `.\eax test story` on its own first (25 to 45 minutes); System admin › Self-test › Story shows it scene by scene. A scene that fails names the step and what the page showed: a word that differs on the screen is the story's to correct; a screen that misbehaves is discussed first.
- [ ] Migration 0131 (D1026) runs at the rebuild: without it a run with api-scenario or story is refused when it is recorded.
- [ ] After the story: the Story tab's Play, the zip of captions and pictures, and the video download; the run's end removes the story's project, survey and model backups.
- [ ] A clean rebuild of api, ops, web and the test runner (`eax test --build`): today's changes are in all four.
- [ ] `.\eax dev check`: it now makes the estate diagrams and the website first (D1021).
- [ ] `.\eax test api-scenario` on its own first (102 scenarios, D1019, D1022), then `.\eax test full`; the first run deletes, for up to two minutes, Documents' folders of earlier test projects (D1020): watch the run's log for "Documents: n of m test project folder(s)" and run again until none are left.
- [ ] Read the api-scenario results: a field read back under another name is the test's to correct; a refusal in other words, or a 500, is discussed first.
- [ ] Once, with the risky box (`.\eax test full --risky`): the settings transfer scenarios AS-84 and AS-85.
- [ ] Watch: `GET /api/v1/admin/coverage` answers within the minute for every role (D1020); the project upload no longer answers 503.
- [ ] The calendar links (D1023, D1024): AS-103 (a project's) and AS-105 (the organisation's) pass; their events are gone from both calendars after the run.
- [ ] By 31 Dec 2026: CVE-2026-17106 and CVE-2026-78661 (the ops image's docker:29-cli plug-ins) stop being accepted; check whether a newer docker:29-cli carries the fixes, rebuild ops clean, and the security gate passes, or the owner decides again.

## Release 14.10.0 (with 14.9.0 inside it, D996): testing this evening, before anything else is built (owner, 29 Nov 2026, 08:12: "lets accept the release and we can start testing. Lets finish all testing before we build anything else"; D990)

Release 22 accepted as 14.9.0 (D989), the first published release since 14.5.0 (it holds 14.6, 14.7, 14.8 and 22). Nothing new is built until every item here passes; what fails is fixed and run again.

- [ ] `python tools/build_website.py` (the website's 14.9.0 copy, with the deploy page on its home and install pages, D987).
- [ ] `.\eax clean-restart --wait-all` (14.6's breaking change: a laptop only).
- [ ] `.\eax test full`: the dev check, the self-test with the attack test, SonarQube, the site mirror, every safe eax command; then the backup and restore test, the backup cases, the DR drill, the release test and the upgrade test (D1041).
- [ ] Only if Jenkins is wanted: `.\eax jenkins up`, then `.\eax test jenkins` (never part of the full test, D992).
- [ ] The new commands' refusals, by hand: `.\eax upgrade --from 14.5.0` (refused: the installation reports 14.9.0), `.\eax upgrade --from 14.9.0` (nothing newer published), `.\eax update` (offers only the next release, none yet), `python tools/release.py next 14.8.0` (14.9.0), `python tools/release.py check v14.9.0` (consistent).
- [ ] The DR check by hand once: `.\dr\eax-drill.ps1 -Install <folder> -Dr <new folder> -Temp <folder> -SmokeAfter -Strict -ThenBack` (a failed smoke test now fails the drill).
- [ ] The deploy page opened from the deploy repository folder: the newest release at the top, the release choice on the basic and advanced installs, the Upgrade tile naming the next release (14.9.0 after 14.8.0) and refusing 14.5.0, the Commands tile's upgrade.
- [ ] New in tonight's run (D997): `.\eax test site-mirror` on its own first (Windows may ask to let Python listen on port 8080: allow it); then System admin › Self-test › Manual tests opens, a result saves, both downloads work.
- [ ] First: a clean rebuild of api, web and ops (D999 to D1003, D1007 to D1010), `git rm -r manual-tests/data`, commit.
- [ ] On the full test's browser results: every "pop-up: …" line (D1010) passes, and "pop-ups opened" names no pop-up not reached; a pop-up not reached gets a journey, a failed one is fixed and run again (`eax test --repeat`).
- [ ] `.\eax test replication` and `.\eax test risky` (their tabs on Test runs), then the Full test with the risky box ticked (D999).
- [ ] `.\eax sync-demo out` and `.\eax sync-demo in` (docs/sync-demo.md; manual 02-18 to 02-20), then `.\eax sync-demo clean`.
- [ ] The manual tests: manual-tests\manual-tests.xlsx, or on the Self-test page (12 areas, 151 steps; site pairing's new 02-21 to 02-24: Copy, Open and the tabs, a model made later, uncommitted changes with DR; 11-21 to 11-28: plain errors on top with a red pointer, models and projects from scratch, the library and derived, a greyed button saying why, a page's message on top).
- [ ] Then the release, 14.10.0 (14.9.0 is not tagged on its own, D996): `python tools/release.py check 14.10.0`, then `python tools/release.py commands 14.10.0`. Was: `python tools/release.py commands 14.9.0` (both repositories, the deploy repository tagged v14.9.0 too); Publish images (Actions); the 11 packages made public once; `.\eax test release --published`; the basic install double-clicked on Windows and run on Linux (it now fetches the deploy repository at v14.9.0).

## After every 14.10 fix passes (owner, 1 Dec 2026, 18:18: "after everything is fixed"; D1053)

- [ ] The story test makes its project and waits for its repository in Documents before part 1, not in the middle of
  part 7 (D1048, D1052): the wait in a setup step of its own, the story itself straight through, as the narrated video
  will (R20.10).

## Release 14.10: AWS and Azure, accepted in 14.10.0 (D995, D996)

Accepted 29 Nov 2026, 10:14. Nothing has run in a cloud account yet: the owner tries it in his own.

- [ ] `eax dev check` (tests/test_r14_10_cloud.py, and the option and deploy repository tests).
- [ ] Commit, then `python tools/deploy_repo.py --to ../EA-Explorer-Deploy` (the cloud files are taken from git: they reach the deploy repository only once committed).
- [ ] `eax test smoke --url https://localhost --insecure` against the laptop (the checks over an address).
- [ ] R14.10.8 in an AWS account of its own: `./eax-cloud check`, `deploy`, the DNS records, `deploy` again, `test --smoke`, `backup`, `teardown`; then the same in Azure. First things to watch: the Fargate tasks finding each other by name, Azure's TCP ports and the front door's names there, the managed certificates, the setup job on the share, Keycloak and Mayan on the managed database.
- [ ] Decide: Jenkins in the cloud with no agent (R14.10.7); the Health page's three checks on Azure (a core change, so the owner's call).

## The order to the end of development (owner, 29 Nov 2026, 18:20 and 18:23; D1005, D1006, docs/build-phases.md)

- [ ] **Release 15: pictures, documents, books and the website, one release**: every screenshot first (R16.1), then every document checked (R15, R15.1), the books on those pictures (R17, R18, R19, R23), the printed guides made again (R16.2), the website from them (R16.3) on GitHub Pages (R16.4).
- [ ] **R24: the final publish** to both repositories, EA-Enterpise and EA-Explorer-Deploy.
- [ ] **Release 20: the videos**, ending with R20.9: the videos linked back to the website, and the website published again; then development work closes.
- [ ] **Release 20: a video on architecture trade-offs** (owner, 22 Dec 2026, 09:10: "We need a video on architecture trade offs please ensure its part of Release 20"; D1263): the Trade-offs tab on the sample TO-001 in Protea Claims Transformation 2028: the question and its criteria, the options scored and linked, the comparison and Excel, the selection combining two options and what it meets, the sign-off and its decision record. Its outline: the LinkedIn carousel of 22 Dec 2026 (10 slides). Recorded once D1263 has passed its tests.
- The security extras carried from Release 6 (the config file encrypted, certificates for the remaining internal links, ACME) are dropped.
- The rest of Release 22 (R22.2 to R22.4, R22.6 to R22.9, R22.11, R22.13 to R22.17) is no release of its own (owner, 2 Dec 2026, 12:11; D1062): done in every release that builds new features, as part of that release.

## After the current work: marketing, making EA Explorer known (owner, 29 Nov 2026, 08:24: "after all the current work is done, we need to start focusing on marketing and making this visible. We have a good product but I have no idea how to make people aware of this")

- [ ] When: **now** (owner, 28 Dec 2026, 21:11: "I also think marketing can start now"; D1337), no longer after Release 20 (owner, 15 Dec 2026, 12:07: "we will do all this after Release 20"). The marketing site is live (https://gauravvermaea.github.io/EA-Explorer-Web/), the 30-minute demo is on YouTube (https://youtu.be/N18JiQhTgUY) and its LinkedIn posts are drafted (28 Dec 2026). The framing (12:06): open source, free and his own, not competing with anyone; one line used everywhere; LinkedIn business posts twice a week with a clip, YouTube, GitHub, the TOGAF and ArchiMate communities; the Lab as the front door; launch moments for 19.5, the Lab, 19.8 and 20.
- [ ] The offer (owner, 15 Dec 2026, 12:23: "When we market we want to also start saying we will provide SAAS and managed services"): EA Explorer stays free and open source to run yourself; SaaS (we host it for you) and managed services (we run it on your own servers or cloud) said from the start. To settle before saying it: who provides it (which company), what each includes (hosting, backups and DR, updates, support hours, response times), prices, where data is hosted, and the hosting itself (the cloud deployment from Release 14.10). Claude leads the marketing: the owner has asked for help with all of it (12:07).

- [ ] A product website, built new (owner, 15 Dec 2026, 17:50: "Add another marketing story, product website. Current core website is a documentation not marketing or branding page so we will have to build it"): the documentation website stays as it is; a separate marketing and branding site in front of it: what EA Explorer is and who it is for, in one look; screens and short clips; the Lab as the front door; free and open source to run yourself, with managed service and hosting (the LinkedIn contact, D1202); the guides, tutorials, How do I pages, deploy page and GitHub linked from it. To settle with the owner first: its address (a domain of its own or a GitHub Pages site), the look and brand (logo, colours, the banner of D1201), the pages and their words, and where it is kept (a repository of its own or a folder of the code repository). Claude drafts it; the owner approves the look before it is built.
- [ ] The sites under one domain (owner, 15 Dec 2026, 17:53): eaexplorer.com, the one-page marketing site (new); docs.eaexplorer.com, today's website (gauravvermaea.github.io/EA-Explorer); deploy.eaexplorer.com, the deploy page (gauravvermaea.github.io/EA-Explorer-Deploy); demo.eaexplorer.com, EA Explorer itself running as a demo; the tutorials and videos stay inside the docs site (no site of their own); GitHub stays as it is. Needs: the domain bought by the owner and its DNS (CNAME records to GitHub Pages for docs and deploy, a CNAME file in each published site, HTTPS on); the addresses in the code moved (build_website.py SITE_URL and DEPLOY, the deploy page, README, guides, Lab, help, tests), with the old github.io addresses still working (GitHub redirects them once a custom domain is set); the demo: a server of its own (not the laptop), sample data only, reset every night, no real data, sign-in for visitors: a free Auditor account (owner, 17:54: "On the demo site we will give a free auditor account for them to play with or something"; the Auditor role sees everything and changes nothing, secrets hidden, R5.22, D693; then, for anyone who wants more (17:55: "and users who are interested can get an account or launch themselvs in the lab"): an account of their own on request (to settle: who gives it, what role, how long it lasts), or their own EA Explorer in the Lab (GitHub Codespaces, full access, nothing to install); to settle: hiding the System Admin pages that show the server from the Auditor on the demo), its cost and who looks after it.
- [ ] To discuss with the owner once 14.9.0 is released and the planned releases are done: who it is for first, the message, the channels and a plan. Nothing built for it until then.

## Release 14.7: Monte Carlo simulation, decided (owner, 27 Nov 2026, D957)

- [x] **Discussed and decided 27 Nov 2026, 15:13 to 15:20 (D957): all four uses; the AI and a screen; ranges kept in a project study; PERT, triangular and an event; move-together groups; a currency per study and the risk scales set once; release 14.7. To be built after 14.6.** Was: **Discuss the proposal before anything is built** (owner, 08:11: "Please make a new release for this but before we start documentation. We will discuss then"): docs/release-14.7-monte-carlo.md, its seven questions; then the decisions and the rows R14.7.1 to R14.7.6 in docs/build-phases.md.

## Release 14.8: a separate repository for deploying (owner, 27 Nov 2026, D961)

- [ ] **When it is built**: the owner makes the repository; the images go to both GitHub's registry and Docker Hub (D963): the owner makes a Docker Hub account and access token, and a GitHub token that writes packages, both kept as eax secrets; what the deploy guides are; a first-run container so `docker compose up` alone starts everything. Replaces the code/ and deployment/ split (D958, D960).

- After 14.8 (owner, 28 Nov 2026, 10:36): R14.8.4 in build-phases.md (D978): upgrade in both repositories, PDFs only in the deploy repository, the repositories and websites pointing to each other, the website baked into the images.
- [x] Folded into the Release 14.9.0 testing above (29 Nov 2026). Was: 14.6, 14.7 and 14.8 accepted by the owner (28 Nov 2026, 22:38) with these still to run, each to be fixed as found: `python tools/build_website.py` (the website folder is behind its sources); a clean restart, then `eax test backup-cases` (it never ran in the full test of 28 Nov: the containers were older than its code), `eax test ui` (the ArchiMate drop-down journey, its test fixed), `eax test reports` (DR-01 timed out once) and `eax dev check`; `eax test release` (D980, first run); Publish images run once (Actions), the 11 packages made public, `eax test release --published`; the basic install double-clicked on Windows and run on Linux; version.toml to 14.8.0 and the tag v14.8.0 when the owner says.
- [x] Release 21 closed 29 Nov 2026 (D983): done by 14.8; R21.2 and R21.3 dropped. Several database servers for performance: later (owner, 28 Nov 2026).
- [x] The deploy page's AWS, Azure and DigitalOcean VM choices taken off (29 Nov 2026, D991); native containers are Release 14.10, after 14.9.0's testing.
## Carried out of Release 7 (D786): now in Release 15 (the guides' labels, the drawn-view pictures, the stale lines, the deep dives' text, GitHub Pages), D1005, D1006

- [ ] **R7.7: the website on GitHub Pages**, published with each release (the folder services/web/public/site/<version> as it is).
- [ ] **R7.7: the deep technical dives** (architecture, the database, the API, MCP, the metamodel, security, testing), each with its video (R9).
- [ ] **The printed guides: four labels to check on screen**: Relate to, Do again, What is this?, Send for review (D781).
- [ ] **The drawn-view pictures**: the four drawn-view How do I pages show the Custom views list; point them at a drawn view the demo model has (D781).
- [ ] **Stale lines in the documentation**: command-line-and-console.md (deploys to AWS, Azure and DigitalOcean; a key vault in phase 36: both dropped, D744, D746); release-process.md names decisions in its text; security-r3.md labels table rows by story.

## Waiting on a test (Gaurav)

- [ ] **Test R6.7, settings import and export** (D768, 18 Nov 2026): `.\eax restart` (migration 0106), then System Admin
  > Settings > Settings import and export: Export to a file (all parts); change two settings and the banner; Choose that
  file: the differences show here and in the file; tick one, Take; the safety copy is listed; Undo puts it back. From
  the machine: `.\eax settings export work\exports\s.json`, `.\eax settings import work\exports\s.json` (shows, changes
  nothing), `--yes` (takes), `.\eax settings copies`, `.\eax settings undo <id>`. In Jenkins: eax-admin > Settings.
  Optional: Put on git, then From git.
- [ ] **Test the health watch** (D769): after `.\eax up` a stopped test runner raises no alert. Jenkins itself is
  tested in Release 6.8 (D773).

- [ ] **Test backups that carry everything** (D410, 10 Nov 2026): `.\eax up` (the backup container mounts the reports'
  home and the import and export folders); `.\eax backup check` and look at its `manifest.json` (`contents`: every
  database, the file sets, what is not included and why); `.\eax restore check --what full`; on Administration >
  Backups, Back up every model now, then Restore all (the organisation part: own views, project templates, skills, the
  board, the enterprise library); a model put back over itself has its drawn views and icons as in the backup; a
  project restored as new keeps its evidence links. On a second server (or a fresh `clean-restart`), restore a backup
  from the first: the logins and roles are made. Older backups still restore (they say what they lack).

- [x] **Accept phase 1** (accepted 4 Nov 2026).
- [x] **Accept phase 2** (accepted 4 Nov 2026; checks passed, MCP tried from Claude Code).
- [x] **Phase 2 closed** (4 Nov 2026, version 0.2.1).
- [x] **Role and permission model agreed** (4 Nov 2026, D58-D63): see the Roles sheet of the requirements
  workbook and phase 3.1 in the plan. Settled 4 Nov: only Model Admins change the metamodel (D89);
  Model Admins also edit and commit content (D90).

## Phase 3 (version 0.3.0)

- [x] **SQL window read-only** (D52): *Allow changes* removed; every run is rolled back.
- [x] **Phase 3 accepted** (4 Nov 2026). Was: test phase 3 (Gaurav): `.\eax clean-run`, the demo and checks in [phase-3.md](phase-3.md).

## Phase 3.1 (version 0.3.1)

- [x] **Phase 3.1 accepted** (4 Nov 2026). Was: test phase 3.1 (Gaurav): `.\eax clean-run`, the demo and checks in [phase-3.1.md](phase-3.1.md).
- [x] Superset reports by model (phase 5, D138). Mayan cabinets by model (phase 13), as planned.

## Phase 5 (version 0.5.0)

- [x] **Phase 5 accepted and closed** (4 Nov 2026, D143): the reports basically work.
- [ ] **Check each of the 32 report dashboards** in the testing phase 36.1 (D143), with the checklist in [phase-5.md](phase-5.md).

## Phase 6 (version 0.6.0)

- [x] **Phase 6 accepted and closed** (4 Nov 2026, D146); end-to-end test in phase 36.1.
- [x] **Plan reviewed** (4 Nov 2026, D147): 7, 8 (with 38.2), 8.2 reports and views, 8.3 model tags, 8.4 backups, 9, 10, 10.1 import sheets, then the rest.

## Phase 7 (version 0.7.0)

- [x] **Test phase 7** (accepted 4 Nov 2026, D157; end-to-end test in 36.1): `.\eax clean-restart`, the demo and checks in [phase-7.md](phase-7.md).
- [x] **Test phase 8.2** (accepted 5 Nov 2026, D164; each report checked in 36.1): `.\eax clean-restart`, the demo and checks in [phase-8.2.md](phase-8.2.md). The Superset charts new in 8.2 (network, sankey, treemap, bubble) could not be tried here: check they draw.
- [x] **Test phase 8** (accepted 5 Nov 2026, D171; end-to-end test in 36.1) (0.8.3): `.\eax clean-restart`, the demo and checks in [phase-8.md](phase-8.md). New test users `user_committer` and `user_history_viewer` (same password as the others).
- [x] **Phase 12 accepted and closed** (6 Nov 2026, D254): validation and data quality (0.13.0).
- [ ] **Test phase 12.1** (0.13.1): `.\eax clean-restart` (and once with `--wait-all`), the demo and checks in [phase-12.1.md](phase-12.1.md).
- [ ] **After the phase 13 test: map an uploaded template library zip (D269).** A zip in the organisation's own folder
  structure (any depth) goes to a mapping screen before it is stored: every folder with a suggested phase (by name),
  accepted or changed, sub-folders following their parent; then each file to a deliverable or artifact of the phase, a
  new item of the library in that phase, or a phase-level document. Every zip upload is mapped separately (nothing remembered), the TOGAF 10 zip included (its template names
  give the suggestions; the person confirms).
- [x] **Hide frozen and archived models and projects** (owner, 9 Nov 2026, D360; built 9 Nov 2026 in 0.15.1): the model and project lists, the start page tiles, Architecture work and the switchers show only live ones; a *Show frozen and archived (n)* checkbox brings them back, greyed, remembered per person; switchers and pickers never offer them.
- [x] **Test phase 15.2, the library** (0.15.1; accepted 9 Nov 2026, D356): `.\eax clean-restart`; Enterprise library on the menu (the sample folders, *Start here*, search for "claims"), a project's Library tab (Protea Claims: shown in the enterprise library; Fynbos Board reporting pack: its own address), make and edit a page with a table and links, upload a file, Recent changes and undo as `user_library_admin`, System settings › Enterprise library set to link and to off, `.\eax service library off` and on, a project backup and restore with its library. See [phase-15.2.md](phase-15.2.md).
- [ ] **Test phase 13** (0.14.0): `.\eax clean-restart`, the one-time TOGAF template task (D262) and the template library setup (D264), then the demo and checks in [phase-13.md](phase-13.md). The Mayan API calls (cabinets, upload, versions, check-out) are untested against a running Mayan until then.
- [ ] **Test phase 13.0.2** (0.14.1): every slow button as a background task, the task drawer and the Background tasks tab (D273): the checks in [phase-13.0.2.md](phase-13.0.2.md); first the merge that gave a 500.
- [x] **Moved to Release 14 as R14.14 (owner, 21 Nov 2026, 20:44: "Move all open bugs to bug fixing release we have", D837).** **Was: Fix later (owner, 6 Nov 2026): `dms` and `reports-init` show a problem** on Administration > Containers after the phase 12.1 start. Looked at on 6 Nov 2026 (container logs, docker inspect, docker stats); not caused by the new start-up order:
  - **`dms` (Mayan) runs out of memory.** *Changed in phase 13 (D263): 2 web workers, one task per queue, 3 GB; check it stays up.* Its laptop limit is 2 GB (deploy/compose/docker-compose.laptop.yml); about 40 s after it starts its web server and Celery workers run together, and Docker kills processes (`Worker was sent SIGKILL! Perhaps out of memory?`, `mayan-edms-worker_b/e terminated by SIGKILL`; inspect: `OOMKilled=true`). Supervisor restarts them, so it keeps running, at about 1.66 GB of 2 GB (83%). Fix: fewer Mayan workers on a laptop (its gunicorn and Celery worker counts) or a higher limit, or both; the same 98% was seen before.
  - **`reports-init` finished well but shows unhealthy.** It exited 0 (*report datasets ready (104 datasets, 47 added)*, *Superset ready*), but it uses the Superset image, whose built-in health check expects the Superset server on port 8088, which the set-up container never runs, so Docker marks it unhealthy and the Containers summary shows Problem. Fix: `healthcheck: disable: true` on reports-init, and treat a set-up container that exited 0 as done (green) in the Containers summary.
- [x] **Done 10 Nov 2026 (D408):** the pictures are tidied when saved as a drawn view or downloaded: the shared builder (exporting.js `tidy`, `drawioXml`) snaps boxes to the grid, gives entities their minimum size and their type's ArchiMate notation, grows containers round their parts, draws lines as the picture does (straight; elbows for the trees) and binds them to the relationships; heat maps, the matrices, the value stream map and the roadmap were re-spaced; each checked as a drawn view. **Was (owner, 6 Nov 2026): the draw.io diagrams need tidying.** Now that every picture opens in draw.io (D256), the layouts show too much spacing and look poor. Go through each one and fix the layout (box sizes, gaps, alignment, nesting, line routing): the ER diagram (MetamodelDiagram.jsx drawioXml), the entity graph, the hierarchy map, the model tree, the relation matrix, the value stream map and the roadmap (Maps.jsx), and the view heat map and matrix (Views.jsx); the shared builder is exporting.js drawioXml.
- [ ] **Test phase 8.3** (0.8.4): `.\eax clean-restart`, the demo and checks in [phase-8.3.md](phase-8.3.md).
- [ ] **Test phase 9** (0.9.0), with 8.3: `.\eax clean-restart`, the demo and checks in [phase-9.md](phase-9.md).
- [ ] **Test phase 10** (0.10.0), with 8.3 and 9: the demo and checks in [phase-10.md](phase-10.md).
- [ ] **Test phase 10.1** (0.10.1): the demo and checks in [phase-10.1.md](phase-10.1.md); open the .xlsm in Excel.
- [x] **Design discussion for draw.io (web), phases 28 and 29** (D174): agreed 9 Nov 2026 (D354 to D398), see [phase-28.md](phase-28.md).
- [x] **Phase 28-29 rule (D167)**: superseded by D354: a view's file is saved as a version of the view; the relationships drawn are each person's uncommitted changes, committed like every other change.
- [ ] **Test phases 28 and 29** (0.16.0, migration 0033): a model's Views tab › Drawn views and the editor ([phase-28.md](phase-28.md), As built: the screens), on the sample drawn views of the demo estate.
- [ ] **Phase 28 screens, left out**: *Save as a drawn view* for the capability and hierarchy maps; picking a drawn view as evidence from a deliverable's own page (today from the editor).
- [ ] **Phase 28 follow-ups**: offer the junction type to models made before 0.16.0; carry drawn views in model packages (file merges, other installations); leave the junction type out of catalogues, counts and reports where it shows as an element.
- [ ] **Phase 10: clean up the start page (owner, 5 Nov 2026, D163). Discuss with the owner first, then build.** It has grown into a list of build features
  (Grid, Data entry...) that mean little to a user. Rework it with the home dashboard: start from what a person wants
  to do (my models, my favourites and recent items, find something, my reports and dashboards for my audience,
  things waiting for me), and move the "what is coming" cards to an About or roadmap page.
- [ ] Phase 10: application settings on the admin screen: currency (USD), location and time zone, formats, financial year (D156).
- [ ] Phase 8: person-based change log, My changes and the View change history permission (D151).
- [ ] **Phase 8 design inputs (owner, 5 Nov 2026, D165)**, being settled question by question:
  1. Content (data only, not the metamodel) entered in a model is private to the person who entered it until it is
     committed; no one else sees it. A new role may commit. Only committed data is in the version history.
  2. A changes page shows every uncommitted change: commit, reject or roll back, a whole change set or row by row.
  3. Model Admins and Model Sub Admins can also commit.
  4. From that page a person either commits (if they have the commit role) or raises a request for commit. Nothing
     is committed automatically.
  5. Draft models: every model creation (new, copy, child, upload) starts as a draft and is approved or rejected,
     even when the person could approve it; people may approve or reject their own drafts.
  6. Upload a model (Excel or zip) into an existing or draft model and merge it: entities, attributes and
     relationships of the other model added or updated, with merge management and conflict resolution.
  Answers (5 Nov 2026): Committer is a **model role** (People tab). Uncommitted changes are seen **only by the person
  who made them, and by the model's committers once a request for commit is raised**. Two people changing the same
  entity: the **conflict is shown at commit** (keep committed, take theirs, or merge field by field). **Roll back**
  covers both: discard uncommitted changes (whole set or row) and undo a committed commit (whole or row) as a new
  commit. A request for commit goes to **all the model's Committers, Model Admins and Sub Admins**, any of whom can
  commit, reject or send it back with a note. **Draft models** are approved or rejected by the creator, Super Admins,
  the Model Admins of the model a child merges into, and Library Admins for library models; while a draft, people
  with roles can **work in it but it is hidden** from the model list, library and reports. **Merge upload**: entities
  matched by **type and name**; every conflict listed and **decided one by one** (keep mine, take theirs, type a
  value, or all mine or all theirs); types, attributes and relationship types the target lacks are **offered to a
  Model Admin to add** (one new metamodel version) or left out; the merged content becomes **one uncommitted change
  set** that goes through commit.
- [ ] **Production upgrades keep the data (D162, at production deployment, phase 36)**: keep a database upgrade script for
  every version, match the database's version to the release and run the scripts in order; take a backup before every
  upgrade (and refuse to upgrade without one); in production the clean restart is switched off by a setting in the
  .env file, and someone has to change that setting on purpose to allow a clean start there. Clean restarts stay the
  rule in development.

## Phase 14, backup and restore (owner, 4 Nov 2026)

- [ ] **On-demand backups** from the web (IT Admin, Super Admin), **on-demand restores** (of a chosen backup, with
  a confirmation and a backup taken first) and **scheduled backups** whose schedule and retention are set on
  screen (today a fixed nightly backup at 2 am from the config file). Restore works from the web screens
  **and from a backup file at a location the person browses to and gives** (a backup from another
  installation, a share, a downloaded file). In phase 14 as planned; to cover in the discussion after phase 6.

## Model tags (owner, 4 Nov 2026): phase to settle in the discussion after phase 6

- [ ] **Tag a whole model with all its data**, like a git tag: a named, read-only point in time of the model's
  metamodel and content. Roll the model back to a tag; compare a model with itself at a tag (gaps within a
  model), two tags of one model, two models at their tags, and a model with its parent at tags. Builds on
  the full history kept for every row (and deep copies keep it, D132) and origin guids for matching (D133).
  Closest planned phase: 24.1 (model versions, comparison and gap analysis, D111), which may move earlier.

## Richer reports (owner, 4 Nov 2026): for the discussion after phase 6

- [ ] **Reports and dashboards by audience** (owner, 4 Nov 2026, D153; phase 8.2). An audience is the kind of person
  a report interests (CEO, CFO, architect...). Audiences are **not** roles in the system and give no access:
  model access still decides what anyone sees. Reports and dashboards are grouped by audience, one report can
  serve several audiences, and each audience gets its own dashboard. Every new report is given its audiences.
  Draft audiences (to confirm in 8.2):
  - *Executive*: CEO, CFO, CIO, CTO, COO, Chief Risk Officer (CRO), Chief Information Security Officer
    (CISO), Chief Data Officer, Chief Compliance Officer.
  - *Business*: Business unit head, Product owner, Process owner, Change manager, Portfolio manager (PMO).
  - *Architecture*: Enterprise architect, Business architect, Solution architect, Application architect,
    Data architect, Technology architect, Integration architect, Security architect, Architecture board.
  - *Operations and control*: Application owner, IT operations, Procurement and vendor manager, Internal
    audit, Model owner, Data steward.
  Draft distribution of the thirty standard reports:

  | Report | Title | Audiences |
  |---|---|---|
  | SR-01 | Application portfolio inventory | CIO, Application architect, Application owner, Portfolio manager |
  | SR-02 | Business capability catalogue | CEO, COO, Business architect, Business unit head |
  | SR-03 | Technology component inventory | CTO, Technology architect, IT operations |
  | SR-04 | Data entity catalogue | Chief Data Officer, Data architect |
  | SR-05 | Business process catalogue | COO, Process owner, Business architect |
  | SR-06 | Interface and integration catalogue | Integration architect, Solution architect, IT operations |
  | SR-07 | Stakeholder and actor catalogue | Enterprise architect, Change manager |
  | SR-08 | Motivation catalogue | CEO, Architecture board, Enterprise architect |
  | SR-09 | Application against capability | CIO, Business architect, Application architect |
  | SR-10 | Application against process | COO, Process owner, Application owner |
  | SR-11 | Application against data entity (CRUD) | Chief Data Officer, Data architect, CISO |
  | SR-12 | Application against technology | CTO, Technology architect, Application architect |
  | SR-13 | Process against role | COO, Process owner |
  | SR-14 | Capability against value stream | CEO, COO, Business architect, Product owner |
  | SR-15 | Application interaction matrix | Integration architect, Solution architect |
  | SR-16 | Capability heatmap | CEO, CIO, COO, Business architect |
  | SR-17 | Technology lifecycle and end-of-life | CTO, CRO, Technology architect, IT operations |
  | SR-18 | Application TIME quadrant | CIO, CFO, Portfolio manager |
  | SR-19 | Criticality against technical health | CIO, CTO, Portfolio manager |
  | SR-20 | Cost by capability | CFO, CEO, CIO |
  | SR-21 | Vendor concentration | CFO, Procurement and vendor manager, CRO |
  | SR-22 | Impact analysis | Solution architect, Change manager, Enterprise architect |
  | SR-23 | Obsolescence risk | CRO, CTO, CISO, Internal audit |
  | SR-24 | Single points of failure | CRO, CTO, IT operations |
  | SR-25 | Rationalisation candidates | CIO, CFO, Portfolio manager |
  | SR-26 | Completeness by type and owner | Model owner, Enterprise architect |
  | SR-27 | Orphans and missing relationships | Model owner, Data steward |
  | SR-28 | Duplicate candidates | Model owner, Data steward |
  | SR-29 | Change activity | Architecture board, Internal audit, Model owner |
  | SR-30 | Version and baseline comparison | Enterprise architect, Architecture board |

- [ ] The standard reports are mostly tables and pivots; the owner wants more impressive reports. Market review
  (source "Market review", D114) found 19 report types to add. In Superset: bubble portfolio with TIME quadrants,
  capability treemap or sunburst coloured by a KPI, integration graph and data-flow sankey, KPI tiles with trends
  (needs snapshots), world map, maturity spider, cost waterfall, calendar heatmap, obsolescence projection,
  persona dashboards. As EA Explorer pages: nested capability landscape with applications inside, coloured by a
  switchable attribute; items-in-cells matrix; lifecycle and transformation roadmap (Gantt); impact and
  traceability explorer; technology radar. With switchable colouring, click-through to the entity, hover
  highlighting, drill-down, a time slider (model tags) and saved views.

## Open Group reports and views (owner, 4 Nov 2026): for the discussion after phase 6

- [ ] Follow the Open Group: the TOGAF 10 catalogs, matrices and diagrams by ADM phase, the 25 ArchiMate 4 example
  views (basic, motivation, strategy, implementation and migration) and the business architecture maps (capability
  map heat-mapped by maturity, importance, investment or risk; value stream map; value stream x capability with heat;
  organisation map; information map; strategy to capability tracing). Gaps found against the 30 standard reports:
  principles, stakeholder map, contract/measure, location and glossary catalogs; strategy/capability,
  capability/organisation, data entity/function, data security, role/application, application/organisation matrices;
  value stream map, organisation map, information map, business footprint, decompositions, conceptual/logical data,
  data dissemination and lifecycle, application communication, application and user location, service realisation and
  layered views, environments and platform decomposition, technology standards, project context, benefits, migration
  and implementation and migration, outcome realisation, resource map, requirements realisation. Diagram-type views
  overlap with the standard views (phases 30-31, draw.io); the catalogs and matrices are Superset reports.
- [ ] Checked against the ArchiMate 4 Specification (owner's copy, 4 Nov 2026): Appendix C has 25 example views
  (13 basic in four categories: composition, support, cooperation, realization; 4 motivation; 5 strategy; 3
  implementation and migration), each with stakeholders, concerns, purpose, scope and the element types it allows
  (grouping and junctions in all; Layered allows every core element). Section 13.4: a view's representation may
  be a diagram, a catalog, a matrix or another visualisation, and attribute profiles can colour views as heat maps.
  Our ArchiMate 4 template matches the 3.2 to 4 changes (Appendix E.4). Idea: views as data (element types per
  view) so any model can be shown through any view as a diagram, catalog, matrix or heat map.

## Deployment (to discuss when we reach the deployment phase)

- [ ] **Publish the EA Explorer images on Docker Hub** (api, web, superset, backup) so an installation can pull
  them instead of building. How to build and push (GitHub Actions on a version tag, an eax command, or
  both), the namespace and the tags are to be discussed then (owner, 4 Nov 2026).

## Decisions waiting before their phase

- [x] Import, export and survey sheets: both Excel and CSV (D88).
- [x] Retiring an entity type makes its entities read-only until it is restored (D87, built in 0.3.0).
- [x] **ETL tool for the integration phase (34.1, D91)**: Apache Hop (D128). The connectors needed are
  settled in that phase's design session.
- [ ] **Kinds of notification and request (8.1, D83)**: to agree in that phase's design session.

## Principles, still to settle (D267, D270; was part of the 13.0.1 design session)

Phase 13.0.1 was built on 7 Nov 2026 from the owner's 22 points (D274 to D279): the project's scope, goals and outcomes,
sponsor, notes and files, editing a running project, placeholders, views, sign-off, the landing page and finishing.
Projects are created and changed in the background (D273). What is left from that design session:

- **root-principle-model (D271, seeded in phase 13)**: the 20 principles by name and category; enter their statement,
  rationale and implications from the owner's copy (by hand, or with an import sheet, 10.1, once the model is
  unlocked for it); more principle sets to come from the owner.
- **Principles, agreed (D270), not built yet**: a principle is a model entity of type Principle (name, statement,
  rationale, implications); a project's principles are derived from the model(s) it selects; added ones go into the
  project's model as new Principle entities, committed like any change; the separate principles library goes. Still
  to settle: the screen, and how a project refines a principle without changing the model it came from.
- ~~**An execution phase of a project**~~: **not in scope** (owner, 8 Nov 2026, D336): EA Explorer is for architecture;
  solutions execute it. Governance of the delivery, where needed, is in the project (its governance log, D321) or the
  solution.

- [ ] **Test phase 13.0.1** (0.14.2): the checks in [phase-13.0.1.md](phase-13.0.1.md).
- [ ] **Test phase 13.0.3** (0.14.3): model roles and the 14 project templates: the checks in [phase-13.0.3.md](phase-13.0.3.md).
- [ ] **Test phase 13.0.4** (0.14.4): the five areas, the model wizards, Duplicates and the system wizards: the checks in [phase-13.0.4.md](phase-13.0.4.md).
- [ ] **Test phase 13.0.5** (0.14.5): common analysis: the checks in [phase-13.0.5.md](phase-13.0.5.md).
- [ ] **Test phase 13.0.6** (0.14.6): the repository as a table: the checks in [phase-13.0.6.md](phase-13.0.6.md).
- [ ] Common analysis later: compare two of its results side by side, and save its settings as a named profile (as comparison profiles).
- [ ] **Check the tool for conformance (owner, 7 Nov 2026; D287, build phase 33.1)**, after the XML exchange format (phase 33): ArchiMate 4 (language, relationships and derivation rules, views, notation), the Model Exchange File Format (our files validate against the schemas; other tools' files import and export again without loss) and TOGAF 10 (content framework, ADM deliverables). Also (owner, same day): the **rules for what can go in what** (allowed relationships between each pair of element types, what may be nested in or composed of what), checked against the specification's tables and enforced on entry, import and exchange; and **every entity type has its domain** (list any without one and set it). A conformance report: met, partly met, not met, with evidence; gaps to the backlog.
- [ ] **Story DIA-023: standard ArchiMate notation everywhere (owner, 7 Nov 2026; D288).** The views do not use the standard iconography yet. Every element type (shape, type icon, domain colours) and relationship type (line, ends, dashing, junctions) drawn with the standard notation in views, the draw.io stencil, the ER diagram, graphs and maps, legends, pickers and exports; one shared set of shapes; afterwards every existing view, report and map is moved onto it. Built with draw.io, phase 28 (owner, 7 Nov 2026).
- [ ] **Example content (phase to think through, owner 7 Nov 2026)**: every installation has example content to learn and test with, and production work. Two ways to weigh: **marked examples** in one realm (an EXAMPLE badge, an Examples area; a System admin switches examples on or off, admins give people access or take it away, each person shows or hides them; reset or remove by a wizard), or **two realms** (Example and Production) in one installation. Design session first.
- [ ] **Later (owner: "much later")**: sign-in through **LDAP** (Keycloak LDAP federation, users and groups synced, groups to roles; no Active Directory) and **Entra ID** (how users work with Entra: sign-in, groups to roles, guests). Stories in the requirements.
- [x] **Principles: built 8 Nov 2026 (D327, checks in [phase-13.8.md](phase-13.8.md))**. Was: discuss with the owner (7 Nov 2026: "what we have are useless") before changing them: what a project's principles are for, where they come from, how they are written and used. Owner's points so far: open a principle and see its details; in admin, principles that are **mandatory for every project** or **optional**; projects add principles of their own.
  Owner, 8 Nov 2026 ("currently they look messy"):
  - the project's Principles screen is a **grid, grouped by area** (Business, Security, Data and so on), showing each principle's name, statement, **rationale and implications**, not just the name;
  - principles **forced by a Super Admin** are ticked in every project and cannot be unticked;
  - **add a principle**: the name is plain text, everything else (statement, rationale, implications) is rich text;
  - **add a top-level area** (Business, Security, Data...);
  - **link a higher-level principle to the lower-level ones** that refine it;
  - an **Administration screen to configure principles** (areas, the principles, which are forced).
- [ ] **New-view wizard** and **new-report wizard** (owner, 7 Nov 2026; D284): later.
- [ ] **Design the architecture screens** with the owner (D284): data entry, catalogs, matrices, diagrams, gap analysis, reports around the model and project pages.
- [ ] **Email for alerts (owner, 7 Nov 2026)**: sign-off requests and decisions, and other alerts, also by email (and
  to other external systems). Needs its own phase: the mail server, the addresses (Keycloak), what is sent, opting
  out. Until then everything is in the application (D276).

## Design session for phase 40, organisation maturity (owner, 6 Nov 2026, D272)

- Find the organisation's maturity. To discuss: what is measured (the EA capability, business capabilities, processes,
  data, technology, the whole organisation); the maturity model; who assesses and how (surveys, 38.1; workshops;
  evidence from the repository and data quality); scores, targets and gaps; reports; how it feeds roadmaps and projects.

## Design session for phase 15.3, business architecture artifacts (owner, 6 Nov 2026, D268; its own phase, D335)

Moved into [phase-15.3.md](phase-15.3.md) with everything agreed so far and what is still to discuss.

## Design session before phase 15 (architecture projects and repository, D103-D105)

*Held 6 Nov 2026: settled in [design-architecture-projects.md](design-architecture-projects.md) and D258-D263; phases 13 and 15 merged into 13 to 13.3. Still open: **custom registers** (parked by the owner), and which report view generates each artifact (13.3).*

- Projects and models: several projects on one model, or a project on a copy merged back. What happens to a project's content when
  the project closes, is merged or is abandoned? Can one project work on more than one model?
- Which registers are organisation-wide and which per project, beyond those in D104 (risks? standards waivers?).
- The ADM framework definition: TOGAF 10 phases and deliverables shipped; how an organisation adds its own; gates and who approves.
- Artefact templates: which ones ship (the TOGAF sample content in the project files is a good start), and how a catalogue,
  matrix or view is generated into a workbook or document.
- Review and approval: how it uses the actions, alerts and workflows of phase 8.1 and the commits of phase 8.
- Roles on a project (do they flow to its models, or stay separate from model roles?).
- **Project workflow wizard** (owner, 5 Nov 2026, D160): one guided path through a project, steps to confirm:
  1. Create the project (purpose, scope, sponsor, people).
  2. Choose a model or create one (from the core model or a copy, with lineage).
  3. Set up documents and templates (setup pack, starter documents in Mayan, starter diagrams and reports).
  4. Plan the ADM: which phases, in what order, **several running at the same time**, each with deliverables,
     owners, dates and a gate.
  5. Run the phases: work the deliverables, produce artefacts from templates, review and approve them.
  6. Track governance: decisions, compliance reviews, dispensations, risks, issues, change requests and
     requirements, with dashboards.
  7. Gate reviews and phase sign-off.
  8. Implementation governance (Phase G): Architecture Contracts and compliance reviews of delivery projects.
  9. Change management (Phase H): change requests, and starting a new iteration or project.
  10. Close the project: what happens to its content, the final deliverables, lessons learned.
  To settle: whether the wizard is a step-by-step screen, a project cockpit with a checklist, or both; who may
  skip steps; whether the steps come from the framework definition so an organisation can change them.

## Design session before phase 24.1 (model versions, comparison and gap analysis, D111)

- What counts as a change: which fields, attributes and relationship types; how to treat renames, moves in a hierarchy, retired
  versus deleted, and values that differ only in format (dates, numbers, case, whitespace).
- Matching across models: origin (copied from), display ID, type and name; how manual matches are kept; what to do with
  one-to-many matches (one application split into two).
- Comparison profiles: which ship (application portfolio, capabilities, technology), who may save shared ones.
- Version storage: full snapshots, or history replayed to a point; size and speed on large models.
- Gap analysis: the matrix layout (TOGAF baseline by target), what a gap carries (note, resolution, work package), and the gap
  report's Word and Excel layouts.

## Phase 4 questions (answered 4 Nov 2026)

- [x] Package format: zip with JSON and CSV, and an Excel workbook too (D116).
- [x] Pack files: built with Mayan in phase 13 (D117).
- [x] Who curates the library: a new Library Admin role (D118).
- [x] Own roots as library models: yes, as roots of their own (D119).
- [x] AI drafting: step-by-step and whole-file tools, the person chooses; same rights as editing by hand (D120).
- [x] New framework versions: copy with mapping or upgrade in place, Model Admin chooses; delete: Super Admin, refused
  while others depend (D121).

## Waiting on input (Gaurav)

- [ ] **Repository set-up files** for project setup (PRJ-004, build phase 16.1): share the files
  that define a project's repository structure and starter material.

## Platform follow-ups (from phase 0)

- [ ] Pin the Mayan image (`mayanedms/mayanedms:s4`, ran as 4.12.2) and the other images by digest
  once the checklist passes.
- [ ] Confirm Mayan document upload and OCR jobs run with `dms-broker` (Valkey) as its only broker.
- [ ] Single sign-out: after signing out of the start page, Superset asks to sign in again.
- [ ] draw.io embed mode when self-hosted: prove before phase 28.
- [ ] Superset row filtering by model: needed from phase 5.

## Productionising stories (discuss before the final deployment scripts, phase 36)

Noted 4 Nov 2026 (D99). To discuss and settle when we build the final deployment scripts:

- [ ] **Infrastructure stories (owner, 8 Nov 2026, D334; were phases 13.6 and 13.7)**: [load balancing and scaling up and
  down](story-load-balancing.md) and [real-time mirrors of PostgreSQL and the other servers](story-real-time-mirrors.md).
- [ ] **Release planning (owner, 8 Nov 2026)**: each release is frozen when it is done: its migration is never edited
  again (the next change is a new migration and a new version; 0.15.1's 0032 is the first to freeze), and an upgrade
  from the previous release with real data in it is tested. Settled when we plan the releases.
- [ ] **Download and upgrade from the command line or the web (owner, 8 Nov 2026)**: an administrator downloads a new
  version of EA Explorer and upgrades the installation, either with an eax command or from the web application
  (System admin): see what version is available and what changed, back up first, upgrade, keep the data, go back if
  it fails. To discuss in the deployment phase.
- [ ] **How EA Explorer is deployed in production (owner, 8 Nov 2026)**: the production deployment as a whole: where it
  runs (a server, Azure or AWS, Kubernetes or a container service), the databases (managed PostgreSQL or our own),
  the certificates and addresses, sign-in, secrets, backups, monitoring, scaling and failover. To discuss in the
  deployment phase.
- [ ] **The console on a remote machine, and in the cloud (owner, 8 Nov 2026; D330; settle in phase 36)**. `eax console`
  runs on the machine itself (no sign-in) and, with `--server`, against a running installation through its API. Still
  to work out: connecting the console to a **remote machine** when its API is down (for example over SSH to the server
  and running the console there, or a small console agent on the server), and how the console works when EA Explorer
  runs on an **Azure or AWS cluster** (managed Kubernetes or container services, managed PostgreSQL, no single
  machine to sign in to): what replaces Start / Stop / Restart (the platform's own scaling and restarts), where the
  logs, backups and restores come from (the cloud's), how passwords are reset (the key vault), and who may connect.
- [ ] **Scale-out**: run the API, job runner, reports and documents on several servers behind a load
  balancer; database and storage sized and placed for production. **The library service (15.2, D346) has its own
  database: on a laptop it shares the PostgreSQL server, in production its database runs in its own container.**
- [ ] **Users on another platform**: keep the people and roles in an existing identity platform
  rather than only in our Keycloak (Keycloak federating to it, or replaced by it).
- [ ] **Integrated AD-based sign-in**: Active Directory through Keycloak, with AD groups mapped to
  Keycloak roles in Keycloak (D93); brings back SEC-003, which is "not planned now" (D73).
- [ ] **Sign-in and paths in the config file**: choose the identity providers and sign-in settings,
  and the folders and storage paths (data, backups, imports, exports, documents), in the config file
  for each deployment.
- [ ] **A key vault for secrets**: database passwords, client secrets, the break-glass password and
  every other password held in a vault (for example HashiCorp Vault, Azure Key Vault or AWS Secrets
  Manager) instead of the config file; containers read them at start.

- [ ] **End-to-end testing of phase 4 onwards** (D129): deferred to phase 36.1; the checklist is in
  docs/phase-4.md and each later phase adds its own.

- [ ] **Drafts, approvals and publishing** (D135): design session and stories in phase 38.2. Known gap: a
  Model Admin of a draft's source model cannot see the requested draft to approve it.

## Backlog (to work out later)

- [ ] **Switching modules on and off (owner, 8 Nov 2026: hold on to this thought)**. Admins switching whole modules on and
  off (governance log, calendars, tracking sheets, stakeholders, analyses, data quality...), users not seeing what is
  off. Not now: Projects, Repository and References (D329) and the optional services cover the "lighter installation";
  roles decide who uses what; every switch is a lasting cost in menus, pages, links, API, MCP, jobs and tests. The
  pattern exists (D329): add a switch when an organisation asks for one. Possibly instead: hide, rather than grey out,
  controls a person can never use (decide after the owner's test).
- [ ] **The security phase, 36.2 (owner, 8 Nov 2026, D333)**: dependency and image scanning in CI, generated passwords
  on a server install (not the laptop's shared one), the API reviewed against the OWASP list, the key vault, a
  penetration test; one phase, later.
- [ ] **The full test suite, phase 36.1 (owner, 8 Nov 2026, D332)**: browser end-to-end journeys in CI (sign in, project,
  model, governance approval, backup and restore, the switches), an upgrade from the previous release with data, load
  with a large estate; built and run as one testing phase later, not piecemeal.

- [ ] **Feature request (owner, 6 Nov 2026): API servers that scale themselves.** Thresholds on the API and job
  servers (D249) so that when usage rises more servers start, and when it falls they stop again. To settle: what is
  measured (CPU, memory, requests per second, response time, waiting background jobs), the thresholds and how long they
  must hold before acting, the lowest and highest number of servers, a cool-down between changes, who sets them
  (Administration > Containers, Super and IT Admins) and how each change is shown and logged. Builds on `eax servers`
  and the operations helper, which already add and remove servers without a restart. Phase to settle.

- [ ] **Feature request (owner, 6 Nov 2026): model actions on the model hierarchy screen.** From a model in the hierarchy,
  (1) **merge it into its parent** (the merge of phase 8, started from the tree), and (2) **create a model from it**,
  either as its child (derived, with lineage) or as a stand-alone copy (phase 4's create and copy, started from the
  tree), and (3) the model's other life-cycle actions from the same place: **archive**, **delete** and the like (with
  the usual rules and confirmations). Phase to settle.

- **Similarity (fuzzy) matching in Compare and gap analyses** (owner, 5 Nov 2026: not now, keep in the plan; D178). An extra
  matching step after the exact ones, among still unmatched elements of the same entity type, on tidied names (case,
  punctuation, filler words such as "system" or "platform"), with a threshold on the filter screen. To decide when it is
  taken up: suggested and confirmed by a person, or automatic and marked with its score. Goes with the screen for
  hand-made matches (phase 19).

- [ ] **Enterprise readiness: what needs improving** (owner, 4 Nov 2026, D158). From the review of whether EA
  Explorer is enterprise-scale and how it compares with free and paid tools. **Now in the plan (D159):** phase
  8.5 (F9, F10, F11, F12, F14) and phase 36.2 (F1 to F8, F13, F15 to F20).
  - *Trust and security*
    - F1 Penetration test and security review before any bank or insurer uses it (reconsider D56) (37).
    - F2 Dependency and container image scanning on every build; patch policy for the open-source
      products inside (36).
    - F3 Encryption at rest for the database, documents and backups; secrets in a key vault (36).
    - F4 Tamper-evident audit log (entries chained or signed, kept read-only, exported to a log store) (25).
    - F5 Rate limits and abuse protection per user and per token on the API and MCP (25).
  - *Scale and availability*
    - F6 Scale test with a large model and many users (backlog D5), with response-time targets for grids,
      search, reports, copies and imports, and fixes for what is slow (37).
    - F7 High availability: database replica and failover, more than one API and web container, no single
      point of failure (36).
    - F8 Disaster recovery: stated recovery point and recovery time, a tested restore drill, backups kept
      off the server (8.4 and 36).
    - F9 Monitoring and alerting: metrics, logs and alerts to the operations team (35).
  - *Upgrades and releases*
    - F10 Upgrades that keep the data: every new version upgrades a running installation in place
      (migrations only, no clean restart), tested from each released version (36).
    - F11 Release process: continuous integration running every check and test, versioned releases,
      release notes, a supported-versions policy (36.1 and 37).
    - F12 Raise automated test coverage across API, database and screens, so changes do not break earlier
      phases (36.1).
  - *Quality of what users see*
    - F13 Reports good enough for executives (owner: today's reports are not): every report checked and
      redesigned (8.2 and 36.1).
    - F14 Superset set-up and report import tested on a real installation end to end (8.2).
    - F15 Usability: consistent screens, fewer clicks for common tasks, a usability test with real
      architects, accessibility to WCAG 2.1 AA (37).
    - F16 Diagramming depth: drawing with model elements as smooth as a desktop modelling tool (28 and 29).
    - F17 Content: reference models and starter packs good enough to start with on day one (39).
  - *Enterprise identity*
    - F18 Active Directory and other identity providers, group-to-role mapping (25 and 36).
  - *Product and continuity*
    - F19 Decide who the product is for (suggested: consultancies and mid-to-large financial-services
      organisations wanting a self-hosted, ArchiMate 4, AI-first repository) and choose backlog items that
      sharpen that, rather than everything other tools have.
    - F20 Continuity: more than one maintainer, contributor guide, architecture documentation for
      developers, and a support model (who answers when it breaks).

- [ ] **Market review of open-source EA tools** (owner, 4 Nov 2026, D154): features found that the plan and the
  backlog above do not yet have. Phases to be set; the phase in brackets is only a suggestion.
  - *Process and delivery*
    - E1 Process modelling (BPMN 2.0): a process editor and viewer in the browser; process versions (draft,
      published, archived) with approval; process steps linked to entities (applications, data, roles);
      process maturity assessments (efficiency, effectiveness, compliance, automation, 1 to 5) with
      actions and history; process map, process x capability, process x application reports (16.3).
    - E2 Initiatives and delivery portfolio: initiatives with a Gantt overview and health; periodic
      status reports (schedule, cost, scope: on track, at risk, off track); work breakdown with
      milestones and roll-up; a task board (to do, doing, done, blocked); capex and opex budget lines by
      financial year against actuals; initiative risks with a probability x impact matrix (16.3, with
      roadmaps A1).
    - E3 Benefits and value tracking: expected and realised value of initiatives and architecture work
      over time (23.1).
  - *Data quality and governance*
    - E4 Approval state per entity: draft, approved, rejected, and "approval broken" when a substantive
      field changes after approval; shown on the entity and in reports (8).
    - E5 Quality score per entity (0 to 100%) weighted by field importance set in the metamodel, plus
      stale entities (not reviewed for N months) (12).
    - E6 Stakeholders per entity with roles the organisation defines (owner, steward, SME, accountable,
      consulted...), driving notifications, surveys and tasks (22).
    - E7 Tag groups: tags in named groups, single or multi select, mandatory per entity type (12).
    - E8 Form layout designer: drag sections and fields on an entity type's form (10).
    - E9 Automations: rules of the form "when this happens and this is true, do that" (notify, set a
      value, create a task, start a survey) without code (8.1).
  - *Reports*
    - E10 Time slider on reports: any report as it was on a past date, and with effective dates (A2) as
      it will be (8.2 with 9).
    - E11 Print and PDF layout for every report and page (8.2).
    - E12 Matrix reports with grouped, collapsible hierarchy headers on both axes (8.2).
    - E13 Process and project reports from E1 and E2 (8.2 once those exist).
  - *AI (adds to C1)*
    - E14 Description suggestions: draft an entity's description from public web sources, with the
      sources and a confidence, for chosen entity types; a local or a hosted model (27.1).
    - E15 Vendor normalisation: one canonical vendor list and hierarchy from messy vendor names (27.1).
    - E16 Modernisation assessment: effort, priority and recommendation per application (27.1).
    - E17 Target-architecture wizard: from a goal to a draft target architecture, a layered dependency
      view, an initiative and a draft decision record, all as proposals into staging (27.1 with 27).
    - E18 Regulatory scans: check the model against POPIA, the Prudential Authority and other sector rules,
      ISO 27001, and others chosen; findings become risks in the register (A5) (27.1).
  - *Integration and exchange*
    - E19 End-of-life feed: link technology entities to a public end-of-life data source (for example
      endoflife.date) with fuzzy matching and bulk linking, keeping end-of-life dates current (34).
    - E20 ServiceNow CMDB two-way sync with field mapping, direction per field and staged review (34).
    - E21 Cloud and tool extractors: AWS, Azure, Confluence, Jira into staging (34.1).
    - E22 Jira task sync and Slack notifications, beside Teams and email (B3) (34).
    - E23 Import preview: a change-by-change difference (new, changed, removed) before any import or
      exchange file is applied (10.1 and 33).
    - E24 Architecture as code: export and import a model as readable YAML files kept in Git, a lint
      command for pipelines (types, relationships, references), and sync from a Git repository (33).
    - E25 Command-line tool: import, export, lint, run reports and analysis scripts from a terminal or a
      pipeline, using API tokens (D2) (33).
    - E26 Scripting: run scripts (Python) against a model in a sandbox for bulk analysis and changes, the
      changes going into staging (27).
    - E27 Static HTML export: a whole model as an offline, browsable website (zip) to send to people
      outside the tool (24.2 with the portal B2).
  - *Diagrams*
    - E28 Specialisation icons and label expressions on draw.io shapes (a shape's label built from
      attributes, for example name and lifecycle) (28).
    - E29 Free-form sketch and canvas pages (whiteboard) beside the ArchiMate views (29).
  - *Platform*
    - E30 Interface in several languages (English first; for example Afrikaans, isiZulu, French,
      Portuguese, German, Spanish) (37).
    - E31 Custom roles made from the product's permissions, beyond the agreed roles (25).
    - E32 Kubernetes Helm chart and Terraform scripts; images for amd64 and arm64, signed, with a
      software bill of materials (36).
    - E33 Move a model or the whole installation to another installation in one step (8.4 with backups).
    - E34 Extension store: add-ons installed from the admin screens (assessments, value tracker, register
      packs such as an operational resilience register) (with D6, after 1.0).
    - E35 Currency settings: the base currency is USD (owner, 4 Nov 2026); other currencies (for example ZAR)
      with exchange rates for cost attributes, converted to USD in reports (23.1).
    - E37 Live updates (agreed by the owner, 4 Nov 2026): open pages and grids refresh, or warn, when someone
      else changes the same data (8).

- [ ] **Product gap review** (owner, 4 Nov 2026, D152): added to the backlog, phases to be set. The phase in
  brackets is only a suggestion.
  - *Planning content*
    - A1 Roadmaps and transition architectures: baseline, transition and target plateaus, gaps and work
      packages, a timeline or Gantt roadmap from the model (16.3).
    - A2 Effective dates: valid-from and valid-to on entities and relationships; see the architecture as it
      will be on any date (16.3).
    - A3 Scenarios and options: branch a target state into options and compare cost, risk and impact (16.3;
      joins the what-if item below).
    - A4 Cost and investment: cost per application, roll-ups to capabilities, value streams and
      organisations, run and change spend, simple business cases (23.1).
    - A5 Risk, controls and compliance: regulatory obligation register (POPIA, sector regulators), controls
      mapped to applications, data and processes, risk ratings, compliance gap reports (23.2).
    - A6 Computed attributes and roll-ups: formulas, values inherited from parents, aggregates over
      children such as capability health from its applications (8.5).
    - A7 Technology radar and standards lifecycle: adopt, trial, hold, retire; end-of-life dates driving
      obsolescence alerts (23.2).
  - *Producing and sharing*
    - B1 Document generation: Word, PDF and PowerPoint deliverables (Architecture Definition Document,
      Statement of Architecture Work, catalogues) from templates filled with live model data (16.4).
    - B2 Published read-only portal: browse and search an approved model without a role in the tool (24.2).
    - B3 Notifications to Microsoft Teams and email (10.2).
    - B4 Help, guided tours and onboarding inside the product (10.2; joins the documentation item below).
    - B5 Phone and tablet layout: read-only browsing and approvals (10.2).
  - *Intelligence*
    - C1 In-app AI assistant: ask the model questions in the tool; suggestions for missing relationships,
      descriptions, classifications, duplicates and rule fixes; draft artefacts from model data (27.1).
  - *Platform and governance*
    - D1 Several organisations in one installation, each with its own admins, users, branding and data (25.2;
      only if wanted).
    - D2 API tokens and service accounts: long-lived, scoped, for scripts, ETL and integrations (25.1).
    - D3 Personal data and POPIA: find and export one person's data, anonymise people who leave,
      retention rules (25.1).
    - D4 Archive and purge: archive whole models read-only, purge after a retention period (25.1).
    - D5 Scale and performance test: a large model (for example 100,000 entities, 500,000 relationships)
      through grids, search, reports and copies (37).
    - D6 Extensions: custom pages, widgets and report types without changing core code (after 1.0).

- [ ] **What-if analysis in the reports phase** (asked 4 Nov 2026): explore the effect of a change before
  making it (for example retiring an application: which capabilities, processes and projects lose
  support). Either built into the reports (scenarios over a copy or a baseline of the model) or done
  through a language model over the MCP tools, or both. To decide before the reports phases (5, 11).

- [ ] **Full documentation, guidebooks and inline help** (asked 4 Nov 2026, D126; to build later, phase to be
  set). Three parts:
  - *Full documentation*: a documentation site published with every version, covering every screen,
    concept (models, metamodels, roots, library, child and independent models, packages, drafts),
    role and permission, the REST API, the MCP tools, operations and upgrades.
  - *Guidebooks*: step-by-step guides per role and per task (first model, building a root metamodel,
    sharing a library model, testing an upload, drafting a metamodel with AI, giving people roles),
    with screenshots, downloadable as PDF.
  - *Inline help*: a help panel on every screen (what it is, what you can do there, what your roles
    allow), help for every field from the metamodel's own help text, a "?" beside each section that
    opens the matching guide page, and search across the help from the top bar. Builds on the tooltips
    and greyed-out controls of phase 4 (D123, D125).
  - *The command line and the console* (owner, 8 Nov 2026): the detailed documentation includes every eax command and
    the console item by item; it starts from [command-line-and-console.md](command-line-and-console.md), kept up to date
    with every change to eax or the console.
  To settle: the documentation tool (kept in the repository and built with the product), whether the
  help is per version, and how the industry guides of phase 39 fit in.

- **Upgrading a project backup when it is restored** (owner, 7 Nov 2026). **Built 8 Nov 2026 (D328); checks in [phase-13.8.md](phase-13.8.md).** Today a project backup from an older version
  restores with the columns it has and the defaults for the new ones (D293). Later: each project backup format version
  gets upgrade steps run on restore, as migrations do for the database:
  - fill new fields from old ones where they can be worked out, not only with defaults;
  - turn renamed or reshaped data into the new form (for example sign-off, steps or document states that change shape);
  - say on the restore which version the file is from, what was upgraded, and refuse a file newer than this installation;
  - the same for the model backups inside an application backup.

## Later (already in the requirements)

- MCP as a remote connector for claude.ai and Claude Desktop custom connectors: public https and
  Keycloak OAuth on server installations (AI-011, phase 26).

- [x] **Drawn views, accepted as they are (owner, 10 Nov 2026)**: straight lines crossing boxes on busy diagrams saved from the graph, and a capability drawn twice on the value stream map when it enables two stages: "we can live with these".
