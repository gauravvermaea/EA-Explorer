# 02 Site mirror

Two sites paired one way (Release 6.5, D749): content sync and DR sync. First the simulator (eax sync-sim), which plays the other site on port 8080; then, for committing and taking over, a second installation on this laptop (16 GB of memory or more; switch Reports and Documents off on the second). Folder 02-site-mirror: the test model and the second site's settings.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 02-01

**Do:** .\eax test site-mirror

**Should happen:** Every check passes: content sync and DR sync, chosen models and the entire site, both ways. Sending: gap, damaged, Site 2 down and back, incremental, stopped, resumed, refused, waiting then by itself, an untrusted certificate, bad input, the organisation, the entire site, DR. Receiving: every answer, in order only, the model made again from the batch, a later change, discarded, stopped, removed, refused, committed by itself, every kind of an entire-site sync, DR committed (the model and the people, a test person made) then taken over. Its own model, project and person are deleted at the end. The report in work\tests\site-mirror-<time>.

## 02-02

**Do:** Set up: Model Admin › New model 'Protea Claims (02 mirror)', ArchiMate 4 metamodel. Open it › Import and export › Upload 02-site-mirror\protea-claims-model.zip; accept the upload and commit it with the note 'test data'.

**Test data:** 02-site-mirror\protea-claims-model.zip

**Should happen:** The preview shows 32 entities (7 applications, 3 nodes, 4 capabilities, 4 processes, 3 roles, 4 data objects, 6 work packages, 1 plateau) and 34 relationships, no problem rows; after the commit the model holds them and its change log has the commit.

## 02-03

**Do:** .\eax sync-sim sink --gap-at 2 --damage-at 3; on Site pairings › Pair with a site give the address, key and Trust it prints, the model 'Protea Claims (02 mirror)' only; Sync now three times.

**Should happen:** The sink shows batch 1 received, batch 2 a gap (sent again from 1), batch 3 damaged then received; Site pairings shows the same.

## 02-04

**Do:** Site pairings › Make a key; .\eax sync-sim source --key <it> --replay work\sync-sim\received; accept the pairing when it waits.

**Should happen:** Each case answered as it should; the replayed batches (the model) wait on Site pairings to commit: commit one, discard the rest.

## 02-05

**Do:** Second installation: clone the deploy repository into C:\EA-Explorer-Site2; put the lines of 02-site-mirror\site2-settings.txt in its work\eaexplorer.env and 'eaexplorer-site2' in its work\compose-project; start it (.\eax.cmd up --wait-all).

**Test data:** 02-site-mirror\site2-settings.txt

**Should happen:** https://localhost:8443 opens a second EA Explorer; both run at once.

## 02-06

**Do:** Site 2: System Admin › Running › Site pairings › Make a key. Copy it.

**Should happen:** The key is shown once.

## 02-07

**Do:** Site 1: Site pairings › Pair with a site: address https://host.docker.internal:8443 (the containers reach Site 2 through the host), the key, Content sync, the model 'Protea Claims (02 mirror)' only.

**Should happen:** Site 1 shows the pairing waiting for Site 2.

## 02-08

**Do:** Site 2: open the pairing waiting; check where it comes from; Accept; commit by hand.

**Should happen:** Paired on both sites.

## 02-09

**Do:** Site 1: Sync now.

**Should happen:** A batch is sent and answered; Site 2 lists it to commit.

## 02-10

**Do:** Site 2: look at what arrived, then commit it.

**Should happen:** Site 2 has the model 'Protea Claims (02 mirror)' with 32 entities and 34 relationships.

## 02-11

**Do:** Site 1: add an application 'Test Sync App' to the model and commit; Sync now.

**Should happen:** Only the change goes; after Site 2 commits it has Test Sync App.

## 02-12

**Do:** Site 1: set it to send by itself every 5 minutes; make another change; wait.

**Should happen:** It arrives without Sync now.

## 02-13

**Do:** Stop Site 2 for a while; make a change on Site 1; start Site 2.

