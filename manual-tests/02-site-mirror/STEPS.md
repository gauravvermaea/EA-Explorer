# 02 Site mirror

Two sites paired one way (Release 6.5, D749): content sync and DR sync. First the simulator (eax sync-sim), which plays the other site on port 8080; then, for committing and taking over, a second installation on this laptop (16 GB of memory or more; switch Reports and Documents off on the second).

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 02-01

**Do:** .\eax test site-mirror

**Should happen:** Every check passes: this site sends to the simulator (a gap, a damaged batch, the simulator down and back, stopped) and the simulator sends to this site (waiting, accepted, duplicate, gap, damaged, not a batch, newer, wrong key, a real batch, stopped). Nothing committed; the report in work\tests\site-mirror-<time>.

## 02-02

**Do:** .\eax sync-sim sink --gap-at 2 --damage-at 3; on Site pairings › Pair with a site give the address, key and Trust it prints; Sync now three times.

**Should happen:** The sink shows batch 1 received, batch 2 a gap (sent again from 1), batch 3 damaged then received; Site pairings shows the same.

## 02-03

**Do:** Site pairings › Make a key; .\eax sync-sim source --key <it> --replay work\sync-sim\received; accept the pairing when it waits.

**Should happen:** Each case answered as it should; the replayed batches (real models) wait on Site pairings to commit: commit one, discard the rest.

## 02-04

**Do:** Second installation: clone the deploy repository into C:\EA-Explorer-Site2; in its work\eaexplorer.env set EAX_HTTPS_PORT=8443, EAX_HTTP_PORT=8081, EAX_MTLS_PORT=9444; write 'eaexplorer-site2' into its work\compose-project; start it (.\eax.cmd up --wait-all).

**Should happen:** https://localhost:8443 opens a second EA Explorer; both run at once.

## 02-05

**Do:** Site 2: System Admin › Running › Site pairings › Make a key. Copy it.

**Should happen:** The key is shown once.

## 02-06

**Do:** Site 1: Site pairings › Pair with a site: address https://host.docker.internal:8443 (the containers reach Site 2 through the host), the key, Content sync, the model 'Protea Claims (test)' only.

**Should happen:** Site 1 shows the pairing waiting for Site 2.

## 02-07

**Do:** Site 2: open the pairing waiting; check where it comes from; Accept; commit by hand.

**Should happen:** Paired on both sites.

## 02-08

**Do:** Site 1: Sync now.

**Should happen:** A batch is sent and answered; Site 2 lists it to commit.

## 02-09

**Do:** Site 2: look at what arrived, then commit it.

**Should happen:** Site 2 has the model 'Protea Claims (test)' with 32 entities and 34 relationships.

## 02-10

**Do:** Site 1: add an application 'Test Sync App' to the model and commit; Sync now.

**Should happen:** Only the change goes; after Site 2 commits it has Test Sync App.

## 02-11

**Do:** Site 1: set it to send by itself every 5 minutes; make another change; wait.

**Should happen:** It arrives without Sync now.

## 02-12

**Do:** Stop Site 2 for a while; make a change on Site 1; start Site 2.

**Should happen:** The batches queue on Site 1 and are sent in order when Site 2 is back; no gap.

## 02-13

**Do:** Remove the content pairing on both. Pair again as DR sync (the entire site).

**Should happen:** Site 2 says it is a DR copy and is read only: editing anything there is refused.

## 02-14

**Do:** Site 1: add a person in Keycloak and give them a role; Sync now.

**Should happen:** The person and role are on Site 2 (no password: they use Forgot password or the directory).

## 02-15

**Do:** Site 2: the DR pairing › Stop and take over.

**Should happen:** Site 2 is no longer read only; the pairing has stopped.

## 02-16

**Do:** Fail back: pair the other way (Site 2 sends to Site 1) with DR sync, then switch back.

**Should happen:** Site 1 gets Site 2's changes.

## 02-17

**Do:** Clean up: on Site 2 .\eax.cmd down; delete C:\EA-Explorer-Site2.

**Should happen:** Only Site 1 is left.
