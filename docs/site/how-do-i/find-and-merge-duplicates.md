---
title: Find and merge duplicates
summary: Entities that are the same thing under close names, found and merged into one, their relationships moved to it.
group: Data quality
roles: model-admin, user
screen: #/metamodel/{m}/duplicates
---

## Why do this

Duplicates creep in when several people and systems add data: "CRM", "CRM System", "Customer Relationship Mgmt". They split relationships between copies, so impact analysis misses dependencies. Finding and merging them keeps the model whole, and the old IDs still find the kept entity. See [[data-quality]].

Quality is not a one-off clean-up but a habit: rules catch problems as they are saved, the score shows the trend, and owners fix what is theirs. A model people trust is one they keep using.

**In TOGAF terms:** Supports every ADM phase: the content framework is only useful if its building blocks are complete and correct. See [[ea-explorer-and-togaf]].

**The goal:** Each real thing is recorded once.

> **Before you start** You need a role that may change the model.

## Steps

1. Open the model, **Quality › Duplicates**.
2. Choose an entity type (type a few letters to find it) and how close the names must be. Tick attributes to match on
   as well, for example Vendor and Version.
3. **Find duplicates**. Download the result with **Excel**, or open a group with **Compare and merge**.
4. Choose the entity kept and each field's value; relationships move to it, and its old IDs still find it.
5. Commit, as any change.

## On this screen

**Models**: Every model you can see, and each model's page with its content, views, quality, reports and metamodel. Pick a model from the list or the Model box in the top bar. On a model, the tabs are grouped (Content, Views, Quality, Reports, Metamodel, Manage); ▦ beside your name changes how tabs are shown. Right-click an entity row for Open, Edit, History, Add to a view and more.

- **Quality** (a tab): Data quality: score, completeness, rules passed, freshness, orphans and duplicates, drilling down to entities. Open any tile to see the entities behind it; Duplicates finds and merges likely duplicates.
- **Duplicates** (a tab): Likely duplicates in the model: entities of one type with the same or close names, or the same values in attributes you choose. Choose an entity type (type a few letters to find it) and how close the names must be. Tick attributes to match on as well, for example Vendor and Version. Press Find duplicates. Nothing found says so, with what was searched. Download the result with Excel, or open a group with Compare and merge.
- **Find duplicates** (a button): Look for likely duplicates.
- **Compare and merge** (a button): Compare side by side, then merge.

**For example:** Completeness 82%: open it to see what is missing.

## Related

- [Check and improve data quality](../guides/improve-data-quality.md)
