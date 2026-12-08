---
title: Accept a delivery
summary: Take in what another system sent; it is committed as your load.
group: Bringing data in
roles: model-admin, user
screen: #/metamodel/{m}/import/deliveries
---

## Why do this

A delivery is a file another system sent: the application inventory, the server list, the HR teams. It waits until a person has looked at it, because automated data can be wrong in ways a machine does not notice: a renamed column, a test file sent by mistake, half the rows missing. Accepting it is your statement that it is right. See [[bringing-data-in-and-out]].

Every route in ends the same way: what arrives is shown as new, changed, kept and problem rows, and a person decides. That review is what lets you automate feeds without losing control of the model.

**In TOGAF terms:** Supports the content of phases B, C and D (baseline architectures), keeping the Architecture Landscape current from the systems that already know it. See [[ea-explorer-and-togaf]].

**The goal:** Data another system sent becomes part of the model, under your name.

> **Before you start** You need Committer, Model Sub Admin or Model Admin on the model.

## Steps

1. Open the model, **Import and export › Deliveries**, and the delivery.
2. Check the new, changed, kept and problem rows.
3. **Accept**.

## On this screen

**Models**: Every model you can see, and each model's page with its content, views, quality, reports and metamodel. Pick a model from the list or the Model box in the top bar. On a model, the tabs are grouped (Content, Views, Quality, Reports, Metamodel, Manage); ▦ beside your name changes how tabs are shown. Right-click an entity row for Open, Edit, History, Add to a view and more.

- **Import and export** (a tab): Loading and downloading content: Excel and CSV sheets, deliveries from other systems, and empty templates. Download a sheet, fill it, upload it: a preview shows new, changed and problem rows before it loads. Deliveries lists files sent by other systems for review.

**For example:** Load 30 applications from an Excel sheet.

