---
title: "The Architect's Bible, Part 3: The library, reference models and your AI"
summary: Never starting from a blank page: the model library, reference models, industry packs and library projects; copying or referring; comparing against a reference and bringing parts in; giving back; and working with your own AI assistant through MCP, with every screen an architect uses.
new: written for the printed guides (R18, owner, 2 Dec 2026)
---

## About this part

Good architecture reuses. The TOGAF Standard calls the place reusable content lives the **Architecture Repository**, and within it the **Reference Library**: reference models, patterns, templates and guidelines that the organisation, its industry and the wider profession have already worked out. An architect who starts from a reference model finishes sooner, misses less and speaks a language others recognise. This part shows what EA Explorer offers to start from, how to use it without being bound by it, and how to give back what you build.

It ends with the AI: your own assistant, connected through the Model Context Protocol (MCP), working beside you in projects and models.

## What there is to start from

| What | Where | What it holds |
| --- | --- | --- |
| **The model library** | Repository › Library | Reference and template models to start new models from: industry reference models, the TOGAF Government Reference Model, the Digital Business Reference Model, the model templates of each project type, and models the organisation has promoted |
| **Industry packs** | A reference model's **Pack** tab | Each industry's own files: the book (a learner guide), the workbook, the metamodel Excel to study and its empty template, ArchiMate 4 views, Excel templates and PowerPoints |
| **Library projects** | Repository › Project library | Reference material every project can use: reference models, regulations, patterns, standards, useful links |
| **The enterprise library** | Repository › Enterprise library | The organisation's own reference content: principles, standards, templates and reference models |
| **The reference library** | Repository › Reference library | Published reference material: the TOGAF Standard and the Series Guides EA Explorer follows (number, title, page at The Open Group, what EA Explorer uses it for; references only, no text), and the organisation's own guides, uploaded as a zip with their folders |
| **The principles library** | Repository › Principles | The organisation's principles, enforced or optional |
| **Document templates** | Each project's phase folders | Templates for the documents and deliverables of each phase |

## Reference models

### What they are for

A reference model is a description of a whole domain, generic enough to fit many organisations: the capabilities an insurer has, the functions and services of government, the elements of a digital business. It is not a target to copy. It is a **checklist** and a **common language**: place your organisation against it, and what is missing, duplicated or different becomes visible; use its names, and others understand you.

### The ones EA Explorer ships

- **Industry reference models** for banking, government, healthcare, insurance, logistics, manufacturing, minerals and mining, pharmaceuticals, retail and telecommunications, each with its pack.
- **The Government Reference Model** (TOGAF Series Guide G21D): the public sector's business architecture in three levels (eleven sectors, their functions and their services) with each sector's drivers for change; used in Phase B to place departments, agencies and services and find the functions they share.
- **The Digital Business Reference Model** (TOGAF Series Guide): the domains and core elements of a digital business, with the Digital Practitioner Body of Knowledge's contexts and competencies; used by the Digital transformation project type in Phase B.
- **Model templates** for each newer project type (Agile, Digital transformation, EA capability, Risk and security, Data governance, Government): the structure a project's models start from.

### Copy or refer

The first decision with any library model:

- **Refer** to it: join it to your project in the role **Reference**. It is read only for everyone in the project. Compare against it, take parts of it into your own models, but never change it. Use this for reference models: they stay the shared yardstick.
- **Copy** it: make your own model from it. As a **child**, your model can take later changes from the library model; as a **separate copy**, it is independent. Use this when the library model is the starting point of your own.

A third way, **extend from another model**, brings chosen types or items from one model into another.

### Comparing against a reference and bringing parts in

Compare your model with the reference (**Compare**, or **Run a gap analysis between models**): what the reference has that you lack, and what you have that it does not. Then bring in what you need, by type or item by item, rather than copying the whole. **Common analysis** finds what several models share, which is useful when several business units are placed against the same reference.

### Good practice

