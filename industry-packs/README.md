# Industry packs

More industry packs for EA Explorer, added without a new version of EA Explorer (D1118). An installation reads this
folder from GitHub when a Library Admin or Super Admin presses **Check for packs** (Model library, Industry packs from
GitHub), and installs the packs they choose: each file is checked against its size and SHA-256 before anything is kept.
Other organisations can keep packs in their own GitHub repositories the same way; admins add those as sources.

## A pack

One subfolder per pack, named by the pack's id (small letters, digits and hyphens), with:

| File | What it holds |
| --- | --- |
| `pack.json` | `id`, `name`, `industry`, `version` (three numbers: raise it for every change), `about`, `publisher`, `needs_ea_explorer` (the oldest EA Explorer it works with), and `files`: each with its `path` inside the pack, its `kind` and its `title` |
| the files | anywhere inside the pack's folder, as `files` lists them |

A file's `kind` is the library tile it shows on: `readme`, `book`, `workbook`, `metamodel`, `metamodel_template`,
`template`, `powerpoint` or `example_views`. A file marked not for AI use or automated processing is refused (D547).

## Adding or changing a pack

1. Put the pack's folder here, with its `pack.json` (no sizes or SHA-256 needed: the tool writes them).
2. Raise `version` when anything in an existing pack changes.
3. Run `python tools/industry_packs_index.py`: it writes each file's size and SHA-256 into `pack.json` and the list of
   packs into `index.json`.
4. Commit and push. Installations see it the next time an admin checks for packs.

`sample-dummy-industry-pack` is a stand-in for testing: three small files, no real content.
