# EA Explorer 16.5.0

Release of 5 December 2026: **testing everything**. The owner tested the whole product with the full test (a clean
restart, the dev check, the self-test, the site mirror, every safe eax command, OCR, backup and restore, the DR drill,
the release and upgrade tests) on 3, 4 and 5 Dec 2026, and what it found is put right. Accepted by the owner on
5 Dec 2026.

## What is new

- **Fully loaded**: the start-up status now says when EA Explorer is up but still working through its background
  work (documents being read by OCR), and only says it is ready once that is done. `eax up --wait-all` and the full
  test wait for it, however long it takes, so the tests start on a system that is fully loaded.
- **Wizards say when their list could not be read**: the model and project pickers of every wizard say "The models
  could not be read" (or projects) with the reason, and "Reading…" while they load, instead of an empty list.
- **DR-01 Dependencies of an entity**: choose a model first, then one of its entities (the first of each is chosen
  when it opens), so the report always opens with something to show.

## Put right

- **EA Explorer Lite**: its session token is always checked with Lite's own key; the GitHub routes refuse on an
  installation that is not Lite; a long list is always split into files of 100 rows; Lite's settings carry every
  setting the setup asks for.
- **Documents**: EA Explorer's own document type is made before OCR is switched off, so switching it off no longer
  fails on a fresh installation.
- **The tests themselves**: every model and project wizard is checked to offer the run's model or project, each as a
  journey of its own; a report whose page does not open is tried once more in a new page; the deploy scripts keep
  their Linux line endings; the security scan's accepted findings and the API scenarios' dates no longer change from
  day to day.

## Good to know

- Three API checks of the self-test got no answer in the full test of 5 Dec 2026 (`GET /api/v1/admin/mounts/{mid}`,
  its `/search`, and `GET /api/v1/documentation`); they are left as they are for now.
- SonarQube did not start in the full tests; the code scan is not part of this release's results.
- Lite's own documentation (How do I pages and the help, R27.12) is still to come.
- **Release 17 follows**: the videos.

## Before you update

- A full EA Explorer upgrades from 16.0.0, backed up first (`eax upgrade`, the deploy page's Upgrade tile).
- EA Explorer Lite: download the install file again from the deploy page's EA Explorer Lite tile.

## Decisions

D1096 to D1101 (docs/decisions.md).
