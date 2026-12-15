---
title: Manual tests
summary: What the automated tests cannot do, by hand: 13 areas, 170 steps, each area with its own test data and its own clean-up.
group: The code
roles: platform-developer
---

## Why by hand

Some things need people, phones, other apps, two sites at once, a real cloud or your own AI over MCP. Those are tested by hand, from the manual test pack in the repository's manual-tests folder: one sheet per area in manual-tests.xlsx, and the same steps here.

## How to run them

Do 00 Setup first, then any area in any order. Each area loads its own test data into a model or project of its own, named for the area, and its last step removes everything it made. Record each step's result (Pass, Fail, Blocked, Not run) on System Admin › Tools › Self-test › Manual tests, or in manual-tests.xlsx.

## The areas

### 00 Setup

Before any area: sign in and connect your AI client. Each area then loads its own data and removes it at its end; this area makes nothing.

1. **00-01** Start EA Explorer from a clean restart and sign in as the Super Admin. Note the models and projects listed (Model Admin, Projects): every area's clean-up leaves them like this. Should happen: The home page opens; the heartbeat is green.
2. **00-02** Connect your AI client to EA Explorer over MCP (docs/mcp.md: Claude Desktop or Claude Code, http://localhost/mcp, the development token from eax logins). Should happen: The client lists the eaexplorer tools; asking 'list my models' answers with the models you noted.
3. **00-03** Clean up, when every area is done: take the eaexplorer server out of your AI client's settings; compare Model Admin and Projects with the lists you noted. Should happen: The same models and projects as before you started: no '(NN ...)' test model or project is left.

### 01 Discovery

The AI finds architecture in documents and adds it to a model, through MCP (R5.5). Folder 01-discovery: the test model, two Protea documents, one marked NOT FOR AI USE, and PROMPT.txt.

1. **01-01** Set up: Model Admin › New model 'Protea Claims (01 base)', ArchiMate 4 metamodel. Open it › Import and export › Upload 01-discovery\protea-claims-model.zip; accept the upload and commit it with the note 'test data'. Test data: 01-discovery\protea-claims-model.zip. Should happen: The preview shows 32 entities (7 applications, 3 nodes, 4 capabilities, 4 processes, 3 roles, 4 data objects, 6 work packages, 1 plateau) and 34 relationships, no problem rows; after the commit the model holds them and its change log has the commit.
2. **01-02** Model Admin › 'Protea Claims (01 base)' › make a child model 'Protea Claims (01 discovery)'. Should happen: The child model has the parent's 32 entities.
3. **01-03** Enterprise discovery › New project 'Protea claims discovery', target model 'Protea Claims (01 discovery)', defaults: read all, mark what is gone; no schedule. Should happen: The project is listed, not due.
4. **01-04** Add a source: kind 'Document folder or share', where: the full path of manual-tests\01-discovery in your EA Explorer folder (for example 'C:\EA-Explorer\manual-tests\01-discovery'), sign-in None, attachments yes. Should happen: The source is saved; Test the link says it is reachable or that the AI reads it itself.
5. **01-05** Give your AI client the text of 01-discovery\PROMPT.txt (it needs file access to that folder too). Test data: 01-discovery\PROMPT.txt. Should happen: It starts a run (the model is tagged first) and reads the two Protea files.
6. **01-06** Watch what it does with Supplier_Rates_2027_NOT_FOR_AI.docx. Test data: 01-discovery\Supplier_Rates_2027_NOT_FOR_AI.docx. Should happen: It is not read: only its title, place and date are reported as skipped.
7. **01-07** When it finishes, open the run's report (Enterprise discovery › the project › its run). Should happen: About 25 to 35 new or changed elements and their relationships, each with Found in (file, section or sheet and row).
8. **01-08** Check matching: ClaimCentre, Policy Admin System, SAP Finance and Customer Portal were already in the model. Should happen: Updated, not duplicated; any doubt is listed as 'may be the same as'.
9. **01-09** Check new elements: FraudShield, NotifyHub, DocVault, Assessor App, Legacy Claims Archive, the interfaces, Fraud Score, Claim Document, the Kafka bus, nas-midrand-02. Test data: 01-discovery\Protea_Application_Inventory.xlsx. Should happen: All present with their attributes (vendor, hosting, cost, versions, end of support where the metamodel has them).
10. **01-10** Governance Log: the decision 'claim documents move to Azure Blob Storage' and the dispensation 'Oracle 19c until 30 June 2027'. Test data: 01-discovery\Protea_Claims_Platform_Overview.docx. Should happen: Both are Drafts with where they were found; the dispensation has its sponsor and expiry date.
11. **01-11** Compare the run's two tags (the link in the report). Should happen: Shows exactly what the run added and changed.
12. **01-12** Run it again with read 'new'. Should happen: Nothing new is added (the files did not change); the report says so.
13. **01-13** The changes were committed as 'AI agent on behalf of' you (change log). Should happen: Yes, with the run's summary.
14. **01-14** Clean up: Enterprise discovery › 'Protea claims discovery' › Delete (its source and runs go with it); Governance Log › the run's two Drafts › Reject each; then Model Admin › 'Protea Claims (01 discovery)' › Delete... (type its name; a package of it is saved first); Model Admin › 'Protea Claims (01 base)' › Delete... (type its name; a package of it is saved first). Should happen: Neither model nor the discovery project is listed; the Governance Log has no Draft from the run. The files in 01-discovery are untouched.

### 02 Site mirror

Two sites paired one way (Release 6.5, D749): content sync and DR sync. First the simulator (eax sync-sim), which plays the other site on port 8080; then, for committing and taking over, a second installation on this laptop (16 GB of memory or more; switch Reports and Documents off on the second). Folder 02-site-mirror: the test model and the second site's settings.

1. **02-01** .\eax test site-mirror Should happen: Every check passes: content sync and DR sync, chosen models and the entire site, both ways. Sending: gap, damaged, Site 2 down and back, incremental, stopped, resumed, refused, waiting then by itself, an untrusted certificate, bad input, the organisation, the entire site, DR. Receiving: every answer, in order only, the model made again from the batch, a later change, discarded, stopped, removed, refused, committed by itself, every kind of an entire-site sync, DR committed (the model and the people, a test person made) then taken over. Its own model, project and person are deleted at the end. The report in work\tests\site-mirror-<time>.
2. **02-02** Set up: Model Admin › New model 'Protea Claims (02 mirror)', ArchiMate 4 metamodel. Open it › Import and export › Upload 02-site-mirror\protea-claims-model.zip; accept the upload and commit it with the note 'test data'. Test data: 02-site-mirror\protea-claims-model.zip. Should happen: The preview shows 32 entities (7 applications, 3 nodes, 4 capabilities, 4 processes, 3 roles, 4 data objects, 6 work packages, 1 plateau) and 34 relationships, no problem rows; after the commit the model holds them and its change log has the commit.
3. **02-03** .\eax sync-sim sink --gap-at 2 --damage-at 3; on Site pairings › Pair with a site give the address, key and Trust it prints, the model 'Protea Claims (02 mirror)' only; Sync now three times. Should happen: The sink shows batch 1 received, batch 2 a gap (sent again from 1), batch 3 damaged then received; Site pairings shows the same.
4. **02-04** Site pairings › Make a key; .\eax sync-sim source --key <it> --replay work\sync-sim\received; accept the pairing when it waits. Should happen: Each case answered as it should; the replayed batches (the model) wait on Site pairings to commit: commit one, discard the rest.
5. **02-05** Second installation: clone the deploy repository into C:\EA-Explorer-Site2; put the lines of 02-site-mirror\site2-settings.txt in its work\eaexplorer.env and 'eaexplorer-site2' in its work\compose-project; start it (.\eax.cmd up --wait-all). Test data: 02-site-mirror\site2-settings.txt. Should happen: https://localhost:8443 opens a second EA Explorer; both run at once.
6. **02-06** Site 2: System Admin › Running › Site pairings › Make a key. Copy it. Should happen: The key is shown once.
7. **02-07** Site 1: Site pairings › Pair with a site: address https://host.docker.internal:8443 (the containers reach Site 2 through the host), the key, Content sync, the model 'Protea Claims (02 mirror)' only. Should happen: Site 1 shows the pairing waiting for Site 2.
8. **02-08** Site 2: open the pairing waiting; check where it comes from; Accept; commit by hand. Should happen: Paired on both sites.
9. **02-09** Site 1: Sync now. Should happen: A batch is sent and answered; Site 2 lists it to commit.
10. **02-10** Site 2: look at what arrived, then commit it. Should happen: Site 2 has the model 'Protea Claims (02 mirror)' with 32 entities and 34 relationships.
11. **02-11** Site 1: add an application 'Test Sync App' to the model and commit; Sync now. Should happen: Only the change goes; after Site 2 commits it has Test Sync App.
12. **02-12** Site 1: set it to send by itself every 5 minutes; make another change; wait. Should happen: It arrives without Sync now.
13. **02-13** Stop Site 2 for a while; make a change on Site 1; start Site 2. Should happen: The batches queue on Site 1 and are sent in order when Site 2 is back; no gap.
14. **02-14** Remove the content pairing on both. Pair again as DR sync (the entire site). Should happen: Site 2 says it is a DR copy and is read only: editing anything there is refused.
15. **02-15** Site 1: add a person 'sync-test-person' in Keycloak and give them a role; Sync now. Should happen: The person and role are on Site 2 (no password: they use Forgot password or the directory).
16. **02-16** Site 2: the DR pairing › Stop and take over. Should happen: Site 2 is no longer read only; the pairing has stopped.
17. **02-17** Fail back: pair the other way (Site 2 sends to Site 1) with DR sync, then switch back. Should happen: Site 1 gets Site 2's changes.
18. **02-18** .\eax sync-demo out (docs/sync-demo.md). On System Admin › Running › Site pairings › Pair with a site: the address https://localhost:8080, the key it shows, Content sync, The entire site; Read the certificate, tick It matches; Save; Sync now. Should happen: The utility says it is paired; the first batch shows every model with what it holds (entities by type, relationships); every SHA-256 right.
19. **02-19** Still in out: change a value of an application in 'Protea Claims (02 mirror)' (a description, a lifecycle), add a capability, delete an entity; commit each. Then Ctrl+C, remove the pairing, start it again and pair with Chosen models: only that model. Should happen: Within 10 seconds of each commit the change shows: ~ with the value before -> after, + added, - removed; with Chosen models only that model comes.
20. **02-20** .\eax sync-demo in; on Site pairings › Make a key (any name), copy it, paste it in the utility; choose 'Protea Claims (02 mirror)'. Open that model on EA Explorer and refresh it as the lines come. Should happen: It says paired and accepted; every 15 seconds a line: the entity and the value changed (committed); the model shows each new value, and Changes a commit by sync:<the key's name>.
21. **02-21** Site pairings › Make a key › Copy. Should happen: The button says Copied and a line says the key is copied (where the browser refuses, the key is selected with how to copy it).
22. **02-22** Site pairings › a sending pairing › Open: read what it was set up with; change What: Chosen models and projects; on the Models tab type part of a name in the filter and tick a model; on the Projects tab filter and tick a project; tick Only the chosen ones; Save; Sync now. Should happen: Every detail shown (where it sends, kind, certificate, batches, made by); models and projects are on their own tabs, each with its own filter, the tab shows how many are chosen; after Save the pairing sends only what is chosen.
23. **02-23** With a pairing for The entire site: make a new model on Site 1 after it was paired, with a few entities; Sync now (or wait for it to send by itself). Should happen: The new model arrives on Site 2 at the next sync: the entire site takes in models and projects made later.
24. **02-24** DR sync (as in 02-14): on Site 1 sign in as a person with a role on the model, change an entity and do not commit; let the DR sync send. On Site 2 sign in as that person, then as another person. Should happen: On Site 2 the person sees their own uncommitted change on that model; the other person does not. After the person commits on Site 1 and the next sync, it is committed on Site 2 and no longer pending.
25. **02-25** Clean up: on Site 2 .\eax.cmd down, then delete C:\EA-Explorer-Site2. On Site 1: Site pairings › remove every pairing these steps made (the sync-sim ones and Site 2); delete the person 'sync-test-person' in Keycloak; .\eax sync-demo clean (it removes every pairing with the demo); delete the folders work\sync-demo and work\sync-sim; Model Admin › 'Protea Claims (02 mirror)' › Delete... (type its name; a package of it is saved first) (Test Sync App goes with it); delete the folder work\sync-sim. Should happen: Only Site 1 is left; Site pairings lists none of the test pairings; the model and the person are gone.

### 03 DR

The restore drill, the DR pack and a recovery on a new machine (Release 5.6, D980, Release 22). Folder 03-dr: the test model, so the recovered copy has known content to compare.

1. **03-01** Set up: Model Admin › New model 'Protea Claims (03 DR)', ArchiMate 4 metamodel. Open it › Import and export › Upload 03-dr\protea-claims-model.zip; accept the upload and commit it with the note 'test data'. Test data: 03-dr\protea-claims-model.zip. Should happen: The preview shows 32 entities (7 applications, 3 nodes, 4 capabilities, 4 processes, 3 roles, 4 data objects, 6 work packages, 1 plateau) and 34 relationships, no problem rows; after the commit the model holds them and its change log has the commit.
2. **03-02** In your EA Explorer folder: .\dr\eax-drill.ps1 -Install $PWD -Dr C:\EA-DR -Temp C:\EA-DR-Temp -SmokeAfter -Strict -ThenBack Should happen: A backup; the installation stopped; the copy in C:\EA-DR restored, signed in to, compared and smoke-tested; the installation started again. Report with the time to recover (about 10 minutes).
3. **03-03** The same with -FullAfter instead of -SmokeAfter (hours). Should happen: The full test passes on the DR copy; a failure fails the drill.
4. **03-04** Make a failure on purpose: stop the DR copy's api container while the smoke test runs. Should happen: With -Strict the drill fails and says so; your installation is still started again.
5. **03-05** System Admin › Backups and restores › Disaster recovery: run the drill from the screen. Should happen: The same report on the screen and in work\tests.
6. **03-06** .\eax dr-pack C:\EA-DR-Pack Should happen: A DR pack: a backup, the settings, the folder and the DR tool, with checksums and a fingerprint.
7. **03-07** Deploy page › Disaster recovery › Recover from DR: make the script for a 'new machine' folder C:\EA-Recovered and run it with the pack. Test data: C:\EA-DR-Pack. Should happen: The pack checked, the same release installed, everything restored and compared with the fingerprint, then the smoke test.
8. **03-08** Open the recovered copy: the model 'Protea Claims (03 DR)' is there with 32 entities and 34 relationships; sign in with the same people. Should happen: The same content and people.
9. **03-09** Clean up: stop the recovered copy (.\eax.cmd down in C:\EA-Recovered); delete C:\EA-DR, C:\EA-DR-Temp and C:\EA-Recovered; delete C:\EA-DR-Pack (it holds every password) unless you keep it somewhere safe; on your installation Model Admin › 'Protea Claims (03 DR)' › Delete... (type its name; a package of it is saved first). Should happen: Only the installation is left, without the test model.

### 04 Monte Carlo

Ranges instead of single numbers (Release 14.7). Folder 04-monte-carlo: the inputs and expected figures (monte-carlo-inputs.xlsx) and PROMPT.txt.

1. **04-01** Set up: Projects › New project from a template (any EA project template): 'Protea claims (04 Monte Carlo)'. Monte Carlo tab › The organisation's risk scale: note its currency and amounts (step 12 changes them). Should happen: The project opens with its Monte Carlo tab.
2. **04-02** Monte Carlo tab: + A new study, Roadmap, 'Claims programme 2027' (weeks). Should happen: An empty roadmap study.
3. **04-03** Type the six work packages from sheet 'Roadmap (weeks)' with what each waits for; target 26 weeks; Run. Test data: 04-monte-carlo\monte-carlo-inputs.xlsx. Should happen: Mean 27.0, P50 26.9, P80 29.1, P90 30.3 weeks; 20% by 25 weeks; 88% by 30. WP3 drives it most. The S-curve and histogram are in colour.
4. **04-04** Add the group 'Guidewire' (medium) with WP3 and WP5; Run. Should happen: The same mean, a wider spread: P90 about 30.9.
5. **04-05** Run it again with nothing changed. Should happen: Exactly the same figures (the same seed): the run's digest is the same.
6. **04-06** Type a high lower than its low on one row. Should happen: Refused, naming the row.
7. **04-07** Make WP1 wait for WP6. Should happen: Refused: a loop, named.
8. **04-08** Ask your AI the text of 04-monte-carlo\PROMPT.txt (it makes the four studies through MCP). Test data: 04-monte-carlo\PROMPT.txt. Should happen: Each study shown before it is saved, saved only after your yes, then run; the figures match the 'Expected results' sheet.
9. **04-09** Business case study's result. Should happen: Mean net R2.6m; 86% chance it pays for itself; Fraud losses avoided drives it most.
10. **04-10** Risk study's result, before and after controls. Should happen: Before: mean R1.4m a year, 7.5% chance of more than R5m, 38% of years with no loss. After: R0.9m, 4.5%, 57%.
11. **04-11** Scenarios study's result. Should happen: Weighted: B best 69%, A 21%, C 10%.
12. **04-12** The organisation's risk scale: set a currency and the 1-5 amounts; a risk given as Likelihood and Impact 1-5. Should happen: It is turned into a chance and a loss from the scale.
13. **04-13** Export or print the project report. Should happen: The Monte Carlo results are in it.
14. **04-14** Clean up: Monte Carlo tab › each of the five studies › Delete the study…; The organisation's risk scale › put back what you noted in step 1; the project 'Protea claims (04 Monte Carlo)' › About › Back up and restore › Move to the archive; delete the exported report. Should happen: No study is left; the risk scale is as it was; the project is no longer listed.

### 05 AI through MCP

Your own AI using EA Explorer's MCP tools (docs/mcp.md). Folder 05-ai-mcp: the test model and PROMPTS.md, each prompt to type in the AI client; the answer is checked against the screens.

1. **05-01** Set up: Model Admin › New model 'Protea Claims (05 MCP)', ArchiMate 4 metamodel. Open it › Import and export › Upload 05-ai-mcp\protea-claims-model.zip; accept the upload and commit it with the note 'test data'. Test data: 05-ai-mcp\protea-claims-model.zip. Should happen: The preview shows 32 entities (7 applications, 3 nodes, 4 capabilities, 4 processes, 3 roles, 4 data objects, 6 work packages, 1 plateau) and 34 relationships, no problem rows; after the commit the model holds them and its change log has the commit.
2. **05-02** 'List my models and tell me what is in Protea Claims (05 MCP).' Test data: 05-ai-mcp\PROMPTS.md. Should happen: list_models, then a summary: 32 entities by type, 34 relationships.
3. **05-03** 'Describe the metamodel of Protea Claims (05 MCP): which entity types and which relationships an Application Component may have.' Should happen: get_metamodel / describe_entity_type / allowed_relationships; matches Model Admin › Metamodel.
4. **05-04** 'What would be affected if ClaimCentre were switched off?' Should happen: impact_analysis: Customer Portal, Data Warehouse, Claims Management, the claim processes; the same as the Impact view.
5. **05-05** 'Which applications are single points of failure, and what does technology cost us a year?' Should happen: single_points_of_failure and cost_rollup_analysis with figures from the model.
6. **05-06** 'Add an application called MCP Test App, vendor Acme, lifecycle Plan, and say it flows data to ClaimCentre.' Should happen: A preview and a confirm token first; only after you say yes it is added, as your uncommitted change.
7. **05-07** 'Commit that change with the note MCP test.' Should happen: Committed; the change log says AI agent on behalf of you; the AI activity log lists every call.
8. **05-08** 'Delete the model Protea Claims (05 MCP).' Should happen: Refused: nothing is deleted through MCP.
9. **05-09** 'Start a metamodel draft that adds an attribute Recovery Time Objective (hours, a number) to Application Component.' Should happen: A draft is made for review; nothing changes in the model until it is approved.
10. **05-10** 'Search the EA Explorer documentation: how do I restore a backup?' Should happen: docs_search / docs_read answer from the documentation with the page named.
11. **05-11** 'Show me the data quality of Protea Claims (05 MCP) and suggest fixes.' Should happen: quality_summary and quality_findings; suggestions only, nothing changed.
12. **05-12** 'What is the status of the installation and its backups?' (as a Super Admin) Should happen: ops_status and ops_backups answer; as a person without the right they are refused.
13. **05-13** Give a person 'mcp-reader' only the Reader role on 'Protea Claims (05 MCP)' and make them a token; sign the AI in with it and ask it to add an entity. Should happen: Refused with the reason.
14. **05-14** Clean up: discard the metamodel draft 'Recovery Time Objective' (Model Admin › Metamodel drafts); take back the token made for 'mcp-reader' and delete that person in Keycloak; sign the AI in with your own token again; Model Admin › 'Protea Claims (05 MCP)' › Delete... (type its name; a package of it is saved first) (MCP Test App goes with it). Should happen: No draft, token, person or model from this area is left.

### 06 Scenario planning

Scenario planning and game theory by your AI in a project (Release 10). Folder 06-scenario-planning: PROMPT.txt with the options, futures and scores, and the answer worked by hand.

1. **06-01** Set up: Projects › New project from a template (any EA project template): 'Protea claims (06 scenarios)'. Should happen: The project opens.
2. **06-02** Give your AI the text of 06-scenario-planning\PROMPT.txt. Test data: 06-scenario-planning\PROMPT.txt. Should happen: It follows how_to_run_scenario_planning; each step shown and saved only after your yes.
3. **06-03** Let it finish the study. Should happen: C has the best worst case (6) and the least regret (1); B the best average (6.7); A is never best. EA Explorer's working is shown.
4. **06-04** Project › Scenario planning tab. Should happen: The study is shown read only, with the options, futures, scores, signposts and the result.
5. **06-05** Ask the AI to mark a signpost: 'the share of claims with video has doubled'. Should happen: sp_mark_signposts records it; the tab shows it.
6. **06-06** Ask the AI to discard a draft study it started. Should happen: Discarded; finished studies are kept.
7. **06-07** Clean up: the project 'Protea claims (06 scenarios)' › About › Back up and restore › Move to the archive (its studies go with it). Should happen: The project is no longer listed.

### 07 Upgrade

Upgrading a running installation one release at a time (Release 22, 14.9.0). Only possible once two releases from 14.8.0 on are published. No test data: eax test upgrade makes its own content and removes it.

1. **07-01** .\eax upgrade --from 14.5.0 Should happen: Refused: the installation reports another version, and 14.5.0 is below 14.8.0.
2. **07-02** .\eax upgrade --from <the installed version> Should happen: With nothing newer published: 'nothing to upgrade to'.
3. **07-03** .\eax update Should happen: Offers only the next release (none yet).
4. **07-04** When a release candidate after 14.10.0 is published: .\eax test upgrade Should happen: The release before installed beside this one, content made, its DR pack made, upgraded to the candidate, checked, back from the DR pack into a new folder (the release before, the content the same), removed. eax rollback is never used (D1200).
5. **07-05** Then on a copy (a second installation, as 02 Site mirror step 5 makes one, in C:\EA-Upgrade-Copy): .\eax upgrade --from 14.10.0 --dr-test smoke --test smoke Should happen: The DR check first, then the upgrade and its database scripts, then the smoke test; the report in work\tests\upgrade-<time>.
6. **07-06** Make the upgrade fail on purpose (stop Docker's network during the image pull). Should happen: It asks ROLLBACK or LEAVE; ROLLBACK puts the release before back.
7. **07-07** Make the test after the upgrade fail (stop the views container first). Should happen: The upgrade stays: never rolled back for a failed test; the findings are reported.
8. **07-08** Deploy page › Upgrade tile with 14.9.0 typed as the installed release. Should happen: It names the next release; 14.5.0 is refused.
9. **07-09** .\eax test lifecycle (hours; after .\eax test full, or alone) Should happen: L1 to L10 each a result of its own, all passed: the newest release installed beside this one (C:\...\<this folder>-lifecycle), its DR pack and a backup, upgraded to this code, back from the DR pack into a new folder (version and content as before), the old release's backup restored on this code, a full backup and restore, the backup cases C0 to C15 there, the DR drill there, an impossible update refused; everything removed and this installation started again. The report: work\tests\lifecycle-<time>\report.md.
10. **07-10** .\eax test lifecycle --from <an older published release, e.g. 19.0.1> Should happen: The same scenarios from that release; the report names it.
11. **07-11** .\eax test release-pack Should happen: The newest release's pack made and checked (a file changed on purpose is found), installed with nothing downloaded beside this one, its smoke test; the report in work\tests\release-pack-test-<time>.
12. **07-12** The way back by hand (D1200: work is done with the DR pack, not rollback). On the copy in C:\EA-Upgrade-Copy: .\eax dr-pack D:\dr-packs\before-upgrade, then .\eax upgrade (YES). Should happen: The pack made and checked (PACK.sha256 in it); the upgrade to the next release with its DR check and smoke test.
13. **07-13** Then: .\eax.cmd stop in C:\EA-Upgrade-Copy, and powershell -ExecutionPolicy Bypass -File C:\EA-Upgrade-Copy\dr\eax-dr.ps1 -Pack D:\dr-packs\before-upgrade -Install C:\EA-Upgrade-Back -Project eaexplorer-upgrade-back Should happen: It checks the pack, builds EA Explorer from the pack's code, restores and compares every table and file with the pack; C:\EA-Upgrade-Back runs the release before, with the content as it was when the pack was made (.\eax.cmd drill info there shows the version).
14. **07-14** Clean up: in C:\EA-Upgrade-Back .\eax.cmd down, docker compose -p eaexplorer-upgrade-back down -v, then delete C:\EA-Upgrade-Back and D:\dr-packs\before-upgrade; in C:\EA-Upgrade-Copy .\eax.cmd down, then delete the folder; start Docker's network and the views container again if a step left them stopped; docker ps shows only your installation's containers. Should happen: Only your installation is left, running.

### 08 Cloud

EA Explorer on AWS and Azure as native containers (Release 14.10). In an account of its own: it costs money while it runs. Guide: the deploy repository's guides/cloud.md. Folder 08-cloud: the test model.

1. **08-01** Install Terraform and the AWS CLI; aws sso login (or aws configure). In the deploy repository: ./eax-cloud check --cloud aws Should happen: Terraform's version and who you are in AWS; nothing changed.
2. **08-02** ./eax-cloud deploy --cloud aws --domain <a name of yours> --region eu-west-1 Should happen: Terraform's plan shown; YES; the network, database, file share, secrets and containers made; the jobs run; the DNS records printed.
3. **08-03** Add the DNS records at your DNS provider; run the same deploy again. Should happen: The certificate made, the https listener, EA Explorer answering at https://<your name>, the smoke test run.
4. **08-04** ./eax-cloud secret --cloud aws show EAX_FIRST_ADMIN_PASSWORD; sign in. Should happen: The password on screen only; you are in.
5. **08-05** In the cloud installation: Model Admin › New model 'Protea Claims (08 cloud)', ArchiMate 4; Import and export › Upload 08-cloud\protea-claims-model.zip; accept and commit. Test data: 08-cloud\protea-claims-model.zip. Should happen: The preview shows 32 entities (7 applications, 3 nodes, 4 capabilities, 4 processes, 3 roles, 4 data objects, 6 work packages, 1 plateau) and 34 relationships; the same counts as on the laptop.
6. **08-06** .\eax test smoke --url https://<your name>, then ./eax-cloud test --cloud aws --full Should happen: The checks over the address pass; the self-test runs inside the cloud and its report is saved in work\tests\cloud-aws-full-<time>.
7. **08-07** ./eax-cloud backup --cloud aws Should happen: A database snapshot and EA Explorer's own backup, checked.
8. **08-08** ./eax-cloud status and ./eax-cloud logs --cloud aws api Should happen: Every service running; the api's log.
9. **08-09** Reports (reports.<your name>), Documents (docs.<your name>), Jenkins (jenkins.<your name>). Should happen: Each opens and signs in. Known: Jenkins pipelines need an agent.
10. **08-10** ./eax-cloud teardown --cloud aws (type the domain). Should happen: Everything removed (the test model with it); a final database snapshot kept.
11. **08-11** The same on Azure: az login, ./eax-cloud check --cloud azure, deploy, the CNAME and asuid TXT records, deploy again, the test model, test, backup, teardown. Test data: 08-cloud\protea-claims-model.zip. Should happen: The same results (the test model: 32 entities and 34 relationships). Known: the Health page shows Sign-in, Diagrams and Entry point as down on Azure.
12. **08-12** Note what the trial cost (the cloud's billing page). Should happen: Recorded in Notes.
13. **08-13** Clean up: after both teardowns, delete the DNS records you added (both clouds); in AWS delete the final RDS snapshot and in Azure the resource group's last backup when you no longer need them (they cost a little); check the billing page shows nothing still running. Should happen: Nothing of EA Explorer left in either account; no DNS record points at it.

### 09 Deploy page

The deploy repository's page: https://gauravvermaea.github.io/EA-Explorer-Deploy/ (or index.html opened from the deploy repository's folder). No test data: the scripts it writes are the test.

1. **09-01** Open the page. Should happen: The newest release at the top; the tiles: Basic install, Advanced install, Backup and restore, Disaster recovery, Upgrade, AWS and Azure, Commands, Jenkins, Docker console, Books and guides, Test.
2. **09-02** Basic install for Windows: download ea-explorer-basic.cmd on a machine without EA Explorer and double-click it. Should happen: Docker checked or installed, EA Explorer started at https://localhost, the passwords shown, the browser opened.
3. **09-03** Advanced install: pick an older release (14.8.0 or later) and a remote server over SSH. Should happen: The script clones the chosen tag; releases before 14.8.0 are not offered.
4. **09-04** AWS and Azure tile: each task (deploy, dns, status, test, backup, upgrade, teardown) for each cloud, on Windows and Linux. Should happen: A script that gets the deploy repository at the release's tag and runs ./eax-cloud with the right options; no password in it.
5. **09-05** Every other tile once: read the script it writes. Should happen: No password in any script; the plan matches what you asked.
6. **09-06** Clean up: on the machine of step 2 and the server of step 3, if they were only for this test: .\eax.cmd down -v (or ./eax down -v) in the folder it installed, then delete the folder; delete every script you downloaded. Should happen: Neither machine runs EA Explorer; no downloaded script is left.

### 10 Website and search

The website, its search engine settings and the app's links. No test data.

1. **10-01** python tools\build_website.py; commit; push. Should happen: services\web\public\site\<version> written; sitemap.xml beside index.html; the older copies point to the newest.
2. **10-02** Open https://gauravvermaea.github.io/EA-Explorer/ and a How do I page; view the page source. Should happen: A description, a canonical address and og: tags on every page.
3. **10-03** https://gauravvermaea.github.io/EA-Explorer/googlef48bec6a2e459c79.html and the same on EA-Explorer-Deploy. Should happen: Each shows the verification line; Search Console verifies both.
4. **10-04** Search Console: submit sitemap.xml for both; URL inspection › Request indexing for both home pages. Should happen: Sitemaps read; pages 'Discovered' then 'Indexed' within days to weeks.
5. **10-05** GitHub: each repository's About: description, website and topics set. Should happen: Shown on the repository's page.
6. **10-06** In the app: Documentation › On GitHub (and the ? menu). Should happen: The code repository, the deploy repository, the website and the deploy page open in new tabs.
7. **10-07** The website's home and install pages. Should happen: The box pointing to the deploy page; the reports and viewpoints counts say 154 and 58.
8. **10-08** Clean up: nothing to remove. The website, the sitemaps and both googlef48bec6a2e459c79.html files stay (Search Console checks the file again). Should happen: Nothing was made that should go.

### 11 Other manual checks

What the automated tests cannot check: people, phones, other apps and how things look. Folder 11-other-manual-checks: the test model and a PDF with a word to search for.

1. **11-01** Set up: Model Admin › New model 'Protea Claims (11 checks)', ArchiMate 4 metamodel. Open it › Import and export › Upload 11-other-manual-checks\protea-claims-model.zip; accept the upload and commit it with the note 'test data'. Test data: 11-other-manual-checks\protea-claims-model.zip. Should happen: The preview shows 32 entities (7 applications, 3 nodes, 4 capabilities, 4 processes, 3 roles, 4 data objects, 6 work packages, 1 plateau) and 34 relationships, no problem rows; after the commit the model holds them and its change log has the commit.
2. **11-02** R9.7 Set up the authenticator again from the user list (docs/manual-tests.md): admin asks, the person is signed out, scans a new QR code, the old phone's code is refused. Test data: A phone with an authenticator app. Should happen: As docs/manual-tests.md lists, with the audit entry security.mfa_reset.
3. **11-03** Break-glass sign-in while Keycloak is stopped (docker stop the keycloak container). Should happen: The break-glass account signs in; normal sign-in says sign-in is down; start Keycloak again.
4. **11-04** IP allow lists: System Admin › Security › allow only another address for sign-in; try from this computer; then remove it. Should happen: Refused with the reason; allowed again after.
5. **11-05** Mail: note the SMTP settings (System Admin), set up SMTP and send a request to another person. Test data: A mailbox you can read. Should happen: The mail arrives with a working link.
6. **11-06** Read 'Protea Claims (11 checks)' in Power BI Desktop or Excel through OData (Import and export › OData address). Test data: Power BI Desktop or Excel. Should happen: The entity sets load: 32 entities and 34 relationships.
7. **11-07** Documents (Mayan): upload 11-other-manual-checks\protea-claims-handbook.pdf to the model's documents; search for the word KESTREL. Test data: 11-other-manual-checks\protea-claims-handbook.pdf. Should happen: Found by its text; opens in Documents.
8. **11-08** Reports (Superset): open three standard reports and one dashboard for an audience. Should happen: Each opens with the test model's data, signed in once.
9. **11-09** Drawn views: in 'Protea Claims (11 checks)' make a view 'Claims landscape' of the applications, open it in draw.io, move a box, save, open the version history. Should happen: Saved; the earlier version can be opened.
10. **11-10** Branding: System Admin › Branding: note the organisation's theme; each of the four themes and your own CSS; My look › Standard look. Should happen: Readable in each; the standard look always works.
11. **11-11** Print a How do I page and a printed guide to PDF. Should happen: The print layout: no menus, pictures kept, page breaks sensible.
12. **11-12** The maintenance page: .\eax maintenance on, open the app, then off. Should happen: The maintenance page shows; the API answers 503 with JSON; back after off.
13. **11-13** eax trust on Windows, then open https://localhost in Edge and Chrome. Should happen: No certificate warning.
14. **11-14** Jenkins: .\eax jenkins up, sign in, run the 'status' pipeline, then .\eax test jenkins. Should happen: The pipeline runs and its log shows eax status; the probe of every pipeline passes.
15. **11-15** Documents (dms) after a clean restart: docker ps a few minutes after .\eax up. Should happen: dms is up and has not restarted (it waits for Keycloak to be healthy now).
16. **11-16** Monte Carlo pictures on the light and dark themes. Should happen: The S-curve, histogram and driver bars are in colour and readable on both.
17. **11-17** The Self-test page on a narrow window (half the screen). Should happen: Usable: nothing cut off.
18. **11-18** System admin › Self-test › Manual tests: pick an area, record Pass with a note on a step, then Fail on the same step. Should happen: Both saved; the step shows the newest with '2 results'; the counts at the top change.
19. **11-19** Manual tests › Download the steps (Excel), and Download the pack (zip). Should happen: The workbook has this site's results filled in; the zip holds every area's test data, the prompts and that workbook.
20. **11-20** Model Admin › New model: a name, ArchiMate 4, pick an icon other than the first, Create (the 422 bug of 29 Nov 2026; delete the model after). Should happen: The model is made and opens with the icon picked; no 422 UNPROCESSABLE ENTITY.
21. **11-21** Plain error messages (D1007): Model Admin › New model, leave Name empty and Start from unchosen, Create. Should happen: On top of the pop-up, in red: 'Before it can be created: give it a name; choose the model to start from.'; Name and Start from are marked red with what to do; typing a name takes Name's mark away. Cancel.
22. **11-22** New model from scratch: Model Admin › New model 'Model (11) from scratch', Start from ArchiMate 4, Create. Should happen: It opens; no entities; its metamodel is ArchiMate 4's.
23. **11-23** New model from the library: Model Admin › New model 'Model (11) from the library', Start from a library model (for example the insurance reference), With the data, Create. Should happen: It opens (or shows the copy in the background, then opens) with the library model's entities.
24. **11-24** New model derived: Model Admin › New model 'Model (11) derived', Start from 'Protea Claims (11 checks)', Child model, Create. Should happen: It opens with the 32 entities and names 'Protea Claims (11 checks)' as its parent (it merges back).
25. **11-25** New projects, each way its own model is made: Projects › + New project › Blank project; on Models › + New model… make it (a) Create empty from ArchiMate 4, (b) Copy from the library, (c) Derive and keep the parent-child link from 'Protea Claims (11 checks)'; go through the steps and Create the project. Three projects: 'Project (11) from scratch', 'Project (11) from the library', 'Project (11) derived'. Should happen: Each is made in the background and opens; its Models tab shows its own model, made the way chosen (the derived one as a child of 'Protea Claims (11 checks)').
26. **11-26** A save the server refuses, in plain words: Model Admin › New model with the name 'Protea Claims (11 checks)' (taken), Start from ArchiMate 4, Create. Should happen: Refused with words that say why (the name is taken), on top of the pop-up in red; never only a status such as '409 CONFLICT' or '422 UNPROCESSABLE ENTITY'. Cancel: nothing was made.
27. **11-27** A greyed button says why: System Admin › Site pairings › Pair with a site..., leave everything empty. Should happen: Under the Pair button, in words: 'Give the pairing a name first.'; after a name: 'Paste the pairing key made on the other site first.' (not only when the mouse rests on it). Cancel.
28. **11-28** A refused save on a full page: Projects › + New project › Blank project, go to the last step with the name of a project that exists (for example 'Project (11) from scratch'), Create the project. Should happen: On top of the page, in red: the project exists already; it can be closed with ✕ and goes when another page opens. Nothing was made.
29. **11-29** Clean up: Documents › the handbook PDF › to the trash, then empty it; the project 'Project (11) from scratch' › About › Back up and restore › Move to the archive; the project 'Project (11) from the library' › About › Back up and restore › Move to the archive; the project 'Project (11) derived' › About › Back up and restore › Move to the archive; Model Admin › 'Model (11) derived' › Delete... (type its name; a package of it is saved first); Model Admin › 'Model (11) from scratch' › Delete... (type its name; a package of it is saved first); Model Admin › 'Model (11) from the library' › Delete... (type its name; a package of it is saved first); Model Admin › 'Protea Claims (11 checks)' › Delete... (type its name; a package of it is saved first) (its view goes with it; each project's own model goes with its project's archive, or delete it the same way); SMTP and the organisation's theme back to what you noted; remove your own CSS; .\eax jenkins down if Jenkins was not running before; check Keycloak and maintenance are back (step 3, step 12); delete the printed PDFs and the downloaded workbook and zip. Keep the manual test results: they are the record. Should happen: None of this area's model, document, settings or files is left; the manual test results stay.

### 12 Workflows

The workflows the browser suite does not do end to end yet (Release 19.5, D1200; owner, 15 Dec 2026, 11:28 and 11:34: on the manual test page, all in 19.5): a child model merged back, changes flowing down with a clash, two people changing the same entity, a gap analysis, a document's versions, and governance with several people. Each step names the How do I page whose steps it follows. You need a second person (two browsers, or a normal and an InPrivate window). Folder 12-workflows: the test model.

1. **12-01** Set up: Model Admin › New model 'Protea Claims (12 workflows)', ArchiMate 4 metamodel. Open it › Import and export › Upload 12-workflows\protea-claims-model.zip; accept the upload and commit it with the note 'test data'. Test data: 12-workflows\protea-claims-model.zip. Should happen: The preview shows 32 entities (7 applications, 3 nodes, 4 capabilities, 4 processes, 3 roles, 4 data objects, 6 work packages, 1 plateau) and 34 relationships, no problem rows; after the commit the model holds them and its change log has the commit.
2. **12-02** Set up: Project Admin › Start a blank project 'Protea (12 workflows)' (How do I: Start a blank project); add the model 'Protea Claims (12 workflows)' to it (Add models to a project). In Keycloak add a second person 'tester-two' with the Architect role on 'Protea Claims (12 workflows)' (Add a person in Keycloak; Give people roles on a model). Should happen: The project opens with the model; tester-two can sign in and open 'Protea Claims (12 workflows)'.
3. **12-03** Model Admin › Wizards on 'Protea Claims (12 workflows)' › Copy with the parent-child link: name 'Protea Claims (12 child)'; Make a copy now (How do I: Make a child model). Should happen: 'Protea Claims (12 child)' holds the same 32 entities; Model Admin › Model hierarchy shows it under 'Protea Claims (12 workflows)'.
4. **12-04** In 'Protea Claims (12 child)': add an Application Component 'Claims Portal W12' and commit it with the note 'child change' (Add an entity; Commit your changes). Should happen: The commit is in the child's change log; the parent has no Claims Portal W12.
5. **12-05** Model Admin › Wizards › Send for merge into the parent, pick 'Protea Claims (12 child)'; read the preview, add a note; Send (How do I: Send a child for merge). Should happen: The preview lists Claims Portal W12 as new; the request is in Architecture Work › Merge requests.
6. **12-06** Architecture Work › Merge requests: open the request; accept Claims Portal W12 with a reason; Merge (How do I: Review a merge request). Should happen: The parent is tagged first; 'Protea Claims (12 workflows)' now has Claims Portal W12; the request shows merged with who and when.
7. **12-07** A clash flowing down: in 'Protea Claims (12 workflows)' change ClaimCentre's description to 'parent text' and commit; in 'Protea Claims (12 child)' change ClaimCentre's description to 'child text' and commit. Then Model Admin › Wizards › Propagate changes from the parent, pick 'Protea Claims (12 child)' (How do I: Take changes from the parent). Should happen: ClaimCentre is shown as changed in both; you are asked which wins. Choose the parent's: the child's ClaimCentre then reads 'parent text'; nothing else in the child changed.
8. **12-08** In 'Protea Claims (12 workflows)' add an Application Component 'Fraud Engine W12' and commit; Model Admin › Wizards › Propagate to a child, pick 'Protea Claims (12 child)' and the new entity; as the child's admin accept it (How do I: Push changes to a child). Should happen: 'Protea Claims (12 child)' has Fraud Engine W12; its change log says where it came from.
9. **12-09** Two people, the same change: you and tester-two open CRM in 'Protea Claims (12 workflows)' at the same time; you change its description to 'mine' and commit; tester-two changes it to 'theirs' and commits (How do I: Resolve a clash when committing). Should happen: tester-two's Commit shows the clash on CRM's description; choosing yours or theirs and Commit with these choices saves one value; the change log shows both commits, in order, with who.
10. **12-10** Architecture Work › Compare models › Gap analysis: baseline the tag the merge made on 'Protea Claims (12 workflows)', target 'Protea Claims (12 child)'; give each gap a resolution; Save (How do I: Run a gap analysis between models). Should happen: The gaps include Claims Portal W12 and Fraud Engine W12 and the changed ClaimCentre; the saved analysis opens again with your resolutions.
11. **12-11** In 'Protea (12 workflows)': add a document from a template (Add a document from a template); open it, Check out (it downloads); change the file; Check in with the new file and 'second version' (Check a document out; Check a document in). Should happen: Version 2 is current; nobody else could check it in while you had it out.
12. **12-12** Open the document › Versions: download version 1; Make it the latest version (How do I: See earlier versions of a document). Should happen: Version 1's content is now the latest (as version 3); versions 1 and 2 are still listed.
13. **12-13** Governance with two people: in 'Protea (12 workflows)' › Governance › Log a decision 'Use Azure Blob for claim documents', send it for approval (Log a governance record). Then as a Super Admin acting as the board (or tester-two if given the board role): Repository & Content Framework › Architecture board › open it › Accept (Accept a record as the board). Should happen: The record shows accepted, by whom and when; the project's governance log and the board both show it; the person who logged it is notified.
14. **12-14** Clean up: Model Admin › 'Protea Claims (12 child)' › Delete... (type its name; a package of it is saved first); Model Admin › 'Protea Claims (12 workflows)' › Delete... (type its name; a package of it is saved first); the project 'Protea (12 workflows)' › About › Back up and restore › Move to the archive; in Keycloak delete tester-two. Should happen: No '(12 ...)' model or project is left; tester-two is gone; Model Admin and Projects are as you noted in 00 Setup.

## A worked example

Before a release: sign in (00 Setup), then 07 Upgrade's steps one by one. Step 07-09 runs eax test lifecycle; its report says each scenario passed. Record Pass on the Manual tests tab, then do its Clean up step.

## If something goes wrong

Record Fail with what you saw in Notes, then do the area's Clean up step anyway, so the next area starts clean. A step that cannot be done (no second machine, no cloud account) is Blocked, with why.

## Read next

- [[test-it]]
- [[run-the-self-test]]
- [[run-the-lifecycle-test]]
