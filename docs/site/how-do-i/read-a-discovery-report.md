---
title: Read a discovery run's report
summary: What a run found, skipped, doubted and no longer found.
group: AI
roles: model-admin
screen: #/discovery-projects
---

## Why do this

Each discovery run reports what it found and where, what it skipped (titles only, for documents marked NOT FOR AI), what may be duplicates, and what is no longer found. You accept or reject each proposal. See [[ai-in-ea-explorer]].

Using AI in EA Explorer is always your assistant working with your rights: it reads and drafts, you review and commit. Used well, it takes the slow parts of architecture work (searching, cross-checking, first drafts) so you spend your time on judgement.

**In TOGAF terms:** Outside the standard's method, but in service of it: AI speeds up gathering content (phases B to D), analysis (E) and reporting to stakeholders, with people reviewing every change. See [[ea-explorer-and-togaf]].

**The goal:** You see what the AI found, skipped and doubted, and decide.

> **Before you start** You need the Discovery Admin role.

## Steps

1. Open the discovery project and a run.
2. Read **Found**, each with where it was found; documents marked NOT FOR AI were skipped by title only.
3. Accept or reject what it proposes.

## On this screen

**Enterprise discovery**: Discovery projects: each names a target model and the sources it covers (mailboxes, document folders, FTP and SFTP, SharePoint, Git repositories, wikis, ticket systems and the CMDB, Teams and Slack channels, database schemas, cloud storage and accounts, recordings). Your own AI assistant, connected through MCP, reads the sources, builds the metamodel and content in the target model and says where each element was found. EA Explorer keeps the setup and takes back what is found: it never reads a source itself and holds no AI key. 1. A Discovery Admin (or a Super Admin) clicks Set up a discovery project: a name, the target model (a child of the main model to review first, or the main model once you trust the AI), what a run reads by default (only what is new, or everything), what to do with elements whose source item is gone (mark or delete) and a schedule. 2. Open the project and add its sources: the kind, where it is, what to include, whether attachments are read and how it signs in. Test the link with a sign-in typed there: it is used once and forgotten. At run time the AI brings its own access. 3. Ask your AI assistant: run discovery project <name>. It asks what to read and what to do with what is gone, tags the target model, reads each source, adds the content, records where each element was found and finishes the run: its changes are committed as the AI agent on behalf of the person who set the project up, and the model is tagged again. 4. For the schedule, give your AI client a scheduled task that asks discovery projects due and runs each. EA Explorer runs nothing itself: a run more than two hours late shows as Overdue here and in the alerts. 5. Open a run to see its report: what it found and where, what it skipped as NOT FOR AI USE (titles only), what may be the same as an element already there (merge them with Dedupe, then mark them Dealt with) and what was no longer found. Compare the run's tags to see what it changed, the metamodel first.

