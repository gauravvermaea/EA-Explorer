# Manual tests

What the automated tests cannot do: people, phones, other apps, two sites at once, real clouds, and your own AI
through MCP. The owner, 29 Nov 2026: "make a manual test folder which we will check in ... Each having it's test data
and steps"; "Test steps in excel"; "Where possible test data can be uploaded as a project or model".

**The steps: [manual-tests.xlsx](manual-tests.xlsx)**, one sheet per area, with a Result drop-down (Pass, Fail,
Blocked, Not run), Notes, Tested by and Date, and a Summary sheet that counts them. Commit it with your results.

**Each area stands on its own** (owner, 29 Nov 2026: "each manual test should have its data with it including how
to remove it in steps"). Its folder holds its steps (STEPS.md, the same as its sheet) and all its test data; its first
steps (Set up) load that data into a model or project of its own, named for the area ('Protea Claims (05 MCP)'), so
areas never share or change each other's; its last step (Clean up) removes everything the area made. Do 00 Setup
first (sign in, connect your AI); then any area, in any order.

| Folder | Its test data |
|---|---|
| [00-setup/](00-setup) | none: sign in and connect your AI; its clean-up checks nothing is left at the end |
| [01-discovery/](01-discovery) | the test model; two Protea documents for the AI to discover from (a Word overview with a decision and a dispensation, an Excel inventory), one marked NOT FOR AI USE; PROMPT.txt |
| [02-site-mirror/](02-site-mirror) | the test model; the second site's settings (other ports, its own Docker project) |
| [03-dr/](03-dr) | the test model, so the recovered copy has known content to compare |
| [04-monte-carlo/](04-monte-carlo) | `monte-carlo-inputs.xlsx`: the four studies' inputs and the expected results worked out by EA Explorer's own engine; PROMPT.txt for the AI |
| [05-ai-mcp/](05-ai-mcp) | the test model; PROMPTS.md: each prompt to type, and what should happen |
| [06-scenario-planning/](06-scenario-planning) | PROMPT.txt with the options, futures and scores, and the answer worked by hand |
| [07-upgrade/](07-upgrade) | none: eax test upgrade makes its own content and removes it |
| [08-cloud/](08-cloud) | the test model, to load into the cloud installation |
| [09-deploy-page/](09-deploy-page), [10-website-and-search/](10-website-and-search) | none |
| [11-other-manual-checks/](11-other-manual-checks) | the test model; `protea-claims-handbook.pdf` with the word KESTREL to search for |
| [12-workflows/](12-workflows) | the test model: a child merged back, changes flowing down with a clash, two people on one entity, a gap analysis, a document's versions, governance with two people |
| [13-how-do-i-by-hand/](13-how-do-i-by-hand) | the test model: the How do I pages that need a second person, sign-off by others, a command on the machine, the reporting tool, a database login, a dropped file or an Excel workbook (D1210) |
| [14-changes-for-everyone/](14-changes-for-everyone) | the test model: the How do I pages that change the installation, or what every project or model starts from, for everyone; each setting put back (D1210) |
| [15-offline-install-pack/](15-offline-install-pack) | none: a release pack made on a machine with internet and installed on one with none, then an upgrade from a pack (D1196, D1377) |
| [16-linux-server/](16-linux-server) | none: a new Linux server step by step: the disk, Docker, the install from the deploy repository, its name and certificate, a reboot, a nightly backup; tutorial S-01 followed (D1377) |
| [17-upgrading/](17-upgrading) | the test model: the release before upgraded to the newest with a DR pack first, then the way back from the pack; tutorial S-05 followed (D1377) |
| [18-backing-up/](18-backing-up) | the test model: every way of taking a backup, from the screen, the command line and Jenkins, on a schedule and stopped; tutorial S-04's backup part followed (D1377) |
| [19-restoring/](19-restoring) | the test model: a model, a project, the databases and everything restored, a restore undone, a DR copy and the drill; tutorial S-04's restore and DR parts followed (D1377) |
| [20-day-to-day-tutorials/](20-day-to-day-tutorials) | none: tutorials S-09 (the command line) and S-10 (Jenkins) done by hand; their commands, pipelines and fields are checked by a test too (D1377) |

The test model, `protea-claims-model.zip` (32 entities, 34 relationships, ArchiMate 4, in EA Explorer's CSV import
format), is uploaded on a model's Import and export tab. Each folder that needs it has its own copy; the copies are
the same (a test checks it).

**Adding a case**: write it in [cases.py](cases.py), then `python tools/manual_tests.py` (it writes manual-tests.xlsx
and cases.json); `eax dev check` fails while they are out of step. The test model: change every copy of `protea-claims-model.zip`
and COUNTS in cases.py together. A new area gets its own folder (FOLDERS in tools/manual_tests.py), its own data, Set up
steps and one Clean up step at its end; tests/test_manual_tests_pack.py fails otherwise.

The older hand checks (R9.7, the authenticator) are in [docs/manual-tests.md](../docs/manual-tests.md) and in sheet 11.
