# EA Explorer 14.10.1: what the full tests found, put right

Accepted on 2 Dec 2026 (the owner: "Lets accept this release and publish it"). 14.10.0 brought EA Explorer to AWS and
Azure; this release is the testing that followed it: every screen, workflow and API call tested end to end, and what
those tests found put right (D998 to D1058). It upgrades in place from 14.10.0 (`eax upgrade`); migrations 0131 and
0132 run with it (the self-test's new suites, and the version).

## What you will notice

- **Plain error messages, where you are looking** (D1007, D1008): a refusal says what to do, at the top of the form with
  a red pointer to the field; every error message of the screens and the API is tested.
- **Every greyed button says why** (D1009), and every form points at what it still needs.
- **Send for approval says it was sent** on a project's Sign-off tab (D1049).
- **OCR is a setting in the config file** (`EAX_DOCUMENTS_OCR`), read before the industry packs load, and shown in the
  header's start-up list (D1035); switched on, its progress shows at once (D1047).
- **Site pairing, easier to try** (D1000 to D1003): `eax sync-demo` shows a pairing working, pairing with
  https://localhost works, a pairing opens and its key copies with a word to say so, and a DR sync also carries each
  person's uncommitted changes, as their own.
- **System admin › Tools › Setup is the deploy page** (D1028), with its Setup guides.
- **Application backups and restores** (D1032, D1033): one part's database error no longer stops a backup, and a change
  to an entity added before it is no clash on restore.

## Testing (for the people who run EA Explorer)

- **`eax test full` tests the site first** (site mirror, every safe eax command, OCR), then what stops, copies or installs
  it (backups and restores, the backup cases, the DR drill, the release and upgrade tests) (D1041, D1057); its summary
  has a line a step (failed of total, % passed, start, end and time) and a card for each part (D1042, D1043, D1045). A
  step that only ran out of time is a warning, not a failure (D1040).
- **The story** (D1026): one connected story through the screens, six people taking turns, from setting up the team to
  an approved architecture vision; part of the full test, with its own tab (System admin › Self-test › Story).
- **API scenarios** (D1019, D1022): each screen's and workflow's API calls in order, positive and negative, each read back
  field by field.
- **The OCR suite** (`eax test ocr`, D1044), a journey for every pop-up (D1010), the organisation's calendar and its
  published link (D1023, D1024), `eax clean-restart-full-test` (D1013).
- **No test runs by itself** (D1017): scheduled tests and the tests after an install are off until someone turns them
  on. SonarQube stops once its scan is done (D1011).

## Known

- The backup cases' fix (D1058: a scheduled backup is waited for until it is written) and tonight's clean full test
  were not yet run when the release was accepted; what they find is fixed in 14.10.x.
- One question open: whether Add a document waits by itself while a project's repository is still being built (D1048).
- AWS and Azure: as in 14.10.0, not yet run by the project in a real account (try it in an account of its own first).

## Decisions

D998 to D1058; D1061 (this release).
