---
title: What enterprise architecture is for
summary: Why an organisation keeps a picture of itself, and what EA Explorer adds to that.
group: The practice
roles: user, executive, model-admin, project-admin, industry-modeller, system-admin, developer
---

## The short version

An organisation is a web of things that depend on each other: the capabilities it needs, the processes that deliver
them, the people and teams who run them, the applications and data they use, the technology underneath, and the
suppliers, rules and money around all of it. Enterprise architecture is the discipline of keeping a reliable picture
of that web, so that decisions about change are made with the whole in view rather than one part at a time.

Without it, the same questions are answered again and again from scratch: what does this system support, who uses it,
what breaks if we switch it off, what will the new strategy actually change? With it, those answers are already
there, kept up to date, and can be trusted because everyone works from the same picture.

## What the picture is made of

The picture is a set of **models**: each model holds **entities** (a capability, an application, a process, a
person's role) and the **relationships** between them (this application serves that process). What kinds of entity
and relationship a model may hold is set by its **metamodel**: see [[metamodels]] and [[models]].

From the models come **views**: diagrams, catalogues, matrices and heat maps that answer one question for one
audience. See [[views-and-reports]].

## How the picture changes

The picture changes in two ways. Day to day, architects keep it current: a new application goes live, a team
reorganises. And through **architecture projects**, which take a deliberate route from how things are to how they
should be, following the TOGAF Architecture Development Method: see [[the-adm]] and [[kinds-of-projects]].

## Where EA Explorer fits

EA Explorer is the repository where all of this lives: the models and their metamodels, the views and reports, the
projects with their deliverables and sign-offs, the principles and standards, and the history of every change. It is
open source and you run it yourself, so the picture of your organisation stays with you. Your own AI assistant can
read and work on it too: see [[ai-in-ea-explorer]].

## An example

Protea Insurance's board asks what it would take to retire its ageing policy administration system. Without
an architecture, the answer takes a month of interviews. With one, an architect opens the system's page: the
capabilities it supports, the processes and people that use it, the data it holds and where else that data lives, the
servers it runs on, the contract that ends next year. The impact view shows what else would break. The first honest
answer is ready the same afternoon, and the project that follows starts from it.

## Read next

- [[the-adm]]
- [[metamodels]]
- [[architecture-repository]]
