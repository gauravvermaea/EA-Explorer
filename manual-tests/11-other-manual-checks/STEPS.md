# 11 Other manual checks

What the automated tests cannot check: people, phones, other apps and how things look. Folder 11-other-manual-checks: the test model and a PDF with a word to search for.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 11-01

**Do:** Set up: Model Admin › New model 'Protea Claims (11 checks)', ArchiMate 4 metamodel. Open it › Import and export › Upload 11-other-manual-checks\protea-claims-model.zip; accept the upload and commit it with the note 'test data'.

**Test data:** 11-other-manual-checks\protea-claims-model.zip

**Should happen:** The preview shows 32 entities (7 applications, 3 nodes, 4 capabilities, 4 processes, 3 roles, 4 data objects, 6 work packages, 1 plateau) and 34 relationships, no problem rows; after the commit the model holds them and its change log has the commit.

## 11-02

**Do:** R9.7 Set up the authenticator again from the user list (docs/manual-tests.md): admin asks, the person is signed out, scans a new QR code, the old phone's code is refused.

**Test data:** A phone with an authenticator app

**Should happen:** As docs/manual-tests.md lists, with the audit entry security.mfa_reset.

## 11-03

**Do:** Break-glass sign-in while Keycloak is stopped (docker stop the keycloak container).

**Should happen:** The break-glass account signs in; normal sign-in says sign-in is down; start Keycloak again.

## 11-04

**Do:** IP allow lists: System Admin › Security › allow only another address for sign-in; try from this computer; then remove it.

**Should happen:** Refused with the reason; allowed again after.

## 11-05

**Do:** Mail: note the SMTP settings (System Admin), set up SMTP and send a request to another person.

**Test data:** A mailbox you can read

**Should happen:** The mail arrives with a working link.

## 11-06

**Do:** Read 'Protea Claims (11 checks)' in Power BI Desktop or Excel through OData (Import and export › OData address).

**Test data:** Power BI Desktop or Excel

**Should happen:** The entity sets load: 32 entities and 34 relationships.

## 11-07

**Do:** Documents (Mayan): upload 11-other-manual-checks\protea-claims-handbook.pdf to the model's documents; search for the word KESTREL.

**Test data:** 11-other-manual-checks\protea-claims-handbook.pdf

**Should happen:** Found by its text; opens in Documents.

## 11-08

**Do:** Reports (Superset): open three standard reports and one dashboard for an audience.

**Should happen:** Each opens with the test model's data, signed in once.

## 11-09

**Do:** Drawn views: in 'Protea Claims (11 checks)' make a view 'Claims landscape' of the applications, open it in draw.io, move a box, save, open the version history.

**Should happen:** Saved; the earlier version can be opened.

## 11-10

**Do:** Branding: System Admin › Branding: note the organisation's theme; each of the four themes and your own CSS; My look › Standard look.

**Should happen:** Readable in each; the standard look always works.

## 11-11

**Do:** Print a How do I page and a printed guide to PDF.

**Should happen:** The print layout: no menus, pictures kept, page breaks sensible.

## 11-12

**Do:** The maintenance page: .\eax maintenance on, open the app, then off.

**Should happen:** The maintenance page shows; the API answers 503 with JSON; back after off.

## 11-13

**Do:** eax trust on Windows, then open https://localhost in Edge and Chrome.

**Should happen:** No certificate warning.

## 11-14

**Do:** Jenkins: .\eax jenkins up, sign in, run the 'status' pipeline, then .\eax test jenkins.

**Should happen:** The pipeline runs and its log shows eax status; the probe of every pipeline passes.

## 11-15

**Do:** Documents (dms) after a clean restart: docker ps a few minutes after .\eax up.

**Should happen:** dms is up and has not restarted (it waits for Keycloak to be healthy now).

## 11-16

**Do:** Monte Carlo pictures on the light and dark themes.

**Should happen:** The S-curve, histogram and driver bars are in colour and readable on both.

## 11-17

**Do:** The Self-test page on a narrow window (half the screen).

**Should happen:** Usable: nothing cut off.

## 11-18

**Do:** System admin › Self-test › Manual tests: pick an area, record Pass with a note on a step, then Fail on the same step.

**Should happen:** Both saved; the step shows the newest with '2 results'; the counts at the top change.

## 11-19

**Do:** Manual tests › Download the steps (Excel), and Download the pack (zip).

**Should happen:** The workbook has this site's results filled in; the zip holds every area's test data, the prompts and that workbook.

## 11-20

**Do:** Model Admin › New model: a name, ArchiMate 4, pick an icon other than the first, Create (the 422 bug of 29 Nov 2026; delete the model after).

**Should happen:** The model is made and opens with the icon picked; no 422 UNPROCESSABLE ENTITY.

## 11-21

**Do:** Plain error messages (D1007): Model Admin › New model, leave Name empty and Start from unchosen, Create.

**Should happen:** On top of the pop-up, in red: 'Before it can be created: give it a name; choose the model to start from.'; Name and Start from are marked red with what to do; typing a name takes Name's mark away. Cancel.

## 11-22

**Do:** New model from scratch: Model Admin › New model 'Model (11) from scratch', Start from ArchiMate 4, Create.

**Should happen:** It opens; no entities; its metamodel is ArchiMate 4's.

## 11-23

