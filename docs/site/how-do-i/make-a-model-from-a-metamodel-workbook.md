---
title: Make a model from a metamodel workbook
summary: A new model whose metamodel comes from a workbook.
group: Metamodels
roles: industry-modeller, model-admin
screen: #/model-admin/wizards?wizard=new
---

## Why do this

Once a metamodel is designed in a workbook, EA Explorer checks it and builds a model on it, ready for content. See [[metamodels]].

A metamodel change ripples: into what people may record, what reports read, what rules check and what integrations send. That is why it goes through drafts and review, and why each version is kept and can be compared.

**In TOGAF terms:** The content framework and content metamodel: what building blocks and relationships the architecture may hold. See [[ea-explorer-and-togaf]].

**The goal:** A model is built from the metamodel you designed in Excel.

> **Before you start** You need the Model Creator role.

## Steps

1. Download the empty metamodel workbook; fill in the types, attributes and allowed relationships.
2. **New model**, **A model from a metamodel workbook**: choose the file.
3. Read the checks; **Create the model**.

## On this screen

**Model admin**: Every model wizard and admin task for one model: copy, merge, freeze, split, extend, people, tags, backups. Wizards: pick the job; each wizard explains itself and asks before changing anything. Changes: merges, merge requests, push down and change documents. Admin: metamodel, people, tags, backups and the family of the model.

- **New model** (a pop-up): Create a model. Name it and choose what it starts from; Create the model.
- **A model from a metamodel workbook** (a pop-up): Make a new model from a metamodel workbook (entity types, attributes, allowed relationships). Download the empty template or a model's metamodel; fill it in Excel; upload it. Choose blank or added to an existing model (it only adds, never takes away); check the preview; Make the model.

**For example:** Upload 'Reinsurance programme.xlsx' on ArchiMate 4.

## Related

- [Build a metamodel in Excel](build-a-metamodel-in-excel.md)
