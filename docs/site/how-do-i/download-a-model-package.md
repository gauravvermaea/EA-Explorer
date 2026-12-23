---
title: Download a model as a package
summary: One file of the whole model, to keep, move or put on git.
group: Models
roles: model-admin, developer
screen: #/model-admin/wizards?wizard=download
---

## Why do this

A model package holds everything of one model, with or without data, optionally with its history. It is how a model moves between installations or into git, and a simple way to keep a copy before major change.

A model's life has stages: started, worked on, copied or split, handed over, locked or frozen at key moments, archived when done. Each stage has its wizard, and each asks before it changes anything.

**In TOGAF terms:** The Architecture Landscape in the Architecture Repository: the models at strategic, segment, capability and transition levels. See [[ea-explorer-and-togaf]].

**The goal:** A whole model is in one file, to keep or move.

> **Before you start** You need a role on the model.

## Steps

1. Open **Model Admin › Wizards** on the model and choose **Download**.
2. Choose Excel, zip or **XML**, and without data, with data, or deep with its history (XML has no history). For XML
   choose its format: **EA Explorer XML** (everything a package holds), **ArchiMate 4 exchange (draft)** for other
   ArchiMate tools, or a format your organisation added. **The XML formats...** lists them, gives each one's XSD and
   XSLTs, and lets a Model Admin add one (an XSD and two XSLTs).
3. **Download**, or **Put it on git** (Excel and zip).

## On this screen

**Model admin**: Every model wizard and admin task for one model: copy, merge, freeze, split, extend, people, tags, backups. Wizards: pick the job; each wizard explains itself and asks before changing anything. Changes: merges, merge requests, push down and change documents. Admin: metamodel, people, tags, backups and the family of the model.

- **Wizards** (a tab): Guided jobs: each explains what it does and asks before changing anything. Pick a wizard card; follow its steps.

## Related

- [Upload a model package](upload-a-model-package.md)
