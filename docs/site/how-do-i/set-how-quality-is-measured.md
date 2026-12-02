---
title: Set how data quality is measured
summary: The weights, rules and stale period behind a model's quality score.
group: Data quality
roles: model-admin
screen: #/metamodel/{m}/quality
---

## Why do this

Different models need different things: owners matter everywhere, costs only in some. Setting the weights and the stale period makes the score meaningful for this model. See [[data-quality]].

Quality is not a one-off clean-up but a habit: rules catch problems as they are saved, the score shows the trend, and owners fix what is theirs. A model people trust is one they keep using.

**In TOGAF terms:** Supports every ADM phase: the content framework is only useful if its building blocks are complete and correct. See [[ea-explorer-and-togaf]].

**The goal:** The quality score reflects what matters for this model.

> **Before you start** You need the Model Admin role on the model.

## Steps

1. Open the model's **Quality**, **Data quality** settings.
2. Set the weights, rules and the stale period.
3. **Save**.

## On this screen

**Models**: Every model you can see, and each model's page with its content, views, quality, reports and metamodel. Pick a model from the list or the Model box in the top bar. On a model, the tabs are grouped (Content, Views, Quality, Reports, Metamodel, Manage); ▦ beside your name changes how tabs are shown. Right-click an entity row for Open, Edit, History, Add to a view and more.

- **Quality** (a tab): Data quality: score, completeness, rules passed, freshness, orphans and duplicates, drilling down to entities. Open any tile to see the entities behind it; Duplicates finds and merges likely duplicates.
- **Data quality** (a tab): Data quality: score, completeness, rules passed, freshness, orphans and duplicates, drilling down to entities. Open any tile to see the entities behind it; Duplicates finds and merges likely duplicates.
- **Data quality** (a pop-up): How data quality is measured for this model. Weights, rules and the stale period; Save.

**For example:** Completeness 82%: open it to see what is missing.

