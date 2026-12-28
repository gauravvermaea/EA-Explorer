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
`template`, `powerpoint`, `example_views` or `model` (a
model package, the .zip Download a model makes, installed as a reference model in the library, D1119). A file marked not for AI use or automated processing is refused (D547).

## Adding or changing a pack

1. Put the pack's folder here, with its `pack.json` (no sizes or SHA-256 needed: the tool writes them).
2. Raise `version` when anything in an existing pack changes.
3. Run `python tools/industry_packs_index.py`: it writes each file's size and SHA-256 into `pack.json` and the list of
   packs into `index.json`.
4. Commit and push. Installations see it the next time an admin checks for packs.

`sample-dummy-industry-pack` is a stand-in for testing: three small files, no real content.

The other starter packs (D1270), each the same four files (the read me, the book, the worked example's workbook and
its reference model): `manufacturing-starter-pack` (Kestrel Industrial Group), `mining-and-resources-starter-pack`
(Thabazibo Mining Group), `retail-starter-pack` (Halverson Stores Group), `telecommunications-starter-pack` (Northwind
Telecom) and `oil-gas-and-liquid-fuels-starter-pack` (Soutrivier Fuels Group). Each model is named "<Industry> reference
model (<Company>)", never the name of a built-in industry model. A pack file's path holds no comma.

Four more (D1299), the same four files each: `logistics-starter-pack` (Sandkruin Logistics Group), `public-sector-starter-pack`
(Nolwandle Metropolitan Municipality), `healthcare-starter-pack` (Ravensmere Health Network) and
`pharmaceuticals-starter-pack` (Calderon Therapeutics). All the starter packs are brought up to date from the owner's
folder with `python tools/industry_packs_books.py`.

`finance-starter-pack` (D1316), the same four files: the finance function (the CFO's office) of a South African company,
cross-industry, its worked example Mispelhoek Industrial Holdings.

`hr-starter-pack` (D1326), the same four files: the people function (HR) of a South African company, cross-industry,
its worked example Soetdoring Group.

`electricity-starter-pack` is the Electricity starter pack (D1265): the read me, the book, the worked example's
workbook (Alstroom Energy) and the Electricity reference model. A pack's reference model is made from its
`<Industry>_TOGAF_Metamodel.xlsx` with `python tools/industry_pack_model.py` (see docs/industry-packs.md).
