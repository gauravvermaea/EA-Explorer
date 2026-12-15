# 12 Workflows

The workflows the browser suite does not do end to end yet (Release 19.5, D1200; owner, 15 Dec 2026, 11:28 and 11:34: on the manual test page, all in 19.5): a child model merged back, changes flowing down with a clash, two people changing the same entity, a gap analysis, a document's versions, and governance with several people. Each step names the How do I page whose steps it follows. You need a second person (two browsers, or a normal and an InPrivate window). Folder 12-workflows: the test model.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 12-01

**Do:** Set up: Model Admin › New model 'Protea Claims (12 workflows)', ArchiMate 4 metamodel. Open it › Import and export › Upload 12-workflows\protea-claims-model.zip; accept the upload and commit it with the note 'test data'.

**Test data:** 12-workflows\protea-claims-model.zip

**Should happen:** The preview shows 32 entities (7 applications, 3 nodes, 4 capabilities, 4 processes, 3 roles, 4 data objects, 6 work packages, 1 plateau) and 34 relationships, no problem rows; after the commit the model holds them and its change log has the commit.

## 12-02

**Do:** Set up: Project Admin › Start a blank project 'Protea (12 workflows)' (How do I: Start a blank project); add the model 'Protea Claims (12 workflows)' to it (Add models to a project). In Keycloak add a second person 'tester-two' with the Architect role on 'Protea Claims (12 workflows)' (Add a person in Keycloak; Give people roles on a model).

**Should happen:** The project opens with the model; tester-two can sign in and open 'Protea Claims (12 workflows)'.

## 12-03

**Do:** Model Admin › Wizards on 'Protea Claims (12 workflows)' › Copy with the parent-child link: name 'Protea Claims (12 child)'; Make a copy now (How do I: Make a child model).

**Should happen:** 'Protea Claims (12 child)' holds the same 32 entities; Model Admin › Model hierarchy shows it under 'Protea Claims (12 workflows)'.

## 12-04

**Do:** In 'Protea Claims (12 child)': add an Application Component 'Claims Portal W12' and commit it with the note 'child change' (Add an entity; Commit your changes).

**Should happen:** The commit is in the child's change log; the parent has no Claims Portal W12.

## 12-05

**Do:** Model Admin › Wizards › Send for merge into the parent, pick 'Protea Claims (12 child)'; read the preview, add a note; Send (How do I: Send a child for merge).

**Should happen:** The preview lists Claims Portal W12 as new; the request is in Architecture Work › Merge requests.

## 12-06

**Do:** Architecture Work › Merge requests: open the request; accept Claims Portal W12 with a reason; Merge (How do I: Review a merge request).

**Should happen:** The parent is tagged first; 'Protea Claims (12 workflows)' now has Claims Portal W12; the request shows merged with who and when.

## 12-07

**Do:** A clash flowing down: in 'Protea Claims (12 workflows)' change ClaimCentre's description to 'parent text' and commit; in 'Protea Claims (12 child)' change ClaimCentre's description to 'child text' and commit. Then Model Admin › Wizards › Propagate changes from the parent, pick 'Protea Claims (12 child)' (How do I: Take changes from the parent).

**Should happen:** ClaimCentre is shown as changed in both; you are asked which wins. Choose the parent's: the child's ClaimCentre then reads 'parent text'; nothing else in the child changed.

## 12-08

**Do:** In 'Protea Claims (12 workflows)' add an Application Component 'Fraud Engine W12' and commit; Model Admin › Wizards › Propagate to a child, pick 'Protea Claims (12 child)' and the new entity; as the child's admin accept it (How do I: Push changes to a child).

**Should happen:** 'Protea Claims (12 child)' has Fraud Engine W12; its change log says where it came from.

## 12-09

**Do:** Two people, the same change: you and tester-two open CRM in 'Protea Claims (12 workflows)' at the same time; you change its description to 'mine' and commit; tester-two changes it to 'theirs' and commits (How do I: Resolve a clash when committing).

**Should happen:** tester-two's Commit shows the clash on CRM's description; choosing yours or theirs and Commit with these choices saves one value; the change log shows both commits, in order, with who.

## 12-10

**Do:** Architecture Work › Compare models › Gap analysis: baseline the tag the merge made on 'Protea Claims (12 workflows)', target 'Protea Claims (12 child)'; give each gap a resolution; Save (How do I: Run a gap analysis between models).

**Should happen:** The gaps include Claims Portal W12 and Fraud Engine W12 and the changed ClaimCentre; the saved analysis opens again with your resolutions.

## 12-11

**Do:** In 'Protea (12 workflows)': add a document from a template (Add a document from a template); open it, Check out (it downloads); change the file; Check in with the new file and 'second version' (Check a document out; Check a document in).

**Should happen:** Version 2 is current; nobody else could check it in while you had it out.

## 12-12

**Do:** Open the document › Versions: download version 1; Make it the latest version (How do I: See earlier versions of a document).

**Should happen:** Version 1's content is now the latest (as version 3); versions 1 and 2 are still listed.

## 12-13

**Do:** Governance with two people: in 'Protea (12 workflows)' › Governance › Log a decision 'Use Azure Blob for claim documents', send it for approval (Log a governance record). Then as a Super Admin acting as the board (or tester-two if given the board role): Repository & Content Framework › Architecture board › open it › Accept (Accept a record as the board).

**Should happen:** The record shows accepted, by whom and when; the project's governance log and the board both show it; the person who logged it is notified.

## 12-14

**Do:** Clean up: Model Admin › 'Protea Claims (12 child)' › Delete... (type its name; a package of it is saved first); Model Admin › 'Protea Claims (12 workflows)' › Delete... (type its name; a package of it is saved first); the project 'Protea (12 workflows)' › About › Back up and restore › Move to the archive; in Keycloak delete tester-two.

**Should happen:** No '(12 ...)' model or project is left; tester-two is gone; Model Admin and Projects are as you noted in 00 Setup.
