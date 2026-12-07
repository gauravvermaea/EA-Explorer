# EA Explorer 17.0.1

Release of 7 December 2026: **industry packs from GitHub bring their models**. Made on 7 Dec 2026; accepted after the owner's testing round.

## What is new

- **An industry pack's model goes in the library** when the pack is installed from GitHub (Model library, Industry
  packs from GitHub, Install): the pack carries the package EA Explorer's Download a model makes, and installing it
  does what Model Admin > Wizards > Upload a model does, with nothing to download or upload by hand. The model is a
  locked reference model at the pack's version, under its root metamodel when this installation has it, else with a
  root of its own. Installing a newer version of the pack adds the model's new version beside the old one (models built
  on the old keep working); removing the pack withdraws its models from the library, never deletes them.
- Every model package is read and its metamodel checked before anything of the pack is kept.
- The sample dummy industry pack (1.1.0) now carries a small model, "Sample dummy industry model", to try it.
- The full test installs the sample pack from EA Explorer's own repository and removes it again (API scenarios
  AS-111 and AS-112): it needs the server to reach GitHub.

## Before you update

- A full EA Explorer upgrades from 17.0.0, backed up first (`eax upgrade`, the deploy page's Upgrade tile).
- EA Explorer Lite: download the install file again from the deploy page's EA Explorer Lite tile.

## Decisions

D1119 (docs/decisions.md).