- **Refer to reference models; copy templates.** A changed reference model is no longer a reference.
- **Use the reference's names** where they fit. Your own names for the same things cost every future reader a translation.
- **Bring in parts, not the whole.** A thousand reference capabilities nobody owns are worse than a hundred you do.

### The screens

Copy a model from the library; use an industry pack; copy a view into your model; extend from another model; make a model of common elements; run a gap analysis between models; compare two models.

## Library projects and the enterprise library

### What they are for

Not everything reusable is a model. Regulations, patterns, standards, approved templates, links to the sources a project must read: these live in **library projects**, which every project can read, and in the **enterprise library**. A new project copies what it needs from them in the wizard's **Reference** step, or later from its **Library** tab.

### How it is done

- **Project library**: open a library project to read its Reference area; a Super Admin makes a project a library project, or stops it being one.
- **Enterprise library**: browse or search; open an item to see it and where it is used; Library Admins add and change items.
- **A project's Library tab**: project pages, reference material and the enterprise reference library; link items into the project.

### The screens

Make a library project; add to the reference library; the principles library; read the documentation; upload a document template.

## Giving back

### Why it matters

A library that only takes is soon out of date. When a model is good enough for others to start from (a reference model adapted to the organisation, a well-built capability map, a pattern), it should be given back.

### How it is done

- **Promote a model to the library**: a Model Admin asks; it is reviewed and published. **Request publishing** and **approve and publish** do the same for other content.
- **Withdraw a library model** when it is out of date; models made from it are not changed.
- **Save a project as a template** when its setup should be reused (Part 1).
- **Organisation guides** go into the reference library as a zip, by a Super Admin.

### The screens

Promote a model to the library; request publishing; approve and publish; withdraw a library model; save a project as a template.

## Working with your AI

### What it is

EA Explorer does not have an AI of its own. It lets **your own AI assistant** (Claude, ChatGPT, Copilot, or any other that speaks MCP) work with it: read models and projects, answer questions about them, propose changes, plan and write. You connect it once; from then on you ask in your own words.

### The rules it follows

- **It acts as you**, with your roles: it can read only what you can read and change only what you can change. A read-only token can only read.
- **Every change is previewed first.** A tool that changes something answers first with what it will do and a confirm token; it does it only when called again with that token (once, by you, for the same request, within 30 minutes). In practice: your AI says "here is what I will do; shall I?" and you say yes.
- **Content changes are your own uncommitted changes**, which you review and commit as any others (Part 2).
- **The working is EA Explorer's own.** Scores, comparisons, equilibria, percentiles: calculated by EA Explorer's code and shown so a person can check them; the AI interviews and writes.
- **Everything is recorded** under **AI activity**: each call, your question, what came back, what changed and links to the changes. Admins see everyone's.
- **Documents marked NOT FOR AI USE** are never given to it.

### What you can ask it to do

| In a project | In a model |
| --- | --- |
| Plan a project from a template, and fill its charter, stakeholders and key questions | Explore the model and answer questions about it |
| Draft documents and the project report | Propose changes, as your own uncommitted changes |
| Run the scenario planning wizard and a Monte Carlo study (their own book) | Build a model from a description, or fill one from documents |
| Make and compare scenarios, and record an assessment | Find duplicates and quality problems |
| Draft decision records and compliance reviews for you to log | Write a report on what the model shows |
| Design surveys and read their results | Run a discovery project (its own book) |

**Connect** shows the MCP address and how to add EA Explorer to your AI app; **What it can do** shows tiles in plain words, each with what you need first and things to say; **Tools** lists every tool it can use.

### Good practice

- **Treat it as a capable junior colleague**: fast and tireless, and to be checked. Read the preview before you say yes.
- **Ask for its sources.** When it drafts a number or a fact, ask where it came from.
- **Keep the decision yours.** It can draft the options and the record; you choose and sign.

### The screens

Connect your AI assistant; explore a model with AI; change content with AI; plan a project with AI; analyse with AI; write a report with AI; use AI for surveys; see your AI activity; discover the enterprise with AI.
