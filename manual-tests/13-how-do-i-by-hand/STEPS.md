# 13 How do I by hand

The How do I pages no automated test can do unattended (19.6, D1210; owner, 16 Dec 2026, 09:46: "anything that has to be done manually or needs a person or cant be done unattened, remove them from batch and add them to manual test"): a second person in Keycloak, sign-off by other people, a command on the machine that shows a password, the reporting tool, a database login, a file written into a folder on the machine, and workbooks filled in Excel. Each step names the How do I page it follows. You need a second person (two browsers, or a normal and an InPrivate window) and a phone with an authenticator app. Folder 13-how-do-i-by-hand: the test model.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 13-01

**Do:** Set up: Model Admin › New model 'Protea Claims (13 by hand)', ArchiMate 4 metamodel. Open it › Import and export › Upload 13-how-do-i-by-hand\protea-claims-model.zip; accept the upload and commit it with the note 'test data'.

**Test data:** 13-how-do-i-by-hand\protea-claims-model.zip

**Should happen:** The preview shows 32 entities (7 applications, 3 nodes, 4 capabilities, 4 processes, 3 roles, 4 data objects, 6 work packages, 1 plateau) and 34 relationships, no problem rows; after the commit the model holds them and its change log has the commit.

## 13-02

**Do:** Set up: Project Admin › Start a blank project 'Protea (13 by hand)' with the model 'Protea Claims (13 by hand)'. In Keycloak (System Admin › Users and roles › Keycloak) add a person 'tester-three' with a temporary password (How do I: Add a person in Keycloak).

**Should happen:** The project opens with the model; tester-three appears in System Admin › Users and roles.

## 13-03

**Do:** In Keycloak open tester-three › Role mapping › Assign role: user (How do I: Give someone a role on the installation). tester-three signs in, in the second browser.

**Should happen:** tester-three is asked for a new password, then sees the start page; System Admin › Users and roles shows the role, from Keycloak.

## 13-04

**Do:** Model 'Protea Claims (13 by hand)' › People: search tester-three; Make Architect; then Remove all, then Make Architect again (How do I: Give people roles on a model).

**Should happen:** tester-three can change content in the model after a refresh; with the role taken away the model's content is read only for them.

## 13-05

**Do:** Project 'Protea (13 by hand)' › ✎ Edit › People and sign-off: give tester-three access as Architect, and make tester-three a sign-off person for phase A; Save the changes (How do I: Give people roles on a project).

**Should happen:** tester-three sees the project; phase A lists tester-three as its sign-off person.

## 13-06

**Do:** Model Admin › Wizards › Hand over, on 'Protea Claims (13 by hand)': tester-three in as a Model Admin, keep yourself; Confirm. Then hand it back: tester-three out (How do I: Hand a model over).

**Should happen:** The model's People tab shows tester-three as Model Admin, then not; the model always keeps at least one Model Admin; the change log has both.

## 13-07

**Do:** In Keycloak make a group 'ea-13' and put tester-three in it. System Admin › Users and roles › Map a Keycloak role: the group 'ea-13' gives Report Viewer; Save (How do I: Map a Keycloak role). tester-three signs out and in again. Then remove the mapping.

**Should happen:** After signing in again tester-three has Report Viewer (from the group); after the mapping is removed and another sign-in, not.

## 13-08

**Do:** Sign-off: project 'Protea (13 by hand)' › Phases › A › ⬆ Add a document 'Vision (13)' as a Deliverable with any small file; Send for approval; in the pop-up copy the link (How do I: Send someone a sign-off link). Give the link to tester-three.

**Should happen:** The pop-up says the signers are told and shows the link; tester-three's notifications list the request.

## 13-09

**Do:** As tester-three: open the link (signing in first); read the document; Approve, with a comment (How do I: Approve or reject a deliverable).

**Should happen:** The request shows approved by tester-three, with the comment; the document's state is approved.

## 13-10

**Do:** Add a second document 'Vision (13) v2' to phase A, Send for approval; then as yourself on Sign-off › Record a decision with evidence…: signer tester-three, Approved, a comment, the evidence file (any PDF or email file); Record it (How do I: Record a sign-off decision).

**Should happen:** The decision shows 'recorded by' you with the evidence's name; the evidence opens.

## 13-11

