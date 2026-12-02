---
title: "The Architect's Bible, Part 2: In a model"
summary: The architect's work on the architecture content itself: finding it, changing it privately and committing it, the metamodel, views and drawing, versions and tags, data quality, reports, bringing data in and out, and journeys and canvases, with every screen an architect uses.
new: written for the printed guides (R18, owner, 2 Dec 2026)
---

## About this part

Part 1 was about the work around the architecture: the question, the people, the phases, the decisions. This part is about the architecture itself: the **model**. A model holds the elements (capabilities, value streams, organisation units, processes, applications, data, technology, goals, requirements, work packages) and the relationships between them, in a **metamodel** that says what may exist and what may connect to what.

Models outlive projects. A project uses models in roles and changes some of them; the model goes on being read by everyone else. Everything in this part is about keeping a model **true, consistent and trusted**, because a model nobody trusts is not used, and a model not used is out of date within months.

## Who does what in a model

| Role | What it may do |
| --- | --- |
| **Model Admin** | Everything on the model: its metamodel (through drafts), people, merges, tags, freezing, locking, archiving, backups |
| **Model Sub Admin** | Day-to-day: people, merges, tags, quality rules; not deleting the model |
| **Committer** | Commits their own and others' changes; reviews changes sent back; accepts deliveries |
| **Architect** | Changes content: their changes stay private until committed (by them, if the model lets them, or by a Committer) |
| **Report Viewer** | Reads the model, its views and reports; changes nothing |

Model Creators and Super Admins create models. A project gives its people roles on its models when the models join it.

## Finding your way around a model

**Architecture work › Models** lists every model you may read; the **Model** box in the top bar picks one from anywhere. A model's tabs are grouped:

| Group | Tabs | What they hold |
| --- | --- | --- |
| **Content** | Entity types, Grid, Data entry, Hierarchy, Graph, Changes | The elements and relationships, in the ways you can see and change them |
| **Views** | Custom views, Standard views | Pictures of the model for stakeholders |
| **Quality** | Quality, Failing checks, Duplicates, Close names | How complete and correct the model is |
| **Reports** | Reports, Report designer, KPIs, OData | Reports and dashboards, your own reports, the key figures and the feed for Power BI and Excel |
| **Metamodel** | Metamodel, ER diagram, Relationship types, Metamodel drafts | What may exist and connect |
| **Manage** | People, Tags, Family, History, Import and export, Documents, Change documents, Merge requests, Wizards | The model's people, versions, family, loads and admin jobs |

**▦** beside your name changes how tabs are shown. **Right-click** an element's row for Open, Edit, History, Add to a view and more.

## Finding content

### Why it matters

An architect spends more time finding than changing. The faster you find the right element, the less likely you are to create a duplicate of it.

### How it is done

