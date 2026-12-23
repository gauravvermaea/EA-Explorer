# EA Explorer 19.6.0

Release of 23 December 2026: **architecture trade-offs, models in XML, the security fixes and the EA capability
project's questions**. Made on 23 Dec 2026, published before its full test (owner, 22 Dec 2026): what that test finds
is fixed in the next release.

## What is new

- **Architecture trade-offs** (D1263): a Trade-offs tab in each project's Architecture group. Each trade-off has its
  question, weighted criteria, options with their pros and cons scored against each criterion, links to the project's
  vision, principles, requirements, asks and key questions, the option or options selected (each taken for some
  criteria), why, and what the selection meets, partly meets and does not meet. Sent for sign-off through the
  Governance log as an architecture decision record, with the project's signers and quorum; downloaded as a document.
- **Models in XML** (Release 19.8, D1255): download and upload a model as XML on the model screens and through the
  API: EA Explorer XML (everything a package holds), an ArchiMate 4 exchange format (a draft until The Open Group
  publishes the official one), or a format your organisation adds (a Model Admin gives an XSD and two XSLTs). Every XML
  file is checked against its XSD, with no DTDs, entities, files or network reached.
- **The security fixes** (Release 19.9, D1264): every SQL statement in the code reviewed and listed with why it is
  safe, and an injection test of the API in the full test; three more web security headers on the front door
  (Permissions-Policy, Cross-Origin-Opener-Policy, Cross-Origin-Resource-Policy); a check that the application's own
  database login cannot drop or change tables; XML read safely everywhere; every outside call with a time limit; errors
  no longer passed over silently.
- **The EA capability project** (D1262): the Establish EA capability kind of project suggests its key questions (what
  the EA capability supports, which capabilities it covers, the kind of team, how success is measured), and the
  project's home warns while they are not accepted.
- **Sample projects at each stage** (D1251): five laptop sample projects, from just started to closed, each run to
  its stage by its Project Manager.
- **Put right** from the full tests of 19 and 20 Dec 2026 (D1248 to D1250, D1252 to D1254, D1257 to D1261): the
  upgrade test keeps an installation's reports when a step fails, goes on when only a smoke test fails, says which
  upgrade it is testing and no longer goes back from a DR pack; the updater on older releases with switched-off
  services; a test that dies leaves nothing running in the way.
- **TOGAF and ArchiMate books, and other reference material** (D1269): the Reference library uploads your licensed
  TOGAF books (Standards/TOGAF), ArchiMate books (Standards/ArchiMate), your guides and any other reference material,
  each as a zip or a whole folder, its folders kept and every file searchable. The books stay in your installation,
  tagged Licensed copy and kept from AI unless your licence allows it. A big folder is sent in parts by itself.
- **Report screens proven on known data** (D1267): 25 more API scenarios (AS-148 to AS-172) check the KPIs, the tree,
  the views, the heat map, the value stream map, the roadmap and the designer's preview; the heat map no longer colours
  a cleared value.
- **The EA capability sample** (D1268) holds its twelve suggested key questions in their different states, and the
  Release 20 demos are written as stories (in the owner's video tooling, not in the product).
- **Industry packs from GitHub**: the Electricity starter pack (D1265) is offered by Check for packs, with its book,
  workbook and reference model; it needs no release.

## Before you update

- A full EA Explorer upgrades from 19.5.0, backed up first (`eax upgrade`, the deploy page's Upgrade tile). The
  database gains the trade-offs' tables (0153), the XML formats' table (0154) and the EA capability questions (0152),
  besides the version.
- The API image now includes lxml (for the XML formats): the upgrade pulls the new images.
- EA Explorer Lite: download it again from this release's page or the deploy page's EA Explorer Lite tile.

## Decisions

D1248 to D1269 (docs/decisions.md).