**Do:** New model from the library: Model Admin › New model 'Model (11) from the library', Start from a library model (for example the insurance reference), With the data, Create.

**Should happen:** It opens (or shows the copy in the background, then opens) with the library model's entities.

## 11-24

**Do:** New model derived: Model Admin › New model 'Model (11) derived', Start from 'Protea Claims (11 checks)', Child model, Create.

**Should happen:** It opens with the 32 entities and names 'Protea Claims (11 checks)' as its parent (it merges back).

## 11-25

**Do:** New projects, each way its own model is made: Projects › + New project › Blank project; on Models › + New model… make it (a) Create empty from ArchiMate 4, (b) Copy from the library, (c) Derive and keep the parent-child link from 'Protea Claims (11 checks)'; go through the steps and Create the project. Three projects: 'Project (11) from scratch', 'Project (11) from the library', 'Project (11) derived'.

**Should happen:** Each is made in the background and opens; its Models tab shows its own model, made the way chosen (the derived one as a child of 'Protea Claims (11 checks)').

## 11-26

**Do:** A save the server refuses, in plain words: Model Admin › New model with the name 'Protea Claims (11 checks)' (taken), Start from ArchiMate 4, Create.

**Should happen:** Refused with words that say why (the name is taken), on top of the pop-up in red; never only a status such as '409 CONFLICT' or '422 UNPROCESSABLE ENTITY'. Cancel: nothing was made.

## 11-27

**Do:** A greyed button says why: System Admin › Site pairings › Pair with a site..., leave everything empty.

**Should happen:** Under the Pair button, in words: 'Give the pairing a name first.'; after a name: 'Paste the pairing key made on the other site first.' (not only when the mouse rests on it). Cancel.

## 11-28

**Do:** A refused save on a full page: Projects › + New project › Blank project, go to the last step with the name of a project that exists (for example 'Project (11) from scratch'), Create the project.

**Should happen:** On top of the page, in red: the project exists already; it can be closed with ✕ and goes when another page opens. Nothing was made.

## 11-29

**Do:** Virus scanning off (D1236): Projects › 'Project (11) from scratch' › Other views and documents, and its Documents tab. Note whether System Admin › Services › Virus scan is on or off (off is the default).

**Should happen:** While it is off: above the files, in words, 'Virus scanning is switched off: uploaded files are not checked for viruses', with where to switch it on; no file shows the shield.

## 11-30

**Do:** Virus scanning on (D1236): System Admin › Services › Virus scan › switch it on; wait until its container shows running (its first start downloads its signatures: a few minutes). Projects › 'Project (11) from scratch' › Other views and documents › ⬆ Upload files: a small text file of your own; then upload a text file holding only the EICAR test text (copy it from eicar.org: harmless, every virus scanner reports it). Open (download) the first file.

**Test data:** A small text file; a text file with the EICAR test text

**Should happen:** The warning is gone. Your file is kept and its row shows '🛡 Scanned by ClamAV' (the tip names ClamAV's version and when); it opens as the file you uploaded. The EICAR file is refused in words naming the virus (Eicar), and nothing of it is kept; System Admin › Audit shows security.virus_found. Afterwards delete your file and switch Virus scan back to what you noted.

## 11-31

**Do:** TOGAF and ArchiMate books, and other reference material, as a folder (D1269): make a folder on your computer named 'Books (11)' holding two small PDFs or text files, one of them in a sub-folder 'Part 1'. Reference library › ⬆ ArchiMate books › a folder › choose 'Books (11)', Into the folder: 'Books (11) ArchiMate', leave the AI box unticked › Upload. Then ⬆ Other reference material › a zip › a zip of the same folder, Into the folder: 'Books (11) other' › Upload. Search the library for a word inside one of the files.

**Test data:** A folder of two small files, one in a sub-folder; a zip of it

**Should happen:** The folder upload says '2 added' and the files are under Books (11) ArchiMate, one of them in Part 1 (the folder's own name is not repeated); each is tagged ArchiMate book and Licensed copy and its description ends NOT FOR AI USE OR AUTOMATED PROCESSING. The zip's files are under Books (11) other, tagged Reference material and not Licensed copy. The search finds the file by the word inside it. Uploading the same folder again says '2 unchanged'. Afterwards delete the four entries and the two folders.

## 11-32

**Do:** Clean up: Documents › the handbook PDF › to the trash, then empty it; the project 'Project (11) from scratch' › About › Back up and restore › Move to the archive; the project 'Project (11) from the library' › About › Back up and restore › Move to the archive; the project 'Project (11) derived' › About › Back up and restore › Move to the archive; Model Admin › 'Model (11) derived' › Delete... (type its name; a package of it is saved first); Model Admin › 'Model (11) from scratch' › Delete... (type its name; a package of it is saved first); Model Admin › 'Model (11) from the library' › Delete... (type its name; a package of it is saved first); Model Admin › 'Protea Claims (11 checks)' › Delete... (type its name; a package of it is saved first) (its view goes with it; each project's own model goes with its project's archive, or delete it the same way); SMTP and the organisation's theme back to what you noted; remove your own CSS; .\eax jenkins down if Jenkins was not running before; check Keycloak and maintenance are back (step 3, step 12); delete the printed PDFs and the downloaded workbook and zip. Keep the manual test results: they are the record.

**Should happen:** None of this area's model, document, settings or files is left; the manual test results stay.
