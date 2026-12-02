---
title: Create a model
summary: A new model: blank on a metamodel, a copy of another, a child that merges back, or started from a library model.
group: Models
roles: model-admin, industry-modeller
---

## Why do this

There are several ways to start a model: blank, from the library, as a child, as a separate copy, from a workbook, or by splitting one. Which is right depends on whether you want to start fresh, reuse a reference, or keep a link to an original. See [[models]].

A model's life has stages: started, worked on, copied or split, handed over, locked or frozen at key moments, archived when done. Each stage has its wizard, and each asks before it changes anything.

**In TOGAF terms:** The Architecture Landscape in the Architecture Repository: the models at strategic, segment, capability and transition levels. See [[ea-explorer-and-togaf]].

**The goal:** You start a model the right way for its purpose.

> **Before you start** You need the Model Creator role to make a model from nothing, or Model Admin on the model you copy.

## The ways to do it

1. Open **Model Admin › Wizards**, then choose:
   - **New model**: blank, on the metamodel you choose (ArchiMate 4, TOGAF 10, an industry's, or your own).
   - **Copy a model from the library**: start from a reference or template model.
   - **Copy with the parent-child link**: a child; its work merges back, and the parent's metamodel changes flow down.
   - **Copy without the link**: a separate copy, with or without the data.
2. Give it a name and say who looks after it. Every wizard asks before it changes anything.
3. Open the new model and give people their roles on its **People** tab.

## Check it worked

The model is listed on Model Admin › Models and in Model hierarchy, under its parent if it has one.

## If something goes wrong

- **The wrong metamodel was chosen**: a new model is quicker than changing it; delete the empty one.
- **A separate copy was made where a child was wanted**: it cannot be linked afterwards; make a child and move the work.

## An example

The claims team at Protea Insurance needs a place to work on next year's target without touching the live
model. A Model Admin uses **Copy with the parent-child link** on Protea Insurance and names it *Protea Claims 2027
target*. The team gets Architect on its People tab. When the target is agreed, it is sent for merge into the parent.

## Each task, one page

1. [Make a blank model](../how-do-i/make-a-blank-model.md)
2. [Copy a model from the library](../how-do-i/copy-a-model-from-the-library.md)
3. [Make a child model](../how-do-i/make-a-child-model.md)
4. [Make a separate copy of a model](../how-do-i/make-a-separate-copy.md)
5. [Make a model from a metamodel workbook](../how-do-i/make-a-model-from-a-metamodel-workbook.md)
6. [Split part of a model into a new model](../how-do-i/split-part-of-a-model.md)
7. [Give people roles on a model](../how-do-i/give-people-roles-on-a-model.md)

## Related

- [Give people roles on a model](../how-do-i/give-people-roles-on-a-model.md)
- [Build a metamodel in Excel](../how-do-i/build-a-metamodel-in-excel.md)
