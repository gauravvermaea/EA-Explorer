# Industry packs (phase 39; D546 to D549)

Each industry reference model in the library has a **pack**: the owner's own files for that industry. People download
them from tiles on the library's **Pack** tab (Library › a reference model › Pack), also reached from a reference
model's page ("its industry pack").

| Tile | What |
|---|---|
| Read me first | What is in the pack and where to start |
| The book | The learner guide: a starter pack for enterprise architects in this industry |
| The workbook | Exercises and worked answers to go with the book |
| Metamodel Excel to study | The populated worked example the reference model was built from (`<Industry>_TOGAF_Metamodel.xlsx`) |
| Metamodel template | The same workbook, empty, to fill in for your own organisation |
| ArchiMate 4 views | The worked example's views, as PowerPoint |
| Excel templates | Comparison tool, maturity assessment, principles and standards, transcription forms, workshop capture |
| PowerPoints | Executive briefing, view templates, workshop pack, how-to-use decks |

Government, Logistics, Minerals and Mining and Telecommunications have only the metamodel Excel and the ArchiMate 4
views (D548): their packs show those two tiles. A tile with no file shows "Not loaded yet".

## Where the files are
- **In the repository**: `library/industry-packs/<Industry>/`, one folder per industry (Banking, Government, Healthcare,
  Insurance, Logistics, Manufacturing, Minerals_and_Mining, Pharmaceuticals, Retail, Telecommunications). The "complete
  set" zips are opened and each file kept once (by checksum). A file over 50 MB is kept as parts below 45 MB
  (`<name>.part01`, `.part02`...) with `<name>.parts.json` (name, parts, size, sha256), joined again when loaded: no Git
  LFS. These are the owner's own packs, committed at his request (the "never commit template files" rule is about the
  TOGAF templates).
- **In the API container**: mounted read-only at `/data/industry-packs` (docker-compose), not baked into the image.
- **In Documents (Mayan)**: a cabinet "EA Explorer industry packs" with a cabinet per industry, one document per file.
  `core.industry_pack_files` says which document holds which file, with its checksum.

## How they get into Documents
- **At every start** (a later step of the seed, every deployment): new or changed files only (by checksum; a changed
  file becomes a new version of its document). Unchanged files are skipped, so it is quick after the first start.
- If Documents is off or still starting, a job looks every 10 minutes and loads them once it answers.
- **By hand**: `eax packs load` (or `eax packs reload`) loads the shipped packs now; `eax packs load "<folder>"` loads
  another folder on this computer (copied into the api container first); `eax packs status` lists each pack. A Library
  Admin or Super Admin can also click **Load packs from the folder on the server** on the Pack tab.

## Bringing the owner's files into the repository
**Nothing to run by hand** (D584): every `eax up`, `run`, `restart`, `clean-restart` and `clean-run` copies what is
new or changed in the pack sources into `library/industry-packs` first (`eax packs auto`; quick when nothing changed;
nothing to do when no source folder is there), and EA Explorer loads them into Documents as it starts (the start-up
status shows "Industry packs loading n of N"). The sources: `eax packs source <folder...>` (kept in
`persist/settings.json`, so it survives resets), else `EAX_PACKS_SOURCE` in the config (several separated by `;`), else
the owner's folders in the home folder (`Enterprise_Architecture\Industry Specific Guidance`,
`Sample_Repo\Metamodels_And_Views_by_Industry`, `Sample_Repo\MetaModel_And_Views`).

`eax packs collect` (optional) does the copy now, ready to commit:

```
.\eax packs collect
.\eax packs collect "C:\Users\gaura\Enterprise_Architecture\Industry Specific Guidance" "C:\Users\gaura\Enterprise_Architecture\Sample_Repo\Metamodels_And_Views_by_Industry"
```

Without folders it reads `Enterprise_Architecture\Industry Specific Guidance`, `Sample_Repo\Metamodels_And_Views_by_Industry`
and `Sample_Repo\MetaModel_And_Views` in the home folder. It opens the zips, keeps each file once, leaves out (and lists)
any file marked not for AI use, splits files over 50 MB, and prints the total. Then commit `library/industry-packs`
and run `.\eax packs reload` (or restart).

## The rule on AI use (D547)
Every file is checked for "NOT FOR AI USE OR AUTOMATED PROCESSING" or an AI USE RESTRICTION clause (in the text of
Office files and PDFs) before it is copied and again before it is loaded; a marked file is never copied or loaded,
only listed.

## The reference models built from the packs
`tools/build_industry_models.py` (default folder: `library/industry-packs`) writes `services/api/eax/seed/industry_<code>.py`
from each `<Industry>_TOGAF_Metamodel.xlsx`; the seed loads any that is missing at start-up. Meridian Assurance's
workbook has its own layout and its own reader (D549).

## Packs from GitHub (D1118, D1119)
Since D1118 a new industry is a folder in `industry-packs/` and a push, with no release: `industry-packs/<id>/pack.json`, its `files/`, and `index.json` written by `python tools/industry_packs_index.py`. The packs there:

