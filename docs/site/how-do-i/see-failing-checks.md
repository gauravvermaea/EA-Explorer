---
title: See the checks a model fails
summary: Every rule an entity breaks, to fix them.
group: Data quality
roles: user, model-admin
screen: #/metamodel/{m}/checks
---

## Why do this

Failing checks lists every rule an entity breaks, so you can fix them in order. Errors block commits, so fixing them first unblocks people's work. See [[data-quality]].

Quality is not a one-off clean-up but a habit: rules catch problems as they are saved, the score shows the trend, and owners fix what is theirs. A model people trust is one they keep using.

**In TOGAF terms:** Supports every ADM phase: the content framework is only useful if its building blocks are complete and correct. See [[ea-explorer-and-togaf]].

**The goal:** You see which entities break which rules.

## Steps

1. Open the model, **Quality › Failing checks**.
2. Open an entity to fix it.
3. Errors block commits; warnings do not.

## On this screen

**Models**: Every model you can see, and each model's page with its content, views, quality, reports and metamodel. Pick a model from the list or the Model box in the top bar. On a model, the tabs are grouped (Content, Views, Quality, Reports, Metamodel, Manage); ▦ beside your name changes how tabs are shown. Right-click an entity row for Open, Edit, History, Add to a view and more.

- **Quality** (a tab): Data quality: score, completeness, rules passed, freshness, orphans and duplicates, drilling down to entities. Open any tile to see the entities behind it; Duplicates finds and merges likely duplicates.
- **Failing checks** (a tab): Entities that fail the model's checks: required values missing, wrong values, broken rules. Open an entity to fix it; Recalculate after fixing.

**For example:** Completeness 82%: open it to see what is missing.