- **Search** (press **/**): every element in every model you may read, by name, ID, description, tag or value; narrow by model or type; results grouped by entity type if you wish.
- **Entity types**: the model's types with how many of each; open a type to see its elements.
- **Grid**: the elements of a type in a spreadsheet-like table; filter columns; choose and order columns.
- **Hierarchy**: elements in their parent-child tree (capabilities in levels, organisation units under their parents).
- **Graph**: the model drawn from one element outwards, as far as you choose.
- **An element's page**: **Details** (its attributes), **Relations**, **History**, **Notes**, **Linked decisions and dispensations**, and **Found in** for what discovery found.

### Good practice

- **Search before you add.** A near spelling finds what is already there.
- **Tag elements with labels** for groups the metamodel does not have (a programme, a review).

### The screens

Find anything; search everything; see the hierarchy; see an entity's network; see an entity's history; comment on an entity; tag entities with labels; see every model.

## Changing content: private until committed

### Why it matters

A shared repository needs two things at once: architects free to work, try things and change their minds, and readers who see only what has been agreed. EA Explorer does this the way software teams do: **every change is the author's own until it is committed**. The author sees it in views and reports at once; no one else does. When it is committed, it becomes everyone's, with a message saying why.

### How it is done

- **Add an entity** in the **Grid** (a new row), in **Data entry** (a form, one at a time), from a drawing, or by loading.
- **Add a relationship** from the element's **Relations** tab, or by connecting shapes on a drawing; the metamodel offers only the relationships it allows. **Relate an entity to many** joins one element to several at once.
- **Edit in the grid**: click a cell; Ctrl+C and Ctrl+V work; set up the grid's columns once.
- **Delete** an element (with its relationships); **roll an entity back** to an earlier version.
- **Changes** lists the uncommitted changes in the model: yours and others'. **Commit** yours with a message; a **Committer** commits or sends back others'.
- **A clash** when committing (someone committed a change to the same thing since you started) shows both; choose which wins.
- **Roll back a commit** if it was wrong; the history keeps both.

### Who may do it

Architects change; Committers commit (Architects commit their own where the model allows).

### Good practice

- **Commit deliberately, with a reason.** "Retired the quotation tool (ADR-2026-014)" is a record; "updates" is noise.
- **Commit in pieces that make sense alone**, so one can be rolled back without the rest.
- **Throw away what you no longer want** rather than leaving it uncommitted for weeks.

### The screens

Add an entity; add a relationship; relate an entity to many; edit entities in the grid; set up a grid column; delete an entity; roll an entity back; commit your changes; resolve a clash when committing; review someone else's changes; roll back a commit.

## The metamodel

### Why it matters

The metamodel is what makes a model consistent: every application has an owner field, a capability cannot be "deployed on" a server, a value stream's stages are in order. EA Explorer's models start from a standard metamodel: the **TOGAF content metamodel** or **ArchiMate 4**, and the organisation's own extensions. The metamodel is the contract between everyone who writes to the model and everyone who reads it.

### How it is done

- **Metamodel**: the model's entity types, their attributes and the relationships allowed; the **ER diagram** draws it; **Relationship types** shows how many of each are used.
- **Metamodel drafts**: a Model Admin changes the metamodel through a draft (add an entity type, add an attribute, allow a relationship, set relationship attributes); the draft is compared, commented on, approved and published. Children of the model receive the change to accept (**push down**).
- **Build a metamodel in Excel**, and **make a model from a metamodel workbook**, for metamodels designed outside.
- **Upgrade to another framework** moves a model to a newer metamodel.
- **Set how quality is measured**: required attributes and rules (next chapter).

### Who may do it

Model Admins change the metamodel; everyone reads it.

### Good practice

- **Need a type? Ask.** Raising a metamodel draft is better than misusing another type, which breaks every report that reads it.
- **Few attributes, always filled**, beat many attributes, rarely filled.

### The screens

Start a metamodel draft; review a metamodel draft; add an entity type; add an attribute; allow a relationship; set relationship attributes; build a metamodel in Excel; make a model from a metamodel workbook; download a metamodel; upgrade to another framework.

## Views and drawing

### Why it matters

Stakeholders do not read models; they read views. A **view** is a picture of part of the model chosen to answer a concern. The TOGAF Standard and ArchiMate define **viewpoints** (the kind of picture and the concerns it answers); a view is a viewpoint applied to a model. EA Explorer's catalogue has 58 (VP-01 to VP-58).

### How it is done

- **Standard views**: generated from the model each time, so always current. Open one; colour it as a **heat map** by cost, risk or maturity; save it as a drawn view to change it by hand.
- **Custom views**: drawn views made by people, and saved generated views. **+ New drawn view** opens draw.io inside EA Explorer, with the model's stencil (ArchiMate or TOGAF shapes).
- **On a drawing**: **Find in the model** drops elements onto the canvas; **Relationships** puts a related element on the drawing with its line; **Allowed relationships** shows what the metamodel allows for the selected shape; **Properties** shows and edits its attributes; **Uncommitted changes** lists what you changed on the drawing. Each shape is **bound** to its element, so the drawing stays true to the model; a placeholder shape asks whether to bind it to an existing element, create one or leave it.
- **Export** a drawn view as .drawio, PNG, SVG or PDF; **copy a view** into another model; **save a picture as a drawn view**.

### Good practice

- **Prefer standard views** for anything that must stay current; draw only where the layout itself carries meaning.
- **One view, one concern.** A view that answers everything answers nothing.
- **Bind every shape.** An unbound shape is a picture, not architecture.

### The screens

Open a standard view; make a view; draw a view; bind a drawn shape; choose the stencil; colour a view as a heat map; export a drawn view; copy a view into your model; save a picture as a drawn view.

## Versions, tags and the model family

### Why it matters

Architecture is compared across time (as it was, as it is, as it will be) and across copies (ours and the target, the parent and its child). EA Explorer keeps every commit, lets you name moments with **tags**, and relates models in a **family**.

### How it is done

- **History**: every commit, with before and after.
- **Tags**: named moments; tag now, compare two tags, download the model as at a tag, **go back to a tag**.
- **Family**: the model's parent, children and copies. A **child** takes changes from its parent (**take changes from the parent**) and sends its own back (**send a child for merge**); the parent's people review each change and merge the accepted ones as one commit. A **separate copy** never merges.
- **Wizards** for the family's jobs: make a child, make a separate copy, extend from another model, split part of a model, give a model a new parent, detach a model from its parent, push changes to a child.
- **Freeze** a model when it is a record; **lock** it while something must not change; **archive** it to the archive database when it is no longer used, and bring it back when needed.

### Who may do it

Model Admins and Sub Admins for the family and freezing; Architects tag and compare.

### Good practice

- **Tag before anything big**, and at every sign-off.
- **Targets as children**, so finishing is a merge.

### The screens

Tag a model; go back to a tag; compare two models; make a child model; make a separate copy; take changes from the parent; send a child for merge; review a merge request; push changes to a child; split part of a model; give a model a new parent; detach a model from its parent; see the model hierarchy; freeze a model; unfreeze a model; lock a model; unlock a model; archive a model; bring a model back from the archive.

## Data quality

### Why it matters

A model is only as useful as it is complete and correct. A report on cost by capability is wrong if half the applications have no cost; an obsolescence report is empty if technology has no lifecycle dates. Quality is not a clean-up at the end; it is a habit.

### How it is done

- **Quality**: the model's score, completeness, rules passed, freshness, orphans and duplicates, each tile drilling down to the elements behind it.
- **Failing checks**: elements that fail the model's checks (required values missing, wrong values, broken rules); fix, then recalculate.
- **Quality rules**: added by Model Admins (an application must have an owner; a capability must be related to something).
- **The data quality wizard** walks through what is missing, type by type.
- **Duplicates** finds elements of one type with the same or close names, or the same values in chosen attributes, and merges them; **Close names** confirms or rejects pairs.
- **Quality across models** compares models' scores.

### Good practice

- **Look weekly.** A model at 60% that rises a point a week is healthier than one cleaned up once a year.
- **Fix at the source.** If a load keeps bringing bad data, fix the source or its mapping.

### The screens

See a model's quality score; see failing checks; add a quality rule; set how quality is measured; run the data quality wizard; find and merge duplicates; see quality across models.

## Reports, dashboards and KPIs

### Why it matters

Reports turn the model into answers: what does this capability cost, which applications are at risk, where is technology out of support. EA Explorer ships 154 standard reports. The website's report pages say, for each, what it shows, how to read it, what good looks like, what to watch for, what to do about it, and what it needs from the model.

### How it is done

- **Reports**: open a standard report; filter by model; dashboards group reports for an audience.
- **Report designer**: build your own: a type, its columns, related types and filters; preview; save; make the chart in the reporting tool.
- **KPIs**: the model's key figures month by month and at every tag, as trends; Model Admins add their own.
- **OData**: the model's feed address for Power BI and Excel; sign in with your user name and password, or a token.
- **SQL** on the reporting views, for those allowed.

### Good practice

- **Start from the key questions.** Open the reports that answer them; ignore the rest until needed.
- **Read "what it needs"** on each report's page before trusting it: a report on cost needs costs.

### The screens

Open a standard report; read a dashboard; build your own report; add your own KPI; see the model KPIs; read a model in Power BI; read a model in Excel.

## Bringing data in and taking it out

### Why it matters

Typing what a system already knows is slow and goes stale. Every serious repository is fed from the systems that own the facts.

### How it is done

- **Import and export**: download an empty template, fill it, upload it; a preview shows new, changed and problem rows before anything loads. **Bring data in with the guide** walks through it.
- **Deliveries**: files and pushes from other systems, previewed and **accepted** (committed as that person's load) or **declined**. **Undo a load** reverses an accepted one. A row that failed can be corrected.
- **Discovery sources**: OData feeds, pushes (with the Python kit), documents read by AI, folders; and enterprise discovery projects run by your own AI (*Discovery with your AI*).
- **Model packages**: download and upload a whole model.
- **Take data out with the guide**: sheets, packages and feeds.

### Who may do it

Architects load into models they may change; Committers, Model Sub Admins and Model Admins accept deliveries.

### The screens

Load data from Excel; bring data in with the guide; download an empty template; fill in a delivery template; drop a file in the import folder; accept a delivery; decline a delivery; correct a row that failed to load; undo a load; set up a delivery source; add a discovery source; read an OData feed from another system; push data with Python; upload a model package; download a model package; take data out with the guide.

## Journeys, canvases and documents on a model

### Why it matters

Some of the architecture is better told than drawn: how a customer experiences the organisation, how the business makes money. Keeping these with the model means a pain point can be traced to the capability and application that cause it.

### How it is done

- **Customer journeys** and the **Business model canvas**, kept in a project and linked to the model's elements (Part 1, Phase B).
- **Documents** on a model: anything that belongs with the content, with versions.
- **Change documents**: a change to the model's metamodel or content, what was asked, decided and done.

### The screens

Map a customer journey; fill in the business model canvas; add documents to a model.