**Do:** Model Admin › Wizards › Collect data from people, on 'Protea Claims (13 by hand)': Application Component, its description, from tester-three, due next week; Send (How do I: Collect data from people). As tester-three: open the request, download the workbook, fill two descriptions, upload it.

**Should happen:** Your review lists tester-three's two changes as a commit request; committing them puts the descriptions in the model.

## 13-12

**Do:** On the machine: sign in as tester-three with a wrong password six times, so Keycloak locks the account; then run .\eax access unlock tester-three (How do I: Unlock an administrator).

**Should happen:** Before: tester-three is told the account is locked. After the command: tester-three signs in at once with the right password.

## 13-13

**Do:** On the machine: .\eax access reset-password tester-three (How do I: Reset an administrator's password). Read the temporary password on the screen only; give it to tester-three by hand.

**Should happen:** The password shows on the screen and in no log or file; tester-three signs in with it and must choose a new one.

## 13-14

**Do:** tester-three sets up an authenticator (the phone's app) at sign-in. Then on the machine: .\eax access mfa-off tester-three (How do I: Remove a lost authenticator).

**Should happen:** At the next sign-in tester-three is asked to set up an authenticator again; the old code is refused.

## 13-15

**Do:** System Admin › SQL: sign in with the read-only database login (.\eax logins shows it, on the screen only); pick the database 'ea'; SELECT name FROM core.models ORDER BY name; Run; Export CSV (How do I: Run a SQL query).

**Should happen:** The rows list the models, 'Protea Claims (13 by hand)' among them; the CSV downloads; a change statement is refused for the read-only login.

## 13-16

**Do:** Model 'Protea Claims (13 by hand)' › Reports › Reports: open a standard report, for example the application portfolio (How do I: Open a standard report); in the reporting tool filter it and click a chart (How do I: Read a dashboard).

**Should happen:** The reporting tool opens signed in, on this model's data; the filter and the click narrow what is shown.

## 13-17

**Do:** System Admin › Setup: pick a guide (for example a server install); Give your values: the server's name and folders; copy a command; download the guide (How do I: Follow a setup guide).

**Should happen:** Every command shows your values; the downloaded guide holds them.

## 13-18

**Do:** Model › Import and export › Download sheets: tick Application Component, Empty template; build and download (How do I: Fill in a delivery template). In Excel add two rows 'Folder app 13 A' and 'Folder app 13 B', keeping the columns and drop-downs as they are; save.

**Should happen:** The template has the columns and drop-downs but no rows; Excel keeps the drop-downs.

## 13-19

**Do:** Import and export › Deliveries › + Add a source 'Folder (13)'; on the machine copy the filled workbook into its folder (deliveries\<model>\folder-13\incoming, shown on its panel); Take dropped files (How do I: Drop a file in the import folder).

**Should happen:** The file becomes a delivery waiting for review with the two rows; accepting it adds them (or Decline, saying why).

## 13-20

**Do:** Model Admin › Wizards › Model from a metamodel workbook: download the empty template (How do I: Build a metamodel in Excel); fill Model, Domains (one), Types (two), Allowed relationships (one); upload it; read the checks; New model, blank, 'Model (13) from a workbook' (How do I: Make a model from a metamodel workbook).

**Should happen:** The checks list what it will make with no errors; the new model's metamodel has exactly the two types and the relationship.

## 13-21

**Do:** System Admin › Running › Alerts: add a check of your own: Key 'test-13', Kind An address answers (ms), Address https://localhost (or this site), Warning at 1, Critical at 100000; Add the check. Wait two minutes; open the alert; Acknowledge (How do I: Acknowledge an alert). Then Remove the check.

**Should happen:** The check goes to WARNING and alerts; acknowledged, it shows who and when; removed, it is gone from the list.

## 13-22

**Do:** Clean up: Model Admin › 'Model (13) from a workbook' › Delete... (type its name; a package of it is saved first); Model Admin › 'Protea Claims (13 by hand)' › Delete... (type its name; a package of it is saved first); the project 'Protea (13 by hand)' › About › Back up and restore › Move to the archive; in Keycloak delete tester-three and the group 'ea-13'; delete the downloaded and filled workbooks and the CSV.

**Should happen:** No '(13 ...)' model, project, person or group is left; Model Admin and Projects are as you noted in 00 Setup.
