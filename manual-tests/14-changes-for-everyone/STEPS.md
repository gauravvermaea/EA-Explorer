# 14 Changes for everyone

The How do I pages whose task changes the installation, or what every project or model starts from, for everyone: never done by an automated test (owner, 16 Dec 2026, 09:47: "Dont test the things that are going to change for everyone remove them from testing in automated manner. Put them also in manual test suite"; D1210). Do them on a test installation, or when nobody else is working, and note each setting before you change it: each step puts it back. Folder 14-changes-for-everyone: the test model.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 14-01

**Do:** Set up: Model Admin › New model 'Protea Claims (14 everyone)', ArchiMate 4 metamodel. Open it › Import and export › Upload 14-changes-for-everyone\protea-claims-model.zip; accept the upload and commit it with the note 'test data'.

**Test data:** 14-changes-for-everyone\protea-claims-model.zip

**Should happen:** The preview shows 32 entities (7 applications, 3 nodes, 4 capabilities, 4 processes, 3 roles, 4 data objects, 6 work packages, 1 plateau) and 34 relationships, no problem rows; after the commit the model holds them and its change log has the commit.

## 14-02

**Do:** Set up: note the branding, the application settings, the alert levels and who is told, the update channels, the persisted settings, the allowed addresses and the secrets schedule as they are now (a screenshot of each page will do). System Admin › Settings import and export › Export everything (keep the file).

**Should happen:** You have the file and the notes; nothing is changed yet.

## 14-03

**Do:** System Admin › Settings › Branding: upload a logo, pick a theme; Save (How do I: Set the logo and themes). Check the standard look link still gives the standard look. Put the logo and theme back as noted.

**Should happen:** Every page shows the logo and theme; the standard look still works; afterwards the branding is as it was.

## 14-04

**Do:** System Admin › Settings › Application settings: change one setting (for example the session timeout); Save (How do I: Set the application settings); then put it back.

**Should happen:** The new value applies (said on the page); afterwards it is as noted.

## 14-05

**Do:** System Admin › Running › Alerts: change a check's warning level and who is told; Save (How do I: Set up alerts). Silence the same check for 30 minutes (How do I: Silence a check during planned work). Put the levels back.

**Should happen:** The levels show changed; the check shows silenced until the time and alerts again after it; afterwards the levels are as noted.

## 14-06

**Do:** System Admin › Updates › Repository and channels: paste the public git link, tick rc as well as prod; Save (How do I: Choose where releases come from). Put the channels back.

**Should happen:** Check for updates lists the release candidates too; afterwards the channels are as noted.

## 14-07

**Do:** System Admin › Running › Optimisation: read each suggestion; apply one you agree with (How do I: Tune the installation). Note what it changed; undo it if it is not wanted.

**Should happen:** The suggestion is marked applied; the installation runs on; the measurement after shows the effect.

## 14-08

**Do:** System Admin › Running › Persist: read what is kept over a reset; untick one item; Save (How do I: Set what survives a reset). Tick it again.

**Should happen:** The page shows the item as not kept, then kept again.

## 14-09

**Do:** System Admin › Settings import and export › Import: choose the file exported at the start; read every difference; tick one; Import; then Undo (How do I: Import settings from a file).

**Should happen:** The differences are those you changed and put back (or none); the import keeps a safety copy; Undo puts it back.

## 14-10

**Do:** System Admin › Security › Allowed addresses: on the admin list add your own address with a name and why; Save (How do I: Set who may reach EA Explorer by address; Limit who can reach EA Explorer). From another machine or a phone open System Admin. Then empty the admin list again.

**Should happen:** Your machine still opens System Admin; the other one is refused at once, without a restart; with the list empty again both open it.

## 14-11

**Do:** System Admin › System settings: switch a service you can spare off (for example OCR, if on), then on again (How do I: Switch a service on or off).

**Should happen:** When a restart is needed you are asked first; the service shows off, then on and healthy.

## 14-12

**Do:** System Admin › Secrets › Schedule: one time, in an hour; Save (How do I: Rotate passwords and keys on a schedule); then take the schedule away before it runs.

**Should happen:** The schedule shows the time and the maintenance warning to come; afterwards no schedule.

## 14-13

**Do:** Take a backup first (Back up now). System Admin › Secrets: find the reporting tool's password; Rotate; confirm (How do I: Rotate one password or key).

**Should happen:** What uses it restarts; Reports opens and signs in afterwards; no password is shown or logged.

## 14-14

**Do:** System Admin › Secrets › Rotate all; read and accept the maintenance warning; restart when asked (on Windows: .\eax secrets rotate --all --restart) (How do I: Rotate every password and key).

**Should happen:** Everything comes back; every part signs in (eax status is all up); the break-glass sign-in and the MCP connector work with their new secrets.

## 14-15

**Do:** Project Admin › Principles: add a principle 'Principle (14)' with a statement, rationale and implications; Save (How do I: Look after the principles library). Take it out again.

**Should happen:** It is in the library and a project can add it; afterwards it is gone.

## 14-16

**Do:** Project Admin › Project content template library › Upload a template: any small file, for a deliverable of phase A (How do I: Upload your own document template). Then delete it.

**Should happen:** A project's Template library offers it for phase A; afterwards it is gone.

## 14-17

**Do:** Project Admin › Project templates › Change a project template: change one decision of a copy you make of a template, 'Template (14)'; Save (How do I: Change a project template). Then delete the copy.

**Should happen:** New projects from 'Template (14)' have the change; projects made before do not; afterwards it is gone.

## 14-18

**Do:** Set up a project to work with: Project Admin › Start a blank project 'Protea (14 everyone)' with the model 'Protea Claims (14 everyone)'. Project Admin › Wizards › Save a project as a template: the project, 'Template (14) saved' (How do I: Save a project as a template); then Project library › Make a project a library project: the project, 'Library (14)' (How do I: Make a library project); then no longer a library project, with a reason.

**Should happen:** The template is offered for new projects; the library project is listed in the project library, then not.

## 14-19

**Do:** Enterprise Repository › Reference library: A new page 'Reference (14)' with a short text; Save (How do I: Add to the enterprise reference library). Then delete it.

**Should happen:** Projects can link it; afterwards it is gone.

## 14-20

**Do:** Model Admin › Wizards › Promote to the library: 'Protea Claims (14 everyone)', library name 'Library model (14)', reference (How do I: Promote a model to the library). Request publishing, saying what changed (How do I: Ask for a library model to be published); as a Library Admin › Approve and publish › Publish (How do I: Approve and publish a library model). Then Withdraw from the library, with a reason (How do I: Withdraw a library model).

**Should happen:** The draft becomes a published library model others can start from; withdrawn, nobody can start a new model from it and models made from it keep working.

## 14-21

**Do:** Clean up: Model Admin › 'Library model (14)' › Delete... (type its name; a package of it is saved first); Model Admin › 'Protea Claims (14 everyone)' › Delete... (type its name; a package of it is saved first); the project 'Protea (14 everyone)' › About › Back up and restore › Move to the archive; delete 'Template (14) saved'; check every setting noted at the start is as it was (Settings import and export › Import of the starting file shows no differences); delete the exported file.

**Should happen:** No '(14 ...)' model, project, template or page is left and every setting is as it was before.
