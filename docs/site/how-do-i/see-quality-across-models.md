---
title: See data quality across every model
summary: Each model's quality score side by side.
group: Data quality
roles: system-admin, model-admin
screen: #/admin/quality
---

## Why do this

Seeing every model's score side by side shows where the repository is strong and where it needs attention, and which owners to support. See [[data-quality]].

Quality is not a one-off clean-up but a habit: rules catch problems as they are saved, the score shows the trend, and owners fix what is theirs. A model people trust is one they keep using.

**In TOGAF terms:** Supports every ADM phase: the content framework is only useful if its building blocks are complete and correct. See [[ea-explorer-and-togaf]].

**The goal:** You compare data quality across every model.

## Steps

1. Open **System Admin › Running › Data quality**.
2. Sort by score; open a model to fix it.

## On this screen

**System admin**: Running the installation: settings, users, health, containers, backups, restores, quality, machine access and operations. Choose a tab; most need the Super Admin or IT Admin role. Changes to settings are kept with who made them and when. Anything that restarts or restores asks you to confirm first.

- **Data quality** (a tab): Data quality: score, completeness, rules passed, freshness, orphans and duplicates, drilling down to entities. Open any tile to see the entities behind it; Duplicates finds and merges likely duplicates.
- **Data quality** (a pop-up): How data quality is measured for this model. Weights, rules and the stale period; Save.

**For example:** Completeness 82%: open it to see what is missing.

