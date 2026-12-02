---
title: Allow a relationship between two types
summary: Which types may be related, and how.
group: Metamodels
roles: model-admin, industry-modeller
screen: #/metamodel/{m}/rels
---

## Why do this

The metamodel says which relationships are meaningful between which types. Allowing a new one lets people record a dependency the organisation cares about, while keeping out connections that would only add noise. See [[metamodels]].

A metamodel change ripples: into what people may record, what reports read, what rules check and what integrations send. That is why it goes through drafts and review, and why each version is kept and can be compared.

**In TOGAF terms:** The content framework and content metamodel: what building blocks and relationships the architecture may hold. See [[ea-explorer-and-togaf]].

**The goal:** Two types may now be related in a new way.

> **Before you start** You need the Model Admin role on the model.

## Steps

1. Open the model, **Metamodel › Relationships**.
2. **New**: the from type, the kind (composition, serving, flow…) and the to type.
3. Add relationship attributes if needed; **Save**.

## On this screen

**Models**: Every model you can see, and each model's page with its content, views, quality, reports and metamodel. Pick a model from the list or the Model box in the top bar. On a model, the tabs are grouped (Content, Views, Quality, Reports, Metamodel, Manage); ▦ beside your name changes how tabs are shown. Right-click an entity row for Open, Edit, History, Add to a view and more.

- **Metamodel** (a tab): The model's metamodel: entity types, attributes and allowed relationships. Model Admins change it through a draft: changes are reviewed before they apply.
- **Relationships** (a tab): The selected entity's relationships in the model, grouped by type and direction; those already on the drawing are marked. Click one to put the related entity on the drawing with its line.

**For example:** Add the attribute 'Hosting' to Application Component.

