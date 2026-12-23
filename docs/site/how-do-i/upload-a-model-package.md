---
title: Upload a model package
summary: A package from this or another installation, placed where you choose.
group: Models
roles: model-admin
screen: #/model-admin/wizards?wizard=upload
---

## Why do this

A model package from this or another installation can be uploaded as a new model or over the one it came from. It is how models move between sites.

A model's life has stages: started, worked on, copied or split, handed over, locked or frozen at key moments, archived when done. Each stage has its wizard, and each asks before it changes anything.

**In TOGAF terms:** The Architecture Landscape in the Architecture Repository: the models at strategic, segment, capability and transition levels. See [[ea-explorer-and-togaf]].

**The goal:** A model from a package is here.

> **Before you start** You need the Model Creator or Library Admin role.

## Steps

1. Open **Model Admin › Wizards** and choose **Upload a model**.
2. Choose the file: a zip, an Excel workbook or an XML file (EA Explorer XML, ArchiMate 4 exchange, or a format your
   organisation added; EA Explorer knows which by its namespace). Or take it from git.
3. As a new model, or over the model it came from; **Upload**.

## On this screen

**Model admin**: Every model wizard and admin task for one model: copy, merge, freeze, split, extend, people, tags, backups. Wizards: pick the job; each wizard explains itself and asks before changing anything. Changes: merges, merge requests, push down and change documents. Admin: metamodel, people, tags, backups and the family of the model.

- **Wizards** (a tab): Guided jobs: each explains what it does and asks before changing anything. Pick a wizard card; follow its steps.
- **Upload a model** (a pop-up): Upload a model file (from a model backup). Choose the file; as a new model or over itself; Upload.
- **Upload** (a field): Choose files to put into this folder of the container.

