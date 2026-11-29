# 11 Other manual checks

What the automated tests cannot check: people, phones, other apps and how things look.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 11-01

**Do:** R9.7 Set up the authenticator again from the user list (docs/manual-tests.md): admin asks, the person is signed out, scans a new QR code, the old phone's code is refused.

**Test data:** A phone with an authenticator app

**Should happen:** As docs/manual-tests.md lists, with the audit entry security.mfa_reset.

## 11-02

**Do:** Break-glass sign-in while Keycloak is stopped (docker stop the keycloak container).

**Should happen:** The break-glass account signs in; normal sign-in says sign-in is down; start Keycloak again.

## 11-03

**Do:** IP allow lists: System Admin › Security › allow only another address for sign-in; try from this computer; then remove it.

**Should happen:** Refused with the reason; allowed again after.

## 11-04

**Do:** Mail: set up SMTP (System Admin) and send a request to another person.

**Test data:** A mailbox you can read

**Should happen:** The mail arrives with a working link.

## 11-05

**Do:** Read a model in Power BI Desktop or Excel through OData (Import and export › OData address).

**Test data:** Power BI Desktop or Excel

**Should happen:** The entity sets load; the counts match the model.

## 11-06

**Do:** Documents (Mayan): upload a PDF to the model's documents; search for a word in it.

**Test data:** Any PDF

**Should happen:** Found by its text (OCR); opens in Documents.

## 11-07

**Do:** Reports (Superset): open three standard reports and one dashboard for an audience.

**Should happen:** Each opens with the test model's data, signed in once.

## 11-08

**Do:** Drawn views: open a view in draw.io, move a box, save, open the version history.

**Should happen:** Saved; the earlier version can be opened.

## 11-09

**Do:** Branding: System Admin › Branding: each of the four themes and your own CSS; My look › Standard look.

**Should happen:** Readable in each; the standard look always works.

## 11-10

**Do:** Print a How do I page and a printed guide to PDF.

**Should happen:** The print layout: no menus, pictures kept, page breaks sensible.

## 11-11

**Do:** The maintenance page: .\eax maintenance on, open the app, then off.

**Should happen:** The maintenance page shows; the API answers 503 with JSON; back after off.

## 11-12

**Do:** eax trust on Windows, then open https://localhost in Edge and Chrome.

**Should happen:** No certificate warning.

## 11-13

**Do:** Jenkins: .\eax jenkins up, sign in, run the 'status' pipeline, then .\eax test jenkins.

**Should happen:** The pipeline runs and its log shows eax status; the probe of every pipeline passes.

## 11-14

**Do:** Documents (dms) after a clean restart: docker ps a few minutes after .\eax up.

**Should happen:** dms is up and has not restarted (it waits for Keycloak to be healthy now).

## 11-15

**Do:** Monte Carlo pictures on the light and dark themes.

**Should happen:** The S-curve, histogram and driver bars are in colour and readable on both.

## 11-16

**Do:** The Self-test page on a narrow window (half the screen).

**Should happen:** Usable: nothing cut off.

## 11-17

**Do:** System admin › Self-test › Manual tests: pick an area, record Pass with a note on a step, then Fail on the same step.

**Should happen:** Both saved; the step shows the newest with '2 results'; the counts at the top change.

## 11-18

**Do:** Manual tests › Download the steps (Excel), and Download the pack (zip).

**Should happen:** The workbook has this site's results filled in; the zip holds the test data, the prompts and that workbook.
