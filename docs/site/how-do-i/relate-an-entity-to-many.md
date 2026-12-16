---
title: Relate an entity to several others at once
summary: Many relationships of one type in one go.
group: Working with content
roles: user
screen: #/search?q=Claims%20Platform
do: follow "Claims Platform"; tab "Relations"
---

## Why do this

When an entity connects to many others in the same way (an application serving ten processes), relating them in one go saves repeating the same steps.

Content work is the everyday heart of architecture: recording what exists and what should, and how it all connects. EA Explorer checks it against the metamodel as you go and keeps it as your change until it is reviewed.

**In TOGAF terms:** Phases B, C and D: recording the building blocks and relationships of the baseline and target architectures. See [[ea-explorer-and-togaf]].

**The goal:** Many relationships of one kind are added at once.

> **Before you start** You need a role on the model that may change content (Architect or higher).

## Steps

1. Open the entity, its **Relations** tab; **+ Relationship**.
2. Choose the relationship and the type at the other end; search for an entity by name or ID, click it and **Add**. The dialog stays open, listing what was added: choose the next one and **Add** again.
3. **Done** when you have them all; each is your change until committed.

## On this screen

**Search**: Find anything: entities in every model you can read, by name, ID, description, tag or value. Type at least two letters; narrow by model or type; open a result to go to it.

- **Relations** (a tab): The entity's relationships. Add a relationship; open the related entity.
- **+ Relationship** (a pop-up): Choose the relationship and the type at the other end, find an entity and Add; it stays open for the next one; Done.

**For example:** Claims Platform serves ten business processes, added one after another in one dialog.
