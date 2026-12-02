---
title: Set a relationship's attributes
summary: Values on the relationship itself, such as a protocol or a port.
group: Working with content
roles: user
screen: #/search?q=Claims%20Platform
---

## Why do this

Some facts belong to a relationship, not to either end: the protocol of an interface, the share of a process an application supports. Relationship attributes hold them. See [[metamodels]].

Content work is the everyday heart of architecture: recording what exists and what should, and how it all connects. EA Explorer checks it against the metamodel as you go and keeps it as your change until it is reviewed.

**In TOGAF terms:** Phases B, C and D: recording the building blocks and relationships of the baseline and target architectures. See [[ea-explorer-and-togaf]].

**The goal:** A relationship carries its own details.

> **Before you start** You need a role on the model that may change content (Architect or higher).

## Steps

1. Open the relationship (from either entity).
2. **Relationship attributes**: type or pick each value as key : value; a * marks a required one.
3. **Save**. Leave a value empty to clear it.

## On this screen

**Search**: Find anything: entities in every model you can read, by name, ID, description, tag or value. Type at least two letters; narrow by model or type; open a result to go to it.

- **Relations** (a tab): The entity's relationships. Add a relationship; open the related entity.
- **Relationship attributes** (a pop-up): A relationship's name and its attribute values, as key:value rows. Which attributes it has comes from the metamodel: those of its relationship type (on every allowed relationship of that type) and those of its allowed relationship (source type, relationship type and target type). Type or pick each value; a * marks a required one. Leave a value empty to clear it. Save. In a model with commits it is your change until it is committed. Values that no longer belong (its ends changed type) are kept and listed as findings, never deleted.

**For example:** Primary Data Centre Cluster Association Disaster Recovery Cluster: Connection protocol: SFTP, Port: 22.