**Should happen:** The batches queue on Site 1 and are sent in order when Site 2 is back; no gap.

## 02-14

**Do:** Remove the content pairing on both. Pair again as DR sync (the entire site).

**Should happen:** Site 2 says it is a DR copy and is read only: editing anything there is refused.

## 02-15

**Do:** Site 1: add a person 'sync-test-person' in Keycloak and give them a role; Sync now.

**Should happen:** The person and role are on Site 2 (no password: they use Forgot password or the directory).

## 02-16

**Do:** Site 2: the DR pairing › Stop and take over.

**Should happen:** Site 2 is no longer read only; the pairing has stopped.

## 02-17

**Do:** Fail back: pair the other way (Site 2 sends to Site 1) with DR sync, then switch back.

**Should happen:** Site 1 gets Site 2's changes.

## 02-18

**Do:** .\eax sync-demo out (docs/sync-demo.md). On System Admin › Running › Site pairings › Pair with a site: the address https://localhost:8080, the key it shows, Content sync, The entire site; Read the certificate, tick It matches; Save; Sync now.

**Should happen:** The utility says it is paired; the first batch shows every model with what it holds (entities by type, relationships); every SHA-256 right.

## 02-19

**Do:** Still in out: change a value of an application in 'Protea Claims (02 mirror)' (a description, a lifecycle), add a capability, delete an entity; commit each. Then Ctrl+C, remove the pairing, start it again and pair with Chosen models: only that model.

**Should happen:** Within 10 seconds of each commit the change shows: ~ with the value before -> after, + added, - removed; with Chosen models only that model comes.

## 02-20

**Do:** .\eax sync-demo in; on Site pairings › Make a key (any name), copy it, paste it in the utility; choose 'Protea Claims (02 mirror)'. Open that model on EA Explorer and refresh it as the lines come.

**Should happen:** It says paired and accepted; every 15 seconds a line: the entity and the value changed (committed); the model shows each new value, and Changes a commit by sync:<the key's name>.

## 02-21

**Do:** Site pairings › Make a key › Copy.

**Should happen:** The button says Copied and a line says the key is copied (where the browser refuses, the key is selected with how to copy it).

## 02-22

**Do:** Site pairings › a sending pairing › Open: read what it was set up with; change What: Chosen models and projects; on the Models tab type part of a name in the filter and tick a model; on the Projects tab filter and tick a project; tick Only the chosen ones; Save; Sync now.

**Should happen:** Every detail shown (where it sends, kind, certificate, batches, made by); models and projects are on their own tabs, each with its own filter, the tab shows how many are chosen; after Save the pairing sends only what is chosen.

## 02-23

**Do:** With a pairing for The entire site: make a new model on Site 1 after it was paired, with a few entities; Sync now (or wait for it to send by itself).

**Should happen:** The new model arrives on Site 2 at the next sync: the entire site takes in models and projects made later.

## 02-24

**Do:** DR sync (as in 02-14): on Site 1 sign in as a person with a role on the model, change an entity and do not commit; let the DR sync send. On Site 2 sign in as that person, then as another person.

**Should happen:** On Site 2 the person sees their own uncommitted change on that model; the other person does not. After the person commits on Site 1 and the next sync, it is committed on Site 2 and no longer pending.

## 02-25

**Do:** Clean up: on Site 2 .\eax.cmd down, then delete C:\EA-Explorer-Site2. On Site 1: Site pairings › remove every pairing these steps made (the sync-sim ones and Site 2); delete the person 'sync-test-person' in Keycloak; .\eax sync-demo clean (it removes every pairing with the demo); delete the folders work\sync-demo and work\sync-sim; Model Admin › 'Protea Claims (02 mirror)' › Delete... (type its name; a package of it is saved first) (Test Sync App goes with it); delete the folder work\sync-sim.

**Should happen:** Only Site 1 is left; Site pairings lists none of the test pairings; the model and the person are gone.