| Pack | Industry | What it holds |
|---|---|---|
| sample-dummy-industry-pack | Sample industry | Stand-in files and a small model, for testing |
| electricity-starter-pack | Electricity | Read me, the book, the worked example's workbook (Alstroom Energy) and the Electricity reference model (D1265) |
| manufacturing-starter-pack | Manufacturing | Read me, the book, the worked example's workbook (Kestrel Industrial Group) and its reference model, "Manufacturing reference model (Kestrel Industrial Group)" (D1270) |
| mining-and-resources-starter-pack | Mining and Resources | Read me, the book, the worked example's workbook (Thabazibo Mining Group) and its reference model, "Mining and Resources reference model (Thabazibo Mining Group)" (D1270) |
| retail-starter-pack | Retail | Read me, the book, the worked example's workbook (Halverson Stores Group) and its reference model, "Retail reference model (Halverson Stores Group)" (D1270) |
| telecommunications-starter-pack | Telecommunications | Read me, the book, the worked example's workbook (Northwind Telecom) and its reference model, "Telecommunications reference model (Northwind Telecom)" (D1270) |
| oil-gas-and-liquid-fuels-starter-pack | Oil, Gas and Liquid Fuels | Read me, the book, the worked example's workbook (Soutrivier Fuels Group) and its reference model, "Oil, Gas and Liquid Fuels reference model (Soutrivier Fuels Group)" (D1270) |
| logistics-starter-pack | Logistics | Read me, the book, the worked example's workbook (Sandkruin Logistics Group) and its reference model, "Logistics reference model (Sandkruin Logistics Group)" (D1299) |
| public-sector-starter-pack | Public Sector | Read me, the book, the worked example's workbook (Nolwandle Metropolitan Municipality) and its reference model, "Public Sector reference model (Nolwandle Metropolitan Municipality)" (D1299) |
| healthcare-starter-pack | Healthcare | Read me, the book, the worked example's workbook (Ravensmere Health Network) and its reference model, "Healthcare reference model (Ravensmere Health Network)" (D1299) |
| pharmaceuticals-starter-pack | Pharmaceuticals | Read me, the book, the worked example's workbook (Calderon Therapeutics) and its reference model, "Pharmaceuticals reference model (Calderon Therapeutics)" (D1299) |
| finance-starter-pack | Finance | The finance function (the CFO's office), cross-industry: read me, the book, the worked example's workbook (Mispelhoek Industrial Holdings) and its reference model, "Finance reference model (Mispelhoek Industrial Holdings)" (D1316) |
| hr-starter-pack | HR | The people function (HR), cross-industry: read me, the book, the worked example's workbook (Soetdoring Group) and its reference model, "HR reference model (Soetdoring Group)" (D1326) |

A pack's reference model is a model package (kind model). `tools/industry_pack_model.py` makes one from a pack's `<Industry>_TOGAF_Metamodel.xlsx`:

```
python tools/industry_pack_model.py Electricity_TOGAF_Metamodel.xlsx "industry-packs/electricity-starter-pack/files/Electricity reference model.zip" --industry Electricity --company "Alstroom Energy" --version 1.0.0
python tools/industry_packs_index.py
```

Raise the pack's version in pack.json and the model's `--version` together when its content changes: an installation then shows it as an update, and the new model version goes beside the old one.

All the starter packs at once, from the owner's folder (`Enterprise_Architecture\Industry Specific Guidance`), on the laptop (D1299): `python tools/industry_packs_books.py` copies every pack's book and workbook over what the pack has, raises the version of a pack whose book or workbook changed (1.0.0 to 1.0.1; a changed workbook makes its reference model again with that version), then writes the index. `work\update-industry-packs.ps1` runs it and pushes each changed file on its own: the files first, then each pack.json, index.json last.

## A pack of your own (D1273)
For an industry expert who keeps their own packs in their own Git (owner, 24 Dec 2026: "just ask them a folder location where a template will be setup and they can manage git themselves"). EA Explorer sets the folder up and checks it; the expert commits and pushes with their own client, to any host that serves raw files. No credential is ever given to EA Explorer.

```
.\eax packs start "D:\Packs\water" --name "Water utilities" --industry "Water" --company "Rivermoor Water"
.\eax packs build "D:\Packs\water"
```

`start` writes `.gitattributes` (every file byte for byte), `HOW-TO-MAKE-A-PACK.md` (the layout, the kinds, the rules, the steps), `README.md`, `index.json` and the pack's folder with its `pack.json` and `files/read-me-first.md`. It never overwrites a pack that is there. `build` writes each file's size and SHA-256 and `index.json`, then runs every check an installation makes (pack.json as installations accept it, no comma and nothing outside the pack, the size limits, nothing marked not for AI use, a model that is a model package and does not take a built-in reference model's name); `--check` only says. Push only when it says every pack is right. Both run `eax.pack_kit` in a short-lived setup container with the folder mounted, so the checks are the API's own. The reference model is made in EA Explorer itself (import the workbook or model it on the screens) and downloaded as a model package.
