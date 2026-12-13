# EA Explorer 19.0.0

Release of 13 December 2026: **the Lab, EA Explorer to try in your browser**. Made on 13 Dec 2026.

## What is new

- **The Lab**: **Launch the Lab**, at the top right of the website and the deploy page, opens EA Explorer in a GitHub
  Codespace on your own GitHub account, with nothing to install: the Protea Insurance sample data, the screens, Reports
  and Documents, no sign-in and full admin rights. A page first says what it needs: a GitHub account, its free monthly
  Codespaces allowance, a first start of several minutes, no real data, and deleting the codespace when done (D1171).
- In the Lab, backups, restores, updates, certificate and password rotation, the self-test, Jenkins and SonarQube are
  shown greyed, *Not available in the Lab*, and refused if asked for (EAX-LAB-001); Documents keep their files without
  reading their text (OCR).
- Every tutorial says whether it works in the Lab (70 of the 80); a How do I page and a setup guide, *The Lab*, in the
  Install guide (03).
- `eax site links`: every link of the published website and deploy page checked, its report in work/tests (D1173).
- The tutorials' downloads always point to their newest files, and a lesson with no files links none (D1172).

## Before you update

- A full EA Explorer upgrades from 18.0.1, backed up first (`eax upgrade`, the deploy page's Upgrade tile). Nothing in
  the database changes but the version.
- EA Explorer Lite: download the install file again from the deploy page's EA Explorer Lite tile.

## Decisions

D1170 to D1173 (docs/decisions.md).
