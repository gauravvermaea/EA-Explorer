---
title: Freeze a model
summary: Make a model read only for good; it can still be copied, compared and reported on.
group: Models
roles: model-admin
screen: #/model-admin/wizards?wizard=freeze
---

## Why do this

Some models must stay exactly as they were: an approved baseline, a record submitted to a regulator, the state at an acquisition. Freezing makes the model read only for good, while it can still be copied, compared and reported on.

A model's life has stages: started, worked on, copied or split, handed over, locked or frozen at key moments, archived when done. Each stage has its wizard, and each asks before it changes anything.

**In TOGAF terms:** The Architecture Landscape in the Architecture Repository: the models at strategic, segment, capability and transition levels. See [[ea-explorer-and-togaf]].

**The goal:** A model can never change again, and everyone can trust that.

> **Before you start** You need the Model Admin role on the model. Only a Super Admin can unfreeze it.

## Steps

1. Open **Model Admin › Wizards** on the model and choose **Freeze**.
2. Read what it means and confirm.

## On this screen

**Model admin**: Every model wizard and admin task for one model: copy, merge, freeze, split, extend, people, tags, backups. Wizards: pick the job; each wizard explains itself and asks before changing anything. Changes: merges, merge requests, push down and change documents. Admin: metamodel, people, tags, backups and the family of the model.

- **Wizards** (a tab): Guided jobs: each explains what it does and asks before changing anything. Pick a wizard card; follow its steps.

## Related

- [Tag a model](tag-a-model.md)
