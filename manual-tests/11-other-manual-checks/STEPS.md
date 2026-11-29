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

**Do:** Clean up: Documents › the handbook PDF › to the trash, then empty it; Model Admin › 'Protea Claims (11 checks)' › Delete... (type its name; a package of it is saved first) (its view goes with it); SMTP and the organisation's theme back to what you noted; remove your own CSS; .\eax jenkins down if Jenkins was not running before; check Keycloak and maintenance are back (step 3, step 12); delete the printed PDFs and the downloaded workbook and zip. Keep the manual test results: they are the record.

**Should happen:** None of this area's model, document, settings or files is left; the manual test results stay.
