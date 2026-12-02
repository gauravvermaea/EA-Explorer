---
title: Add an entity type
summary: A new kind of element in a model's metamodel.
group: Metamodels
roles: model-admin, industry-modeller
screen: #/metamodel/{m}/types
---

## Why do this

An entity type is a kind of thing the model records: a capability, an application, a contract. A new type is needed when the organisation wants to answer questions about something the metamodel has no place for. Like any metamodel change it is reviewed before it applies. See [[metamodels]].

A metamodel change ripples: into what people may record, what reports read, what rules check and what integrations send. That is why it goes through drafts and review, and why each version is kept and can be compared.

**In TOGAF terms:** The content framework and content metamodel: what building blocks and relationships the architecture may hold. See [[ea-explorer-and-togaf]].

**The goal:** The metamodel can hold a new kind of thing.

> **Before you start** You need the Model Admin role on the model.

## Steps

1. Open the model, **Metamodel › Types**.
2. **New**: name, description, domain and icon.
3. Add its attributes; **Save**. It is a draft until accepted.

## On this screen

**Models**: Every model you can see, and each model's page with its content, views, quality, reports and metamodel. Pick a model from the list or the Model box in the top bar. On a model, the tabs are grouped (Content, Views, Quality, Reports, Metamodel, Manage); ▦ beside your name changes how tabs are shown. Right-click an entity row for Open, Edit, History, Add to a view and more.

- **Metamodel** (a tab): The model's metamodel: entity types, attributes and allowed relationships. Model Admins change it through a draft: changes are reviewed before they apply.

**For example:** Add the attribute 'Hosting' to Application Component.

