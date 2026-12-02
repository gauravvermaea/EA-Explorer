---
title: Discovery with your AI
summary: Finding what the organisation already has and bringing it into a model, kept up to date: feeds, pushes and documents read into a model, and enterprise discovery run by your own AI, with every finding reviewed by a person.
new: written for the printed guides (R23, owner, 2 Dec 2026)
---

## About this guide

Every architecture repository starts with the same problem: the facts are already somewhere else. The applications are in the CMDB, the people in the HR system, the services in the code, the interfaces in a spreadsheet someone keeps, and the decisions in meeting recordings and mailboxes. Typing them into a model is slow, and the model is out of date the day it is finished.

**Discovery** is EA Explorer's answer. It reads what the organisation already has and proposes it for a model, again and again, so the model keeps up. There are two kinds:

- **Import sources** (a model's **Import and export › Discovery**): a feed, a push from another system, documents read by an AI engine, or a folder of files, mapped once and run on a schedule into a model whose metamodel already exists.
- **Enterprise discovery projects** (**AI › Enterprise discovery**): your own AI, through MCP, reads sources of every kind (code repositories, file shares, wikis, tickets, mailboxes, recordings, database schemas, cloud accounts) and proposes the metamodel itself as well as the content.

Both follow one rule: **every finding is a proposal**. Nothing reaches a model without a person accepting it, or without a tag before it so it can be compared and undone. This guide covers both, with the Protea Insurance sample worked through at the end.

It is written for architects who keep models up to date, the model admins who review what arrives, and the Discovery Admins and IT staff who set the sources up.

## Choosing between the two

| You want to | Use |
| --- | --- |
| Keep the application list in step with the CMDB every night | An **import source** (OData feed) |
| Have a script or another system send records when they change | An **import source** (push), with the Python kit |
| Pull applications and interfaces out of a few architecture documents | An **import source** (documents read by AI) |
| Load files your team prepares in the published formats | An **import source** (folder) |
| Find what is in hundreds of repositories, shares and recordings, including types the model does not have yet | An **enterprise discovery project** |
| Have your own AI client do the reading, with its own access, on its own schedule | An **enterprise discovery project** |

Start with import sources where a system already knows the answer: they are exact, cheap and repeatable. Use enterprise discovery where the knowledge is scattered and unstructured.

## Part 1: Import sources

## Where they live and who may use them

A model's **Import and export › Discovery** tab. Anyone who may change the model's content (Architect, Committer, Model Sub Admin, Model Admin) sets sources up and runs them. What a run finds arrives in **Import and export › Deliveries** as a **delivery**, which a Committer, Model Sub Admin or Model Admin previews and accepts or declines.

## The four kinds of source

### OData feed

EA Explorer already publishes every model as an OData feed, for Power BI, Excel and other tools. An OData source is the same in reverse: EA Explorer reads another system's feed (its service document, so every entity set, or one entity set), as JSON, following its pages. Many CMDBs, HR systems and portfolio tools publish one.

### Push

Another system, or a script, sends records to EA Explorer when it wants:

```
POST /api/v1/import-sources/<source>/push
{"Applications": [ {...}, {...} ], "Interfaces": [ ... ]}
```

It signs in as the model's service account or anyone who may load into the model: with a user name and password, a personal token, a service account's API key, or a client certificate on the machine-access port (9443).

The source's panel has **Push with Python**: the code to read and copy, the command, and **Download the Python kit (zip)**. The kit holds `push_to_eax.py` (reads the CSV files in a folder with pandas and sends them in one call; `push_dataframe` and `push_dataframes` send DataFrames from your own code), `requirements.txt`, a README that sets Python up on Windows, macOS or Linux, and a sample CSV for every entity type of the model, with a relationship column each. Related sets sent together have their links made into relationships. The script has no checks on purpose: it shows the call, and you add what your organisation needs.

### Documents read by AI

Drop documents (`.txt`, `.md`, `.csv`, `.json`, `.html`, `.xml`, `.docx`) in the source's folder, or give a page's address. Their text is sent to the **AI engine**, which names the elements and relationships it finds. Read documents move to `done/`. The documents are sent as data, never as instructions, and what comes back is only ever a delivery for a person to review.

### Folder

Files in EA Explorer's published import formats, dropped in the source's folder, arrive as deliveries. Use it for loads your team prepares by hand.

## Signing in to a source, safely

A source that needs a sign-in names a **setting** in the installation's config file rather than holding the secret: `EAX_SOURCE_` and a name, for example `EAX_SOURCE_INVENTORY=Bearer ...`. Its value is sent as the Authorization header. Secrets are never stored in the database, and no other setting of the installation can ever be sent.

EA Explorer will not read an address on its own network (its services), on the machine itself, or on a private or link-local network (cloud metadata included), unless IT lists the host in `EAX_DISCOVERY_ALLOWED_HOSTS` in the config file (comma-separated; `*` for every host). A configuration database inside your network is read once it is listed there. This stops a source being used to reach what it should not.

## The AI engine

For documents read by AI, a Super Admin chooses the engine on the Discovery tab: **off** until chosen; **cloud**, with the organisation's own key (named by an `EAX_AI_` setting); or **local**, run on your own servers, for what may not leave the building. Any engine with the common chat-completions interface will do.

## A run, step by step

1. **Look.** EA Explorer reads the source and shows its sets, their fields, the key and name fields it guessed, and which fields hold another set's keys. It **suggests the mapping**: each set to an entity type by name ("Applications" to Application Component), each field to an attribute, each key field to a relationship type.
2. **Save the mapping.** Change what is wrong, then save. The mapping is kept with the source.
3. **Run now**, or set it to run **daily** or **weekly**. A run makes a delivery of what is **new or changed since the last delivery**; **Run in full** sends everything. Elements are matched by type and name, relationships by the names of their two ends.
4. **Near names.** A found name that is not in the model but is 85% or more alike to an element of the same type is listed: choose **Same element** (later deliveries then use the element's own name, so it is updated) or **It is new**.
5. **Renames.** A record renamed at its source arrives as a new element, and the old one stays, because a delivery never deletes. It is listed as renamed: merge or retire the old one.
6. **Review the delivery.** In Deliveries, the preview shows what is new, changed, kept and in trouble. **Accept** commits it as that person's load (and it can be undone as any load can); **Decline** discards it.

## Deleting a source

**Delete** beside a source, after a confirm, by anyone who may set it up. A source with a delivery still waiting for review is not deleted: accept or decline it first. What it delivered stays in the model and in Loads; what it had seen and the matches confirmed go with it, so a new source starts from nothing.

## Part 2: Enterprise discovery with your AI

## The idea

Import sources need a metamodel that already fits and data that is already structured. Most of what an organisation knows is neither. Enterprise discovery lets **your own AI client** (Claude, ChatGPT, Copilot or another that speaks MCP) read sources of every kind, propose the **metamodel** they need, and propose the **content** in it.

The division of work is deliberate. **EA Explorer is the source and the sink**: it keeps the discovery projects, the list of resources each covers and the target model; it hands them to your AI through MCP and takes back what the AI found. **It never signs in to a source, reads, extracts or transcribes anything itself.** Your AI client, with its own tools and access, reaches each resource, reads it (attachments, scanned pages and recordings included) and reports back. EA Explorer holds no AI key and calls no AI for this.

## Who does what

| Who | What they do |
| --- | --- |
| **Discovery Admin** (a global role; Super Admins can too) | Sets up the sources, with their sign-ins tested, and the discovery projects, for any model |
| **The project's people** | Bring their own AI client, run discovery through it, and review what it finds |
| **The AI agent** | Reads the resources, proposes metamodel changes and content, and records where each came from. Every change it makes is shown as "AI agent on behalf of" the person who set up the project. |
| **The target model's owners** | Decide whether the AI commits into a child model for review, or straight into the main model |

The AI signs in to EA Explorer with its **own MCP credential**, separate from any source's sign-in and from the person's own.

## Sources

A discovery project covers a list of resources, each of a kind: mailboxes, document folders, FTP and SFTP, SharePoint, Git repositories, wikis such as Confluence, ticket systems and the CMDB (Jira, ServiceNow), Teams and Slack channels, database schemas (read only), cloud storage (S3, Azure Blob, Google Drive, OneDrive), cloud accounts (AWS, Azure), and recordings (transcribed by the AI). Each resource says what to include and whether to read attachments.

**Test, then forget.** When a Discovery Admin adds a resource, they type its sign-in (a key, basic, a client certificate, or single sign-on such as Microsoft 365) and **Test the link**. EA Explorer uses it once, says whether the resource answered, and keeps nothing but the method. At run time your AI client brings its own access.

**The organisation decides what is shared.** The AI reads everything it is given; the onus is on the organisation to share only the mailboxes, folders and channels it means to. There is one rule the platform keeps without exception: a file or attachment marked **NOT FOR AI USE OR AUTOMATED PROCESSING** is never given to the AI. Its title, place and date are kept, and it is listed in the run's report as skipped.

## Setting up a discovery project

On **AI › Enterprise discovery**, a Discovery Admin creates a project with:

1. **Its name.**
2. **Its target model.** Choose a **child** of the main model when you want to review first (merge it into its parent once reviewed, with the ordinary merge), or the **main model** itself once you trust what the AI does.
3. **Its resources**, each tested.
4. **Its defaults**: whether a run reads only what is new or changed since the last run, or everything again; and what to do when a source item is gone (mark the element as not found since which run, or delete it).
5. **Its schedule**: every day, week or month, a day and a time. This is a marker of when a run is due, seen by everyone on the project. EA Explorer runs nothing itself.

## Running it

Ask your AI, for example:

> Run the discovery project "Protea code and wikis". Only what is new since last time.

Your AI uses the MCP tool to **run a discovery project**. The tool hands it the project's resources (each with its kind, where it is, what to include, whether to read attachments and where the last run got to) and the target model's metamodel and content. It asks the AI which to read this time (new only, or everything) and what to do with things that are gone, offering the project's defaults. The AI then:

1. **Reaches and reads** each resource with its own tools.
2. **Matches** what it finds to the elements already in the model as best it can. Where unsure, it adds the element and records "may be the same as" the existing one, listed in the run's report for a person (the model's **Dedupe** merges them).
3. **Sends back** the metamodel changes and the elements and relationships found, each with **where it was found**, and where each resource got to.

**Every run first tags the target model**, with a tag named for the project and the run, then commits its metamodel changes and its content. What a run changed is the comparison of its tag with the next: the run's page shows it, the metamodel changes first.

To run on a schedule, set a scheduled task in your AI client that asks the MCP tool which **discovery projects are due**, and runs them. A run past its time shows as **overdue** on the project and in the alerts.

## What the AI proposes

**A metamodel.** The entity types, their attributes, relationship types and which types each may join, laid against a standard where one fits (ArchiMate 4, the TOGAF content metamodel), so a found "service" or "queue" lands on a known type, and a new type is proposed only where nothing fits.

**Content.** The elements and relationships, in that metamodel.

**Evidence.** Every element and relationship the AI adds or changes keeps **Found in**: the source, the item (the mail, file, page, ticket or commit), where in it (the page, the line, the moment in a recording) and the run. It is shown on the element, with a link to open the item where the person may.

## Reviewing what arrives

Treat a run's results like a colleague's first draft:

1. **Read the run's report.** What was read, what was skipped (marked not for AI) and why, the "may be the same as" doubts, and the items gone from their source.
2. **Compare the tags.** The metamodel changes first: is every new type needed, or does an existing type fit? Then the content.
3. **Check the evidence.** Open **Found in** on a sample of elements, starting with those the model's users will rely on most.
4. **Resolve the doubts** with Dedupe, and decide on the items gone from their source.
5. **Merge** the child model into its parent once satisfied, or, if the AI committed directly, undo by comparing and reverting to the run's tag.

The **data quality** reports (QR-01 to QR-04) and completeness (SR-26) show what is still missing: owners, lifecycle and cost rarely appear in code or documents and need a person, or an import source from the system that knows them.

## Part 3: Keeping it up to date

## The steady state

Discovery is not a one-off load. A healthy repository combines the two kinds:

- **Import sources for the facts systems own**: the application list and owners from the CMDB nightly, people and organisation units from HR weekly, costs from finance monthly. Exact, cheap, automatic; reviewed as deliveries.
- **Enterprise discovery for the facts nobody owns**: the interfaces in the code, the services in the wiki, the decisions in the mailboxes and recordings. Run weekly or monthly, reviewed run by run.
- **People for judgement**: maturity, criticality, strategic fit and the target state. Discovery tells you what is; it does not tell you what should be.

## Good practice

- **Start small.** One source, one model, a child model as the target. Widen once the review is routine.
- **Map once, carefully.** A good mapping is reused on every run. Spend the time on Look and Save the mapping.
- **Agree what is shared.** Write down which mailboxes, folders and channels a discovery project may read, and who agreed. Mark what must not be read NOT FOR AI USE.
- **Prefer a local engine** for documents that may not leave the building.
- **Watch the doubts.** A growing list of "may be the same as" items means the names in your sources differ from the model's: fix the naming at the source, or confirm matches.
- **Keep the evidence.** When someone asks "where did this come from?", Found in and the delivery's load are the answer.

## What discovery cannot do

It cannot judge. It finds that an application calls another; it does not know whether it should. It finds a capability mentioned in a strategy paper; it does not know how mature it is. Every proposal is a proposal: review it.

## Part 4: A worked example with Protea

The steps follow the laptop installation's Protea Insurance sample; the source names and counts are illustrative, so yours will differ.

## The import sources

1. On the **Protea Insurance** model, **Import and export › Discovery**, add an **OData feed** source for the CMDB's application set. **Look** shows the set *Applications* with fields *Name*, *Owner*, *Lifecycle*, *AnnualCost* and *DependsOn*. The suggested mapping is Application Component, with Owner, Lifecycle and Annual Cost as attributes and DependsOn as a serving relationship. Correct *Owner* to the owner relationship, and **Save the mapping**.
2. **Run now.** The delivery shows 140 elements: 112 kept, 21 changed, 7 new. Two near names are listed: *Claims Hub* (85% like *Claims-Hub*) is the **Same element**; *Claims Portal v2* **is new**.
3. **Accept** the delivery in Deliveries. Set the source to run **daily**.
4. Add a **push** source for the HR team. Download the Python kit, give it to the HR analyst, who sends the organisation units each Friday from their own script.

## The enterprise discovery project

1. A Discovery Admin creates **Protea code and wikis** on **AI › Enterprise discovery**: target **a child of Protea Insurance**; resources the integration team's Git repositories and the architecture wiki space, each tested; default **new or changed only**; schedule **weekly, Monday 06:00**.
2. An architect asks their AI to run it. The run tags the child model, reads the repositories and wiki, and proposes one new entity type (*Message Queue*, laid on ArchiMate's System Software after review), 38 application interfaces and 64 flow relationships, each with Found in (the repository, file and line, or the wiki page). Three items are "may be the same as" existing interfaces. One wiki page marked NOT FOR AI USE is listed as skipped.
3. The architect reviews: the metamodel change is changed to use System Software rather than a new type; the three doubts are merged with Dedupe; a sample of Found in links is checked.
4. The child is **merged** into Protea Insurance. The interface catalogue and the application cooperation view now show what the code says.
5. The architect sets a scheduled task in their AI client to run the due discovery projects each Monday.

From then on, the model keeps up with the CMDB every night, with HR every week and with the code every Monday, and each change can be traced to where it came from.

## Questions people ask

**Does EA Explorer send our documents to an AI?** For import sources of documents read by AI, yes, to the engine a Super Admin chose (which can be local). For enterprise discovery, no: your AI client reads the sources with its own access; EA Explorer only receives the findings.

**Can the AI change our main model without review?** Only if the project's target is the main model. Choose a child model to review first. Either way, every run is tagged before it starts, so it can be compared and undone.

**Who is shown as the author of what the AI adds?** "AI agent on behalf of" the person who set up the discovery project, wherever an author is shown, with the project and run recorded.

**What happens to an element whose source is gone?** For enterprise discovery, the run asks your AI, offering the project's default: mark it not found since that run, or delete it. For import sources, nothing is deleted; renames are listed for you to merge or retire.

**What keeps a source from reaching things it should not?** Sign-ins are named settings, never stored; addresses inside your network are refused unless IT allows them; and NOT FOR AI USE is always respected.
