---
title: EA Explorer
summary: A free, open-source enterprise architecture repository you run yourself: models, views, reports, projects and AI, in one place.
---

EA Explorer keeps your organisation's architecture in one repository: the capabilities, value streams, processes,
applications, data and technology, how they relate, and how they change over time. People draw views and run reports
from it, architecture projects follow the TOGAF ADM with it, and your own AI assistant can read, analyse and change it
with your permissions.

It is free and open source (AGPL-3.0), with no charge per user, per object or per module, and it runs where you choose:
a laptop, one server, or a machine in your cloud.

## Managed service and hosting

Rather not run it yourself? EA Explorer can be installed on your own servers or in your own AWS or Azure account, or
hosted for you, and looked after: backups, disaster recovery, upgrades and monitoring.
**[Contact for Managed Service and Hosting options](https://www.linkedin.com/in/gaurav-verma-2b8b141b/)**

## Install it

The [deploy page](https://gauravvermaea.github.io/EA-Explorer-Deploy/) asks where and how you want EA Explorer (this machine or a remote server;
the operating system, mount points, the database; or AWS and Azure as native containers with its AWS and Azure tile) and writes a script for your case to download
and run. Its other tabs write the scripts to test an installation, back it up, test DR, make a DR pack, recover and
restore. Everything it uses is in the deploy repository, [EA-Explorer-Deploy](https://github.com/gauravvermaea/EA-Explorer-Deploy).
It shows the newest release and lets you pick one (14.8.0 or newer). An installation is upgraded one release at a time,
in place, with its data: the deploy page's Upgrade tile or `eax upgrade` (a DR check first, then the upgrade, then a test).

## Start with your role

Each page says what EA Explorer has for you, how it is put together, and the tasks you will do, with a How do I page
for each.

| You are | Start here |
|---|---|
| **System Admin**: you run the installation | [What EA Explorer has for System Admins](roles/system-admin.md) |
| **Model Admin**: you look after models and their metamodels | [What EA Explorer has for Model Admins](roles/model-admin.md) |
| **Project Admin**: you run architecture projects | [What EA Explorer has for Project Admins](roles/project-admin.md) |
| **A practising architect**: you find, change, draw and report on the architecture | [What EA Explorer has for practising architects](roles/user.md) |
| **An industry model maker**: you build reference models for an industry | [What EA Explorer has for industry model makers](roles/industry-modeller.md) |
| **A developer**: you bring data in and take it out | [What EA Explorer has for developers](roles/developer.md) |
| **An executive**: you sponsor and decide on architecture work | [What EA Explorer has for executives](roles/executive.md) |
| **A platform developer**: you change EA Explorer itself | [What EA Explorer has for platform developers](roles/platform-developer.md) |

## Understand the ideas

[Concepts](concepts/index.html) explain the thinking behind the work: what enterprise architecture is for, the
TOGAF ADM, metamodels and models, the kinds of project and their goals, governance, data quality, and how each part of
EA Explorer maps to the TOGAF Standard ([[ea-explorer-and-togaf]]). Every page links to the others, as in a wiki.

## Find a task

[How do I](how-do-i/index.html) lists every task, one page each, step by step. Each page prints cleanly or saves as a
PDF: press **Print or save as PDF** at the top of the page.

[Walkthroughs](guides/index.html) take a topic from start to end (making a model, restoring, merging a child model, a DR
site): how its tasks fit together, each task linked to its own How do I page.

[Tutorials](tutorials/index.html) teach EA Explorer by doing it, on the Protea Insurance sample data: a path for each
role, each tutorial a lesson to follow with its starting files to load from Excel and its answers.

## Printed guides

[Printed guides](printed-guides/index.html) has the same content as 33 guides to print and keep, each a PDF with a
cover, its own version, what it is for, who it is for, a table of contents and a picture of every screen: an overview
of EA Explorer and its roles; a guide for each role (System Admins, Model Admins, Project Admins, architects, industry
model makers, developers and platform developers); installing, day-to-day operations, tuning, upgrades,
troubleshooting and security; backups, disaster recovery, site pairing and emergencies; the eax command, Jenkins, AI
and MCP, and Keycloak with your own directory; an example project from start to finish; and every error code with
what to do. Four books go further: *The project types guide*, *Scenario planning and Monte Carlo with your AI*,
*Discovery with your AI*, and *The Architect's Bible* in four parts (in a project, in a model, the library and your
AI, and worked examples, with every screen in its chapters). They are also in the repository, in the documents
folder, and in EA Explorer under Documentation › Printed guides.

## For developers

[Integrate](integrate/index.html) is for developers connecting other systems: connectors, formats, deliveries, push
sources, OData in and out, reports, webhooks, the API and MCP. [Platform](platform/index.html) is for developers working
on EA Explorer itself: running it locally, debugging, testing and releasing.

## Install it

[Install and run](install/index.html) has a guide for each set-up: a laptop, a server, any server over SSH, backups,
restores, a DR site, moving machines, certificates and more. In EA Explorer the same guides are on
System Admin › Tools › Setup, where you give your own values (the server's name, where the files are) and every command
is filled in for you.

## What is in the box

- **The metamodel**: ArchiMate 4 and the TOGAF 10 content metamodel built in, or your own; edited, versioned, reviewed
  and pushed down to the models that use it.
- **Models**: entities and relationships entered in forms and grids, loaded from Excel or CSV, or delivered by other
  systems; private until committed; tagged, compared, copied, split and merged back.
- **Views and diagrams**: networks, impact, capability maps and heat maps, matrices, value stream maps, roadmaps and 58
  standard views, all drawn from the repository when you open them; your own drawn views in the built-in draw.io.
- **Reports**: 154 ready-made reports and dashboards, your own in the report designer, KPI trends, data quality, and an
  OData feed for Power BI and Excel.
- **Projects**: architecture projects of 19 kinds on the TOGAF 10 library (its phases, steps, deliverables and
  artifacts), from a transformation to agile sprints, risk and security, and data governance, with stakeholders, key
  questions, principles, a plan, sign-off and documents.
- **AI**: connect your own AI assistant through MCP; it works as you, with your permissions, and every change it
  proposes waits for your yes. With it: scenario planning and the games, Monte Carlo studies of roadmaps, business
  cases and risks, and discovery of what the organisation already has.
- **Running it**: one command (`eax`) for everything, backups and restores, updates, health and alerts, a DR site kept
  in step, and Jenkins pipelines for the operations.

## Videos

Short videos for each role are on the [EA Explorer YouTube channel](https://www.youtube.com/@ea-explorer-os). See
[Videos](videos.md).
