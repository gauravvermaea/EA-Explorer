---
title: Roll back a commit
summary: Undo a whole commit, as a new commit that puts things back.
group: Working with content
roles: model-admin, user
screen: #/metamodel/{m}/changes/history
---

## Why do this

When a commit was wrong (a bad load, a mistaken bulk change), rolling it back undoes all of it as a new commit, so the history shows both what happened and that it was undone. See [[versions-tags-and-merging]].

Content work is the everyday heart of architecture: recording what exists and what should, and how it all connects. EA Explorer checks it against the metamodel as you go and keeps it as your change until it is reviewed.

**In TOGAF terms:** Phases B, C and D: recording the building blocks and relationships of the baseline and target architectures. See [[ea-explorer-and-togaf]].

**The goal:** A whole commit is undone.

> **Before you start** You need the Committer role or higher.

## Steps

1. Open the model's **History**.
2. Open the commit; **Changed since this commit** shows what came after.
3. **Roll back**; confirm.

## On this screen

**Models**: Every model you can see, and each model's page with its content, views, quality, reports and metamodel. Pick a model from the list or the Model box in the top bar. On a model, the tabs are grouped (Content, Views, Quality, Reports, Metamodel, Manage); ▦ beside your name changes how tabs are shown. Right-click an entity row for Open, Edit, History, Add to a view and more.

- **History** (a tab): What changed over time. Pick an entry to see before and after.
- **History** (a pop-up): What changed over time. Pick an entry for before and after.
- **History** (a field): Your last 50 queries in this browser; choose one to put it back in the box.
- **Changed since this commit** (a pop-up): What changed in the model after this commit. Read the list; open an entity to see it.
- **Roll back** (a pop-up): Put back the backup taken before the update: code, databases, files and settings as they were. Work done since the update is lost; the current state is backed up first; confirm to roll back.
- **Roll back** (a button): Roll back to an earlier version.

