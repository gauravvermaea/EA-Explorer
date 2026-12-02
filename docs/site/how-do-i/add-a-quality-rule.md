---
title: Add a data quality rule
summary: A rule for the model's data, no SQL needed.
group: Data quality
roles: model-admin
screen: #/metamodel/{m}/quality
---

## Why do this

A quality rule states what good data looks like for one type: an owner is required, a retirement date comes after the go-live date. Errors stop a commit until fixed; warnings let it through but count against the score. Rules turn the Model Admin's expectations into checks that run for everyone. See [[data-quality]].

Quality is not a one-off clean-up but a habit: rules catch problems as they are saved, the score shows the trend, and owners fix what is theirs. A model people trust is one they keep using.

**In TOGAF terms:** Supports every ADM phase: the content framework is only useful if its building blocks are complete and correct. See [[ea-explorer-and-togaf]].

**The goal:** Bad values are caught as they are saved, not months later.

> **Before you start** You need the Model Admin role on the model.

## Steps

1. Open the model's **Quality**.
2. **New quality rule**: pick the kind, the type and the condition.
3. Choose error (blocks commits) or warning; **Save**.

## On this screen

**Models**: Every model you can see, and each model's page with its content, views, quality, reports and metamodel. Pick a model from the list or the Model box in the top bar. On a model, the tabs are grouped (Content, Views, Quality, Reports, Metamodel, Manage); ▦ beside your name changes how tabs are shown. Right-click an entity row for Open, Edit, History, Add to a view and more.

- **Quality** (a tab): Data quality: score, completeness, rules passed, freshness, orphans and duplicates, drilling down to entities. Open any tile to see the entities behind it; Duplicates finds and merges likely duplicates.
- **New quality rule** (a pop-up): Add a data quality rule (no SQL needed). Pick the kind, the type and the condition; errors block commits, warnings do not.

**For example:** Completeness 82%: open it to see what is missing.

