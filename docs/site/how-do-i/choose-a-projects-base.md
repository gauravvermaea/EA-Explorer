---
title: Choose a project's base
summary: The base project it derives from, and taking or skipping what the base offers.
group: Projects
roles: project-admin
screen: #/projects/{p}/base
---

## Why do this

The base is what the project derives from: the Organisation base, another base or a library project. A base's principles and standards bind the projects below it, and its steps and charter are where a project starts. When the base changes, what is new or changed is offered to the project to take or skip, so projects keep up without being overwritten.

A project carries one pass of the ADM from vision to sign-off. Each task here is one of the steps along that route, and the project keeps them together so the whole story can be read later.

**In TOGAF terms:** The Architecture Capability and its framework, tailored once and inherited by each project. See [[ea-explorer-and-togaf]].

**The goal:** The project derives from the right base and has what the base holds.

> **Before you start** You need the Project Admin or Lead Architect role; changing the base itself is a Super Admin's.

## Steps

1. Open the project, **Plan › Base**: the chain of bases above the project.
2. Under **Offered from** the base, **Take** or **Skip** each new or changed principle, standard and step (mandatory ones cannot be skipped), or **Take everything**.
3. To derive from another base, a Super Admin chooses it in **Derive from**; **Change (Super Admin)**.

The models the project works on, and the tag a model is taken at, are on its **Models** tab. See [[add-models-to-a-project]].

## On this screen

**Projects**: Architecture projects: each runs one ADM cycle or a piece of architecture work with its models, people, deliverables and sign-off. Open a project; its tabs are grouped as Overview, Plan, Business, Architecture, Governance and Documents. + New project starts the guided wizard.

- **Base** (a tab): What the project derives from: the chain of bases, and what the base offers to take or skip.

**For example:** The Organisation base adds a mandatory security standard: it is offered to every project below it, to take.
