# API scenarios

What each screen or workflow does, as the API calls it makes in order, run by the self-test's api-scenario suite
without a browser (`eax test api-scenario`, and part of the full test; D1019). Made from
`services/api/eax/testing/api_scenarios.py` by `python -m eax.testing.api_scenarios`; a test keeps the two in step.

180 scenarios: 105 positive, 75 negative. Each makes its own data, named
`self_test_<run>_<scenario>`, and removes it in its clean-up, which runs even when a step fails. Positive scenarios
read back what they saved and check it field by field, and after a removal check it is gone. Negative scenarios
check the status, the words of the message, and that nothing was saved.

Placeholders: `{model}`, `{other_model}` and `{project}` are the run's own test model, second model and project;
`{name}` is a value an earlier step kept. Roles are the run's test accounts (svc-self-test-<run>-<role>).

| Id | Screen | Scenario | Kind |
|---|---|---|---|
| AS-01 | Models | make a model from scratch, find it in the list, delete it | positive |
| AS-02 | Models | a new model with missing or wrong data is refused, nothing made | negative |
| AS-03 | Models | deleting a model needs its name typed exactly, and the right role | negative |
| AS-04 | Models | a model that does not exist | negative |
| AS-05 | Model content | add an application, change it, remove it | positive |
| AS-06 | Model content | relate two applications, read the relationship, remove both | positive |
| AS-07 | Model content | an entity with missing or wrong data is refused, nothing saved | negative |
| AS-08 | Model content | roles that may not change content are refused | negative |
| AS-09 | Model tags | tag a model, describe it, download it, compare it with now, remove it | positive |
| AS-10 | Model tags | a tag with no name, by a role that may not, or that is not there | negative |
| AS-11 | Model KPIs | add a KPI, rename it, read it in the trends, stop keeping it | positive |
| AS-12 | Model KPIs | a KPI with missing or wrong data is refused, nothing kept | negative |
| AS-13 | Report designer | design a report, preview it, keep it, rename it, delete it | positive |
| AS-14 | Report designer | a design with no name, and another's design changed, are refused | negative |
| AS-15 | Saved views | save a grid view, rename it, make it a favourite, delete it | positive |
| AS-16 | Saved views | someone else's saved view cannot be deleted | negative |
| AS-17 | Sheets and loads | load an Excel file, preview it, map its columns, delete it before it is added | positive |
| AS-18 | Sheets and loads | a load deleted by someone who may not, or that is not there | negative |
| AS-19 | Model backups | back a model up, pin it, unpin it, delete the backup | positive |
| AS-20 | Model backups | a backup asked for by a role that may not | negative |
| AS-21 | Project › Tasks | add a task, move it to Done, delete it | positive |
| AS-22 | Project › Tasks | a task or status with missing data, or by the Stakeholder, is refused | negative |
| AS-23 | Project › Stakeholders | add a stakeholder, note a discussion, change both, remove them | positive |
| AS-24 | Project › Stakeholders | a stakeholder with no name, or added by the Stakeholder, is refused | negative |
| AS-25 | Project › Key questions | ask, answer, accept, open again, remove | positive |
| AS-26 | Project › Key questions | an empty question, or one asked by the Stakeholder, is refused | negative |
| AS-27 | Project › Canvases | make a canvas, add an item, copy it, compare, export, remove | positive |
| AS-28 | Project › Canvases | canvases with missing data, a clash, a wrong export, and none there | negative |
| AS-29 | Project › Journeys | map a journey: a persona, a stage, a step; copy, compare, export, remove | positive |
| AS-30 | Project › Journeys | journeys with missing data, a clash, an emotion out of range, and none there | negative |
| AS-31 | Project › Principles | add an area and a principle, change it, remove both | positive |
| AS-32 | Project › Principles | a principle with no name, or added by the Stakeholder, is refused | negative |
| AS-33 | Project › Standards | add a standard, make it Active, take it out | positive |
| AS-34 | Project › Standards | a standard with no name, or added by the Stakeholder, is refused | negative |
| AS-35 | Project › Organisation | add a person, change their role, take them out | positive |
| AS-36 | Project › Organisation | a person with no name, or added by the Stakeholder, is refused | negative |
| AS-37 | Project › Governance | log a risk, change it, send it for approval, read its history, take it out | positive |
| AS-38 | Project › Governance | a record with no title or a kind not offered, or by the Stakeholder | negative |
| AS-39 | Project › Calendar | add an event, change it, download the calendar, delete it | positive |
| AS-40 | Project › Calendar | an event with no topic, or added by the Stakeholder, is refused | negative |
| AS-41 | Project › Tracking sheets | make a sheet, describe it, download it, delete it | positive |
| AS-42 | Project › Tracking sheets | a sheet with no name, or made by the Stakeholder, is refused | negative |
| AS-43 | Project › Repository | tag the repository, upload a file, rename it, replace it, zip, remove | positive |
| AS-44 | Project › Repository | a tag by the Stakeholder, and a tag or file that is not there | negative |
| AS-45 | Project › Placeholder views | add a placeholder view, rename it, remove it | positive |
| AS-46 | Project › Placeholder views | a placeholder view added by the Stakeholder is refused | negative |
| AS-47 | Project › Reference | add a folder to Reference, read it, take it away | positive |
| AS-48 | Project › Reference | a folder added by the Stakeholder is refused | negative |
| AS-49 | Admin › Webhooks | add a webhook (off), rename it, read its deliveries, delete it | positive |
| AS-50 | Admin › Webhooks | a webhook with missing or wrong data, or by an Architect, is refused | negative |
| AS-51 | Admin › Sites | add a site, change its note, remove it | positive |
| AS-52 | Admin › Sites | a site with missing or wrong data, not there, or by an Architect | negative |
| AS-53 | Admin › Alerting | add a check of your own, change its levels, silence it, remove it | positive |
| AS-54 | Admin › Alerting | a check added by an Architect is refused | negative |
| AS-55 | Admin › Role mappings | map a Keycloak role to Auditor, take it away | positive |
| AS-56 | Admin › Role mappings | a mapping to a role that is not one, or by an Architect, is refused | negative |
| AS-57 | Admin › API harness | call the API as yourself, save a case, delete it | positive |
| AS-58 | Admin › API harness | the harness used by an Architect is refused | negative |
| AS-59 | Service desk | raise a request, comment, add a file, set its priority, cancel it | positive |
| AS-60 | Service desk | a request with a wrong priority or type, or cancelled by another, is refused | negative |
| AS-61 | Surveys | draft a survey, delete it | positive |
| AS-62 | Surveys | a survey with no title, or by a Report Viewer, is refused | negative |
| AS-63 | Admin › Background jobs | ask the job runner for a heartbeat and follow it to its end | positive |
| AS-64 | Admin | administration pages used by an Architect are refused | negative |
| AS-65 | Admin › Database upkeep | previews of a table and a session that are not there | negative |
| AS-66 | Model › People | give someone a role on a model, then take it away | positive |
| AS-67 | Model › People | a role given by an Architect is refused | negative |
| AS-68 | Projects | make a project from scratch with a model of its own, and open it | positive |
| AS-69 | Projects | a project with no name, and one that is not there | negative |
| AS-70 | Imports | add an import source, deliver a file, accept it, undo it | positive |
| AS-71 | Imports | a source with no name, a delivery accepted twice, by a role that may not | negative |
| AS-72 | Metamodel drafts | draft changes, comment, send back, resubmit, apply | positive |
| AS-73 | Metamodel drafts | a draft rejected, opened again and rejected for good; one by a role that may not | negative |
| AS-74 | Gap analysis | compare the run's model with one of your own, look into it, compare again, download, delete | positive |
| AS-75 | Gap analysis | a gap analysis with no name, or by someone with no role | negative |
| AS-76 | Common analysis | find what two models have in common, compare again, download, delete | positive |
| AS-77 | Common analysis | a common analysis with no name, or by someone with no role | negative |
| AS-78 | Model › Merge | merge another model into yours: plan, apply, and find its content | positive |
| AS-79 | Model › Merge | a merge with nothing named, by a role that may not, and one that is not there | negative |
| AS-80 | Model › Publishing | ask for a draft model to be published, approve it | positive |
| AS-81 | Model › Publishing | approved before it was asked for, asked twice, and asked by a role that may not | negative |
| AS-82 | Model › Restore | back a model up, change it, put it back over itself from the backup | positive |
| AS-83 | Model › Restore | a restore over a model with the wrong name typed, or by a role that may not | negative |
| AS-84 | Admin › Settings transfer | export the settings, compare them, take the same ones in | positive |
| AS-85 | Admin › Settings transfer | a settings file that is not one, or taken in by a role that may not | negative |
| AS-86 | Governance Log | log a decision record, fill it in, accept it, read its history | positive |
| AS-87 | Governance Log | a record accepted before its fields, a dispensation with no end date, by an Architect | negative |
| AS-88 | Governance Log | a dispensation ending soon is listed | positive |
| AS-89 | Enterprise discovery | set up a discovery project, add sources, change it, remove both | positive |
| AS-90 | Enterprise discovery | a project with missing or wrong data, or by an Architect | negative |
| AS-91 | Data quality | add a naming rule, preview it, find it on the quality page, delete it | positive |
| AS-92 | Data quality | a rule with a wrong code or no name, or by an Architect | negative |
| AS-93 | Project › Monte Carlo | make a study, describe it, delete it | positive |
| AS-94 | Project › Monte Carlo | a study with no name, a wrong kind, a clash, no inputs, or by the Stakeholder | negative |
| AS-95 | Project › Agile | sprints and a backlog in a project that is not Agile | negative |
| AS-96 | Viewpoints | add a viewpoint of your own, change it, delete it | positive |
| AS-97 | Viewpoints | a viewpoint with a built-in code, no element types, a clash, or by an Architect | negative |
| AS-98 | Archive | archive a model, find it in the archive, download it, purge it | positive |
| AS-99 | Archive | archive asked wrongly, purge without DELETE, by a role that may not | negative |
| AS-100 | Requests | send a request to someone, they comment and close it | positive |
| AS-101 | Requests | a request with no subject or to no one known; moved along by the wrong person | negative |
| AS-102 | Admin › People | the people list for an administrator, refused for an Architect | negative |
| AS-103 | Project › Calendar | events published to a calendar link, then more added and changed: the link follows | positive |
| AS-104 | Project › Calendar | a link that is not one, a link for someone not on the project, wrong event data | negative |
| AS-105 | Organisation calendar | events published to the organisation's calendar link, then more added and changed | positive |
| AS-106 | Organisation calendar | only Super Admins keep the organisation's calendar | negative |
| AS-107 | Admin › Documents OCR | turn OCR on, watch it work for two and a half minutes, turn it off | positive |
| AS-108 | Admin › Documents OCR | OCR switched by an Architect, or set to a value that is not on or off | negative |
| AS-109 | Project › Operating models | an operating model: items in its areas, a target state, the gaps made tasks, exported, removed | positive |
| AS-110 | Project › Operating models | operating models with missing data, a clash, a cadence or a count that is wrong, and a second target | negative |
| AS-111 | Model library › Industry packs from GitHub | the sample pack checked for, installed with its model, shown in the library, removed | positive |
| AS-112 | Model library › Industry packs from GitHub | a source that is not GitHub, EA Explorer's own removed, a pack or source that is not there, and an Architect at it | negative |
| AS-113 | Model › Commits | two people change the same field: the second commit clashes, theirs kept | positive |
| AS-114 | Model › Commits | two people change the same field: the second commit clashes, mine kept | positive |
| AS-115 | Model › Commits | two people change the same field: the second commit clashes, a value agreed | positive |
| AS-116 | Model › Commits | a clash skipped: the admin's change is dropped, the other person's stands | positive |
| AS-117 | Model › Commits | edit against delete: the application was deleted meanwhile, the edit is skipped | positive |
| AS-118 | Model › Commits | delete against edit: changed meanwhile, the delete is kept on purpose | positive |
| AS-119 | Model › Commits | a relationship to an application deleted meanwhile cannot be added | positive |
| AS-120 | Model › Commits | both make the same application: two are committed, found as duplicates, merged into one | positive |
| AS-121 | Model › Commits | an Architect asks for a commit, the committer rejects it with a reason | positive |
| AS-122 | Model › Commits | a clash is not committed until resolved; an Architect cannot commit; nothing to ask for | negative |
| AS-123 | Model › Merge requests | a field changed only in the child is merged into the parent, the child refreshed | positive |
| AS-124 | Model › Merge requests | a field changed in both is a conflict: decided for the child, merged, child frozen | positive |
| AS-125 | Model › Merge requests | a conflict rejected with a reason: the parent keeps its value | positive |
| AS-126 | Model › Merge requests | what the child adds and removes reaches the parent | positive |
| AS-127 | Model › Merge requests | nothing to merge, sent twice, reviewed by someone with no role, withdrawn | negative |
| AS-128 | Model › Push down | a metamodel change forced down to the child, then passed on to the grandchild | positive |
| AS-129 | Model › Push down | an offered change accepted by the child's admin | positive |
| AS-130 | Model › Push down | an offered change rejected: a reason is needed, and the child differs from its parent | negative |
| AS-131 | Model › Push down | a frozen child is skipped by a forced push | positive |
| AS-132 | Gap analysis | the parent against a child that added, changed and removed: each gap found as TOGAF names it | positive |
| AS-133 | Imports | a second delivery with changed values, the source's values not winning | positive |
| AS-134 | Imports | a second delivery with changed values, the source's values winning | positive |
| AS-135 | Imports | a delivery committed while someone has an uncommitted change: their commit clashes | positive |
| AS-136 | Project › Governance | a risk approved by both sign-off people in turn, the sender told | positive |
| AS-137 | Project › Governance | a risk rejected with a reason, changed and sent again, then approved | positive |
| AS-138 | Project › Governance | a dispensation accepted through the project's sign-off | positive |
| AS-139 | Project › Governance | who may do what: the Stakeholder only reads, someone with no role sees nothing, nothing is decided before it is asked | negative |
| AS-140 | Project › Plan, Tasks, Stakeholders | the Project Manager runs the project: a task, a stakeholder, a milestone | positive |
| AS-141 | Project › People, Principles, Standards, Models | the Project Manager may not change content or raise anyone's rights | negative |
| AS-142 | Projects › Establish or evolve the EA capability | its twelve key questions suggested, the home's warning, one accepted and one taken out | positive |
| AS-143 | Project › Key questions | a suggestion's key is only bookkeeping: trimmed, refused to the Stakeholder, no warning on a project of no such kind | negative |
| AS-144 | Project › Architecture › Trade-offs | a trade-off weighed, two options combined, what it meets, signed off by both sign-off people and locked | positive |
| AS-145 | Project › Architecture › Trade-offs | wrong scores, links outside the project, the Stakeholder and a sign-off out of turn are refused; nothing changes | negative |
| AS-146 | Models › Download, Upload › XML | a model as EA Explorer's XML and as ArchiMate 4, another tool's file read, a custom format added, used both ways and removed | positive |
| AS-147 | Models › Download, Upload › XML | a DOCTYPE, a format nobody has, a format added by someone who may not, a code or namespace taken, a built-in format removed: each refused | negative |
| AS-148 | Model › KPIs on known data | the KPIs count what is there: entities, by type, and the orphans | positive |
| AS-149 | Model › KPIs on known data | applications grouped by TIME and by lifecycle, an empty value as Not set | positive |
| AS-150 | Model › KPIs on known data | the annual cost added up, and technology past or near its end of life | positive |
| AS-151 | Model › KPIs on known data | a Model Admin's own KPIs: a count with a filter and a sum with a filter | positive |
| AS-152 | Model › KPIs on known data | an own KPI that cannot be worked out is refused: nothing kept | negative |
| AS-153 | Model › KPIs on known data | only committed content is counted, by the KPIs and by the reports | positive |
| AS-154 | Model › Tree on known data | the tree counts each type's entities and lists them by name | positive |
| AS-155 | Model › Tree on known data | an entity in the tree: its description, what it is part of, its relationships both ways | positive |
| AS-156 | Model › Views on known data | a view of applications and nodes, serving only: what it shows | positive |
| AS-157 | Model › Views on known data | an organisation's own view counts the model's entities, and follows a change | positive |
| AS-158 | Model › Views on known data | a built-in view changed or deleted, a view not there, a view of nothing: each refused | negative |
| AS-159 | Model › Heat map on known data | coloured by a pick list: the legend in the list's order, each entity its colour, a cleared value no longer coloured | positive |
| AS-160 | Model › Heat map on known data | coloured by a number: given ranges, and five equal bands | positive |
| AS-161 | Model › Heat map on known data | a heat map by an attribute not there, by a date, or with ranges that are not ranges: refused | negative |
| AS-162 | Model › Value stream map on known data | a value stream's stages in the order they flow, each with the capabilities that serve it | positive |
| AS-163 | Model › Roadmap on known data | the roadmap: the plateau first, work packages by start date (no date last), then deliverables, each with what it delivers | positive |
| AS-164 | Reports › Designer on known data | the preview over Reports' views counts the model's applications, and a filter on lifecycle | positive |
| AS-165 | Reports › Designer on known data | a preview of no type, a column the type has not got, a filter with no value, a relationship the model does not allow: refused | negative |
| AS-166 | Model › KPIs on known data | a deletion counted: the entities go down and a type emptied is no longer counted | positive |
| AS-167 | Model › KPIs on known data | a tag keeps the KPIs as they were; the value now moves on | positive |
| AS-168 | Model › Reports on known data | someone with no role on the model is shown none of its reports | negative |
| AS-169 | Model › Value stream map on known data | a value stream with no stages is its own one stage, with the capability that serves it | positive |
| AS-170 | Model › Reports on known data | the reports of a model that is not there: not found | negative |
| AS-171 | Model › KPIs on known data | an own KPI changed: its value follows the new filter; is empty and is not empty | positive |
| AS-172 | Model › Views on known data | a view with no relationship types shows every relationship between its elements, and none to what it leaves out | positive |
| AS-173 | Reference library › ArchiMate books | ArchiMate books as a zip: folders kept, licensed, not for AI, found by their text, the same zip again changes nothing | positive |
| AS-174 | Reference library › TOGAF books | TOGAF books as a folder, the licence allowing AI: the folder's own name dropped, its sub-folders kept | positive |
| AS-175 | Reference library › Other reference material | other material as a folder, with a tag of its own: not marked licensed | positive |
| AS-176 | Reference library › collections | an Architect uploading, a collection nobody has, a zip or a folder that climbs out, a folder's paths missing: each refused, nothing stored | negative |
| AS-177 | Project › Sprints | an Agile project's backlog, two sprints planned and reviewed: one item accepted, one back to the backlog and taken out | positive |
| AS-178 | Project › Sprints | a backlog and sprints sent wrong, out of turn or by someone not on the project: each refused in words, nothing changed | negative |
| AS-179 | Project › Scenario planning | a study made with the AI through MCP, part by part, previewed and confirmed: worked out, finished, shown on the tab, a signpost marked | positive |
| AS-180 | Project › Scenario planning | a study sent wrong, out of turn or by someone who may not: each refused in words, nothing saved, the draft thrown away | negative |

## AS-01 Models: make a model from scratch, find it in the list, delete it (positive)

The New model dialog: the root metamodels listed, a model made from ArchiMate 4, opened; then Model Admin › Delete with the name typed, and the list read again.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as01_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as01_model" |
| 4 | the models list holds it | `GET /api/v1/models` | super-admin | 200 | holds "self_test_<run>_as01_model" |
| 5 | its metamodel came with it | `GET /api/v1/models/{own}/metamodel-spec` | super-admin | 200 | holds "entity_types" |
| 6 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as01 done"}` | super-admin | 200, 201, 409 |  |
| 7 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as01_model` | super-admin | 200, 204 |  |
| 8 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |
| 9 | clean-up: the models list no longer holds it | `GET /api/v1/models` | super-admin | 200 | does not hold "self_test_<run>_as01_model" |

## AS-02 Models: a new model with missing or wrong data is refused, nothing made (negative)

The New model dialog sent without a name, with a field it does not take, and by someone who may not make models.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no name | `POST /api/v1/models` `{"kind": "project"}` | super-admin | 422 | says "Name is needed" |
| 2 | a field the form does not take | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as02_never", "no_such_field": 1}` | super-admin | 422 | says "not something this form takes" |
| 3 | a Report Viewer makes a model | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as02_never", "source": "{model}", "copy": "metamodel", "wait": true}` | report-viewer | refused (401, 403, 404) |  |
| 4 | the models list holds none of them | `GET /api/v1/models` | super-admin | 200 | does not hold "self_test_<run>_as02_never" |

## AS-03 Models: deleting a model needs its name typed exactly, and the right role (negative)

Model Admin › Delete with the wrong name typed, and asked for by an Architect: refused, the model still there.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as03_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as03_model" |
| 4 | the wrong name typed | `DELETE /api/v1/models/{own}?confirm=not-its-name` | super-admin | 400 | says "Type the model's name exactly" |
| 5 | an Architect deletes it | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as03_model` | architect | refused (401, 403, 404) |  |
| 6 | the model is still there | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as03_model" |
| 7 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as03 done"}` | super-admin | 200, 201, 409 |  |
| 8 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as03_model` | super-admin | 200, 204 |  |
| 9 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-04 Models: a model that does not exist (negative)

A link to a model that is not there (deleted, or never was): the page and Delete answer 404.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | open it | `GET /api/v1/models/00000000-0000-0000-0000-000000000000` | super-admin | 404 |  |
| 2 | its metamodel | `GET /api/v1/models/00000000-0000-0000-0000-000000000000/metamodel-spec` | super-admin | 404 |  |
| 3 | delete it | `DELETE /api/v1/models/00000000-0000-0000-0000-000000000000?confirm=nothing` | super-admin | 404 |  |

## AS-05 Model content: add an application, change it, remove it (positive)

The entity form: the form for the type read, an application saved, read back, its description changed and read back, then deleted and the type's list read again.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as05_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as05_model" |
| 4 | the form for applications | `GET /api/v1/models/{own}/forms/ApplicationComponent` | super-admin | 200 |  |
| 5 | save the application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as05 claims portal", "description": "first words"}` | super-admin | 200, 201 | keeps {ent} |
| 6 | open it: the name and description saved | `GET /api/v1/models/{own}/entities/{ent}` | super-admin | 200 | name = "self_test_<run>_as05 claims portal"; description = "first words" |
| 7 | change its description | `PATCH /api/v1/models/{own}/content/entities/{ent}` `{"description": "changed words"}` | super-admin | 200 |  |
| 8 | open it again: the new description | `GET /api/v1/models/{own}/entities/{ent}` | super-admin | 200 | description = "changed words" |
| 9 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as05 saved"}` | super-admin | 200, 201 |  |
| 10 | the applications list holds it | `GET /api/v1/models/{own}/entities?type=ApplicationComponent&limit=500` | super-admin | 200 | holds "self_test_<run>_as05 claims portal" |
| 11 | delete it | `DELETE /api/v1/models/{own}/content/entities/{ent}` | super-admin | 200, 204 |  |
| 12 | commit the delete | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as05 removed"}` | super-admin | 200, 201 |  |
| 13 | the applications list no longer holds it | `GET /api/v1/models/{own}/entities?type=ApplicationComponent&limit=500` | super-admin | 200 | does not hold "self_test_<run>_as05 claims portal" |
| 14 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as05 done"}` | super-admin | 200, 201, 409 |  |
| 15 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as05_model` | super-admin | 200, 204 |  |
| 16 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-06 Model content: relate two applications, read the relationship, remove both (positive)

The relationships tab: two applications, an Association between them read back with its two ends, then removed.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as06_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as06_model" |
| 4 | the first application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as06 portal"}` | super-admin | 200, 201 | keeps {a} |
| 5 | the second application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as06 ledger"}` | super-admin | 200, 201 | keeps {b} |
| 6 | what the first may relate to | `GET /api/v1/models/{own}/content/entities/{a}/relationship-options` | super-admin | 200 |  |
| 7 | relate them | `POST /api/v1/models/{own}/content/relationships` `{"relationship_type": "Association", "source": "{a}", "target": "{b}"}` | super-admin | 200, 201 | keeps {rel} |
| 8 | the relationship, read back, names both ends | `GET /api/v1/models/{own}/content/relationships/{rel}` | super-admin | 200 | holds "self_test_<run>_as06 portal"; holds "self_test_<run>_as06 ledger" |
| 9 | the first application lists it | `GET /api/v1/models/{own}/entities/{a}` | super-admin | 200 | holds "self_test_<run>_as06 ledger" |
| 10 | remove the relationship | `DELETE /api/v1/models/{own}/content/relationships/{rel}` | super-admin | 200, 204 |  |
| 11 | the first application no longer lists it | `GET /api/v1/models/{own}/entities/{a}` | super-admin | 200 | does not hold "self_test_<run>_as06 ledger" |
| 12 | remove the first | `DELETE /api/v1/models/{own}/content/entities/{a}` | super-admin | 200, 204 |  |
| 13 | remove the second | `DELETE /api/v1/models/{own}/content/entities/{b}` | super-admin | 200, 204 |  |
| 14 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as06 done"}` | super-admin | 200, 201, 409 |  |
| 15 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as06_model` | super-admin | 200, 204 |  |
| 16 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-07 Model content: an entity with missing or wrong data is refused, nothing saved (negative)

The entity form sent with no name, a type the metamodel does not have, a change to an entity that is not there, and a relationship to nothing.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as07_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as07_model" |
| 4 | no name | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent"}` | super-admin | 400 | says "Give the entity a name." |
| 5 | a type the metamodel does not have | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "NoSuchType", "name": "self_test_<run>_as07 never"}` | super-admin | 404 | says "No entity type" |
| 6 | change an entity that is not there | `PATCH /api/v1/models/{own}/content/entities/00000000-0000-0000-0000-000000000000` `{"description": "x"}` | super-admin | 404 |  |
| 7 | one application to relate from | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as07 lonely"}` | super-admin | 200, 201 | keeps {a} |
| 8 | a relationship to an entity that is not there | `POST /api/v1/models/{own}/content/relationships` `{"relationship_type": "Association", "source": "{a}", "target": "00000000-0000-0000-0000-000000000000"}` | super-admin | 400, 404 |  |
| 9 | nothing named 'never' was saved | `GET /api/v1/models/{own}/entities?type=ApplicationComponent&limit=500` | super-admin | 200 | does not hold "self_test_<run>_as07 never" |
| 10 | clean-up: remove the application | `DELETE /api/v1/models/{own}/content/entities/{a}` | super-admin | 200, 204 |  |
| 11 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as07 done"}` | super-admin | 200, 201, 409 |  |
| 12 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as07_model` | super-admin | 200, 204 |  |
| 13 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-08 Model content: roles that may not change content are refused (negative)

The run's model, as its Report Viewer, History Viewer and someone with no role: the save is refused and nothing is made.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | a Report Viewer saves an application | `POST /api/v1/models/{model}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as08 never"}` | report-viewer | refused (401, 403, 404) |  |
| 2 | a History Viewer saves one | `POST /api/v1/models/{model}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as08 never"}` | history-viewer | refused (401, 403, 404) |  |
| 3 | someone with no role saves one | `POST /api/v1/models/{model}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as08 never"}` | no-role | refused (401, 403, 404) |  |
| 4 | the applications list holds none | `GET /api/v1/models/{model}/entities?type=ApplicationComponent&limit=500` | model-admin | 200 | does not hold "self_test_<run>_as08 never" |

## AS-09 Model tags: tag a model, describe it, download it, compare it with now, remove it (positive)

Model › Tags: a tag made at once, described and read back, downloaded, compared with the model as it is now, removed and the tags read again.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as09_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as09_model" |
| 4 | tag the model | `POST /api/v1/models/{own}/tags?wait=true` `{"name": "self_test_<run>_as09 baseline"}` | super-admin | 200, 201, 202 | keeps {tag} |
| 5 | describe the tag | `PATCH /api/v1/models/{own}/tags/{tag}` `{"description": "the scenario's tag"}` | super-admin | 200 |  |
| 6 | the tags list holds it, described | `GET /api/v1/models/{own}/tags` | super-admin | 200 | holds "self_test_<run>_as09 baseline"; holds "the scenario's tag" |
| 7 | download it | `GET /api/v1/models/{own}/tags/{tag}/download` | super-admin | 200 |  |
| 8 | compare it with the model now | `POST /api/v1/compare?wait=true` `{"left": {"kind": "tag", "id": "{tag}"}, "right": {"kind": "model", "id": "{own}"}}` | super-admin | 200 |  |
| 9 | remove the tag | `DELETE /api/v1/models/{own}/tags/{tag}` | super-admin | 200, 204 |  |
| 10 | the tags list no longer holds it | `GET /api/v1/models/{own}/tags` | super-admin | 200 | does not hold "self_test_<run>_as09 baseline" |
| 11 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as09 done"}` | super-admin | 200, 201, 409 |  |
| 12 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as09_model` | super-admin | 200, 204 |  |
| 13 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-10 Model tags: a tag with no name, by a role that may not, or that is not there (negative)

Model › Tags sent with no name, by a Report Viewer, and a tag removed that does not exist.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no name | `POST /api/v1/models/{model}/tags?wait=true` `{"name": ""}` | model-admin | 400 | says "Give the tag a name" |
| 2 | a Report Viewer tags the model | `POST /api/v1/models/{model}/tags?wait=true` `{"name": "self_test_<run>_as10 never"}` | report-viewer | refused (401, 403, 404) |  |
| 3 | remove a tag that is not there | `DELETE /api/v1/models/{model}/tags/00000000-0000-0000-0000-000000000000` | model-admin | 404 |  |
| 4 | the tags list holds none | `GET /api/v1/models/{model}/tags` | model-admin | 200 | does not hold "self_test_<run>_as10 never" |

## AS-11 Model KPIs: add a KPI, rename it, read it in the trends, stop keeping it (positive)

Model › KPIs: a count of applications added, renamed, read back in the trends with its new name, then removed.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as11_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as11_model" |
| 4 | add the KPI | `POST /api/v1/models/{own}/kpis/definitions` `{"name": "self_test_<run>_as11 applications", "kind": "count", "entity_type_code": "ApplicationComponent", "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {kpi} |
| 5 | rename it | `PUT /api/v1/models/{own}/kpis/definitions/{kpi}` `{"name": "self_test_<run>_as11 applications kept", "kind": "count", "entity_type_code": "ApplicationComponent"}` | super-admin | 200 |  |
| 6 | the trends hold the new name | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | holds "self_test_<run>_as11 applications kept" |
| 7 | stop keeping it | `POST /api/v1/models/{own}/kpis/definitions/{kpi}/delete` | super-admin | 200 |  |
| 8 | stopping it again: it is no longer kept | `POST /api/v1/models/{own}/kpis/definitions/{kpi}/delete` | super-admin | 404 | says "No such KPI on this model." |
| 9 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as11 done"}` | super-admin | 200, 201, 409 |  |
| 10 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as11_model` | super-admin | 200, 204 |  |
| 11 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-12 Model KPIs: a KPI with missing or wrong data is refused, nothing kept (negative)

Model › KPIs › Add sent with no name, a kind that is not one, no entity type; and by a Report Viewer.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as12_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as12_model" |
| 4 | no name | `POST /api/v1/models/{own}/kpis/definitions` `{"kind": "count", "entity_type_code": "ApplicationComponent"}` | super-admin | 400 | says "Give the KPI a name" |
| 5 | a kind that is not one | `POST /api/v1/models/{own}/kpis/definitions` `{"name": "self_test_<run>_as12 never", "kind": "average", "entity_type_code": "ApplicationComponent"}` | super-admin | 400 | says "A KPI is a count or a sum." |
| 6 | no entity type | `POST /api/v1/models/{own}/kpis/definitions` `{"name": "self_test_<run>_as12 never", "kind": "count"}` | super-admin | 400 | says "Choose the entity type" |
| 7 | a Report Viewer adds one | `POST /api/v1/models/{model}/kpis/definitions` `{"name": "self_test_<run>_as12 never", "kind": "count", "entity_type_code": "ApplicationComponent"}` | report-viewer | refused (401, 403, 404) |  |
| 8 | the trends hold none | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | does not hold "self_test_<run>_as12 never" |
| 9 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as12 done"}` | super-admin | 200, 201, 409 |  |
| 10 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as12_model` | super-admin | 200, 204 |  |
| 11 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-13 Report designer: design a report, preview it, keep it, rename it, delete it (positive)

Reports › Designer, as the run model's Architect: a type the designer offers, a preview, the design kept, renamed and read back, then deleted.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the designer lists the types it offers | `GET /api/v1/models/{model}/report-designer` | architect | 200 | keeps {rdtype} |
| 2 | preview the design | `POST /api/v1/models/{model}/report-designs/preview` `{"spec": {"entity_type": "{rdtype}", "columns": ["name"]}}` | architect | 200 |  |
| 3 | keep it | `POST /api/v1/models/{model}/report-designs` `{"name": "self_test_<run>_as13 design", "spec": {"entity_type": "{rdtype}", "columns": ["name"]}}` | architect | 200, 201 | keeps {design} |
| 4 | rename it | `PUT /api/v1/models/{model}/report-designs/{design}` `{"name": "self_test_<run>_as13 design renamed", "spec": {"entity_type": "{rdtype}", "columns": ["name"]}}` | architect | 200 |  |
| 5 | the designer lists it renamed | `GET /api/v1/models/{model}/report-designer` | architect | 200 | holds "self_test_<run>_as13 design renamed" |
| 6 | clean-up: delete it | `POST /api/v1/models/{model}/report-designs/{design}/delete` | architect | 200 |  |
| 7 | clean-up: the designer no longer lists it | `GET /api/v1/models/{model}/report-designer` | architect | 200 | does not hold "self_test_<run>_as13 design renamed" |

## AS-14 Report designer: a design with no name, and another's design changed, are refused (negative)

Reports › Designer › Keep with no name; and a Report Viewer changing the Architect's design.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the designer lists the types it offers | `GET /api/v1/models/{model}/report-designer` | architect | 200 | keeps {rdtype} |
| 2 | keep it with no name | `POST /api/v1/models/{model}/report-designs` `{"name": "", "spec": {"entity_type": "{rdtype}", "columns": ["name"]}}` | architect | 400 | says "Give the report a name" |
| 3 | the Architect keeps one | `POST /api/v1/models/{model}/report-designs` `{"name": "self_test_<run>_as14 design", "spec": {"entity_type": "{rdtype}", "columns": ["name"]}}` | architect | 200, 201 | keeps {design} |
| 4 | a Report Viewer renames it | `PUT /api/v1/models/{model}/report-designs/{design}` `{"name": "self_test_<run>_as14 taken", "spec": {"entity_type": "{rdtype}", "columns": ["name"]}}` | report-viewer | refused (401, 403, 404) |  |
| 5 | its name is unchanged | `GET /api/v1/models/{model}/report-designer` | architect | 200 | holds "self_test_<run>_as14 design"; does not hold "self_test_<run>_as14 taken" |
| 6 | clean-up: delete it | `POST /api/v1/models/{model}/report-designs/{design}/delete` | architect | 200 |  |

## AS-15 Saved views: save a grid view, rename it, make it a favourite, delete it (positive)

A grid's Save view and the star: a view saved, renamed and read back, starred and unstarred, deleted.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | save the grid's view | `POST /api/v1/me/saved-views` `{"name": "self_test_<run>_as15 view", "view_kind": "entity_grid", "model": "{model}", "target": "ApplicationComponent", "config": {}}` | super-admin | 200, 201 | keeps {view} |
| 2 | rename it | `POST /api/v1/me/saved-views` `{"id": "{view}", "name": "self_test_<run>_as15 view renamed", "view_kind": "entity_grid", "config": {}}` | super-admin | 200 |  |
| 3 | the grid's views hold the new name | `GET /api/v1/me/saved-views?model={model}&kind=entity_grid` | super-admin | 200 | holds "self_test_<run>_as15 view renamed" |
| 4 | star it | `POST /api/v1/me/favourites` `{"kind": "view", "id": "{view}", "favourite": true, "label": "self_test_<run>_as15 view"}` | super-admin | 200 |  |
| 5 | the favourites hold it | `GET /api/v1/me/favourites` | super-admin | 200 | holds "self_test_<run>_as15 view" |
| 6 | unstar it | `POST /api/v1/me/favourites` `{"kind": "view", "id": "{view}", "favourite": false, "label": ""}` | super-admin | 200 |  |
| 7 | the favourites no longer hold it | `GET /api/v1/me/favourites` | super-admin | 200 | does not hold "self_test_<run>_as15 view" |
| 8 | clean-up: delete the view | `DELETE /api/v1/me/saved-views/{view}` | super-admin | 200, 204 |  |
| 9 | clean-up: the grid's views no longer hold it | `GET /api/v1/me/saved-views?model={model}&kind=entity_grid` | super-admin | 200 | does not hold "self_test_<run>_as15 view" |

## AS-16 Saved views: someone else's saved view cannot be deleted (negative)

A view saved by one person; another (an Architect) asks to delete it: refused, the view still there.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | save a view | `POST /api/v1/me/saved-views` `{"name": "self_test_<run>_as16 view", "view_kind": "entity_grid", "model": "{model}", "target": "ApplicationComponent", "config": {}}` | super-admin | 200, 201 | keeps {view} |
| 2 | an Architect deletes it | `DELETE /api/v1/me/saved-views/{view}` | architect | refused (401, 403, 404) |  |
| 3 | it is still there | `GET /api/v1/me/saved-views?model={model}&kind=entity_grid` | super-admin | 200 | holds "self_test_<run>_as16 view" |
| 4 | clean-up: its owner deletes it | `DELETE /api/v1/me/saved-views/{view}` | super-admin | 200, 204 |  |

## AS-17 Sheets and loads: load an Excel file, preview it, map its columns, delete it before it is added (positive)

Model › Load from Excel, as the run model's Architect: the file uploaded, its preview waited for, its columns mapped, the loads listed, then the load deleted: nothing reaches the model.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | upload the file | `POST /api/v1/models/{model}/loads` (uploads deliveries/good.xlsx) | architect | 200, 201, 202 | keeps {load} |
| 2 | its preview is ready | `GET /api/v1/loads/{load}` | architect | 200 | waits for previewed |
| 3 | map its columns as they are | `POST /api/v1/loads/{load}/mapping` `{"mapping": {}}` | architect | 200, 202 |  |
| 4 | the model's loads list it | `GET /api/v1/models/{model}/loads` | architect | 200 | holds "{load}" |
| 5 | clean-up: delete the load before it is added | `DELETE /api/v1/loads/{load}` | architect | 200, 204 |  |
| 6 | clean-up: the load is gone | `GET /api/v1/loads/{load}` | architect | 404 |  |

## AS-18 Sheets and loads: a load deleted by someone who may not, or that is not there (negative)

A Report Viewer deletes the Architect's load; a load that does not exist is opened and deleted.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the Architect uploads a file | `POST /api/v1/models/{model}/loads` (uploads deliveries/good.xlsx) | architect | 200, 201, 202 | keeps {load} |
| 2 | a Report Viewer deletes it | `DELETE /api/v1/loads/{load}` | report-viewer | refused (401, 403, 404) |  |
| 3 | it is still there | `GET /api/v1/loads/{load}` | architect | 200 |  |
| 4 | open a load that is not there | `GET /api/v1/loads/00000000-0000-0000-0000-000000000000` | architect | 404 |  |
| 5 | delete a load that is not there | `DELETE /api/v1/loads/00000000-0000-0000-0000-000000000000` | architect | 404 |  |
| 6 | clean-up: the Architect deletes it | `DELETE /api/v1/loads/{load}` | architect | 200, 204 |  |

## AS-19 Model backups: back a model up, pin it, unpin it, delete the backup (positive)

Model › Backups, as its Model Admin: a backup made in the background and followed to its end, found in the list, pinned and unpinned (read back each time), deleted.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | back the model up | `POST /api/v1/models/{model}/backups` `{"note": "self_test_<run>_as19"}` | model-admin | 200, 202 | waits for done; keeps {task} |
| 2 | the backups list it | `GET /api/v1/models/{model}/backups` | model-admin | 200 | keeps {file} |
| 3 | pin it | `POST /api/v1/models/{model}/backups/{file}/pin` `{"pinned": true}` | model-admin | 200 |  |
| 4 | it reads back pinned | `GET /api/v1/models/{model}/backups` | model-admin | 200 | an item with file = "{file}", pinned = true |
| 5 | unpin it | `POST /api/v1/models/{model}/backups/{file}/pin` `{"pinned": false}` | model-admin | 200 |  |
| 6 | it reads back unpinned | `GET /api/v1/models/{model}/backups` | model-admin | 200 | an item with file = "{file}", pinned = false |
| 7 | clean-up: delete the backup | `POST /api/v1/models/{model}/backups/{file}/delete` | model-admin | 200 |  |
| 8 | clean-up: the backups list no longer holds it | `GET /api/v1/models/{model}/backups` | model-admin | 200 | does not hold "{file}" |

## AS-20 Model backups: a backup asked for by a role that may not (negative)

Model › Backups › Back up now, as the model's Report Viewer and as someone with no role: refused.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | a Report Viewer backs it up | `POST /api/v1/models/{model}/backups` `{"note": "self_test_<run>_as20"}` | report-viewer | refused (401, 403, 404) |  |
| 2 | someone with no role backs it up | `POST /api/v1/models/{model}/backups` `{"note": "self_test_<run>_as20"}` | no-role | refused (401, 403, 404) |  |
| 3 | no backup with the scenario's note | `GET /api/v1/models/{model}/backups` | model-admin | 200 | does not hold "self_test_<run>_as20" |

## AS-21 Project › Tasks: add a task, move it to Done, delete it (positive)

The project's Tasks tab, as its Architect: the tasks listed, one added and read back, its status changed and read back, then deleted and the list read again.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the tasks tab lists the tasks | `GET /api/v1/projects/{project}/tasks` | architect | 200 |  |
| 2 | add a task | `POST /api/v1/projects/{project}/tasks` `{"title": "self_test_<run>_as21 task", "notes_html": "<p>first</p>"}` | architect | 200, 201 | keeps {task} |
| 3 | the list holds it, To do | `GET /api/v1/projects/{project}/tasks` | architect | 200 | an item with title = "self_test_<run>_as21 task" |
| 4 | move it to Done | `PUT /api/v1/projects/{project}/tasks/{task}` `{"status": "Done"}` | architect | 200 |  |
| 5 | the list holds it Done | `GET /api/v1/projects/{project}/tasks` | architect | 200 | an item with title = "self_test_<run>_as21 task", status = "Done" |
| 6 | clean-up: delete it | `DELETE /api/v1/projects/{project}/tasks/{task}` | super-admin | 200, 204 |  |
| 7 | clean-up: the list no longer holds it | `GET /api/v1/projects/{project}/tasks` | architect | 200 | does not hold "self_test_<run>_as21 task" |

## AS-22 Project › Tasks: a task or status with missing data, or by the Stakeholder, is refused (negative)

The Tasks tab's Add sent with no title, a status of the project's own with no name, and a task added by the project's Stakeholder (who only reads).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | a task with no title | `POST /api/v1/projects/{project}/tasks` `{"notes_html": "<p>x</p>"}` | architect | 400 | says "Give the task a title." |
| 2 | a status with no name | `POST /api/v1/projects/{project}/task-statuses` `{"name": "  "}` | architect | 400 | says "Give the status a name." |
| 3 | the Stakeholder adds a task | `POST /api/v1/projects/{project}/tasks` `{"title": "self_test_<run>_as22 never"}` | report-viewer | refused (401, 403, 404) |  |
| 4 | the list holds none | `GET /api/v1/projects/{project}/tasks` | architect | 200 | does not hold "self_test_<run>_as22 never" |

## AS-23 Project › Stakeholders: add a stakeholder, note a discussion, change both, remove them (positive)

The stakeholder matrix: a stakeholder added and read back with its power and interest, its interest changed, a discussion noted and renamed, then the note and the stakeholder removed.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the matrix lists the stakeholders | `GET /api/v1/projects/{project}/stakeholders` | architect | 200 |  |
| 2 | add a stakeholder | `POST /api/v1/projects/{project}/stakeholders` `{"name": "self_test_<run>_as23 claims office", "power": "High", "interest": "Low", "concerns": "turnaround"}` | architect | 200, 201 | keeps {sh} |
| 3 | the matrix holds it, High power, Low interest | `GET /api/v1/projects/{project}/stakeholders` | architect | 200 | an item with name = "self_test_<run>_as23 claims office", power = "H", interest = "L" |
| 4 | raise its interest | `PUT /api/v1/projects/{project}/stakeholders/{sh}` `{"interest": "High"}` | architect | 200 |  |
| 5 | the matrix holds it, High interest | `GET /api/v1/projects/{project}/stakeholders` | architect | 200 | an item with name = "self_test_<run>_as23 claims office", interest = "H" |
| 6 | note a discussion | `POST /api/v1/projects/{project}/stakeholders/{sh}/notes` `{"title": "self_test_<run>_as23 kick-off", "html": "<p>agreed</p>"}` | architect | 200, 201 | keeps {note} |
| 7 | rename the note | `PUT /api/v1/projects/{project}/stakeholder-notes/{note}` `{"title": "self_test_<run>_as23 kick-off, held"}` | architect | 200 |  |
| 8 | the stakeholder's notes hold the new title | `GET /api/v1/projects/{project}/stakeholders/{sh}/notes` | architect | 200 | holds "self_test_<run>_as23 kick-off, held" |
| 9 | clean-up: delete the note | `DELETE /api/v1/projects/{project}/stakeholder-notes/{note}` | super-admin | 200, 204 |  |
| 10 | clean-up: take the stakeholder out | `DELETE /api/v1/projects/{project}/stakeholders/{sh}` | super-admin | 200, 204 |  |
| 11 | clean-up: the matrix no longer holds it | `GET /api/v1/projects/{project}/stakeholders` | architect | 200 | does not hold "self_test_<run>_as23 claims office" |

## AS-24 Project › Stakeholders: a stakeholder with no name, or added by the Stakeholder, is refused (negative)

The matrix's Add sent with no name; and by the project's Stakeholder.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no name | `POST /api/v1/projects/{project}/stakeholders` `{"power": "High"}` | architect | 400 | says "Give the stakeholder a name" |
| 2 | the Stakeholder adds one | `POST /api/v1/projects/{project}/stakeholders` `{"name": "self_test_<run>_as24 never"}` | report-viewer | refused (401, 403, 404) |  |
| 3 | the matrix holds none | `GET /api/v1/projects/{project}/stakeholders` | architect | 200 | does not hold "self_test_<run>_as24 never" |

## AS-25 Project › Key questions: ask, answer, accept, open again, remove (positive)

Key questions: asked by the Architect and read back, answered with a link, accepted by the project's Stakeholder (read back as accepted), opened again, removed.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | ask a key question | `POST /api/v1/projects/{project}/key-questions` `{"question": "self_test_<run>_as25 which claims system stays?"}` | architect | 200, 201 | keeps {kq} |
| 2 | the key questions hold it | `GET /api/v1/projects/{project}/key-questions` | architect | 200 | holds "self_test_<run>_as25 which claims system stays?" |
| 3 | the project page holds it too | `GET /api/v1/projects/{project}` | architect | 200 | holds "self_test_<run>_as25 which claims system stays?" |
| 4 | answer it, pointing to a page | `POST /api/v1/projects/{project}/key-questions/{kq}/answer` `{"answer": "<p>the portal stays</p>", "links": [{"url": "#/projects", "label": "the projects"}]}` | architect | 200 |  |
| 5 | the answer reads back | `GET /api/v1/projects/{project}/key-questions` | architect | 200 | holds "the portal stays" |
| 6 | the Stakeholder accepts it | `POST /api/v1/projects/{project}/key-questions/{kq}/decide` `{"decision": "accepted", "note": "self_test_<run>_as25 accepted"}` | report-viewer | 200 |  |
| 7 | it reads back accepted | `GET /api/v1/projects/{project}/key-questions` | architect | 200 | holds "self_test_<run>_as25 accepted" |
| 8 | open it again | `POST /api/v1/projects/{project}/key-questions/{kq}/reopen` `{"note": "more to say"}` | architect | 200 |  |
| 9 | clean-up: remove it | `DELETE /api/v1/projects/{project}/key-questions/{kq}` | super-admin | 200, 204 |  |
| 10 | clean-up: the key questions no longer hold it | `GET /api/v1/projects/{project}/key-questions` | architect | 200 | does not hold "self_test_<run>_as25 which claims system stays?" |

## AS-26 Project › Key questions: an empty question, or one asked by the Stakeholder, is refused (negative)

Key questions › Ask with nothing written; and asked by the project's Stakeholder.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | nothing written | `POST /api/v1/projects/{project}/key-questions` `{"question": "   "}` | architect | 400 | says "Write the question." |
| 2 | the Stakeholder asks one | `POST /api/v1/projects/{project}/key-questions` `{"question": "self_test_<run>_as26 never"}` | report-viewer | refused (401, 403, 404) |  |
| 3 | the key questions hold none | `GET /api/v1/projects/{project}/key-questions` | architect | 200 | does not hold "self_test_<run>_as26 never" |

## AS-27 Project › Canvases: make a canvas, add an item, copy it, compare, export, remove (positive)

Business Model Canvas: a canvas made and described, an item added to Key partners and changed, a working copy made and compared with it, exported for draw.io, then all removed.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | make a canvas | `POST /api/v1/projects/{project}/canvases` `{"name": "self_test_<run>_as27 canvas", "kind": "current"}` | architect | 200, 201 | keeps {cv} |
| 2 | describe it | `PUT /api/v1/projects/{project}/canvases/{cv}` `{"description": "the claims business today"}` | architect | 200 |  |
| 3 | add a key partner | `POST /api/v1/projects/{project}/canvases/{cv}/items` `{"block": "key_partners", "text": "self_test_<run>_as27 reinsurer"}` | architect | 200, 201 | keeps {item} |
| 4 | the canvases hold it, described | `GET /api/v1/projects/{project}/canvases` | architect | 200 | holds "self_test_<run>_as27 canvas"; holds "the claims business today" |
| 5 | change the item's note | `PUT /api/v1/projects/{project}/canvas-items/{item}` `{"note": "two of them"}` | architect | 200 |  |
| 6 | make a working copy | `POST /api/v1/projects/{project}/canvases/{cv}/copy` `{"kind": "working"}` | architect | 200, 201 | keeps {cv2} |
| 7 | compare the two | `GET /api/v1/projects/{project}/canvases/{cv}/compare/{cv2}` | architect | 200 |  |
| 8 | export it for draw.io | `GET /api/v1/projects/{project}/canvases/{cv}/export?format=drawio` | architect | 200 |  |
| 9 | clean-up: remove the item | `DELETE /api/v1/projects/{project}/canvas-items/{item}` | super-admin | 200, 204 |  |
| 10 | clean-up: remove the working copy | `DELETE /api/v1/projects/{project}/canvases/{cv2}` | super-admin | 200, 204 |  |
| 11 | clean-up: remove the canvas | `DELETE /api/v1/projects/{project}/canvases/{cv}` | super-admin | 200, 204 |  |
| 12 | clean-up: the canvases no longer hold it | `GET /api/v1/projects/{project}/canvases` | architect | 200 | does not hold "self_test_<run>_as27 canvas" |

## AS-28 Project › Canvases: canvases with missing data, a clash, a wrong export, and none there (negative)

A canvas with no name, a second with the same name, an item with no block or no text, an export in a format it does not make, a canvas that is not there, and one made by the Stakeholder.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no name | `POST /api/v1/projects/{project}/canvases` `{"kind": "current"}` | architect | 400 | says "Name the canvas." |
| 2 | one canvas | `POST /api/v1/projects/{project}/canvases` `{"name": "self_test_<run>_as28 canvas", "kind": "current"}` | architect | 200, 201 | keeps {cv} |
| 3 | a second with the same name | `POST /api/v1/projects/{project}/canvases` `{"name": "self_test_<run>_as28 canvas", "kind": "current"}` | architect | 409 | says "already" |
| 4 | an item with no block | `POST /api/v1/projects/{project}/canvases/{cv}/items` `{"text": "x"}` | architect | 400 | says "Choose the block." |
| 5 | an item with no text | `POST /api/v1/projects/{project}/canvases/{cv}/items` `{"block": "key_partners"}` | architect | 400 | says "Write the item." |
| 6 | export as svg | `GET /api/v1/projects/{project}/canvases/{cv}/export?format=svg` | architect | 400 | says "Export as pdf, pptx or drawio." |
| 7 | a canvas that is not there | `PUT /api/v1/projects/{project}/canvases/00000000-0000-0000-0000-000000000000` `{"description": "x"}` | architect | 404 | says "No such canvas" |
| 8 | the Stakeholder makes one | `POST /api/v1/projects/{project}/canvases` `{"name": "self_test_<run>_as28 never", "kind": "current"}` | report-viewer | refused (401, 403, 404) |  |
| 9 | no second canvas and none of the Stakeholder's | `GET /api/v1/projects/{project}/canvases` | architect | 200 | does not hold "self_test_<run>_as28 never" |
| 10 | clean-up: remove the canvas | `DELETE /api/v1/projects/{project}/canvases/{cv}` | super-admin | 200, 204 |  |

## AS-29 Project › Journeys: map a journey: a persona, a stage, a step; copy, compare, export, remove (positive)

Customer journey map: a journey made and given a persona, a stage and a step (with its emotion) added and changed, a working copy compared, exported for draw.io, then all removed.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | make a journey | `POST /api/v1/projects/{project}/journeys` `{"name": "self_test_<run>_as29 claim journey"}` | architect | 200, 201 | keeps {j} |
| 2 | give it a persona | `PUT /api/v1/projects/{project}/journeys/{j}` `{"persona": "a policyholder"}` | architect | 200 |  |
| 3 | add a stage | `POST /api/v1/projects/{project}/journeys/{j}/stages` `{"name": "self_test_<run>_as29 report the loss"}` | architect | 200, 201 | keeps {stage} |
| 4 | add a step to it, unhappy | `POST /api/v1/projects/{project}/journeys/{j}/items` `{"stage": "{stage}", "part": "step", "text": "self_test_<run>_as29 phones the call centre", "score": -1}` | architect | 200, 201 | keeps {step} |
| 5 | the journeys hold it with its persona | `GET /api/v1/projects/{project}/journeys` | architect | 200 | holds "self_test_<run>_as29 claim journey"; holds "a policyholder" |
| 6 | change the step's note | `PUT /api/v1/projects/{project}/journey-items/{step}` `{"note": "waits 20 minutes"}` | architect | 200 |  |
| 7 | make a working copy | `POST /api/v1/projects/{project}/journeys/{j}/copy` `{"kind": "working"}` | architect | 200, 201 | keeps {j2} |
| 8 | compare the two | `GET /api/v1/projects/{project}/journeys/{j}/compare/{j2}` | architect | 200 |  |
| 9 | export it for draw.io | `GET /api/v1/projects/{project}/journeys/{j}/export?format=drawio` | architect | 200 |  |
| 10 | clean-up: remove the step | `DELETE /api/v1/projects/{project}/journey-items/{step}` | super-admin | 200, 204 |  |
| 11 | clean-up: remove the stage | `DELETE /api/v1/projects/{project}/journey-stages/{stage}` | super-admin | 200, 204 |  |
| 12 | clean-up: remove the working copy | `DELETE /api/v1/projects/{project}/journeys/{j2}` | super-admin | 200, 204 |  |
| 13 | clean-up: remove the journey | `DELETE /api/v1/projects/{project}/journeys/{j}` | super-admin | 200, 204 |  |
| 14 | clean-up: the journeys no longer hold it | `GET /api/v1/projects/{project}/journeys` | architect | 200 | does not hold "self_test_<run>_as29 claim journey" |

## AS-30 Project › Journeys: journeys with missing data, a clash, an emotion out of range, and none there (negative)

A journey with no name, a second with the same name, a stage with no name, a step whose emotion is 5 or a word, a journey that is not there, and one made by the Stakeholder.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no name | `POST /api/v1/projects/{project}/journeys` `{}` | architect | 400 | says "Name the journey." |
| 2 | one journey | `POST /api/v1/projects/{project}/journeys` `{"name": "self_test_<run>_as30 journey"}` | architect | 200, 201 | keeps {j} |
| 3 | a second with the same name | `POST /api/v1/projects/{project}/journeys` `{"name": "self_test_<run>_as30 journey"}` | architect | 409 | says "already" |
| 4 | a stage with no name | `POST /api/v1/projects/{project}/journeys/{j}/stages` `{"name": ""}` | architect | 400 | says "Name the stage." |
| 5 | one stage | `POST /api/v1/projects/{project}/journeys/{j}/stages` `{"name": "self_test_<run>_as30 stage"}` | architect | 200, 201 | keeps {stage} |
| 6 | a step whose emotion is 5 | `POST /api/v1/projects/{project}/journeys/{j}/items` `{"stage": "{stage}", "part": "step", "text": "x", "score": 5}` | architect | 400 | says "The emotion is from -2" |
| 7 | a step whose emotion is a word | `POST /api/v1/projects/{project}/journeys/{j}/items` `{"stage": "{stage}", "part": "step", "text": "x", "score": "sad"}` | architect | 400 | says "whole number" |
| 8 | a journey that is not there | `PUT /api/v1/projects/{project}/journeys/00000000-0000-0000-0000-000000000000` `{"persona": "x"}` | architect | 404 | says "No such journey" |
| 9 | the Stakeholder makes one | `POST /api/v1/projects/{project}/journeys` `{"name": "self_test_<run>_as30 never"}` | report-viewer | refused (401, 403, 404) |  |
| 10 | none of the refused ones were saved | `GET /api/v1/projects/{project}/journeys` | architect | 200 | does not hold "self_test_<run>_as30 never" |
| 11 | clean-up: remove the stage | `DELETE /api/v1/projects/{project}/journey-stages/{stage}` | super-admin | 200, 204 |  |
| 12 | clean-up: remove the journey | `DELETE /api/v1/projects/{project}/journeys/{j}` | super-admin | 200, 204 |  |

## AS-31 Project › Principles: add an area and a principle, change it, remove both (positive)

Principles: an area added, a principle in it with its statement, its rationale changed and read back on the project page, then the principle and the area removed.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | add an area | `POST /api/v1/projects/{project}/principle-areas` `{"name": "self_test_<run>_as31 data"}` | architect | 200 |  |
| 2 | add a principle in it | `POST /api/v1/projects/{project}/principles` `{"name": "self_test_<run>_as31 one source of truth", "area": "self_test_<run>_as31 data", "statement": "<p>each fact kept once</p>"}` | architect | 200, 201 | keeps {pr} |
| 3 | change its rationale | `PUT /api/v1/projects/{project}/principles/{pr}` `{"name": "self_test_<run>_as31 one source of truth", "rationale": "<p>fewer reconciliations</p>"}` | architect | 200 |  |
| 4 | the project page holds it with its rationale | `GET /api/v1/projects/{project}` | architect | 200 | holds "self_test_<run>_as31 one source of truth"; holds "fewer reconciliations" |
| 5 | clean-up: remove the principle | `DELETE /api/v1/projects/{project}/principles/{pr}` | super-admin | 200, 204 |  |
| 6 | clean-up: remove the area | `POST /api/v1/projects/{project}/principle-areas` `{"name": "self_test_<run>_as31 data", "remove": true}` | architect | 200 |  |
| 7 | clean-up: the project page no longer holds either | `GET /api/v1/projects/{project}` | architect | 200 | does not hold "self_test_<run>_as31 one source of truth" |

## AS-32 Project › Principles: a principle with no name, or added by the Stakeholder, is refused (negative)

Principles › Add with no name; and by the project's Stakeholder.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no name | `POST /api/v1/projects/{project}/principles` `{"statement": "<p>x</p>"}` | architect | 400 | says "Give the principle a name." |
| 2 | the Stakeholder adds one | `POST /api/v1/projects/{project}/principles` `{"name": "self_test_<run>_as32 never"}` | report-viewer | refused (401, 403, 404) |  |
| 3 | the project page holds none | `GET /api/v1/projects/{project}` | architect | 200 | does not hold "self_test_<run>_as32 never" |

## AS-33 Project › Standards: add a standard, make it Active, take it out (positive)

Standards: one added and read back, its status and source changed and read back, then taken out.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the standards listed | `GET /api/v1/projects/{project}/standards` | architect | 200 |  |
| 2 | add a standard | `POST /api/v1/projects/{project}/standards` `{"name": "self_test_<run>_as33 TLS 1.3", "area": "Technology"}` | architect | 200, 201 | keeps {std} |
| 3 | make it Active | `PUT /api/v1/projects/{project}/standards/{std}` `{"name": "self_test_<run>_as33 TLS 1.3", "status": "Active", "source": "security office"}` | architect | 200 |  |
| 4 | the standards hold it, Active | `GET /api/v1/projects/{project}/standards` | architect | 200 | an item with name = "self_test_<run>_as33 TLS 1.3", status = "Active" |
| 5 | clean-up: take it out | `DELETE /api/v1/projects/{project}/standards/{std}` | super-admin | 200, 204 |  |
| 6 | clean-up: the standards no longer hold it | `GET /api/v1/projects/{project}/standards` | architect | 200 | does not hold "self_test_<run>_as33 TLS 1.3" |

## AS-34 Project › Standards: a standard with no name, or added by the Stakeholder, is refused (negative)

Standards › Add with no name; and by the project's Stakeholder.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no name | `POST /api/v1/projects/{project}/standards` `{"area": "Technology"}` | architect | 400 | says "Give the standard a name." |
| 2 | the Stakeholder adds one | `POST /api/v1/projects/{project}/standards` `{"name": "self_test_<run>_as34 never"}` | report-viewer | refused (401, 403, 404) |  |
| 3 | the standards hold none | `GET /api/v1/projects/{project}/standards` | architect | 200 | does not hold "self_test_<run>_as34 never" |

## AS-35 Project › Organisation: add a person, change their role, take them out (positive)

The project organisation: a person added as Reviewer, made Lead reviewer and read back, then taken out.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | add a person | `POST /api/v1/projects/{project}/organisation` `{"name": "self_test_<run>_as35 Thandi", "role": "Reviewer"}` | architect | 200, 201 | keeps {who} |
| 2 | the organisation holds them as Reviewer | `GET /api/v1/projects/{project}/organisation` | architect | 200 | an item with name = "self_test_<run>_as35 Thandi", role = "Reviewer" |
| 3 | make them Lead reviewer | `PUT /api/v1/projects/{project}/organisation/{who}` `{"name": "self_test_<run>_as35 Thandi", "role": "Lead reviewer"}` | architect | 200 |  |
| 4 | the organisation holds them as Lead reviewer | `GET /api/v1/projects/{project}/organisation` | architect | 200 | an item with name = "self_test_<run>_as35 Thandi", role = "Lead reviewer" |
| 5 | clean-up: take them out | `DELETE /api/v1/projects/{project}/organisation/{who}` | super-admin | 200, 204 |  |
| 6 | clean-up: the organisation no longer holds them | `GET /api/v1/projects/{project}/organisation` | architect | 200 | does not hold "self_test_<run>_as35 Thandi" |

## AS-36 Project › Organisation: a person with no name, or added by the Stakeholder, is refused (negative)

Organisation › Add with no name; and by the project's Stakeholder.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no name | `POST /api/v1/projects/{project}/organisation` `{"role": "Reviewer"}` | architect | 400 | says "Give the person's name." |
| 2 | the Stakeholder adds one | `POST /api/v1/projects/{project}/organisation` `{"name": "self_test_<run>_as36 never"}` | report-viewer | refused (401, 403, 404) |  |
| 3 | the organisation holds none | `GET /api/v1/projects/{project}/organisation` | architect | 200 | does not hold "self_test_<run>_as36 never" |

## AS-37 Project › Governance: log a risk, change it, send it for approval, read its history, take it out (positive)

The governance log: a risk logged and read back, its owner changed and read back, sent for approval (409 when nobody signs off in the project), its history read, taken out; and a kind of record of the project's own added and removed.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | log a risk | `POST /api/v1/projects/{project}/governance` `{"kind": "Risk", "title": "self_test_<run>_as37 vendor exit"}` | architect | 200, 201 | keeps {rec} |
| 2 | give it an owner | `PUT /api/v1/projects/{project}/governance/{rec}` `{"owner": "self_test_<run>_as37 owner"}` | architect | 200 |  |
| 3 | the log holds it with its owner | `GET /api/v1/projects/{project}/governance` | architect | 200 | holds "self_test_<run>_as37 vendor exit"; holds "self_test_<run>_as37 owner" |
| 4 | send it for approval | `POST /api/v1/projects/{project}/governance/{rec}/approval` `{"action": "send", "note": "self_test_<run>_as37"}` | architect | 200, 409 |  |
| 5 | its history | `GET /api/v1/projects/{project}/governance/{rec}/history` | architect | 200 |  |
| 6 | add a kind of record | `POST /api/v1/projects/{project}/governance` `{"new_kind": {"name": "self_test_<run>_as37 kind"}}` | architect | 200, 201 |  |
| 7 | the log offers the kind | `GET /api/v1/projects/{project}/governance` | architect | 200 | holds "self_test_<run>_as37 kind" |
| 8 | remove the kind | `POST /api/v1/projects/{project}/governance` `{"remove_kind": "self_test_<run>_as37 kind"}` | architect | 200, 201 |  |
| 9 | clean-up: take the risk out | `DELETE /api/v1/projects/{project}/governance/{rec}` | super-admin | 200, 204 |  |
| 10 | clean-up: the log no longer holds it | `GET /api/v1/projects/{project}/governance` | architect | 200 | does not hold "self_test_<run>_as37 vendor exit" |

## AS-38 Project › Governance: a record with no title or a kind not offered, or by the Stakeholder (negative)

The governance log's Add with no title, with a kind the project does not have, and by the Stakeholder.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no title | `POST /api/v1/projects/{project}/governance` `{"kind": "Risk"}` | architect | 400 | says "Give the record a title." |
| 2 | a kind that is not one | `POST /api/v1/projects/{project}/governance` `{"kind": "self_test_<run>_as38 nonsense", "title": "self_test_<run>_as38 never"}` | architect | 400 | says "The kind is one of" |
| 3 | the Stakeholder logs one | `POST /api/v1/projects/{project}/governance` `{"kind": "Risk", "title": "self_test_<run>_as38 never"}` | report-viewer | refused (401, 403, 404) |  |
| 4 | the log holds none | `GET /api/v1/projects/{project}/governance` | architect | 200 | does not hold "self_test_<run>_as38 never" |

## AS-39 Project › Calendar: add an event, change it, download the calendar, delete it (positive)

The project calendar: an event added and read back on its day, its notes changed and read back, the calendar downloaded as an .ics file holding it, then deleted.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | add an event | `POST /api/v1/calendars/{project}` `{"topic": "self_test_<run>_as39 design review", "starts_on": "2026-12-01"}` | architect | 200, 201 | keeps {ev} |
| 2 | the calendar holds it on its day | `GET /api/v1/calendars/{project}` | architect | 200 | an item with topic = "self_test_<run>_as39 design review", starts_on = "2026-12-01" |
| 3 | change its notes | `PUT /api/v1/calendars/{project}/events/{ev}` `{"notes": "self_test_<run>_as39 bring the gaps"}` | architect | 200 |  |
| 4 | the calendar holds the notes | `GET /api/v1/calendars/{project}` | architect | 200 | holds "self_test_<run>_as39 bring the gaps" |
| 5 | download it as a calendar file | `GET /api/v1/calendars/{project}/ics` | architect | 200 | holds "self_test_<run>_as39 design review" |
| 6 | clean-up: delete it | `DELETE /api/v1/calendars/{project}/events/{ev}` | super-admin | 200, 204 |  |
| 7 | clean-up: the calendar no longer holds it | `GET /api/v1/calendars/{project}` | architect | 200 | does not hold "self_test_<run>_as39 design review" |

## AS-40 Project › Calendar: an event with no topic, or added by the Stakeholder, is refused (negative)

The calendar's Add with no topic; and by the project's Stakeholder.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no topic | `POST /api/v1/calendars/{project}` `{"starts_on": "2026-12-01"}` | architect | 400 | says "Give the event a topic." |
| 2 | the Stakeholder adds one | `POST /api/v1/calendars/{project}` `{"topic": "self_test_<run>_as40 never", "starts_on": "2026-12-01"}` | report-viewer | refused (401, 403, 404) |  |
| 3 | the calendar holds none | `GET /api/v1/calendars/{project}` | architect | 200 | does not hold "self_test_<run>_as40 never" |

## AS-41 Project › Tracking sheets: make a sheet, describe it, download it, delete it (positive)

Tracking sheets: one made with two columns and read back, described, downloaded as Excel, deleted.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | make a sheet | `POST /api/v1/tracking-sheets/{project}` `{"name": "self_test_<run>_as41 actions", "columns": ["Name", "Owner"]}` | architect | 200, 201 | keeps {sheet} |
| 2 | read it: its name and columns | `GET /api/v1/tracking-sheets/{project}/{sheet}` | architect | 200 | holds "self_test_<run>_as41 actions"; holds "Owner" |
| 3 | describe it | `PUT /api/v1/tracking-sheets/{project}/{sheet}` `{"description": "self_test_<run>_as41 weekly"}` | architect | 200 |  |
| 4 | it reads back described | `GET /api/v1/tracking-sheets/{project}/{sheet}` | architect | 200 | holds "self_test_<run>_as41 weekly" |
| 5 | download it as Excel | `GET /api/v1/tracking-sheets/{project}/{sheet}/xlsx` | architect | 200 |  |
| 6 | clean-up: delete it | `DELETE /api/v1/tracking-sheets/{project}/{sheet}` | super-admin | 200, 204 |  |
| 7 | clean-up: the sheets no longer hold it | `GET /api/v1/tracking-sheets/{project}` | architect | 200 | does not hold "self_test_<run>_as41 actions" |

## AS-42 Project › Tracking sheets: a sheet with no name, or made by the Stakeholder, is refused (negative)

Tracking sheets › New with no name; and by the project's Stakeholder.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no name | `POST /api/v1/tracking-sheets/{project}` `{"columns": ["Name"]}` | architect | 400 | says "Give the sheet a name." |
| 2 | the Stakeholder makes one | `POST /api/v1/tracking-sheets/{project}` `{"name": "self_test_<run>_as42 never"}` | report-viewer | refused (401, 403, 404) |  |
| 3 | the sheets hold none | `GET /api/v1/tracking-sheets/{project}` | architect | 200 | does not hold "self_test_<run>_as42 never" |

## AS-43 Project › Repository: tag the repository, upload a file, rename it, replace it, zip, remove (positive)

The project repository: a tag made and read, a file uploaded and listed, renamed and read back, replaced with a second version, the documents' zip made in the background, then the file and the tag removed.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | tag the repository | `POST /api/v1/projects/{project}/repo-tags` `{"name": "self_test_<run>_as43 tag"}` | architect | 200, 201 | keeps {tag} |
| 2 | read the tag | `GET /api/v1/projects/{project}/repo-tags/{tag}` | architect | 200 | holds "self_test_<run>_as43 tag" |
| 3 | upload a file | `POST /api/v1/projects/{project}/other-uploads` (uploads deliveries/good.xlsx) | architect | 200, 201 | keeps {up} |
| 4 | name it | `PUT /api/v1/projects/{project}/other-uploads/{up}` `{"title": "self_test_<run>_as43 file"}` | architect | 200 |  |
| 5 | the uploads hold it by its name | `GET /api/v1/projects/{project}/other-uploads` | architect | 200 | holds "self_test_<run>_as43 file" |
| 6 | replace it with a second version | `POST /api/v1/projects/{project}/other-uploads/{up}/replace` (uploads uploads/document-v2.pdf) | architect | 200, 201 |  |
| 7 | the documents' zip, in the background | `GET /api/v1/projects/{project}/repo-zip?background=true` | architect | 200, 202 | waits for done; keeps {ztask} |
| 8 | clean-up: delete the file | `DELETE /api/v1/projects/{project}/other-uploads/{up}` | super-admin | 200, 204 |  |
| 9 | clean-up: the uploads no longer hold it | `GET /api/v1/projects/{project}/other-uploads` | architect | 200 | does not hold "self_test_<run>_as43 file" |
| 10 | clean-up: remove the tag | `DELETE /api/v1/projects/{project}/repo-tags/{tag}` | super-admin | 200, 204 |  |
| 11 | clean-up: the tag is gone | `GET /api/v1/projects/{project}/repo-tags/{tag}` | architect | 404 |  |

## AS-44 Project › Repository: a tag by the Stakeholder, and a tag or file that is not there (negative)

The repository's Tag by the project's Stakeholder; a tag and an upload that do not exist.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the Stakeholder tags it | `POST /api/v1/projects/{project}/repo-tags` `{"name": "self_test_<run>_as44 never"}` | report-viewer | refused (401, 403, 404) |  |
| 2 | a tag that is not there | `GET /api/v1/projects/{project}/repo-tags/00000000-0000-0000-0000-000000000000` | architect | 404 |  |
| 3 | rename an upload that is not there | `PUT /api/v1/projects/{project}/other-uploads/00000000-0000-0000-0000-000000000000` `{"title": "self_test_<run>_as44 never"}` | architect | 404 |  |

## AS-45 Project › Placeholder views: add a placeholder view, rename it, remove it (positive)

Views › Add a placeholder: added and read back on the project page, renamed and read back, removed.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | add a placeholder view | `POST /api/v1/projects/{project}/placeholder-views` `{"name": "self_test_<run>_as45 target state", "kind": "text", "description": "to be drawn"}` | architect | 200, 201 | keeps {ph} |
| 2 | the project page holds it | `GET /api/v1/projects/{project}` | architect | 200 | holds "self_test_<run>_as45 target state" |
| 3 | rename it | `PUT /api/v1/projects/{project}/placeholder-views/{ph}` `{"name": "self_test_<run>_as45 target state 2028"}` | architect | 200 |  |
| 4 | the project page holds the new name | `GET /api/v1/projects/{project}` | architect | 200 | holds "self_test_<run>_as45 target state 2028" |
| 5 | clean-up: remove it | `DELETE /api/v1/projects/{project}/placeholder-views/{ph}` | architect | 200, 204 |  |
| 6 | clean-up: the project page no longer holds it | `GET /api/v1/projects/{project}` | architect | 200 | does not hold "self_test_<run>_as45 target state" |

## AS-46 Project › Placeholder views: a placeholder view added by the Stakeholder is refused (negative)

Views › Add a placeholder, as the project's Stakeholder.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the Stakeholder adds one | `POST /api/v1/projects/{project}/placeholder-views` `{"name": "self_test_<run>_as46 never", "kind": "text"}` | report-viewer | refused (401, 403, 404) |  |
| 2 | the project page holds none | `GET /api/v1/projects/{project}` | architect | 200 | does not hold "self_test_<run>_as46 never" |

## AS-47 Project › Reference: add a folder to Reference, read it, take it away (positive)

Reference: a folder added and read back, then taken away and Reference read again.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | add a folder | `POST /api/v1/projects/{project}/reference/folders` `{"path": "self_test_<run>_as47 regulations"}` | architect | 200, 201 | keeps {folder} |
| 2 | Reference holds it | `GET /api/v1/projects/{project}/reference` | architect | 200 | holds "self_test_<run>_as47 regulations" |
| 3 | clean-up: take it away | `POST /api/v1/projects/{project}/reference/folders` `{"path": "{folder}", "delete": true}` | architect | 200, 201 |  |
| 4 | clean-up: Reference no longer holds it | `GET /api/v1/projects/{project}/reference` | architect | 200 | does not hold "self_test_<run>_as47 regulations" |

## AS-48 Project › Reference: a folder added by the Stakeholder is refused (negative)

Reference › Add a folder, as the project's Stakeholder.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the Stakeholder adds one | `POST /api/v1/projects/{project}/reference/folders` `{"path": "self_test_<run>_as48 never"}` | report-viewer | refused (401, 403, 404) |  |
| 2 | Reference holds none | `GET /api/v1/projects/{project}/reference` | architect | 200 | does not hold "self_test_<run>_as48 never" |

## AS-49 Admin › Webhooks: add a webhook (off), rename it, read its deliveries, delete it (positive)

System Admin › Webhooks: one added switched off (its address never resolves), renamed and read back, its deliveries read, deleted.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | add a webhook, switched off | `POST /api/v1/admin/webhooks` `{"name": "self_test_<run>_as49 hook", "url": "https://self-test-<run>.invalid/hook", "kinds": [], "enabled": false}` | super-admin | 200, 201 | keeps {hook} |
| 2 | the webhooks hold it, off | `GET /api/v1/admin/webhooks` | super-admin | 200 | an item with name = "self_test_<run>_as49 hook", enabled = false |
| 3 | rename it | `PATCH /api/v1/admin/webhooks/{hook}` `{"name": "self_test_<run>_as49 hook renamed"}` | super-admin | 200 |  |
| 4 | the webhooks hold the new name | `GET /api/v1/admin/webhooks` | super-admin | 200 | holds "self_test_<run>_as49 hook renamed" |
| 5 | its deliveries (none) | `GET /api/v1/admin/webhooks/{hook}/deliveries` | super-admin | 200 |  |
| 6 | clean-up: delete it | `DELETE /api/v1/admin/webhooks/{hook}` | super-admin | 200, 204 |  |
| 7 | clean-up: the webhooks no longer hold it | `GET /api/v1/admin/webhooks` | super-admin | 200 | does not hold "self_test_<run>_as49 hook" |

## AS-50 Admin › Webhooks: a webhook with missing or wrong data, or by an Architect, is refused (negative)

Webhooks › Add with no name, an address that is not a web address, a kind of event that is not one; and by an Architect.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no name | `POST /api/v1/admin/webhooks` `{"url": "https://self-test-<run>.invalid/hook"}` | super-admin | 400 | says "Give the webhook a name." |
| 2 | an address that is not a web address | `POST /api/v1/admin/webhooks` `{"name": "self_test_<run>_as50 never", "url": "ftp://nowhere"}` | super-admin | 400 | says "The address starts with https://" |
| 3 | a kind of event that is not one | `POST /api/v1/admin/webhooks` `{"name": "self_test_<run>_as50 never", "url": "https://self-test-<run>.invalid/hook", "kinds": ["no.such.kind"]}` | super-admin | 400 | says "Unknown kinds" |
| 4 | an Architect adds one | `POST /api/v1/admin/webhooks` `{"name": "self_test_<run>_as50 never", "url": "https://self-test-<run>.invalid/no"}` | architect | refused (401, 403, 404) |  |
| 5 | the webhooks hold none | `GET /api/v1/admin/webhooks` | super-admin | 200 | does not hold "self_test_<run>_as50 never" |

## AS-51 Admin › Sites: add a site, change its note, remove it (positive)

The sites list (Farm): a site added (an address that never resolves) and read back, its note changed and read back, removed.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | add a site | `POST /api/v1/sites` `{"name": "self_test_<run>_as51 site", "url": "https://self-test-<run>.invalid", "note": "first"}` | super-admin | 200, 201 | keeps {site} |
| 2 | the sites hold it | `GET /api/v1/sites` | super-admin | 200 | an item with name = "self_test_<run>_as51 site", url = "https://self-test-<run>.invalid" |
| 3 | change its note | `PUT /api/v1/sites/{site}` `{"note": "self_test_<run>_as51 the DR site"}` | super-admin | 200 |  |
| 4 | the sites hold the new note | `GET /api/v1/sites` | super-admin | 200 | holds "self_test_<run>_as51 the DR site" |
| 5 | clean-up: remove it | `DELETE /api/v1/sites/{site}` | super-admin | 200, 204 |  |
| 6 | clean-up: the sites no longer hold it | `GET /api/v1/sites` | super-admin | 200 | does not hold "self_test_<run>_as51 site" |

## AS-52 Admin › Sites: a site with missing or wrong data, not there, or by an Architect (negative)

Sites › Add with no name and with an address that is not one; a site that does not exist; and by an Architect.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no name | `POST /api/v1/sites` `{"url": "https://self-test-<run>.invalid"}` | super-admin | 400 | says "Give the site a name" |
| 2 | an address that is not one | `POST /api/v1/sites` `{"name": "self_test_<run>_as52 never", "url": "not an address"}` | super-admin | 400 | says "The address is the site's web address" |
| 3 | a site that is not there | `PUT /api/v1/sites/00000000-0000-0000-0000-000000000000` `{"note": "x"}` | super-admin | 404 | says "No such site." |
| 4 | an Architect adds one | `POST /api/v1/sites` `{"name": "self_test_<run>_as52 never", "url": "https://self-test-<run>.invalid/no"}` | architect | refused (401, 403, 404) |  |
| 5 | the sites hold none | `GET /api/v1/sites` | super-admin | 200 | does not hold "self_test_<run>_as52 never" |

## AS-53 Admin › Alerting: add a check of your own, change its levels, silence it, remove it (positive)

System Admin › Alerting: a SQL check added and read back with its levels, the levels changed, silenced for a minute, removed.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | add a check | `POST /api/v1/admin/alerting/custom` `{"key": "self_test_<run>_as53", "name": "self_test_<run>_as53 check", "kind": "sql", "target": "SELECT 1", "warning": 5, "critical": 10}` | super-admin | 200 |  |
| 2 | the alerting page holds it | `GET /api/v1/admin/alerting` | super-admin | 200 | holds "self_test_<run>_as53 check" |
| 3 | change its levels | `POST /api/v1/admin/alerting/custom:self_test_<run>_as53/config` `{"warning": 6, "critical": 12}` | super-admin | 200 |  |
| 4 | silence it for a minute | `POST /api/v1/admin/alerting/silence` `{"key": "custom:self_test_<run>_as53", "minutes": 1, "reason": "an API scenario"}` | super-admin | 200 |  |
| 5 | clean-up: remove it | `POST /api/v1/admin/alerting/custom:self_test_<run>_as53/delete` `{}` | super-admin | 200 |  |
| 6 | clean-up: the alerting page no longer holds it | `GET /api/v1/admin/alerting` | super-admin | 200 | does not hold "self_test_<run>_as53 check" |

## AS-54 Admin › Alerting: a check added by an Architect is refused (negative)

Alerting › Add a check, as an Architect.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | an Architect adds one | `POST /api/v1/admin/alerting/custom` `{"key": "self_test_<run>_as54", "name": "self_test_<run>_as54 never", "kind": "sql", "target": "SELECT 1"}` | architect | refused (401, 403, 404) |  |
| 2 | the alerting page holds none | `GET /api/v1/admin/alerting` | super-admin | 200 | does not hold "self_test_<run>_as54 never" |

## AS-55 Admin › Role mappings: map a Keycloak role to Auditor, take it away (positive)

Access › Role mappings: a Keycloak role nobody has mapped to Auditor and read back, then taken away.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | map the role | `POST /api/v1/role-mappings` `{"keycloak_role": "self_test_<run>_as55_role", "app_role": "auditor"}` | super-admin | 200, 201 | keeps {map} |
| 2 | the mappings hold it, to Auditor | `GET /api/v1/role-mappings` | super-admin | 200 | an item with keycloak_role = "self_test_<run>_as55_role", app_role = "auditor" |
| 3 | clean-up: take it away | `DELETE /api/v1/role-mappings/{map}` | super-admin | 200, 204 |  |
| 4 | clean-up: the mappings no longer hold it | `GET /api/v1/role-mappings` | super-admin | 200 | does not hold "self_test_<run>_as55_role" |

## AS-56 Admin › Role mappings: a mapping to a role that is not one, or by an Architect, is refused (negative)

Role mappings › Add to an application role that does not exist; and by an Architect.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | a role that is not one | `POST /api/v1/role-mappings` `{"keycloak_role": "self_test_<run>_as56_role", "app_role": "wizard"}` | super-admin | 400 | says "is not a global role" |
| 2 | an Architect maps one | `POST /api/v1/role-mappings` `{"keycloak_role": "self_test_<run>_as56_role", "app_role": "auditor"}` | architect | refused (401, 403, 404) |  |
| 3 | the mappings hold none | `GET /api/v1/role-mappings` | super-admin | 200 | does not hold "self_test_<run>_as56_role" |

## AS-57 Admin › API harness: call the API as yourself, save a case, delete it (positive)

Self-test › API harness: one call made, a case saved and read back, deleted.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | one call as yourself | `POST /api/v1/admin/api-harness/call` `{"method": "get", "path": "/api/v1/me", "as": "me"}` | super-admin | 200 |  |
| 2 | save a case | `POST /api/v1/admin/api-harness/cases` `{"name": "self_test_<run>_as57 case", "method": "get", "path": "/api/v1/me", "as": "super-admin", "expect_status": 200}` | super-admin | 200, 201 | keeps {case} |
| 3 | the cases hold it | `GET /api/v1/admin/api-harness/cases` | super-admin | 200 | an item with name = "self_test_<run>_as57 case", path = "/api/v1/me" |
| 4 | clean-up: delete it | `DELETE /api/v1/admin/api-harness/cases/{case}` | super-admin | 200, 204 |  |
| 5 | clean-up: the cases no longer hold it | `GET /api/v1/admin/api-harness/cases` | super-admin | 200 | does not hold "self_test_<run>_as57 case" |

## AS-58 Admin › API harness: the harness used by an Architect is refused (negative)

API harness › Call and Save case, as an Architect.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | an Architect makes a call | `POST /api/v1/admin/api-harness/call` `{"method": "get", "path": "/api/v1/me"}` | architect | refused (401, 403, 404) |  |
| 2 | an Architect saves a case | `POST /api/v1/admin/api-harness/cases` `{"name": "self_test_<run>_as58 never", "method": "get", "path": "/api/v1/me"}` | architect | refused (401, 403, 404) |  |
| 3 | the cases hold none | `GET /api/v1/admin/api-harness/cases` | super-admin | 200 | does not hold "self_test_<run>_as58 never" |

## AS-59 Service desk: raise a request, comment, add a file, set its priority, cancel it (positive)

Service desk, as an Architect: a request raised and read back, a comment and a file added and read back, its priority set by the desk and read back, then cancelled by the one who asked (requests are never deleted: cancelled is where a test's ends, and it is listed as cancelled).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | raise a request | `POST /api/v1/service-desk/tickets` `{"type": "other", "title": "self_test_<run>_as59 request", "priority": "low", "fields": {"what": "self_test_<run>_as59: nothing, a test"}}` | architect | 200, 201 | keeps {ticket} |
| 2 | read it: the title and priority | `GET /api/v1/service-desk/tickets/{ticket}` | architect | 200 | title = "self_test_<run>_as59 request"; priority = "low" |
| 3 | comment on it | `POST /api/v1/service-desk/tickets/{ticket}/comment` `{"note": "self_test_<run>_as59 comment"}` | architect | 200, 201 |  |
| 4 | add a file | `POST /api/v1/service-desk/tickets/{ticket}/files` (uploads deliveries/good.xlsx) | architect | 200, 201 | keeps {file} |
| 5 | it reads back with the comment and the file | `GET /api/v1/service-desk/tickets/{ticket}` | architect | 200 | holds "self_test_<run>_as59 comment"; holds "good.xlsx" |
| 6 | download the file | `GET /api/v1/service-desk/tickets/{ticket}/files/{file}` | architect | 200 |  |
| 7 | the desk sets its priority | `POST /api/v1/service-desk/tickets/{ticket}/priority` `{"priority": "normal"}` | super-admin | 200 |  |
| 8 | it reads back at normal priority | `GET /api/v1/service-desk/tickets/{ticket}` | architect | 200 | priority = "normal" |
| 9 | clean-up: cancel it | `POST /api/v1/service-desk/tickets/{ticket}/cancel` `{"note": "self_test_<run>_as59: done with"}` | architect | 200 |  |
| 10 | clean-up: it reads back cancelled | `GET /api/v1/service-desk/tickets/{ticket}` | architect | 200 | status = "cancelled" |

## AS-60 Service desk: a request with a wrong priority or type, or cancelled by another, is refused (negative)

Service desk › Raise with a priority that is not one and a type that does not exist; and a Report Viewer cancelling an Architect's request.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | a priority that is not one | `POST /api/v1/service-desk/tickets` `{"type": "other", "title": "self_test_<run>_as60 never", "priority": "urgent!", "fields": {"what": "x"}}` | architect | 400 | says "priority: one of" |
| 2 | a type that does not exist | `POST /api/v1/service-desk/tickets` `{"type": "no-such-type", "title": "self_test_<run>_as60 never"}` | architect | 404 | says "No request type" |
| 3 | the Architect raises one | `POST /api/v1/service-desk/tickets` `{"type": "other", "title": "self_test_<run>_as60 request", "priority": "low", "fields": {"what": "self_test_<run>_as60: a test"}}` | architect | 200, 201 | keeps {ticket} |
| 4 | a Report Viewer cancels it | `POST /api/v1/service-desk/tickets/{ticket}/cancel` `{"note": "no"}` | report-viewer | refused (401, 403, 404) |  |
| 5 | it is not cancelled | `GET /api/v1/service-desk/tickets/{ticket}` | architect | 200 | does not hold ""status": "cancelled"" |
| 6 | none of the refused ones was raised | `GET /api/v1/service-desk/tickets?view=mine&status=all` | architect | 200 | does not hold "self_test_<run>_as60 never" |
| 7 | clean-up: the Architect cancels it | `POST /api/v1/service-desk/tickets/{ticket}/cancel` `{"note": "done"}` | architect | 200 |  |

## AS-61 Surveys: draft a survey, delete it (positive)

Surveys › New: a draft made and read back in the list, then deleted.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | make a draft | `POST /api/v1/surveys` `{"title": "self_test_<run>_as61 survey", "description": "an API scenario"}` | super-admin | 200, 201 | keeps {survey} |
| 2 | the surveys hold it | `GET /api/v1/surveys` | super-admin | 200 | holds "self_test_<run>_as61 survey" |
| 3 | clean-up: delete it | `DELETE /api/v1/surveys/{survey}` | super-admin | 200, 204 |  |
| 4 | clean-up: the surveys no longer hold it | `GET /api/v1/surveys` | super-admin | 200 | does not hold "self_test_<run>_as61 survey" |

## AS-62 Surveys: a survey with no title, or by a Report Viewer, is refused (negative)

Surveys › New with no title; and by a Report Viewer.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no title | `POST /api/v1/surveys` `{"description": "x"}` | super-admin | 400 | says "Give the survey a title." |
| 2 | a Report Viewer makes one | `POST /api/v1/surveys` `{"title": "self_test_<run>_as62 never"}` | report-viewer | refused (401, 403, 404) |  |
| 3 | the surveys hold none | `GET /api/v1/surveys` | super-admin | 200 | does not hold "self_test_<run>_as62 never" |

## AS-63 Admin › Background jobs: ask the job runner for a heartbeat and follow it to its end (positive)

System Admin › Jobs: a heartbeat job queued and followed until it has succeeded (it makes nothing to remove).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | queue a heartbeat | `POST /api/v1/jobs/heartbeat` `{"note": "self_test_<run>_as63"}` | super-admin | 200, 202 | waits for succeeded; keeps {job} |
| 2 | the job reads back succeeded | `GET /api/v1/jobs/{job}` | super-admin | 200 | status = "succeeded" |

## AS-64 Admin: administration pages used by an Architect are refused (negative)

Settings, job slots, the database's upkeep and the SQL window, each asked for by an Architect: refused, nothing changed.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | save the settings | `PUT /api/v1/admin/settings` `{}` | architect | refused (401, 403, 404) |  |
| 2 | change the job slots | `PUT /api/v1/jobs/slots` `{}` | architect | refused (401, 403, 404) |  |
| 3 | check every database | `POST /api/v1/admin/db-maintenance/check` `{}` | architect | refused (401, 403, 404) |  |
| 4 | run a query in the SQL window | `POST /api/v1/sql/query` `{"database": "", "sql": "SELECT 1"}` | architect | refused (401, 403, 404) |  |

## AS-65 Admin › Database upkeep: previews of a table and a session that are not there (negative)

Database upkeep › Compact and Stop session, previewed for a table and a session that do not exist: refused with a reason, nothing compacted or stopped.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | compact a table that is not there | `POST /api/v1/admin/db-maintenance/compact-preview` `{"database": "self_test_<run>_as65", "table": "none"}` | super-admin | 400 |  |
| 2 | stop a session that is not there | `POST /api/v1/admin/db-maintenance/stop-preview` `{"pid": 0}` | super-admin | 400 |  |

## AS-66 Model › People: give someone a role on a model, then take it away (positive)

Model › People: the run's Architect given Report Viewer on the run's second model and read back, then the role taken away and the people read again.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | give the role | `POST /api/v1/models/{other_model}/people` `{"username": "svc-self-test-<run>-architect", "role": "report-viewer"}` | super-admin | 200, 201 |  |
| 2 | the people hold them as Report Viewer | `GET /api/v1/models/{other_model}/people` | super-admin | 200 | an item with username = "svc-self-test-<run>-architect", role = "report-viewer" |
| 3 | clean-up: take the role away | `DELETE /api/v1/models/{other_model}/people/svc-self-test-<run>-architect?role=report-viewer` | super-admin | 200, 204 |  |
| 4 | clean-up: the people no longer hold them with it | `GET /api/v1/models/{other_model}/people` | super-admin | 200 | no item with username = "svc-self-test-<run>-architect", role = "report-viewer" |

## AS-67 Model › People: a role given by an Architect is refused (negative)

Model › People › Add, as an Architect who is not its Model Admin.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | an Architect gives a role | `POST /api/v1/models/{other_model}/people` `{"username": "svc-self-test-<run>-architect", "role": "report-viewer"}` | architect | refused (401, 403, 404) |  |
| 2 | the people do not hold it | `GET /api/v1/models/{other_model}/people` | super-admin | 200 | no item with username = "svc-self-test-<run>-architect", role = "report-viewer" |

## AS-68 Projects: make a project from scratch with a model of its own, and open it (positive)

Projects › New project, from scratch: the root metamodels listed, the project made in the background and followed to its end, found in the projects list, opened with its own model. The API has no delete for a project: it and its model are recorded as the run's test data and removed at the run's end.

Kept for the run's end: the project and its model (no delete in the API; removed with the run's test data).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the wizard lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make the project | `POST /api/v1/projects` `{"name": "self_test_<run>_as68 project", "purpose": "project", "description": "made by an API scenario", "models": [{"how": "created", "start": "empty", "from": "{root}", "name": "self_test_<run>_as68 project model", "role": "current", "home": true}], "members": [], "views": [], "items": []}` | super-admin | 200, 201, 202 | waits for done; keeps {ptask} |
| 3 | the projects list holds it | `GET /api/v1/projects?test_data=1` | super-admin | 200 | keeps {proj} (recorded as the run's test data) |
| 4 | open it: its name and its own model | `GET /api/v1/projects/{proj}` | super-admin | 200 | holds "self_test_<run>_as68 project"; holds "self_test_<run>_as68 project model"; keeps {pmodel} (recorded as the run's test data) |
| 5 | its model opens | `GET /api/v1/models/{pmodel}` | super-admin | 200 | holds "self_test_<run>_as68 project model" |

## AS-69 Projects: a project with no name, and one that is not there (negative)

Projects › New project sent with no name; a project that does not exist opened.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no name | `POST /api/v1/projects` `{"purpose": "project"}` | super-admin | 400 | says "Give the project a name" |
| 2 | open a project that is not there | `GET /api/v1/projects/00000000-0000-0000-0000-000000000000` | super-admin | 404 |  |
| 3 | the projects list holds none named so | `GET /api/v1/projects?test_data=1` | super-admin | 200 | does not hold "self_test_<run>_as69 never" |

## AS-70 Imports: add an import source, deliver a file, accept it, undo it (positive)

Model › Imports, in a model of the scenario's own: a source added and read back, a delivery uploaded and its preview waited for, accepted (committed as the load) and read back added, then undone and read back undone. The source has no delete: it goes with the model.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as70_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as70_model" |
| 4 | add an import source | `POST /api/v1/models/{own}/import-sources` `{"name": "self_test_<run>_as70 CMDB", "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {src} |
| 5 | the model's sources hold it | `GET /api/v1/models/{own}/import-sources` | super-admin | 200 | holds "self_test_<run>_as70 CMDB" |
| 6 | deliver a file | `POST /api/v1/import-sources/{src}/deliveries` (uploads deliveries/good.xlsx) | super-admin | 200, 201, 202 | waits for previewed; keeps {load} |
| 7 | accept it | `POST /api/v1/loads/{load}/accept` `{}` | super-admin | 200, 202 | waits for added |
| 8 | it reads back added | `GET /api/v1/loads/{load}` | super-admin | 200 | status = "added" |
| 9 | undo it | `POST /api/v1/loads/{load}/undo` `{}` | super-admin | 200 |  |
| 10 | it reads back undone | `GET /api/v1/loads/{load}` | super-admin | 200 | status = "undone" |
| 11 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as70 done"}` | super-admin | 200, 201, 409 |  |
| 12 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as70_model` | super-admin | 200, 204 |  |
| 13 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-71 Imports: a source with no name, a delivery accepted twice, by a role that may not (negative)

Model › Imports: a source added with no name; a delivery accepted, then accepted again; and accepted by a Report Viewer.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as71_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as71_model" |
| 4 | a source with no name | `POST /api/v1/models/{own}/import-sources` `{"description": "x"}` | super-admin | 400 | says "Give the source a name" |
| 5 | add a source | `POST /api/v1/models/{own}/import-sources` `{"name": "self_test_<run>_as71 CMDB"}` | super-admin | 200, 201 | keeps {src} |
| 6 | deliver a file | `POST /api/v1/import-sources/{src}/deliveries` (uploads deliveries/good.xlsx) | super-admin | 200, 201, 202 | waits for previewed; keeps {load} |
| 7 | a Report Viewer accepts it | `POST /api/v1/loads/{load}/accept` `{}` | report-viewer | refused (401, 403, 404) |  |
| 8 | it is still waiting | `GET /api/v1/loads/{load}` | super-admin | 200 | status = "previewed" |
| 9 | accept it | `POST /api/v1/loads/{load}/accept` `{}` | super-admin | 200, 202 | waits for added |
| 10 | accept it again | `POST /api/v1/loads/{load}/accept` `{}` | super-admin | 409 | says "already accepted" |
| 11 | undo it | `POST /api/v1/loads/{load}/undo` `{}` | super-admin | 200 |  |
| 12 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as71 done"}` | super-admin | 200, 201, 409 |  |
| 13 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as71_model` | super-admin | 200, 204 |  |
| 14 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-72 Metamodel drafts: draft changes, comment, send back, resubmit, apply (positive)

Metamodel › Drafts, for a model of the scenario's own: a draft made and read back, commented, sent back by the approver, resubmitted, then applied in the background (one new metamodel version) and read back. A draft has no delete: it goes with the model.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as72_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as72_model" |
| 4 | draft changes to the model's metamodel | `POST /api/v1/metamodel-drafts` `{"kind": "changes", "target": "{own}", "name": "self_test_<run>_as72 draft"}` | super-admin | 200, 201 | keeps {draft} |
| 5 | read the draft | `GET /api/v1/metamodel-drafts/{draft}` | super-admin | 200 | holds "self_test_<run>_as72 draft" |
| 6 | comment on it | `POST /api/v1/metamodel-drafts/{draft}/comments` `{"body": "self_test_<run>_as72 a comment"}` | super-admin | 200, 201 |  |
| 7 | the draft holds the comment | `GET /api/v1/metamodel-drafts/{draft}` | super-admin | 200 | holds "self_test_<run>_as72 a comment" |
| 8 | send it back for changes | `POST /api/v1/metamodel-drafts/{draft}/send-back` `{"note": "self_test_<run>_as72 back"}` | super-admin | 200 |  |
| 9 | resubmit it | `POST /api/v1/metamodel-drafts/{draft}/resubmit` `{"note": ""}` | super-admin | 200 |  |
| 10 | apply it, in the background | `POST /api/v1/metamodel-drafts/{draft}/apply` `{"version_label": "self_test_<run>_as72", "description": "applied by an API scenario"}` | super-admin | 200, 202 | waits for done; keeps {atask} |
| 11 | the model's metamodel reads | `GET /api/v1/models/{own}/metamodel-spec` | super-admin | 200 | holds "entity_types" |
| 12 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as72 done"}` | super-admin | 200, 201, 409 |  |
| 13 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as72_model` | super-admin | 200, 204 |  |
| 14 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-73 Metamodel drafts: a draft rejected, opened again and rejected for good; one by a role that may not (negative)

Metamodel › Drafts: a draft rejected with its reason, opened again, rejected for good (read back each time); and a draft started by a Report Viewer for the run's model.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as73_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as73_model" |
| 4 | draft changes | `POST /api/v1/metamodel-drafts` `{"kind": "changes", "target": "{own}", "name": "self_test_<run>_as73 draft"}` | super-admin | 200, 201 | keeps {draft} |
| 5 | reject it | `POST /api/v1/metamodel-drafts/{draft}/reject` `{"reason": "self_test_<run>_as73 not now"}` | super-admin | 200 |  |
| 6 | the draft reads back with the reason | `GET /api/v1/metamodel-drafts/{draft}` | super-admin | 200 | holds "self_test_<run>_as73 not now" |
| 7 | open it again | `POST /api/v1/metamodel-drafts/{draft}/reopen` `{"note": ""}` | super-admin | 200 |  |
| 8 | reject it for good | `POST /api/v1/metamodel-drafts/{draft}/reject` `{"reason": "self_test_<run>_as73 no"}` | super-admin | 200 |  |
| 9 | a Report Viewer drafts the run's model | `POST /api/v1/metamodel-drafts` `{"kind": "changes", "target": "{model}", "name": "self_test_<run>_as73 never"}` | report-viewer | refused (401, 403, 404) |  |
| 10 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as73 done"}` | super-admin | 200, 201, 409 |  |
| 11 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as73_model` | super-admin | 200, 204 |  |
| 12 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-74 Gap analysis: compare the run's model with one of your own, look into it, compare again, download, delete (positive)

Analyses › Gap analysis: the run's second model against a model of the scenario's own, kept in the scenario's model, made in the background; found, opened, its work packages read, compared again and downloaded as Excel, then deleted and the list read again.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as74_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as74_model" |
| 4 | make the gap analysis | `POST /api/v1/gaps` `{"store_in": "{own}", "name": "self_test_<run>_as74 gap", "baseline": {"kind": "model", "id": "{other_model}"}, "target": {"kind": "model", "id": "{own}"}, "template": "all"}` | super-admin | 200, 201, 202 | waits for done; keeps {gtask} |
| 5 | the gap analyses list it | `GET /api/v1/gaps?model={own}` | super-admin | 200 | keeps {gap} |
| 6 | open it | `GET /api/v1/gaps/{gap}` | super-admin | 200 | holds "self_test_<run>_as74 gap" |
| 7 | the work packages it suggests | `GET /api/v1/gaps/{gap}/migration-plan?by=domain` | super-admin | 200 |  |
| 8 | compare it again, in the background | `POST /api/v1/gaps/{gap}/refresh` `{}` | super-admin | 200, 202 | waits for done; keeps {rtask} |
| 9 | download it as Excel, in the background | `GET /api/v1/gaps/{gap}/download?background=true&format=xlsx` | super-admin | 200, 202 | waits for done; keeps {xtask} |
| 10 | clean-up: delete it | `DELETE /api/v1/gaps/{gap}` | super-admin | 200, 204 |  |
| 11 | clean-up: the gap analyses no longer list it | `GET /api/v1/gaps?model={own}` | super-admin | 200 | does not hold "self_test_<run>_as74 gap" |
| 12 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as74 done"}` | super-admin | 200, 201, 409 |  |
| 13 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as74_model` | super-admin | 200, 204 |  |
| 14 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-75 Gap analysis: a gap analysis with no name, or by someone with no role (negative)

Analyses › New gap analysis with no name; and by someone with no role on the models.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no name | `POST /api/v1/gaps` `{"store_in": "{model}", "baseline": {"kind": "model", "id": "{other_model}"}, "target": {"kind": "model", "id": "{model}"}}` | super-admin | 422 | says "Name is needed" |
| 2 | someone with no role makes one | `POST /api/v1/gaps` `{"store_in": "{model}", "name": "self_test_<run>_as75 never", "baseline": {"kind": "model", "id": "{other_model}"}, "target": {"kind": "model", "id": "{model}"}}` | no-role | refused (401, 403, 404) |  |
| 3 | the gap analyses list none | `GET /api/v1/gaps?model={model}` | super-admin | 200 | does not hold "self_test_<run>_as75 never" |

## AS-76 Common analysis: find what two models have in common, compare again, download, delete (positive)

Analyses › Common analysis: the run's second model and a model of the scenario's own, kept in the scenario's model, made in the background; found, compared again, downloaded as Word, deleted.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as76_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as76_model" |
| 4 | an application in the scenario's model | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as76 shared app"}` | super-admin | 200, 201 | keeps {capp} |
| 5 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as76 for the common analysis"}` | super-admin | 200, 201 |  |
| 6 | make the common analysis | `POST /api/v1/commons` `{"store_in": "{own}", "name": "self_test_<run>_as76 common", "sides": [{"kind": "model", "id": "{other_model}"}, {"kind": "model", "id": "{own}"}]}` | super-admin | 200, 201, 202 | waits for done; keeps {ctask} |
| 7 | the common analyses list it | `GET /api/v1/commons?model={own}` | super-admin | 200 | keeps {com} |
| 8 | compare it again, in the background | `POST /api/v1/commons/{com}/refresh` `{}` | super-admin | 200, 202 | waits for done; keeps {rtask} |
| 9 | download it as Word, in the background | `GET /api/v1/commons/{com}/download?background=true&format=docx` | super-admin | 200, 202 | waits for done; keeps {dtask} |
| 10 | clean-up: delete it | `DELETE /api/v1/commons/{com}` | super-admin | 200, 204 |  |
| 11 | clean-up: the common analyses no longer list it | `GET /api/v1/commons?model={own}` | super-admin | 200 | does not hold "self_test_<run>_as76 common" |
| 12 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as76 done"}` | super-admin | 200, 201, 409 |  |
| 13 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as76_model` | super-admin | 200, 204 |  |
| 14 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-77 Common analysis: a common analysis with no name, or by someone with no role (negative)

Analyses › New common analysis with no name; and by someone with no role on the models.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no name | `POST /api/v1/commons` `{"store_in": "{model}", "sides": [{"kind": "model", "id": "{other_model}"}, {"kind": "model", "id": "{model}"}]}` | super-admin | 400 | says "Give the common analysis a name" |
| 2 | someone with no role makes one | `POST /api/v1/commons` `{"store_in": "{model}", "name": "self_test_<run>_as77 never", "sides": [{"kind": "model", "id": "{other_model}"}, {"kind": "model", "id": "{model}"}]}` | no-role | refused (401, 403, 404) |  |
| 3 | the common analyses list none | `GET /api/v1/commons?model={model}` | super-admin | 200 | does not hold "self_test_<run>_as77 never" |

## AS-78 Model › Merge: merge another model into yours: plan, apply, and find its content (positive)

Model Admin › Merge, between two models of the scenario's own: an application saved and committed in the source, the merge planned (nothing changes yet), applied as one commit, and the application then read in the target.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as78_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as78_model" |
| 4 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 5 | make a second model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as78_source", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {src} (recorded as the run's test data) |
| 6 | open it: the model page reads it | `GET /api/v1/models/{src}` | super-admin | 200 | holds "self_test_<run>_as78_source" |
| 7 | an application in the source | `POST /api/v1/models/{src}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as78 merged app"}` | super-admin | 200, 201 | keeps {app} |
| 8 | commit it | `POST /api/v1/models/{src}/changes/commit` `{"message": "self_test_<run>_as78 for the merge"}` | super-admin | 200, 201 |  |
| 9 | plan the merge (nothing changes yet) | `POST /api/v1/models/{own}/merges?wait=true` `{"source_model": "{src}"}` | super-admin | 200 | keeps {merge} |
| 10 | the target does not hold it yet | `GET /api/v1/models/{own}/entities?type=ApplicationComponent&limit=500` | super-admin | 200 | does not hold "self_test_<run>_as78 merged app" |
| 11 | apply it | `POST /api/v1/models/{own}/merges/{merge}/apply?wait=true` `{"add_metamodel": true}` | super-admin | 200 |  |
| 12 | the target holds the application | `GET /api/v1/models/{own}/entities?type=ApplicationComponent&limit=500` | super-admin | 200 | holds "self_test_<run>_as78 merged app" |
| 13 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{src}/changes/commit` `{"message": "self_test_<run>_as78 done"}` | super-admin | 200, 201, 409 |  |
| 14 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{src}?confirm=self_test_<run>_as78_source` | super-admin | 200, 204 |  |
| 15 | clean-up: the model is gone | `GET /api/v1/models/{src}` | super-admin | 404 |  |
| 16 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as78 done"}` | super-admin | 200, 201, 409 |  |
| 17 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as78_model` | super-admin | 200, 204 |  |
| 18 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-79 Model › Merge: a merge with nothing named, by a role that may not, and one that is not there (negative)

Model Admin › Merge sent with no model and no file; planned by a Report Viewer; a merge that does not exist applied.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as79_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as79_model" |
| 4 | no model and no file | `POST /api/v1/models/{own}/merges` `{}` | super-admin | 400 | says "give source_model" |
| 5 | a Report Viewer plans one | `POST /api/v1/models/{model}/merges?wait=true` `{"source_model": "{other_model}"}` | report-viewer | refused (401, 403, 404) |  |
| 6 | apply a merge that is not there | `POST /api/v1/models/{own}/merges/00000000-0000-0000-0000-000000000000/apply?wait=true` `{"add_metamodel": true}` | super-admin | 400, 404, 409 |  |
| 7 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as79 done"}` | super-admin | 200, 201, 409 |  |
| 8 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as79_model` | super-admin | 200, 204 |  |
| 9 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-80 Model › Publishing: ask for a draft model to be published, approve it (positive)

Model › Publishing, for a model of the scenario's own: a draft at first; publishing asked for and read back waiting; approved by a Super Admin and read back published (no longer a draft).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as80_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as80_model" |
| 4 | it is a draft | `GET /api/v1/models/{own}/publishing` | super-admin | 200 | draft = true |
| 5 | ask for it to be published | `POST /api/v1/models/{own}/request-publish` `{"note": "self_test_<run>_as80 ready"}` | super-admin | 200 |  |
| 6 | it reads back waiting | `GET /api/v1/models/{own}/publishing` | super-admin | 200 | state = "requested" |
| 7 | approve it | `POST /api/v1/models/{own}/publish` `{"note": "self_test_<run>_as80 approved"}` | super-admin | 200 |  |
| 8 | it reads back published | `GET /api/v1/models/{own}/publishing` | super-admin | 200 | draft = false |
| 9 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as80 done"}` | super-admin | 200, 201, 409 |  |
| 10 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as80_model` | super-admin | 200, 204 |  |
| 11 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-81 Model › Publishing: approved before it was asked for, asked twice, and asked by a role that may not (negative)

Model › Publishing: approved while still a draft no one asked for; asked for twice; withdrawn; and asked for by a Report Viewer.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as81_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as81_model" |
| 4 | approve it before anyone asked | `POST /api/v1/models/{own}/publish` `{"note": ""}` | super-admin | 409 | says "request publishing first" |
| 5 | ask for it to be published | `POST /api/v1/models/{own}/request-publish` `{"note": "self_test_<run>_as81"}` | super-admin | 200 |  |
| 6 | ask again | `POST /api/v1/models/{own}/request-publish` `{"note": "self_test_<run>_as81"}` | super-admin | 409 | says "already waiting" |
| 7 | withdraw the request | `POST /api/v1/models/{own}/withdraw-publish-request` `{"note": "self_test_<run>_as81"}` | super-admin | 200 |  |
| 8 | it reads back a draft again | `GET /api/v1/models/{own}/publishing` | super-admin | 200 | draft = true |
| 9 | a Report Viewer asks for the run's model | `POST /api/v1/models/{model}/request-publish` `{"note": "self_test_<run>_as81"}` | report-viewer | refused (401, 403, 404, 409) |  |
| 10 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as81 done"}` | super-admin | 200, 201, 409 |  |
| 11 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as81_model` | super-admin | 200, 204 |  |
| 12 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-82 Model › Restore: back a model up, change it, put it back over itself from the backup (positive)

Model › Backups and Restore, for a model of the scenario's own: an application kept, a backup made, a second application added after it, then the model put back over itself from the backup (in the background): the first is there, the second is not. The backup is deleted.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as82_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as82_model" |
| 4 | an application to keep | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as82 kept app"}` | super-admin | 200, 201 | keeps {a} |
| 5 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as82 kept"}` | super-admin | 200, 201 |  |
| 6 | back the model up | `POST /api/v1/models/{own}/backups` `{"note": "self_test_<run>_as82"}` | super-admin | 200, 202 | waits for done; keeps {btask} |
| 7 | the backups list it | `GET /api/v1/models/{own}/backups` | super-admin | 200 | keeps {file} |
| 8 | an application added after the backup | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as82 later app"}` | super-admin | 200, 201 | keeps {b} |
| 9 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as82 later"}` | super-admin | 200, 201 |  |
| 10 | put the model back over itself | `POST /api/v1/admin/backups/restore-model` `{"where": "model", "model": "{own}", "file": "{file}", "mode": "over", "confirm": "self_test_<run>_as82_model"}` | super-admin | 200, 202 | waits for done; keeps {rtask} |
| 11 | the application kept is there | `GET /api/v1/models/{own}/entities?type=ApplicationComponent&limit=500` | super-admin | 200 | holds "self_test_<run>_as82 kept app"; does not hold "self_test_<run>_as82 later app" |
| 12 | clean-up: delete the backup | `POST /api/v1/models/{own}/backups/{file}/delete` | super-admin | 200 |  |
| 13 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as82 done"}` | super-admin | 200, 201, 409 |  |
| 14 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as82_model` | super-admin | 200, 204 |  |
| 15 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-83 Model › Restore: a restore over a model with the wrong name typed, or by a role that may not (negative)

Model › Restore over itself with the wrong name typed; and the run model's backup put back by its Report Viewer.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as83_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as83_model" |
| 4 | back the model up | `POST /api/v1/models/{own}/backups` `{"note": "self_test_<run>_as83"}` | super-admin | 200, 202 | waits for done; keeps {btask} |
| 5 | the backups list it | `GET /api/v1/models/{own}/backups` | super-admin | 200 | keeps {file} |
| 6 | the wrong name typed | `POST /api/v1/admin/backups/restore-model` `{"where": "model", "model": "{own}", "file": "{file}", "mode": "over", "confirm": "not-its-name"}` | super-admin | 400 | says "Type the model's name" |
| 7 | a Report Viewer puts it back | `POST /api/v1/admin/backups/restore-model` `{"where": "model", "model": "{own}", "file": "{file}", "mode": "over", "confirm": "self_test_<run>_as83_model"}` | report-viewer | refused (401, 403, 404) |  |
| 8 | clean-up: delete the backup | `POST /api/v1/models/{own}/backups/{file}/delete` | super-admin | 200 |  |
| 9 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as83 done"}` | super-admin | 200, 201, 409 |  |
| 10 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as83_model` | super-admin | 200, 204 |  |
| 11 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-84 Admin › Settings transfer: export the settings, compare them, take the same ones in (positive)

System Admin › Settings transfer, touching the installation's own settings: the application settings exported, compared with the installation (nothing differs), and taken in again as they are; the settings read before and after are the same. Only with the risky suite (--risky: a laptop or a test installation, D927).

Only with the risky suite (`--risky`: a laptop or a test installation, D927).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the settings as they are | `GET /api/v1/admin/settings` | super-admin | 200 | keeps {before} |
| 2 | export the application settings | `POST /api/v1/admin/settings-transfer/export` `{"parts": ["application"]}` | super-admin | 200 | keeps {file} |
| 3 | compare the file with the installation | `POST /api/v1/admin/settings-transfer/preview` `{"file": "{file}"}` | super-admin | 200 |  |
| 4 | take the same settings in | `POST /api/v1/admin/settings-transfer/import` `{"file": "{file}", "picks": {"application": "all"}}` | super-admin | 200 |  |
| 5 | the settings read the same as before | `GET /api/v1/admin/settings` | super-admin | 200 | the same as {before} |

## AS-85 Admin › Settings transfer: a settings file that is not one, or taken in by a role that may not (negative)

Settings transfer › Import with an empty file, and by an Architect: refused, nothing changed. Only with the risky suite (--risky).

Only with the risky suite (`--risky`: a laptop or a test installation, D927).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the settings as they are | `GET /api/v1/admin/settings` | super-admin | 200 | keeps {before} |
| 2 | an empty file | `POST /api/v1/admin/settings-transfer/import` `{"file": "{}", "picks": {"application": "all"}}` | super-admin | 400, 409, 422 |  |
| 3 | an Architect takes settings in | `POST /api/v1/admin/settings-transfer/import` `{"file": "{}", "picks": {"application": "all"}}` | architect | refused (401, 403, 404) |  |
| 4 | the settings read the same as before | `GET /api/v1/admin/settings` | super-admin | 200 | the same as {before} |

## AS-86 Governance Log: log a decision record, fill it in, accept it, read its history (positive)

The organisation's Governance Log: the templates read, an ADR logged and read back numbered ADR-<year>-<n>, its fields filled in, accepted by the Architecture Board (a Super Admin here) and read back Accepted, its history read. The log has no delete: the record is removed with the run's test data.

Kept for the run's end: the decision record (the log has no delete; removed with the run's test data).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the ADR's and the dispensation's forms | `GET /api/v1/governance/templates` | super-admin | 200 | holds "Architecture Decision Record"; holds "Dispensation" |
| 2 | log a decision record | `POST /api/v1/governance` `{"kind": "Architecture Decision Record", "title": "self_test_<run>_as86 one claims system", "owner": "self_test_<run>_as86 owner"}` | super-admin | 201 | keeps {rec} |
| 3 | the log holds it, numbered | `GET /api/v1/governance` | super-admin | 200 | holds "ADR-"; an item with title = "self_test_<run>_as86 one claims system" |
| 4 | fill in its fields | `PUT /api/v1/governance/{rec}` `{"record_type": "Architecture", "fields": {"context": "the claims platforms overlap", "options": "keep both; keep one", "decision": "keep one", "rationale": "one source of truth", "consequences": "a migration"}}` | super-admin | 200 |  |
| 5 | accept it | `POST /api/v1/governance/{rec}/decision` `{"action": "accept", "comment": "self_test_<run>_as86 agreed"}` | super-admin | 200 |  |
| 6 | the log holds it Accepted | `GET /api/v1/governance` | super-admin | 200 | an item with title = "self_test_<run>_as86 one claims system", status = "Accepted" |
| 7 | its history | `GET /api/v1/governance/{rec}/history` | super-admin | 200 | holds "self_test_<run>_as86 agreed" |

## AS-87 Governance Log: a record accepted before its fields, a dispensation with no end date, by an Architect (negative)

Governance Log: an ADR accepted before its template is filled in (refused, naming what is missing); a dispensation logged with no expiry date; an ADR logged by an Architect.

Kept for the run's end: the decision record (the log has no delete; removed with the run's test data).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | log a decision record | `POST /api/v1/governance` `{"kind": "Architecture Decision Record", "title": "self_test_<run>_as87 half done"}` | super-admin | 201 | keeps {rec} |
| 2 | accept it before its fields | `POST /api/v1/governance/{rec}/decision` `{"action": "accept", "comment": "x"}` | super-admin | 400, 409 | says "record type" |
| 3 | it is not Accepted | `GET /api/v1/governance` | super-admin | 200 | no item with title = "self_test_<run>_as87 half done", status = "Accepted" |
| 4 | a dispensation with no end date | `POST /api/v1/governance` `{"kind": "Dispensation", "title": "self_test_<run>_as87 never", "status": "Accepted"}` | super-admin | 400 | says "expiry" |
| 5 | an Architect logs one | `POST /api/v1/governance` `{"kind": "Architecture Decision Record", "title": "self_test_<run>_as87 never"}` | architect | refused (401, 403, 404) |  |
| 6 | none of the refused ones is in the log | `GET /api/v1/governance` | super-admin | 200 | does not hold "self_test_<run>_as87 never" |

## AS-88 Governance Log: a dispensation ending soon is listed (positive)

Governance Log › Dispensation: logged with its fields and an end date ten days away, accepted, then listed as ending soon; the organisation's report, which leaves test data out, does not show it.

Kept for the run's end: the dispensation (the log has no delete; removed with the run's test data).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | log a dispensation | `POST /api/v1/governance` `{"kind": "Dispensation", "title": "self_test_<run>_as88 ledger waiver", "owner": "self_test_<run>_as88 owner", "sponsor": "self_test_<run>_as88 sponsor", "fields": {"waived": "TLS 1.3 everywhere", "systems": "the legacy ledger", "justification": "vendor end of life", "risks": "older ciphers", "remediation": "replace the ledger"}, "expires_on": "<today + 10 days>"}` | super-admin | 201 | keeps {rec} |
| 2 | accept it | `POST /api/v1/governance/{rec}/decision` `{"action": "accept", "comment": "self_test_<run>_as88 ok"}` | super-admin | 200 |  |
| 3 | it is listed as ending soon | `GET /api/v1/governance/ending-soon` | super-admin | 200 | an item with id = "{rec}" |
| 4 | the organisation's report leaves the test's record out | `GET /api/v1/governance/report` | super-admin | 200 | does not hold "self_test_<run>_as88 ledger waiver" |

## AS-89 Enterprise discovery: set up a discovery project, add sources, change it, remove both (positive)

Enterprise discovery › New project into the run's model: set up and read back with its schedule, two sources added and read back, its purpose changed and read back, a source removed, then the project deleted and shown gone (404).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | set up the project | `POST /api/v1/discovery-projects` `{"name": "self_test_<run>_as89 discovery", "target_model": "{model}", "purpose": "an API scenario", "read_default": "new", "gone_default": "mark", "schedule": "daily", "schedule_time": "02:00"}` | super-admin | 201 | keeps {dp} |
| 2 | it reads back with its schedule | `GET /api/v1/discovery-projects/{dp}` | super-admin | 200 | name = "self_test_<run>_as89 discovery"; schedule = "daily" |
| 3 | add a Git repository | `POST /api/v1/discovery-projects/{dp}/sources` `{"kind": "git", "name": "self_test_<run>_as89 repository", "location": "https://git.example.com/claims.git", "include": "README files", "sign_in": "key"}` | super-admin | 201 | keeps {src} |
| 4 | add a SharePoint site | `POST /api/v1/discovery-projects/{dp}/sources` `{"kind": "sharepoint", "name": "self_test_<run>_as89 site", "location": "https://example.sharepoint.com/sites/claims", "sign_in": "sso", "attachments": false}` | super-admin | 201 | keeps {src2} |
| 5 | the project holds both | `GET /api/v1/discovery-projects/{dp}` | super-admin | 200 | holds "self_test_<run>_as89 repository"; holds "self_test_<run>_as89 site" |
| 6 | change its purpose | `PUT /api/v1/discovery-projects/{dp}` `{"purpose": "self_test_<run>_as89 weekly look"}` | super-admin | 200 |  |
| 7 | it reads back changed | `GET /api/v1/discovery-projects/{dp}` | super-admin | 200 | purpose = "self_test_<run>_as89 weekly look" |
| 8 | remove the site | `DELETE /api/v1/discovery-projects/{dp}/sources/{src2}` | super-admin | 200, 204 |  |
| 9 | the project no longer holds it | `GET /api/v1/discovery-projects/{dp}` | super-admin | 200 | does not hold "self_test_<run>_as89 site" |
| 10 | clean-up: delete the project | `DELETE /api/v1/discovery-projects/{dp}` | super-admin | 200, 204 |  |
| 11 | clean-up: it is gone | `GET /api/v1/discovery-projects/{dp}` | super-admin | 404 |  |

## AS-90 Enterprise discovery: a project with missing or wrong data, or by an Architect (negative)

Enterprise discovery › New project with no name, no target model, a time that is not one; and by an Architect (no Discovery Admin role).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no name | `POST /api/v1/discovery-projects` `{"target_model": "{model}"}` | super-admin | 400 | says "Give the discovery project a name." |
| 2 | no target model | `POST /api/v1/discovery-projects` `{"name": "self_test_<run>_as90 never"}` | super-admin | 400 | says "Choose the target model" |
| 3 | a time that is not one | `POST /api/v1/discovery-projects` `{"name": "self_test_<run>_as90 never", "target_model": "{model}", "schedule": "daily", "schedule_time": "25:99"}` | super-admin | 400 | says "The time is HH:MM" |
| 4 | an Architect sets one up | `POST /api/v1/discovery-projects` `{"name": "self_test_<run>_as90 never", "target_model": "{model}"}` | architect | refused (401, 403) |  |
| 5 | none was set up | `GET /api/v1/discovery-projects` | super-admin | 200 | does not hold "self_test_<run>_as90 never" |

## AS-91 Data quality: add a naming rule, preview it, find it on the quality page, delete it (positive)

Data quality › Rules, in a model of the scenario's own: a naming rule for applications previewed, kept and read back on the model's quality page, then deleted and the page read again.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as91_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as91_model" |
| 4 | preview the rule | `POST /api/v1/models/{own}/quality/rules/preview` `{"code": "SC-91", "name": "self_test_<run>_as91 names", "kind": "naming", "entity_type": "ApplicationComponent", "spec": {"pattern": ".+"}}` | super-admin | 200 |  |
| 5 | keep it | `POST /api/v1/models/{own}/quality/rules` `{"code": "SC-91", "name": "self_test_<run>_as91 names", "kind": "naming", "entity_type": "ApplicationComponent", "spec": {"pattern": ".+"}, "severity": "warning", "enabled": true}` | super-admin | 200, 201 |  |
| 6 | the quality page holds it | `GET /api/v1/models/{own}/quality` | super-admin | 200 | holds "self_test_<run>_as91 names" |
| 7 | delete it | `POST /api/v1/models/{own}/quality/rules/SC-91/delete` | super-admin | 200 |  |
| 8 | the quality page no longer holds it | `GET /api/v1/models/{own}/quality` | super-admin | 200 | does not hold "self_test_<run>_as91 names" |
| 9 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as91 done"}` | super-admin | 200, 201, 409 |  |
| 10 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as91_model` | super-admin | 200, 204 |  |
| 11 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-92 Data quality: a rule with a wrong code or no name, or by an Architect (negative)

Data quality › Rules › Add with a code that is not one and with no name; and by an Architect on the run's model.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as92_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as92_model" |
| 4 | a code that is not one | `POST /api/v1/models/{own}/quality/rules` `{"code": "nope", "name": "self_test_<run>_as92 never", "kind": "naming", "entity_type": "ApplicationComponent", "spec": {"pattern": ".+"}}` | super-admin | 400 | says "Give the rule a code like QR-01" |
| 5 | no name | `POST /api/v1/models/{own}/quality/rules` `{"code": "SC-92", "kind": "naming", "entity_type": "ApplicationComponent", "spec": {"pattern": ".+"}}` | super-admin | 400 | says "Give the rule a name" |
| 6 | an Architect adds one | `POST /api/v1/models/{model}/quality/rules` `{"code": "SC-92", "name": "self_test_<run>_as92 never", "kind": "naming", "entity_type": "ApplicationComponent", "spec": {"pattern": ".+"}}` | architect | refused (401, 403, 404) |  |
| 7 | the quality page holds none | `GET /api/v1/models/{own}/quality` | super-admin | 200 | does not hold "self_test_<run>_as92 never" |
| 8 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as92 done"}` | super-admin | 200, 201, 409 |  |
| 9 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as92_model` | super-admin | 200, 204 |  |
| 10 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-93 Project › Monte Carlo: make a study, describe it, delete it (positive)

Monte Carlo studies in the run's project, as its Architect: a roadmap study made and read back, its question changed and read back, then deleted and shown gone.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | make a roadmap study | `POST /api/v1/projects/{project}/monte-carlo` `{"name": "self_test_<run>_as93 delivery date", "kind": "roadmap", "question": "self_test_<run>_as93 when do we finish?"}` | architect | 200, 201 | keeps {study} |
| 2 | the studies hold it | `GET /api/v1/projects/{project}/monte-carlo` | architect | 200 | holds "self_test_<run>_as93 delivery date" |
| 3 | change its question | `PUT /api/v1/projects/{project}/monte-carlo/{study}` `{"question": "self_test_<run>_as93 by March?"}` | architect | 200 |  |
| 4 | it reads back changed | `GET /api/v1/projects/{project}/monte-carlo/{study}` | architect | 200 | holds "self_test_<run>_as93 by March?" |
| 5 | clean-up: delete it | `DELETE /api/v1/projects/{project}/monte-carlo/{study}` | super-admin | 200, 204 |  |
| 6 | clean-up: it is gone | `GET /api/v1/projects/{project}/monte-carlo/{study}` | architect | 404 |  |
| 7 | clean-up: the studies no longer hold it | `GET /api/v1/projects/{project}/monte-carlo` | architect | 200 | does not hold "self_test_<run>_as93 delivery date" |

## AS-94 Project › Monte Carlo: a study with no name, a wrong kind, a clash, no inputs, or by the Stakeholder (negative)

Monte Carlo › New study with no name and with a kind that is not one; a second with the same name; a run with no inputs; and a study made by the project's Stakeholder.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no name | `POST /api/v1/projects/{project}/monte-carlo` `{"kind": "roadmap"}` | architect | 400 | says "Give the study a name." |
| 2 | a kind that is not one | `POST /api/v1/projects/{project}/monte-carlo` `{"name": "self_test_<run>_as94 never", "kind": "magic"}` | architect | 400 | says "A study's kind is one of" |
| 3 | one study | `POST /api/v1/projects/{project}/monte-carlo` `{"name": "self_test_<run>_as94 study", "kind": "risk"}` | architect | 200, 201 | keeps {study} |
| 4 | a second with the same name | `POST /api/v1/projects/{project}/monte-carlo` `{"name": "self_test_<run>_as94 study", "kind": "risk"}` | architect | 409 | says "already has a study" |
| 5 | run it with no inputs | `POST /api/v1/projects/{project}/monte-carlo/{study}/run` `{}` | architect | 400 | says "has no inputs yet" |
| 6 | the Stakeholder makes one | `POST /api/v1/projects/{project}/monte-carlo` `{"name": "self_test_<run>_as94 never", "kind": "risk"}` | report-viewer | refused (401, 403, 404) |  |
| 7 | none of the refused ones was made | `GET /api/v1/projects/{project}/monte-carlo` | architect | 200 | does not hold "self_test_<run>_as94 never" |
| 8 | clean-up: delete the study | `DELETE /api/v1/projects/{project}/monte-carlo/{study}` | super-admin | 200, 204 |  |

## AS-95 Project › Agile: sprints and a backlog in a project that is not Agile (negative)

Agile › Backlog and Plan a sprint, in the run's project (made from another template): refused in words, nothing added.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | add to the backlog | `POST /api/v1/projects/{project}/agile/backlog` `{"title": "self_test_<run>_as95 never"}` | architect | 409 | says "is not an Agile project" |
| 2 | plan a sprint | `POST /api/v1/projects/{project}/agile/sprints` `{"goal": "self_test_<run>_as95 never"}` | architect | 409 | says "is not an Agile project" |
| 3 | read the board | `GET /api/v1/projects/{project}/agile` | architect | 409 | says "is not an Agile project" |

## AS-96 Viewpoints: add a viewpoint of your own, change it, delete it (positive)

The viewpoint catalogue: one of the organisation's own added (a code the run owns), read back with its element types, its purpose changed and read back, then deleted and shown gone (404).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the catalogue lists the built-in ones | `GET /api/v1/views` | super-admin | 200 | holds ""is_builtin": true" |
| 2 | add a viewpoint | `POST /api/v1/views` `{"code": "ST-<RUN>", "name": "self_test_<run>_as96 claims landscape", "element_types": ["ApplicationComponent"], "purpose": "an API scenario"}` | super-admin | 200, 201 |  |
| 3 | it reads back | `GET /api/v1/views/ST-<RUN>` | super-admin | 200 | holds "ApplicationComponent"; name = "self_test_<run>_as96 claims landscape" |
| 4 | change its purpose | `PUT /api/v1/views/ST-<RUN>` `{"code": "ST-<RUN>", "name": "self_test_<run>_as96 claims landscape", "element_types": ["ApplicationComponent"], "purpose": "self_test_<run>_as96 for the board"}` | super-admin | 200 |  |
| 5 | it reads back changed | `GET /api/v1/views/ST-<RUN>` | super-admin | 200 | purpose = "self_test_<run>_as96 for the board" |
| 6 | clean-up: delete it | `DELETE /api/v1/views/ST-<RUN>` | super-admin | 200, 204 |  |
| 7 | clean-up: it is gone | `GET /api/v1/views/ST-<RUN>` | super-admin | 404 |  |

## AS-97 Viewpoints: a viewpoint with a built-in code, no element types, a clash, or by an Architect (negative)

The viewpoint catalogue › Add with a code of the built-in ones, with no element types, twice with the same code, and by an Architect (not a Library Admin).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | a built-in code | `POST /api/v1/views` `{"code": "VP-99", "name": "self_test_<run>_as97 never", "element_types": ["ApplicationComponent"]}` | super-admin | 400 | says "belong to the built-in views" |
| 2 | no element types | `POST /api/v1/views` `{"code": "ST-<RUN>-2", "name": "self_test_<run>_as97 never", "element_types": []}` | super-admin | 400 | says "Choose at least one element type." |
| 3 | one viewpoint | `POST /api/v1/views` `{"code": "ST-<RUN>-2", "name": "self_test_<run>_as97 one", "element_types": ["ApplicationComponent"]}` | super-admin | 200, 201 |  |
| 4 | the same code again | `POST /api/v1/views` `{"code": "ST-<RUN>-2", "name": "self_test_<run>_as97 two", "element_types": ["ApplicationComponent"]}` | super-admin | 409 | says "There is already a view" |
| 5 | an Architect adds one | `POST /api/v1/views` `{"code": "ST-<RUN>-3", "name": "self_test_<run>_as97 never", "element_types": ["ApplicationComponent"]}` | architect | refused (401, 403, 404) |  |
| 6 | none of the refused ones is in the catalogue | `GET /api/v1/views` | super-admin | 200 | does not hold "self_test_<run>_as97 never" |
| 7 | clean-up: delete the one made | `DELETE /api/v1/views/ST-<RUN>-2` | super-admin | 200, 204 |  |

## AS-98 Archive: archive a model, find it in the archive, download it, purge it (positive)

Model Admin › Archive, for a model of the scenario's own: archived in the background, gone from the working models, listed in the archive, its backup file downloaded, then purged for good (DELETE typed) and gone from the archive.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as98_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as98_model" |
| 4 | what refers to it (nothing) | `GET /api/v1/models/{own}/archive/references` | super-admin | 200 |  |
| 5 | archive it | `POST /api/v1/models/{own}/archive` `{"state": "archived", "note": "self_test_<run>_as98"}` | super-admin | 200, 202 | waits for done; keeps {atask} |
| 6 | it is no longer a working model | `GET /api/v1/models/{own}` | super-admin | 404 |  |
| 7 | the archive lists it | `GET /api/v1/archive` | super-admin | 200 | keeps {arch} |
| 8 | download its backup file | `GET /api/v1/archive/{arch}/download` | super-admin | 200 |  |
| 9 | purge it for good | `POST /api/v1/archive/{arch}/purge` `{"confirm": "DELETE"}` | super-admin | 200 |  |
| 10 | the archive no longer lists it | `GET /api/v1/archive?deleted=1` | super-admin | 200 | does not hold "self_test_<run>_as98_model" |
| 11 | clean-up: if it was never archived: delete the model | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as98_model` | super-admin | 200, 204, 404 |  |
| 12 | clean-up: no working model is left | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-99 Archive: archive asked wrongly, purge without DELETE, by a role that may not (negative)

Model Admin › Archive sent with a state that is not one; a purge of an archived model without DELETE typed; and the run's model archived by its Report Viewer.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as99_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as99_model" |
| 4 | a state that is not one | `POST /api/v1/models/{own}/archive` `{"state": "hidden"}` | super-admin | 422 | says "Say what to do" |
| 5 | a Report Viewer archives the run's model | `POST /api/v1/models/{model}/archive` `{"state": "archived"}` | report-viewer | refused (401, 403, 404) |  |
| 6 | archive it | `POST /api/v1/models/{own}/archive` `{"state": "archived", "note": "self_test_<run>_as99"}` | super-admin | 200, 202 | waits for done; keeps {atask} |
| 7 | the archive lists it | `GET /api/v1/archive` | super-admin | 200 | keeps {arch} |
| 8 | purge it without DELETE typed | `POST /api/v1/archive/{arch}/purge` `{"confirm": "yes"}` | super-admin | 400 | says "Type DELETE to confirm" |
| 9 | it is still in the archive | `GET /api/v1/archive` | super-admin | 200 | holds "self_test_<run>_as99_model" |
| 10 | clean-up: purge it | `POST /api/v1/archive/{arch}/purge` `{"confirm": "DELETE"}` | super-admin | 200 |  |
| 11 | clean-up: if it was never archived: delete the model | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as99_model` | super-admin | 200, 204, 404 |  |

## AS-100 Requests: send a request to someone, they comment and close it (positive)

Requests between two people: the run's Architect sends one to its Report Viewer and reads it in their sent box; the receiver finds it, comments, moves it to done with a note; the sender reads it done with the comment. Requests are never deleted: done is where they end.

Kept for the run's end: the request, done (requests are never deleted: done is where they end).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | send a request | `POST /api/v1/me/requests` `{"to": "svc-self-test-<run>-report-viewer", "subject": "self_test_<run>_as100 review the roadmap", "body": "by Friday please"}` | architect | 200, 201 | keeps {req} |
| 2 | the sender's box holds it | `GET /api/v1/me/requests?box=sent&status=all` | architect | 200 | holds "self_test_<run>_as100 review the roadmap" |
| 3 | the receiver's box holds it | `GET /api/v1/me/requests?box=received&status=all` | report-viewer | 200 | holds "self_test_<run>_as100 review the roadmap" |
| 4 | the receiver comments | `POST /api/v1/me/requests/{req}/comments` `{"body": "self_test_<run>_as100 on it"}` | report-viewer | 200, 201 |  |
| 5 | the receiver closes it, done | `POST /api/v1/me/requests/{req}/status` `{"status": "done", "note": "self_test_<run>_as100 reviewed"}` | report-viewer | 200 |  |
| 6 | the sender reads it done, with the comment | `GET /api/v1/me/requests/{req}` | architect | 200 | holds "self_test_<run>_as100 on it"; holds "self_test_<run>_as100 reviewed" |

## AS-101 Requests: a request with no subject or to no one known; moved along by the wrong person (negative)

Requests › Send with no subject and to someone EA Explorer does not know; the sender moving it to done; the receiver closing it without a note.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no subject | `POST /api/v1/me/requests` `{"to": "svc-self-test-<run>-report-viewer", "body": "x"}` | architect | 400 | says "Give the request a subject." |
| 2 | to someone not known | `POST /api/v1/me/requests` `{"to": "nobody-<run>", "subject": "self_test_<run>_as101 never"}` | architect | 404 | says "is not someone EA Explorer knows" |
| 3 | send one | `POST /api/v1/me/requests` `{"to": "svc-self-test-<run>-report-viewer", "subject": "self_test_<run>_as101 request", "body": "x"}` | architect | 200, 201 | keeps {req} |
| 4 | the sender marks it done | `POST /api/v1/me/requests/{req}/status` `{"status": "done", "note": "x"}` | architect | 403 | says "Only the person it was sent to" |
| 5 | the receiver closes it with no note | `POST /api/v1/me/requests/{req}/status` `{"status": "done"}` | report-viewer | 400 | says "a note is needed" |
| 6 | none of the refused ones was sent | `GET /api/v1/me/requests?box=sent&status=all` | architect | 200 | does not hold "self_test_<run>_as101 never" |
| 7 | clean-up: the receiver closes it | `POST /api/v1/me/requests/{req}/status` `{"status": "declined", "note": "a test"}` | report-viewer | 200 |  |

## AS-102 Admin › People: the people list for an administrator, refused for an Architect (negative)

Access › People: read by a Super Admin (the run's own accounts are in it), and asked for by an Architect: refused.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | a Super Admin finds the first administrator | `GET /api/v1/people?search=eaadmin` | super-admin | 200 | an item with username = "eaadmin" |
| 2 | an Architect reads it | `GET /api/v1/people` | architect | refused (401, 403, 404) |  |

## AS-103 Project › Calendar: events published to a calendar link, then more added and changed: the link follows (positive)

The project calendar's Subscribe link, as a calendar application reads it (no sign-in: the link is the key). The Architect takes the link; an all-day event is added and the link, read with no sign-in, holds it (its date and notes); two more are added (one at a time of day, one repeating weekly) and the link holds all three, the time and the repeat rule; one is renamed, one occurrence is left out and one is deleted, and the link follows each change; the link is renewed: the old one stops (404), the new one holds the calendar.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | take the calendar's link | `POST /api/v1/calendars/{project}/feed` `{}` | architect | 200 | keeps {feed} |
| 2 | add an all-day event | `POST /api/v1/calendars/{project}` `{"topic": "self_test_<run>_as103 design review", "starts_on": "2026-12-01", "notes": "self_test_<run>_as103 bring the gaps"}` | architect | 200, 201 | keeps {ev1} |
| 3 | the link, read with no sign-in, holds it | `GET {feed}` | nobody | 200 | holds "BEGIN:VCALENDAR"; holds "SUMMARY:self_test_<run>_as103 design review"; holds "DTSTART;VALUE=DATE:20261201"; holds "DESCRIPTION:self_test_<run>_as103 bring the gaps" |
| 4 | add an event at a time of day | `POST /api/v1/calendars/{project}` `{"topic": "self_test_<run>_as103 board", "starts_on": "2026-12-02", "at_time": "09:30", "minutes": 45}` | architect | 200, 201 | keeps {ev2} |
| 5 | add a weekly event, Mondays and Wednesdays, four times | `POST /api/v1/calendars/{project}` `{"topic": "self_test_<run>_as103 stand-up", "starts_on": "2026-12-07", "repeat": "weekly", "weekdays": [0, 2], "times": 4}` | architect | 200, 201 | keeps {ev3} |
| 6 | the link holds all three, the time and the repeat | `GET {feed}` | nobody | 200 | holds "SUMMARY:self_test_<run>_as103 design review"; holds "SUMMARY:self_test_<run>_as103 board"; holds "DTSTART:20261202T093000"; holds "DTEND:20261202T101500"; holds "SUMMARY:self_test_<run>_as103 stand-up"; holds "RRULE:FREQ=WEEKLY;BYDAY=MO,WE;COUNT=4" |
| 7 | rename the first | `PUT /api/v1/calendars/{project}/events/{ev1}` `{"topic": "self_test_<run>_as103 architecture review"}` | architect | 200 |  |
| 8 | leave one stand-up out | `PUT /api/v1/calendars/{project}/events/{ev3}` `{"skip": "2026-12-09"}` | architect | 200 |  |
| 9 | delete the board | `DELETE /api/v1/calendars/{project}/events/{ev2}` | super-admin | 200, 204 |  |
| 10 | the link follows: renamed, one left out, one gone | `GET {feed}` | nobody | 200 | holds "SUMMARY:self_test_<run>_as103 architecture review"; holds "SUMMARY:self_test_<run>_as103 stand-up"; holds "EXDATE;VALUE=DATE:20261209"; does not hold "SUMMARY:self_test_<run>_as103 design review"; does not hold "SUMMARY:self_test_<run>_as103 board" |
| 11 | renew the link | `POST /api/v1/calendars/{project}/feed` `{"renew": true}` | architect | 200 | keeps {feed2} |
| 12 | the old link stops | `GET {feed}` | nobody | 404 | says "No such calendar link" |
| 13 | the new link holds the calendar | `GET {feed2}` | nobody | 200 | holds "SUMMARY:self_test_<run>_as103 architecture review"; holds "SUMMARY:self_test_<run>_as103 stand-up" |
| 14 | clean-up: delete the first event | `DELETE /api/v1/calendars/{project}/events/{ev1}` | super-admin | 200, 204 |  |
| 15 | clean-up: delete the board, if it is still there | `DELETE /api/v1/calendars/{project}/events/{ev2}` | super-admin | 200, 204, 404 |  |
| 16 | clean-up: delete the stand-up | `DELETE /api/v1/calendars/{project}/events/{ev3}` | super-admin | 200, 204 |  |
| 17 | clean-up: the link holds none of them | `GET {feed2}` | nobody | 200 | does not hold "SUMMARY:self_test_<run>_as103 architecture review"; does not hold "SUMMARY:self_test_<run>_as103 stand-up" |
| 18 | clean-up: the calendar holds none of them | `GET /api/v1/calendars/{project}` | architect | 200 | does not hold "self_test_<run>_as103 stand-up" |

## AS-104 Project › Calendar: a link that is not one, a link for someone not on the project, wrong event data (negative)

Subscribe links and events: a link that does not exist read with no sign-in; a link asked for by someone with no role in the project; an event with no date, a time that is not one, and one ending before it starts.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | a link that does not exist | `GET /api/v1/calendar-feed/self-test-<run>-nothing.ics` | nobody | 404 | says "No such calendar link" |
| 2 | someone not on the project asks for its link | `POST /api/v1/calendars/{project}/feed` `{}` | no-role | refused (401, 403, 404) |  |
| 3 | an event with no date | `POST /api/v1/calendars/{project}` `{"topic": "self_test_<run>_as104 never"}` | architect | 400 | says "Give the event a date." |
| 4 | a time that is not one | `POST /api/v1/calendars/{project}` `{"topic": "self_test_<run>_as104 never", "starts_on": "2026-12-01", "at_time": "late"}` | architect | 400 | says "The time is HH:MM." |
| 5 | a repeat that ends before it starts | `POST /api/v1/calendars/{project}` `{"topic": "self_test_<run>_as104 never", "starts_on": "2026-12-10", "repeat": "daily", "until_on": "2026-12-01"}` | architect | 400 | says "It cannot end before it starts." |
| 6 | none of them is in the calendar | `GET /api/v1/calendars/{project}` | architect | 200 | does not hold "self_test_<run>_as104 never" |

## AS-105 Organisation calendar: events published to the organisation's calendar link, then more added and changed (positive)

The organisation's calendar (Super Admins keep it, everyone reads it): an Architect takes its Subscribe link; a Super Admin adds an all-day event and the link, read with no sign-in, holds it; a timed and a monthly event are added and the link holds all three; one is renamed and one deleted and the link follows; the calendar, read by the Architect, lists them; the clean-up deletes them and the link then holds none.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | an Architect takes the organisation calendar's link | `POST /api/v1/calendars/org/feed` `{}` | architect | 200 | keeps {feed} |
| 2 | a Super Admin adds an all-day event | `POST /api/v1/calendars/org` `{"topic": "self_test_<run>_as105 quarterly planning", "starts_on": "2026-12-03", "notes": "self_test_<run>_as105 all architects"}` | super-admin | 200, 201 | keeps {ev1} |
| 3 | the link, read with no sign-in, holds it | `GET {feed}` | nobody | 200 | holds "X-WR-CALNAME:Organisation calendar"; holds "SUMMARY:self_test_<run>_as105 quarterly planning"; holds "DTSTART;VALUE=DATE:20261203"; holds "DESCRIPTION:self_test_<run>_as105 all architects" |
| 4 | add an event at a time of day | `POST /api/v1/calendars/org` `{"topic": "self_test_<run>_as105 town hall", "starts_on": "2026-12-04", "at_time": "14:00", "minutes": 90}` | super-admin | 200, 201 | keeps {ev2} |
| 5 | add a monthly event, three times | `POST /api/v1/calendars/org` `{"topic": "self_test_<run>_as105 board", "starts_on": "2026-12-10", "repeat": "monthly", "times": 3}` | super-admin | 200, 201 | keeps {ev3} |
| 6 | the link holds all three, the time and the repeat | `GET {feed}` | nobody | 200 | holds "SUMMARY:self_test_<run>_as105 quarterly planning"; holds "SUMMARY:self_test_<run>_as105 town hall"; holds "DTSTART:20261204T140000"; holds "DTEND:20261204T153000"; holds "SUMMARY:self_test_<run>_as105 board"; holds "RRULE:FREQ=MONTHLY;COUNT=3" |
| 7 | the calendar, read by the Architect, lists them | `GET /api/v1/calendars/org` | architect | 200 | holds "self_test_<run>_as105 quarterly planning"; holds "self_test_<run>_as105 town hall"; holds "self_test_<run>_as105 board" |
| 8 | rename the first | `PUT /api/v1/calendars/org/events/{ev1}` `{"topic": "self_test_<run>_as105 annual planning"}` | super-admin | 200 |  |
| 9 | delete the town hall | `DELETE /api/v1/calendars/org/events/{ev2}` | super-admin | 200, 204 |  |
| 10 | the link follows: renamed, one gone | `GET {feed}` | nobody | 200 | holds "SUMMARY:self_test_<run>_as105 annual planning"; holds "SUMMARY:self_test_<run>_as105 board"; does not hold "SUMMARY:self_test_<run>_as105 quarterly planning"; does not hold "SUMMARY:self_test_<run>_as105 town hall" |
| 11 | clean-up: delete the first event | `DELETE /api/v1/calendars/org/events/{ev1}` | super-admin | 200, 204 |  |
| 12 | clean-up: delete the town hall, if it is still there | `DELETE /api/v1/calendars/org/events/{ev2}` | super-admin | 200, 204, 404 |  |
| 13 | clean-up: delete the board | `DELETE /api/v1/calendars/org/events/{ev3}` | super-admin | 200, 204 |  |
| 14 | clean-up: the link holds none of them | `GET {feed}` | nobody | 200 | does not hold "SUMMARY:self_test_<run>_as105 annual planning"; does not hold "SUMMARY:self_test_<run>_as105 board" |
| 15 | clean-up: the organisation calendar holds none of them | `GET /api/v1/calendars/org` | architect | 200 | does not hold "self_test_<run>_as105 board" |

## AS-106 Organisation calendar: only Super Admins keep the organisation's calendar (negative)

The organisation's calendar: an Architect adds an event, and changes and deletes a Super Admin's: each refused in words, nothing changed; an event with no topic.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | an Architect adds an event | `POST /api/v1/calendars/org` `{"topic": "self_test_<run>_as106 never", "starts_on": "2026-12-03"}` | architect | 403 | says "kept by Super Admins" |
| 2 | a Super Admin adds one | `POST /api/v1/calendars/org` `{"topic": "self_test_<run>_as106 kept", "starts_on": "2026-12-05"}` | super-admin | 200, 201 | keeps {ev} |
| 3 | an Architect renames it | `PUT /api/v1/calendars/org/events/{ev}` `{"topic": "self_test_<run>_as106 taken"}` | architect | 403 | says "kept by Super Admins" |
| 4 | an Architect deletes it | `DELETE /api/v1/calendars/org/events/{ev}` | architect | 403 | says "kept by Super Admins" |
| 5 | it is unchanged | `GET /api/v1/calendars/org` | architect | 200 | holds "self_test_<run>_as106 kept"; does not hold "self_test_<run>_as106 taken" |
| 6 | an event with no topic | `POST /api/v1/calendars/org` `{"starts_on": "2026-12-05"}` | super-admin | 400 | says "Give the event a topic." |
| 7 | none of the refused ones is in the calendar | `GET /api/v1/calendars/org` | architect | 200 | does not hold "self_test_<run>_as106 never" |
| 8 | clean-up: delete it | `DELETE /api/v1/calendars/org/events/{ev}` | super-admin | 200, 204 |  |

## AS-107 Admin › Documents OCR: turn OCR on, watch it work for two and a half minutes, turn it off (positive)

System Admin › Settings › Documents: read scanned pages (OCR), touching the whole installation (the self-test runs on non-production installations only). OCR is off to start with (when it is already on, the scenario leaves it and is skipped). A PDF is uploaded to the run's project so Documents has a document to read; OCR switched on; the status (what everyone sees) reads on and working; it is then read every 30 seconds for 150 seconds: each read on, running or done, and its last check must move (the minute job is following it); OCR switched off; the status reads off with nothing waiting. The clean-up switches it off whatever happened, and deletes the PDF.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | OCR's status, as everyone sees it | `GET /api/v1/documents-ocr` | super-admin | 200 | skipped when on = true |
| 2 | a PDF for Documents to read | `POST /api/v1/projects/{project}/other-uploads` (uploads uploads/document-v2.pdf) | architect | 200, 201 | keeps {up} |
| 3 | name it | `PUT /api/v1/projects/{project}/other-uploads/{up}` `{"title": "self_test_<run>_as107 scan"}` | architect | 200 |  |
| 4 | switch OCR on | `PUT /api/v1/admin/settings` `{"documents_ocr": true}` | super-admin | 200 | holds "OCR is being switched on"; values.documents_ocr = true |
| 5 | the settings hold it on | `GET /api/v1/admin/settings` | super-admin | 200 | an item with key = "documents_ocr", value = true |
| 6 | the status reads on and working | `GET /api/v1/documents-ocr` | super-admin | 200 | on = true; documents at least 1; state one of running, done; read again until it holds (up to 180 s) |
| 7 | it keeps working: read every 30 seconds for 150 seconds | `GET /api/v1/documents-ocr` | super-admin | 200 | on = true; state one of running, done, parked; read again until it holds (up to 60 s); read every 30 s for 150 s, each holding it; checked_at must move |
| 8 | switch OCR off | `PUT /api/v1/admin/settings` `{"documents_ocr": false}` | super-admin | 200 | holds "OCR is being switched off" |
| 9 | the status reads off, nothing waiting | `GET /api/v1/documents-ocr` | super-admin | 200 | on = false; state = "off"; waiting = 0; read again until it holds (up to 180 s) |
| 10 | clean-up: OCR off, whatever happened | `PUT /api/v1/admin/settings` `{"documents_ocr": false}` | super-admin | 200 |  |
| 11 | clean-up: the settings hold it off | `GET /api/v1/admin/settings` | super-admin | 200 | an item with key = "documents_ocr", value = false |
| 12 | clean-up: delete the PDF | `DELETE /api/v1/projects/{project}/other-uploads/{up}` | super-admin | 200, 204 |  |
| 13 | clean-up: the project's uploads no longer hold it | `GET /api/v1/projects/{project}/other-uploads` | architect | 200 | does not hold "self_test_<run>_as107 scan" |

## AS-108 Admin › Documents OCR: OCR switched by an Architect, or set to a value that is not on or off (negative)

System Admin › Settings › Documents' OCR: switched on by an Architect, and sent as 'maybe': refused, OCR still off (skipped when it is already on).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | OCR's status | `GET /api/v1/documents-ocr` | super-admin | 200 | skipped when on = true |
| 2 | an Architect switches it on | `PUT /api/v1/admin/settings` `{"documents_ocr": true}` | architect | refused (401, 403, 404) |  |
| 3 | a value that is not on or off | `PUT /api/v1/admin/settings` `{"documents_ocr": "maybe"}` | super-admin | 400 | says "on or off" |
| 4 | it is still off | `GET /api/v1/documents-ocr` | super-admin | 200 | on = false; read again until it holds (up to 45 s) |
| 5 | the settings hold it off | `GET /api/v1/admin/settings` | super-admin | 200 | an item with key = "documents_ocr", value = false |

## AS-109 Project › Operating models: an operating model: items in its areas, a target state, the gaps made tasks, exported, removed (positive)

Operating models (Release 17, D1109): one made from the starter, a team and a lane's step added, a target state copied from the current one and changed, the gaps between them read and one made a task, exported as PNG, then removed with the task.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | make one from the starter | `POST /api/v1/projects/{project}/operating-models` `{"name": "self_test_<run>_as109 claims operations", "template": "starter"}` | architect | 200, 201 | keeps {om} |
| 2 | its current state | `GET /api/v1/projects/{project}/operating-models/{om}` | architect | 200 | keeps {cur} |
| 3 | add a team to the current state | `POST /api/v1/projects/{project}/operating-model-states/{cur}` `{"area": "teams", "name": "self_test_<run>_as109 triage team", "count": "4", "does": "Sorts claims"}` | architect | 200, 201 | keeps {team} |
| 4 | add a target state, a copy of the current one | `POST /api/v1/projects/{project}/operating-models/{om}/states` `{"kind": "target", "from": "{cur}"}` | architect | 200, 201 | keeps {tgt} |
| 5 | the team has 6 people in the target | `PUT /api/v1/projects/{project}/operating-model-states/{tgt}/teams/{team}` `{"count": "6"}` | architect | 200 |  |
| 6 | the operating models hold it | `GET /api/v1/projects/{project}/operating-models` | architect | 200 | holds "self_test_<run>_as109 claims operations"; holds "Target state" |
| 7 | the gaps say the team changed | `GET /api/v1/projects/{project}/operating-models/{om}/gaps?from={cur}&to={tgt}` | architect | 200 | holds "self_test_<run>_as109 triage team (6)" |
| 8 | the gap made a task | `POST /api/v1/projects/{project}/operating-models/{om}/tasks` `{"from": "{cur}", "to": "{tgt}", "keys": ["teams:{team}"]}` | architect | 200 |  |
| 9 | the tasks hold it (the run's project goes at the end, with its tasks) | `GET /api/v1/projects/{project}/tasks` | architect | 200 | holds "self_test_<run>_as109 triage team" |
| 10 | export the target as PNG | `GET /api/v1/projects/{project}/operating-models/{om}/export?format=png&state={tgt}&compare={cur}` | architect | 200 |  |
| 11 | clean-up: remove the operating model | `DELETE /api/v1/projects/{project}/operating-models/{om}` | super-admin | 200, 204 |  |
| 12 | clean-up: the operating models no longer hold it | `GET /api/v1/projects/{project}/operating-models` | architect | 200 | does not hold "self_test_<run>_as109 claims operations" |

## AS-110 Project › Operating models: operating models with missing data, a clash, a cadence or a count that is wrong, and a second target (negative)

An operating model with no name, a second with the same name, an item with no area or no name, a team whose people are a word, a forum met 'sometimes', a second target state, and one made by the Stakeholder.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | no name | `POST /api/v1/projects/{project}/operating-models` `{}` | architect | 400 | says "Name the operating model." |
| 2 | one operating model | `POST /api/v1/projects/{project}/operating-models` `{"name": "self_test_<run>_as110 model"}` | architect | 200, 201 | keeps {om} |
| 3 | its current state | `GET /api/v1/projects/{project}/operating-models/{om}` | architect | 200 | keeps {cur} |
| 4 | a second with the same name | `POST /api/v1/projects/{project}/operating-models` `{"name": "self_test_<run>_as110 model"}` | architect | 409 | says "already" |
| 5 | an item with no area | `POST /api/v1/projects/{project}/operating-model-states/{cur}` `{"name": "self_test_<run>_as110 x"}` | architect | 400 | says "Choose the area" |
| 6 | a team with no name | `POST /api/v1/projects/{project}/operating-model-states/{cur}` `{"area": "teams"}` | architect | 400 | says "Write the team first" |
| 7 | a team of 'many' people | `POST /api/v1/projects/{project}/operating-model-states/{cur}` `{"area": "teams", "name": "self_test_<run>_as110 x", "count": "many"}` | architect | 400 | says "whole number" |
| 8 | a forum met sometimes | `POST /api/v1/projects/{project}/operating-model-states/{cur}` `{"area": "forums", "name": "self_test_<run>_as110 x", "cadence": "sometimes"}` | architect | 400 | says "The cadence is one of" |
| 9 | a target state | `POST /api/v1/projects/{project}/operating-models/{om}/states` `{"kind": "target"}` | architect | 200, 201 |  |
| 10 | a second target state | `POST /api/v1/projects/{project}/operating-models/{om}/states` `{"kind": "target", "name": "self_test_<run>_as110 again"}` | architect | 409 | says "already" |
| 11 | the Stakeholder makes one | `POST /api/v1/projects/{project}/operating-models` `{"name": "self_test_<run>_as110 never"}` | report-viewer | refused (401, 403, 404) |  |
| 12 | none of the refused ones were saved | `GET /api/v1/projects/{project}/operating-models` | architect | 200 | does not hold "self_test_<run>_as110 never" |
| 13 | clean-up: remove the operating model | `DELETE /api/v1/projects/{project}/operating-models/{om}` | super-admin | 200, 204 |  |

## AS-111 Model library › Industry packs from GitHub: the sample pack checked for, installed with its model, shown in the library, removed (positive)

Industry packs from GitHub (D1118, D1119): Check for packs reads EA Explorer's own repository and finds the sample dummy pack; Install puts its files in the library's tiles and its model package in the library as a reference model; then the pack is removed (its model withdrawn, never deleted). Needs this server to reach GitHub.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | check EA Explorer's own repository for packs | `POST /api/v1/industry-packs/check` `{}` | super-admin | 200, 201 | holds "sample-dummy-industry-pack"; holds "Sample dummy industry pack" |
| 2 | install the sample pack (or again over itself) | `POST /api/v1/industry-packs/install` `{"source": "ea-explorer", "pack": "sample-dummy-industry-pack"}` | super-admin | 200 | holds "Sample dummy industry pack" |
| 3 | the library's packs hold it, from GitHub | `GET /api/v1/industry-packs` | architect | 200 | holds "Sample dummy industry pack" |
| 4 | its tiles hold its files | `GET /api/v1/industry-packs/sample-dummy-industry-pack` | architect | 200 | holds "Read me first"; holds "Sample guide" |
| 5 | its model is in the library | `GET /api/v1/models` | architect | 200 | holds "Sample dummy industry model" |
| 6 | clean-up: remove the pack (its model withdrawn) | `DELETE /api/v1/industry-packs/installed/sample-dummy-industry-pack` | super-admin | 200 |  |
| 7 | clean-up: the library's packs no longer hold it | `GET /api/v1/industry-packs` | architect | 200 | does not hold "Sample dummy industry pack" |

## AS-112 Model library › Industry packs from GitHub: a source that is not GitHub, EA Explorer's own removed, a pack or source that is not there, and an Architect at it (negative)

A source at another site, EA Explorer's own repository removed, a pack with a name no pack has, one from a source that is not there, and an Architect adding a source or checking for packs: each refused, nothing added.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | a source that is not on GitHub | `POST /api/v1/industry-packs/sources` `{"url": "https://gitlab.com/acme/self_test_<run>_as112"}` | super-admin | 400 | says "GitHub repository's address" |
| 2 | an Architect adds a source | `POST /api/v1/industry-packs/sources` `{"url": "https://github.com/acme/self_test_<run>_as112"}` | architect | refused (401, 403, 404) |  |
| 3 | an Architect checks for packs | `POST /api/v1/industry-packs/check` `{}` | architect | refused (401, 403, 404) |  |
| 4 | EA Explorer's own repository removed | `DELETE /api/v1/industry-packs/sources/ea-explorer` | super-admin | 409 | says "cannot be removed" |
| 5 | a pack with a name no pack has | `POST /api/v1/industry-packs/install` `{"source": "ea-explorer", "pack": "Not A Pack"}` | super-admin | 404 | says "No such pack" |
| 6 | a pack from a source that is not there | `POST /api/v1/industry-packs/install` `{"source": "nowhere", "pack": "sample-dummy-industry-pack"}` | super-admin | 404 | says "No such source" |
| 7 | no source was added | `GET /api/v1/industry-packs/sources` | super-admin | 200 | does not hold "self_test_<run>_as112" |

## AS-113 Model › Commits: two people change the same field: the second commit clashes, theirs kept (positive)

The Changes tab, two people at once: the model's admin and its Committer both change an application's description; the Committer commits first; the admin's commit comes back as a clash naming the field, both values and the starting one; resolved (theirs kept) and committed; the application then holds the committer's words.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as113_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as113_model" |
| 4 | give the run's committer a role on the model | `POST /api/v1/models/{own}/people` `{"username": "svc-self-test-<run>-committer", "role": "committer"}` | super-admin | 200, 201 |  |
| 5 | an application, app | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as113 app", "description": "first words"}` | super-admin | 200, 201 | keeps {ent} |
| 6 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as113 app"}` | super-admin | 200, 201 |  |
| 7 | the admin changes the description (not committed) | `PATCH /api/v1/models/{own}/content/entities/{ent}` `{"description": "the admin's words"}` | super-admin | 200 |  |
| 8 | the other person changes it differently | `PATCH /api/v1/models/{own}/content/entities/{ent}` `{"description": "the committer's words"}` | committer | 200 |  |
| 9 | the other person commits first | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as113 first"}` | committer | 200, 201 |  |
| 10 | the admin's commit clashes: each field, theirs and mine | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as113 second"}` | super-admin | 409 | holds "Someone else committed a different value"; holds "the committer's words"; holds "the admin's words"; keeps {chg} |
| 11 | commit again, resolved: theirs kept | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as113 resolved", "resolutions": {"{chg}": {"fields": {"description": "theirs"}}}}` | super-admin | 200, 201 |  |
| 12 | the application holds what was chosen | `GET /api/v1/models/{own}/entities/{ent}` | super-admin | 200 | description = "the committer's words" |
| 13 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as113 done"}` | super-admin | 200, 201, 409 |  |
| 14 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as113_model` | super-admin | 200, 204 |  |
| 15 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-114 Model › Commits: two people change the same field: the second commit clashes, mine kept (positive)

The Changes tab, two people at once: the model's admin and its Committer both change an application's description; the Committer commits first; the admin's commit comes back as a clash naming the field, both values and the starting one; resolved (mine kept) and committed; the application then holds the admin's words.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as114_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as114_model" |
| 4 | give the run's committer a role on the model | `POST /api/v1/models/{own}/people` `{"username": "svc-self-test-<run>-committer", "role": "committer"}` | super-admin | 200, 201 |  |
| 5 | an application, app | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as114 app", "description": "first words"}` | super-admin | 200, 201 | keeps {ent} |
| 6 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as114 app"}` | super-admin | 200, 201 |  |
| 7 | the admin changes the description (not committed) | `PATCH /api/v1/models/{own}/content/entities/{ent}` `{"description": "the admin's words"}` | super-admin | 200 |  |
| 8 | the other person changes it differently | `PATCH /api/v1/models/{own}/content/entities/{ent}` `{"description": "the committer's words"}` | committer | 200 |  |
| 9 | the other person commits first | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as114 first"}` | committer | 200, 201 |  |
| 10 | the admin's commit clashes: each field, theirs and mine | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as114 second"}` | super-admin | 409 | holds "Someone else committed a different value"; holds "the committer's words"; holds "the admin's words"; keeps {chg} |
| 11 | commit again, resolved: mine kept | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as114 resolved", "resolutions": {"{chg}": "mine"}}` | super-admin | 200, 201 |  |
| 12 | the application holds what was chosen | `GET /api/v1/models/{own}/entities/{ent}` | super-admin | 200 | description = "the admin's words" |
| 13 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as114 done"}` | super-admin | 200, 201, 409 |  |
| 14 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as114_model` | super-admin | 200, 204 |  |
| 15 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-115 Model › Commits: two people change the same field: the second commit clashes, a value agreed (positive)

The Changes tab, two people at once: the model's admin and its Committer both change an application's description; the Committer commits first; the admin's commit comes back as a clash naming the field, both values and the starting one; resolved (a value agreed) and committed; the application then holds the agreed words.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as115_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as115_model" |
| 4 | give the run's committer a role on the model | `POST /api/v1/models/{own}/people` `{"username": "svc-self-test-<run>-committer", "role": "committer"}` | super-admin | 200, 201 |  |
| 5 | an application, app | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as115 app", "description": "first words"}` | super-admin | 200, 201 | keeps {ent} |
| 6 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as115 app"}` | super-admin | 200, 201 |  |
| 7 | the admin changes the description (not committed) | `PATCH /api/v1/models/{own}/content/entities/{ent}` `{"description": "the admin's words"}` | super-admin | 200 |  |
| 8 | the other person changes it differently | `PATCH /api/v1/models/{own}/content/entities/{ent}` `{"description": "the committer's words"}` | committer | 200 |  |
| 9 | the other person commits first | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as115 first"}` | committer | 200, 201 |  |
| 10 | the admin's commit clashes: each field, theirs and mine | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as115 second"}` | super-admin | 409 | holds "Someone else committed a different value"; holds "the committer's words"; holds "the admin's words"; keeps {chg} |
| 11 | commit again, resolved: a value agreed | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as115 resolved", "resolutions": {"{chg}": {"fields": {"description": {"value": "the agreed words"}}}}}` | super-admin | 200, 201 |  |
| 12 | the application holds what was chosen | `GET /api/v1/models/{own}/entities/{ent}` | super-admin | 200 | description = "the agreed words" |
| 13 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as115 done"}` | super-admin | 200, 201, 409 |  |
| 14 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as115_model` | super-admin | 200, 204 |  |
| 15 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-116 Model › Commits: a clash skipped: the admin's change is dropped, the other person's stands (positive)

The same clash, resolved by skipping the admin's change: the commit goes through without it, the application keeps the Committer's words and nothing of the admin's is left uncommitted.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as116_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as116_model" |
| 4 | give the run's committer a role on the model | `POST /api/v1/models/{own}/people` `{"username": "svc-self-test-<run>-committer", "role": "committer"}` | super-admin | 200, 201 |  |
| 5 | an application, app | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as116 app", "description": "first words"}` | super-admin | 200, 201 | keeps {ent} |
| 6 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as116 app"}` | super-admin | 200, 201 |  |
| 7 | the admin changes the description (not committed) | `PATCH /api/v1/models/{own}/content/entities/{ent}` `{"description": "the admin's words"}` | super-admin | 200 |  |
| 8 | the other person changes it differently | `PATCH /api/v1/models/{own}/content/entities/{ent}` `{"description": "the committer's words"}` | committer | 200 |  |
| 9 | the other person commits first | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as116 first"}` | committer | 200, 201 |  |
| 10 | the admin's commit clashes: each field, theirs and mine | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as116 second"}` | super-admin | 409 | holds "Someone else committed a different value"; holds "the committer's words"; holds "the admin's words"; keeps {chg} |
| 11 | commit again, the clashing change skipped | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as116 skipped", "resolutions": {"{chg}": "skip"}}` | super-admin | 200, 201 |  |
| 12 | the application keeps the committer's words | `GET /api/v1/models/{own}/entities/{ent}` | super-admin | 200 | description = "the committer's words" |
| 13 | nothing of the admin's is left uncommitted | `GET /api/v1/models/{own}/changes` | super-admin | 200 | does not hold "the admin's words" |
| 14 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as116 done"}` | super-admin | 200, 201, 409 |  |
| 15 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as116_model` | super-admin | 200, 204 |  |
| 16 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-117 Model › Commits: edit against delete: the application was deleted meanwhile, the edit is skipped (positive)

The admin changes an application while the Committer deletes it and commits; the admin's commit comes back saying it was deleted since, with skip as the only choice; skipped, and the application stays deleted.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as117_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as117_model" |
| 4 | give the run's committer a role on the model | `POST /api/v1/models/{own}/people` `{"username": "svc-self-test-<run>-committer", "role": "committer"}` | super-admin | 200, 201 |  |
| 5 | an application, app | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as117 app", "description": "first words"}` | super-admin | 200, 201 | keeps {ent} |
| 6 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as117 app"}` | super-admin | 200, 201 |  |
| 7 | the admin changes it (not committed) | `PATCH /api/v1/models/{own}/content/entities/{ent}` `{"description": "the admin's words"}` | super-admin | 200 |  |
| 8 | the Committer deletes it | `DELETE /api/v1/models/{own}/content/entities/{ent}` | committer | 200, 204 |  |
| 9 | and commits | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as117 deleted"}` | committer | 200, 201 |  |
| 10 | the admin's commit: it was deleted since | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as117 edit"}` | super-admin | 409 | holds "deleted since"; keeps {chg} |
| 11 | commit again, the edit skipped | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as117 skipped", "resolutions": {"{chg}": "skip"}}` | super-admin | 200, 201 |  |
| 12 | the application stays deleted | `GET /api/v1/models/{own}/entities/{ent}` | super-admin | 404 |  |
| 13 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as117 done"}` | super-admin | 200, 201, 409 |  |
| 14 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as117_model` | super-admin | 200, 204 |  |
| 15 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-118 Model › Commits: delete against edit: changed meanwhile, the delete is kept on purpose (positive)

The admin deletes an application while the Committer changes it and commits; the admin's delete comes back saying it was changed since, with the field changed; the admin keeps the delete (mine) and the application is gone.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as118_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as118_model" |
| 4 | give the run's committer a role on the model | `POST /api/v1/models/{own}/people` `{"username": "svc-self-test-<run>-committer", "role": "committer"}` | super-admin | 200, 201 |  |
| 5 | an application, app | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as118 app", "description": "first words"}` | super-admin | 200, 201 | keeps {ent} |
| 6 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as118 app"}` | super-admin | 200, 201 |  |
| 7 | the admin deletes it (not committed) | `DELETE /api/v1/models/{own}/content/entities/{ent}` | super-admin | 200, 204 |  |
| 8 | the Committer changes it | `PATCH /api/v1/models/{own}/content/entities/{ent}` `{"description": "the committer's words"}` | committer | 200 |  |
| 9 | and commits | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as118 changed"}` | committer | 200, 201 |  |
| 10 | the admin's delete: changed by someone else since | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as118 delete"}` | super-admin | 409 | holds "changed by someone else"; holds "the committer's words"; keeps {chg} |
| 11 | commit again, the delete kept | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as118 deleted", "resolutions": {"{chg}": "mine"}}` | super-admin | 200, 201 |  |
| 12 | the application is gone | `GET /api/v1/models/{own}/entities/{ent}` | super-admin | 404 |  |
| 13 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as118 done"}` | super-admin | 200, 201, 409 |  |
| 14 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as118_model` | super-admin | 200, 204 |  |
| 15 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-119 Model › Commits: a relationship to an application deleted meanwhile cannot be added (positive)

The admin relates two applications while the Committer deletes the second and commits; the admin's commit says the relationship cannot be added; skipped, the first application has no relationship to it.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as119_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as119_model" |
| 4 | give the run's committer a role on the model | `POST /api/v1/models/{own}/people` `{"username": "svc-self-test-<run>-committer", "role": "committer"}` | super-admin | 200, 201 |  |
| 5 | an application, portal | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as119 portal", "description": "one"}` | super-admin | 200, 201 | keeps {ent} |
| 6 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as119 portal"}` | super-admin | 200, 201 |  |
| 7 | an application, ledger | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as119 ledger", "description": "two"}` | super-admin | 200, 201 | keeps {b} |
| 8 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as119 ledger"}` | super-admin | 200, 201 |  |
| 9 | the admin relates them (not committed) | `POST /api/v1/models/{own}/content/relationships` `{"relationship_type": "Association", "source": "{ent}", "target": "{b}"}` | super-admin | 200, 201 |  |
| 10 | the Committer deletes the ledger | `DELETE /api/v1/models/{own}/content/entities/{b}` | committer | 200, 204 |  |
| 11 | and commits | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as119 deleted"}` | committer | 200, 201 |  |
| 12 | the admin's commit: the relationship cannot be added | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as119 relate"}` | super-admin | 409 | holds "cannot be added"; keeps {chg} |
| 13 | commit again, the relationship skipped | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as119 skipped", "resolutions": {"{chg}": "skip"}}` | super-admin | 200, 201 |  |
| 14 | the portal relates to nothing gone | `GET /api/v1/models/{own}/entities/{ent}` | super-admin | 200 | does not hold "self_test_<run>_as119 ledger" |
| 15 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as119 done"}` | super-admin | 200, 201, 409 |  |
| 16 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as119_model` | super-admin | 200, 204 |  |
| 17 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-120 Model › Commits: both make the same application: two are committed, found as duplicates, merged into one (positive)

The admin and the Committer each make an application with the same name, and each commits (making is never a clash); Improve data quality then finds the pair, and merging keeps one: the other's old id leads to it (D361) and the pair is no longer listed.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as120_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as120_model" |
| 4 | give the run's committer a role on the model | `POST /api/v1/models/{own}/people` `{"username": "svc-self-test-<run>-committer", "role": "committer"}` | super-admin | 200, 201 |  |
| 5 | the admin makes it | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as120 same"}` | super-admin | 200, 201 | keeps {a} |
| 6 | the Committer makes one with the same name | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as120 same"}` | committer | 200, 201 | keeps {b} |
| 7 | the Committer commits | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as120 theirs"}` | committer | 200, 201 |  |
| 8 | the admin commits: no clash | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as120 mine"}` | super-admin | 200, 201 |  |
| 9 | the likely duplicates hold the pair | `GET /api/v1/models/{own}/duplicates` | super-admin | 200 | holds "self_test_<run>_as120 same" |
| 10 | merge them into the admin's | `POST /api/v1/models/{own}/duplicates/merge` `{"keep": "{a}", "others": ["{b}"]}` | super-admin | 200, 201 |  |
| 11 | the one kept is there | `GET /api/v1/models/{own}/entities/{a}` | super-admin | 200 | name = "self_test_<run>_as120 same" |
| 12 | the other's old id now leads to the one kept | `GET /api/v1/models/{own}/entities/{b}` | super-admin | 200 | id = "{a}" |
| 13 | they are no longer listed as duplicates | `GET /api/v1/models/{own}/duplicates` | super-admin | 200 | does not hold "self_test_<run>_as120 same" |
| 14 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as120 done"}` | super-admin | 200, 201, 409 |  |
| 15 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as120_model` | super-admin | 200, 204 |  |
| 16 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-121 Model › Commits: an Architect asks for a commit, the committer rejects it with a reason (positive)

An Architect, who may change but not commit, changes an application and asks for a commit with a note; the admin reads the request and rejects it with a reason; the application keeps its first words.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as121_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as121_model" |
| 4 | give the run's architect a role on the model | `POST /api/v1/models/{own}/people` `{"username": "svc-self-test-<run>-architect", "role": "architect"}` | super-admin | 200, 201 |  |
| 5 | an application, app | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as121 app", "description": "first words"}` | super-admin | 200, 201 | keeps {ent} |
| 6 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as121 app"}` | super-admin | 200, 201 |  |
| 7 | the Architect changes it | `PATCH /api/v1/models/{own}/content/entities/{ent}` `{"description": "the architect's words"}` | architect | 200 |  |
| 8 | and asks for a commit | `POST /api/v1/models/{own}/changes/request` `{"note": "self_test_<run>_as121 please"}` | architect | 200, 201 | keeps {set} |
| 9 | the admin sees the request | `GET /api/v1/models/{own}/changes` | super-admin | 200 | holds "self_test_<run>_as121 please"; holds "self_test_<run>_as121 app" |
| 10 | and rejects it, saying why | `POST /api/v1/models/{own}/changes/reject` `{"set": "{set}", "note": "self_test_<run>_as121 not now"}` | super-admin | 200, 201 | rejected = 1 |
| 11 | the application keeps its first words | `GET /api/v1/models/{own}/entities/{ent}` | super-admin | 200 | description = "first words" |
| 12 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as121 done"}` | super-admin | 200, 201, 409 |  |
| 13 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as121_model` | super-admin | 200, 204 |  |
| 14 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-122 Model › Commits: a clash is not committed until resolved; an Architect cannot commit; nothing to ask for (negative)

The clash sent again with no resolution is refused again and nothing changes; an Architect committing is refused; asking for a commit with no changes says there are none.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as122_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as122_model" |
| 4 | give the run's committer a role on the model | `POST /api/v1/models/{own}/people` `{"username": "svc-self-test-<run>-committer", "role": "committer"}` | super-admin | 200, 201 |  |
| 5 | give the run's architect a role on the model | `POST /api/v1/models/{own}/people` `{"username": "svc-self-test-<run>-architect", "role": "architect"}` | super-admin | 200, 201 |  |
| 6 | an application, app | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as122 app", "description": "first words"}` | super-admin | 200, 201 | keeps {ent} |
| 7 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as122 app"}` | super-admin | 200, 201 |  |
| 8 | the admin changes the description (not committed) | `PATCH /api/v1/models/{own}/content/entities/{ent}` `{"description": "the admin's words"}` | super-admin | 200 |  |
| 9 | the other person changes it differently | `PATCH /api/v1/models/{own}/content/entities/{ent}` `{"description": "the committer's words"}` | committer | 200 |  |
| 10 | the other person commits first | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as122 first"}` | committer | 200, 201 |  |
| 11 | the admin's commit clashes: each field, theirs and mine | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as122 second"}` | super-admin | 409 | holds "Someone else committed a different value"; holds "the committer's words"; holds "the admin's words"; keeps {chg} |
| 12 | the same commit, no resolution | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as122 again"}` | super-admin | 409 | says "clash with what was committed" |
| 13 | what is committed is the committer's words still (read by the Committer: the admin sees their own pending words over it) | `GET /api/v1/models/{own}/entities/{ent}` | committer | 200 | description = "the committer's words" |
| 14 | an Architect commits | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as122 never"}` | architect | refused (401, 403, 404) |  |
| 15 | an Architect asks for a commit with nothing changed | `POST /api/v1/models/{own}/changes/request` `{"note": "self_test_<run>_as122 nothing"}` | architect | 404 | says "no uncommitted changes" |
| 16 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as122 done"}` | super-admin | 200, 201, 409 |  |
| 17 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as122_model` | super-admin | 200, 204 |  |
| 18 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-123 Model › Merge requests: a field changed only in the child is merged into the parent, the child refreshed (positive)

Merge to parent: an application in the parent, a child made from it; the child changes the description (the parent does not); the preview shows it, the request is sent, the change is pre-accepted and merged; the parent then holds the child's words, and the child is refreshed from the parent.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as123_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as123_model" |
| 4 | an application, app | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as123 app", "description": "first words"}` | super-admin | 200, 201 | keeps {ent} |
| 5 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as123 app"}` | super-admin | 200, 201 |  |
| 6 | make a child of it, with its content (it merges back into it) | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as123_child", "parent": "{own}", "copy": "content", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {kid} (recorded as the run's test data) |
| 7 | the child names its parent | `GET /api/v1/models/{kid}` | super-admin | 200 | holds "self_test_<run>_as123_child" |
| 8 | the child's copy of app | `GET /api/v1/models/{kid}/entity-list?type=ApplicationComponent&limit=500` | super-admin | 200 | keeps {kx} |
| 9 | the child changes the description | `PATCH /api/v1/models/{kid}/content/entities/{kx}` `{"description": "the child's words"}` | super-admin | 200 |  |
| 10 | and commits | `POST /api/v1/models/{kid}/changes/commit` `{"message": "self_test_<run>_as123 child"}` | super-admin | 200, 201 |  |
| 11 | the preview shows the change, no conflict | `GET /api/v1/models/{kid}/merge-requests/preview` | super-admin | 200 | holds "the child's words"; counts.conflicts = 0 |
| 12 | send the child for merge into its parent | `POST /api/v1/models/{kid}/merge-requests?wait=true` `{"note": "self_test_<run>_as123 please merge"}` | super-admin | 200, 201 | keeps {mr} |
| 13 | merge what is accepted into the parent (one commit, tagged first) | `POST /api/v1/merge-requests/{mr}/merge?wait=true` `{}` | super-admin | 200, 201 |  |
| 14 | the child's admin closes it: refresh | `POST /api/v1/merge-requests/{mr}/finish?wait=true` `{"choice": "refresh", "note": "self_test_<run>_as123 refresh"}` | super-admin | 200, 201 | after = "refreshed" |
| 15 | the request is closed | `GET /api/v1/merge-requests/{mr}` | super-admin | 200 | status = "closed" |
| 16 | the parent holds the child's words | `GET /api/v1/models/{own}/entities/{ent}` | super-admin | 200 | description = "the child's words" |
| 17 | clean-up: unfreeze the child if a step froze it | `POST /api/v1/models/{kid}/unfreeze` | super-admin | 200, 409 |  |
| 18 | clean-up: commit what is pending | `POST /api/v1/models/{kid}/changes/commit` `{"message": "self_test_<run>_as123 done"}` | super-admin | 200, 201, 409 |  |
| 19 | clean-up: delete the child, its name typed | `DELETE /api/v1/models/{kid}?confirm=self_test_<run>_as123_child` | super-admin | 200, 204 |  |
| 20 | clean-up: the child is gone | `GET /api/v1/models/{kid}` | super-admin | 404 |  |
| 21 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as123 done"}` | super-admin | 200, 201, 409 |  |
| 22 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as123_model` | super-admin | 200, 204 |  |
| 23 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-124 Model › Merge requests: a field changed in both is a conflict: decided for the child, merged, child frozen (positive)

The child and the parent both change the same description after the child was made; sent for merge it is a conflict; the merge is refused until it is decided; accepted, the parent takes the child's value; the child is then frozen.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as124_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as124_model" |
| 4 | an application, app | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as124 app", "description": "first words"}` | super-admin | 200, 201 | keeps {ent} |
| 5 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as124 app"}` | super-admin | 200, 201 |  |
| 6 | make a child of it, with its content (it merges back into it) | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as124_child", "parent": "{own}", "copy": "content", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {kid} (recorded as the run's test data) |
| 7 | the child names its parent | `GET /api/v1/models/{kid}` | super-admin | 200 | holds "self_test_<run>_as124_child" |
| 8 | the child's copy of app | `GET /api/v1/models/{kid}/entity-list?type=ApplicationComponent&limit=500` | super-admin | 200 | keeps {kx} |
| 9 | the child changes it | `PATCH /api/v1/models/{kid}/content/entities/{kx}` `{"description": "the child's words"}` | super-admin | 200 |  |
| 10 | commit in the child | `POST /api/v1/models/{kid}/changes/commit` `{"message": "self_test_<run>_as124 child"}` | super-admin | 200, 201 |  |
| 11 | the parent changes it too | `PATCH /api/v1/models/{own}/content/entities/{ent}` `{"description": "the parent's words"}` | super-admin | 200 |  |
| 12 | commit in the parent | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as124 parent"}` | super-admin | 200, 201 |  |
| 13 | send the child for merge into its parent | `POST /api/v1/models/{kid}/merge-requests?wait=true` `{"note": "self_test_<run>_as124 please merge"}` | super-admin | 200, 201 | keeps {mr} |
| 14 | the request holds the conflict, both values | `GET /api/v1/merge-requests/{mr}` | super-admin | 200 | holds "the child's words"; holds "the parent's words"; keeps {chg} |
| 15 | merge before it is decided | `POST /api/v1/merge-requests/{mr}/merge?wait=true` `{}` | super-admin | 409 | says "Decide every conflict first" |
| 16 | accept the child's value | `POST /api/v1/merge-requests/{mr}/decisions` `{"decisions": {"{chg}": {"accept": true}}}` | super-admin | 200, 201 | undecided = 0 |
| 17 | merge what is accepted into the parent (one commit, tagged first) | `POST /api/v1/merge-requests/{mr}/merge?wait=true` `{}` | super-admin | 200, 201 |  |
| 18 | the child's admin closes it: freeze | `POST /api/v1/merge-requests/{mr}/finish?wait=true` `{"choice": "freeze", "note": "self_test_<run>_as124 freeze"}` | super-admin | 200, 201 | holds "is frozen" |
| 19 | the request is closed | `GET /api/v1/merge-requests/{mr}` | super-admin | 200 | status = "closed" |
| 20 | the parent holds the child's words | `GET /api/v1/models/{own}/entities/{ent}` | super-admin | 200 | description = "the child's words" |
| 21 | the frozen child cannot be changed | `PATCH /api/v1/models/{kid}/content/entities/{kx}` `{"description": "after the freeze"}` | super-admin | 403, 409, 423 |  |
| 22 | clean-up: unfreeze the child if a step froze it | `POST /api/v1/models/{kid}/unfreeze` | super-admin | 200, 409 |  |
| 23 | clean-up: commit what is pending | `POST /api/v1/models/{kid}/changes/commit` `{"message": "self_test_<run>_as124 done"}` | super-admin | 200, 201, 409 |  |
| 24 | clean-up: delete the child, its name typed | `DELETE /api/v1/models/{kid}?confirm=self_test_<run>_as124_child` | super-admin | 200, 204 |  |
| 25 | clean-up: the child is gone | `GET /api/v1/models/{kid}` | super-admin | 404 |  |
| 26 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as124 done"}` | super-admin | 200, 201, 409 |  |
| 27 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as124_model` | super-admin | 200, 204 |  |
| 28 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-125 Model › Merge requests: a conflict rejected with a reason: the parent keeps its value (positive)

The same conflict, rejected: a rejection without a reason is refused; with one it is kept in the request; merged, the parent keeps its own words.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as125_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as125_model" |
| 4 | an application, app | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as125 app", "description": "first words"}` | super-admin | 200, 201 | keeps {ent} |
| 5 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as125 app"}` | super-admin | 200, 201 |  |
| 6 | make a child of it, with its content (it merges back into it) | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as125_child", "parent": "{own}", "copy": "content", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {kid} (recorded as the run's test data) |
| 7 | the child names its parent | `GET /api/v1/models/{kid}` | super-admin | 200 | holds "self_test_<run>_as125_child" |
| 8 | the child's copy of app | `GET /api/v1/models/{kid}/entity-list?type=ApplicationComponent&limit=500` | super-admin | 200 | keeps {kx} |
| 9 | the child changes it | `PATCH /api/v1/models/{kid}/content/entities/{kx}` `{"description": "the child's words"}` | super-admin | 200 |  |
| 10 | commit in the child | `POST /api/v1/models/{kid}/changes/commit` `{"message": "self_test_<run>_as125 child"}` | super-admin | 200, 201 |  |
| 11 | the parent changes it too | `PATCH /api/v1/models/{own}/content/entities/{ent}` `{"description": "the parent's words"}` | super-admin | 200 |  |
| 12 | commit in the parent | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as125 parent"}` | super-admin | 200, 201 |  |
| 13 | send the child for merge into its parent | `POST /api/v1/models/{kid}/merge-requests?wait=true` `{"note": "self_test_<run>_as125 please merge"}` | super-admin | 200, 201 | keeps {mr} |
| 14 | the request holds the conflict | `GET /api/v1/merge-requests/{mr}` | super-admin | 200 | keeps {chg} |
| 15 | reject it with no reason | `POST /api/v1/merge-requests/{mr}/decisions` `{"decisions": {"{chg}": {"accept": false}}}` | super-admin | 400 | says "Say why" |
| 16 | reject it, saying why | `POST /api/v1/merge-requests/{mr}/decisions` `{"decisions": {"{chg}": {"accept": false, "reason": "self_test_<run>_as125 the parent is right"}}}` | super-admin | 200, 201 | rejected = 1 |
| 17 | merge what is accepted into the parent (one commit, tagged first) | `POST /api/v1/merge-requests/{mr}/merge?wait=true` `{}` | super-admin | 200, 201 |  |
| 18 | the child's admin closes it: refresh | `POST /api/v1/merge-requests/{mr}/finish?wait=true` `{"choice": "refresh", "note": "self_test_<run>_as125 refresh"}` | super-admin | 200, 201 | after = "refreshed" |
| 19 | the request is closed | `GET /api/v1/merge-requests/{mr}` | super-admin | 200 | status = "closed" |
| 20 | the parent keeps its words | `GET /api/v1/models/{own}/entities/{ent}` | super-admin | 200 | description = "the parent's words" |
| 21 | the request keeps the reason | `GET /api/v1/merge-requests/{mr}` | super-admin | 200 | holds "self_test_<run>_as125 the parent is right" |
| 22 | clean-up: unfreeze the child if a step froze it | `POST /api/v1/models/{kid}/unfreeze` | super-admin | 200, 409 |  |
| 23 | clean-up: commit what is pending | `POST /api/v1/models/{kid}/changes/commit` `{"message": "self_test_<run>_as125 done"}` | super-admin | 200, 201, 409 |  |
| 24 | clean-up: delete the child, its name typed | `DELETE /api/v1/models/{kid}?confirm=self_test_<run>_as125_child` | super-admin | 200, 204 |  |
| 25 | clean-up: the child is gone | `GET /api/v1/models/{kid}` | super-admin | 404 |  |
| 26 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as125 done"}` | super-admin | 200, 201, 409 |  |
| 27 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as125_model` | super-admin | 200, 204 |  |
| 28 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-126 Model › Merge requests: what the child adds and removes reaches the parent (positive)

The child adds an application related to one it has, and removes another it was given; merged, the parent holds the new application and no longer holds the removed one.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as126_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as126_model" |
| 4 | an application, app | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as126 app", "description": "first words"}` | super-admin | 200, 201 | keeps {ent} |
| 5 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as126 app"}` | super-admin | 200, 201 |  |
| 6 | an application, old | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as126 old", "description": "to go"}` | super-admin | 200, 201 | keeps {old} |
| 7 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as126 old"}` | super-admin | 200, 201 |  |
| 8 | make a child of it, with its content (it merges back into it) | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as126_child", "parent": "{own}", "copy": "content", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {kid} (recorded as the run's test data) |
| 9 | the child names its parent | `GET /api/v1/models/{kid}` | super-admin | 200 | holds "self_test_<run>_as126_child" |
| 10 | the child's copy of app | `GET /api/v1/models/{kid}/entity-list?type=ApplicationComponent&limit=500` | super-admin | 200 | keeps {kx} |
| 11 | the child's copy of old | `GET /api/v1/models/{kid}/entity-list?type=ApplicationComponent&limit=500` | super-admin | 200 | keeps {kold} |
| 12 | the child adds an application | `POST /api/v1/models/{kid}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as126 new"}` | super-admin | 200, 201 | keeps {knew} |
| 13 | relates it to the one it has | `POST /api/v1/models/{kid}/content/relationships` `{"relationship_type": "Association", "source": "{knew}", "target": "{kx}"}` | super-admin | 200, 201 |  |
| 14 | and removes the old one | `DELETE /api/v1/models/{kid}/content/entities/{kold}` | super-admin | 200, 204 |  |
| 15 | commit in the child | `POST /api/v1/models/{kid}/changes/commit` `{"message": "self_test_<run>_as126 child"}` | super-admin | 200, 201 |  |
| 16 | send the child for merge into its parent | `POST /api/v1/models/{kid}/merge-requests?wait=true` `{"note": "self_test_<run>_as126 please merge"}` | super-admin | 200, 201 | keeps {mr} |
| 17 | the request lists the relationship to make | `GET /api/v1/merge-requests/{mr}` | super-admin | 200 | holds ""kind": "relate"" |
| 18 | merge what is accepted into the parent (one commit, tagged first) | `POST /api/v1/merge-requests/{mr}/merge?wait=true` `{}` | super-admin | 200, 201 |  |
| 19 | the child's admin closes it: refresh | `POST /api/v1/merge-requests/{mr}/finish?wait=true` `{"choice": "refresh", "note": "self_test_<run>_as126 refresh"}` | super-admin | 200, 201 | after = "refreshed" |
| 20 | the request is closed | `GET /api/v1/merge-requests/{mr}` | super-admin | 200 | status = "closed" |
| 21 | the merge made all it took: nothing failed or left out | `GET /api/v1/merge-requests/{mr}` | super-admin | 200 | does not hold ""failed": [{"; does not hold ""left_out": [{" |
| 22 | the parent holds the new application | `GET /api/v1/models/{own}/entities?type=ApplicationComponent&limit=500` | super-admin | 200 | holds "self_test_<run>_as126 new" |
| 23 | related to the application it had | `GET /api/v1/models/{own}/entities/{ent}` | super-admin | 200 | holds "self_test_<run>_as126 new" |
| 24 | the old one is gone from the parent | `GET /api/v1/models/{own}/entities/{old}` | super-admin | 404 |  |
| 25 | clean-up: unfreeze the child if a step froze it | `POST /api/v1/models/{kid}/unfreeze` | super-admin | 200, 409 |  |
| 26 | clean-up: commit what is pending | `POST /api/v1/models/{kid}/changes/commit` `{"message": "self_test_<run>_as126 done"}` | super-admin | 200, 201, 409 |  |
| 27 | clean-up: delete the child, its name typed | `DELETE /api/v1/models/{kid}?confirm=self_test_<run>_as126_child` | super-admin | 200, 204 |  |
| 28 | clean-up: the child is gone | `GET /api/v1/models/{kid}` | super-admin | 404 |  |
| 29 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as126 done"}` | super-admin | 200, 201, 409 |  |
| 30 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as126_model` | super-admin | 200, 204 |  |
| 31 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-127 Model › Merge requests: nothing to merge, sent twice, reviewed by someone with no role, withdrawn (negative)

Sent with nothing changed: refused, saying so; sent once changed, then sent again: refused while the first is open; a decision by an Architect with no role on the parent: refused; then the request withdrawn.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as127_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as127_model" |
| 4 | an application, app | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as127 app", "description": "first words"}` | super-admin | 200, 201 | keeps {ent} |
| 5 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as127 app"}` | super-admin | 200, 201 |  |
| 6 | make a child of it, with its content (it merges back into it) | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as127_child", "parent": "{own}", "copy": "content", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {kid} (recorded as the run's test data) |
| 7 | the child names its parent | `GET /api/v1/models/{kid}` | super-admin | 200 | holds "self_test_<run>_as127_child" |
| 8 | send with nothing changed in the child | `POST /api/v1/models/{kid}/merge-requests?wait=true` `{"note": "self_test_<run>_as127 nothing"}` | super-admin | 409 | says "nothing to merge" |
| 9 | the child's copy of app | `GET /api/v1/models/{kid}/entity-list?type=ApplicationComponent&limit=500` | super-admin | 200 | keeps {kx} |
| 10 | the child changes it | `PATCH /api/v1/models/{kid}/content/entities/{kx}` `{"description": "the child's words"}` | super-admin | 200 |  |
| 11 | commit in the child | `POST /api/v1/models/{kid}/changes/commit` `{"message": "self_test_<run>_as127 child"}` | super-admin | 200, 201 |  |
| 12 | send the child for merge into its parent | `POST /api/v1/models/{kid}/merge-requests?wait=true` `{"note": "self_test_<run>_as127 please merge"}` | super-admin | 200, 201 | keeps {mr} |
| 13 | send it again while it is open | `POST /api/v1/models/{kid}/merge-requests?wait=true` `{"note": "self_test_<run>_as127 again"}` | super-admin | 409 | says "open already" |
| 14 | an Architect with no role on the parent merges it | `POST /api/v1/merge-requests/{mr}/merge?wait=true` `{}` | architect | refused (401, 403, 404) |  |
| 15 | withdraw it | `POST /api/v1/merge-requests/{mr}/withdraw` `{"note": "self_test_<run>_as127 later"}` | super-admin | 200, 201 | status = "withdrawn" |
| 16 | merge a withdrawn request | `POST /api/v1/merge-requests/{mr}/merge?wait=true` `{}` | super-admin | 409 | says "withdrawn" |
| 17 | the parent keeps its first words | `GET /api/v1/models/{own}/entities/{ent}` | super-admin | 200 | description = "first words" |
| 18 | clean-up: unfreeze the child if a step froze it | `POST /api/v1/models/{kid}/unfreeze` | super-admin | 200, 409 |  |
| 19 | clean-up: commit what is pending | `POST /api/v1/models/{kid}/changes/commit` `{"message": "self_test_<run>_as127 done"}` | super-admin | 200, 201, 409 |  |
| 20 | clean-up: delete the child, its name typed | `DELETE /api/v1/models/{kid}?confirm=self_test_<run>_as127_child` | super-admin | 200, 204 |  |
| 21 | clean-up: the child is gone | `GET /api/v1/models/{kid}` | super-admin | 404 |  |
| 22 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as127 done"}` | super-admin | 200, 201, 409 |  |
| 23 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as127_model` | super-admin | 200, 204 |  |
| 24 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-128 Model › Push down: a metamodel change forced down to the child, then passed on to the grandchild (positive)

A parent, its child and the child's child: a pick list added to the parent and pushed down forced reaches the child at once but not the grandchild; the child passes it on, and the grandchild has it too.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as128_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as128_model" |
| 4 | make a child of it, with its content (it merges back into it) | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as128_child", "parent": "{own}", "copy": "content", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {kid} (recorded as the run's test data) |
| 5 | the child names its parent | `GET /api/v1/models/{kid}` | super-admin | 200 | holds "self_test_<run>_as128_child" |
| 6 | make a grandchild of it, with its content (it merges back into it) | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as128_grandchild", "parent": "{kid}", "copy": "content", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {gkid} (recorded as the run's test data) |
| 7 | the grandchild names its parent | `GET /api/v1/models/{gkid}` | super-admin | 200 | holds "self_test_<run>_as128_grandchild" |
| 8 | a pick list added to the parent's metamodel | `POST /api/v1/models/{own}/metamodel/changes` `{"op": "pick_list.create", "name": "self_test_<run>_as128 list", "values": ["One", "Two"]}` | super-admin | 200, 201 |  |
| 9 | push it down, forced | `POST /api/v1/models/{own}/pushdown?wait=true` `{"mode": "forced", "note": "self_test_<run>_as128 forced"}` | super-admin | 200, 201 | holds "Pushed versions" |
| 10 | the child has the pick list | `GET /api/v1/models/{kid}/metamodel/pick-lists` | super-admin | 200 | holds "self_test_<run>_as128 list" |
| 11 | the grandchild has not, yet | `GET /api/v1/models/{gkid}/metamodel/pick-lists` | super-admin | 200 | does not hold "self_test_<run>_as128 list" |
| 12 | push it down, forced | `POST /api/v1/models/{kid}/pushdown?wait=true` `{"mode": "forced", "note": "self_test_<run>_as128 forced", "pass_on": true}` | super-admin | 200, 201 | holds "Pushed versions" |
| 13 | the grandchild has it now | `GET /api/v1/models/{gkid}/metamodel/pick-lists` | super-admin | 200 | holds "self_test_<run>_as128 list" |
| 14 | clean-up: unfreeze the grandchild if a step froze it | `POST /api/v1/models/{gkid}/unfreeze` | super-admin | 200, 409 |  |
| 15 | clean-up: commit what is pending | `POST /api/v1/models/{gkid}/changes/commit` `{"message": "self_test_<run>_as128 done"}` | super-admin | 200, 201, 409 |  |
| 16 | clean-up: delete the grandchild, its name typed | `DELETE /api/v1/models/{gkid}?confirm=self_test_<run>_as128_grandchild` | super-admin | 200, 204 |  |
| 17 | clean-up: the grandchild is gone | `GET /api/v1/models/{gkid}` | super-admin | 404 |  |
| 18 | clean-up: unfreeze the child if a step froze it | `POST /api/v1/models/{kid}/unfreeze` | super-admin | 200, 409 |  |
| 19 | clean-up: commit what is pending | `POST /api/v1/models/{kid}/changes/commit` `{"message": "self_test_<run>_as128 done"}` | super-admin | 200, 201, 409 |  |
| 20 | clean-up: delete the child, its name typed | `DELETE /api/v1/models/{kid}?confirm=self_test_<run>_as128_child` | super-admin | 200, 204 |  |
| 21 | clean-up: the child is gone | `GET /api/v1/models/{kid}` | super-admin | 404 |  |
| 22 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as128 done"}` | super-admin | 200, 201, 409 |  |
| 23 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as128_model` | super-admin | 200, 204 |  |
| 24 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-129 Model › Push down: an offered change accepted by the child's admin (positive)

Pushed down offered: the child does not have it until its admin accepts the package; then it does.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as129_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as129_model" |
| 4 | make a child of it, with its content (it merges back into it) | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as129_child", "parent": "{own}", "copy": "content", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {kid} (recorded as the run's test data) |
| 5 | the child names its parent | `GET /api/v1/models/{kid}` | super-admin | 200 | holds "self_test_<run>_as129_child" |
| 6 | a pick list added to the parent's metamodel | `POST /api/v1/models/{own}/metamodel/changes` `{"op": "pick_list.create", "name": "self_test_<run>_as129 list", "values": ["One", "Two"]}` | super-admin | 200, 201 |  |
| 7 | push it down, offered | `POST /api/v1/models/{own}/pushdown?wait=true` `{"mode": "offered", "note": "self_test_<run>_as129 offered"}` | super-admin | 200, 201 | holds "Pushed versions" |
| 8 | the child has not, while it is offered | `GET /api/v1/models/{kid}/metamodel/pick-lists` | super-admin | 200 | does not hold "self_test_<run>_as129 list" |
| 9 | the child's packages from above: one offered | `GET /api/v1/models/{kid}/pushdown` | super-admin | 200 | keeps {pkg} |
| 10 | its admin accepts it | `POST /api/v1/models/{kid}/pushdown/{pkg}/decide?wait=true` `{"accept": true, "note": "self_test_<run>_as129 yes"}` | super-admin | 200, 201 | status = "applied" |
| 11 | the child has it now | `GET /api/v1/models/{kid}/metamodel/pick-lists` | super-admin | 200 | holds "self_test_<run>_as129 list" |
| 12 | clean-up: unfreeze the child if a step froze it | `POST /api/v1/models/{kid}/unfreeze` | super-admin | 200, 409 |  |
| 13 | clean-up: commit what is pending | `POST /api/v1/models/{kid}/changes/commit` `{"message": "self_test_<run>_as129 done"}` | super-admin | 200, 201, 409 |  |
| 14 | clean-up: delete the child, its name typed | `DELETE /api/v1/models/{kid}?confirm=self_test_<run>_as129_child` | super-admin | 200, 204 |  |
| 15 | clean-up: the child is gone | `GET /api/v1/models/{kid}` | super-admin | 404 |  |
| 16 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as129 done"}` | super-admin | 200, 201, 409 |  |
| 17 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as129_model` | super-admin | 200, 204 |  |
| 18 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-130 Model › Push down: an offered change rejected: a reason is needed, and the child differs from its parent (negative)

Pushed down offered and rejected: a rejection with no reason is refused; with one the child stays without it and is listed as differing from its parent.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as130_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as130_model" |
| 4 | make a child of it, with its content (it merges back into it) | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as130_child", "parent": "{own}", "copy": "content", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {kid} (recorded as the run's test data) |
| 5 | the child names its parent | `GET /api/v1/models/{kid}` | super-admin | 200 | holds "self_test_<run>_as130_child" |
| 6 | a pick list added to the parent's metamodel | `POST /api/v1/models/{own}/metamodel/changes` `{"op": "pick_list.create", "name": "self_test_<run>_as130 list", "values": ["One", "Two"]}` | super-admin | 200, 201 |  |
| 7 | push it down, offered | `POST /api/v1/models/{own}/pushdown?wait=true` `{"mode": "offered", "note": "self_test_<run>_as130 offered"}` | super-admin | 200, 201 | holds "Pushed versions" |
| 8 | the child's packages from above: one offered | `GET /api/v1/models/{kid}/pushdown` | super-admin | 200 | keeps {pkg} |
| 9 | reject it with no reason | `POST /api/v1/models/{kid}/pushdown/{pkg}/decide?wait=true` `{"accept": false}` | super-admin | 400 | says "Say why you reject it" |
| 10 | reject it, saying why | `POST /api/v1/models/{kid}/pushdown/{pkg}/decide?wait=true` `{"accept": false, "note": "self_test_<run>_as130 not for us"}` | super-admin | 200, 201 | status = "rejected" |
| 11 | the child stays without it | `GET /api/v1/models/{kid}/metamodel/pick-lists` | super-admin | 200 | does not hold "self_test_<run>_as130 list" |
| 12 | the child is listed as differing from its parent | `GET /api/v1/models/{kid}/pushdown` | super-admin | 200 | holds "self_test_<run>_as130 not for us"; an item with status = "rejected" |
| 13 | clean-up: unfreeze the child if a step froze it | `POST /api/v1/models/{kid}/unfreeze` | super-admin | 200, 409 |  |
| 14 | clean-up: commit what is pending | `POST /api/v1/models/{kid}/changes/commit` `{"message": "self_test_<run>_as130 done"}` | super-admin | 200, 201, 409 |  |
| 15 | clean-up: delete the child, its name typed | `DELETE /api/v1/models/{kid}?confirm=self_test_<run>_as130_child` | super-admin | 200, 204 |  |
| 16 | clean-up: the child is gone | `GET /api/v1/models/{kid}` | super-admin | 404 |  |
| 17 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as130 done"}` | super-admin | 200, 201, 409 |  |
| 18 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as130_model` | super-admin | 200, 204 |  |
| 19 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-131 Model › Push down: a frozen child is skipped by a forced push (positive)

The child frozen, then a change pushed down forced: the push says the child was skipped (read only), and the child stays without it.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as131_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as131_model" |
| 4 | make a child of it, with its content (it merges back into it) | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as131_child", "parent": "{own}", "copy": "content", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {kid} (recorded as the run's test data) |
| 5 | the child names its parent | `GET /api/v1/models/{kid}` | super-admin | 200 | holds "self_test_<run>_as131_child" |
| 6 | freeze the child | `POST /api/v1/models/{kid}/freeze` `{"note": "self_test_<run>_as131 final"}` | super-admin | 200, 201 |  |
| 7 | a pick list added to the parent's metamodel | `POST /api/v1/models/{own}/metamodel/changes` `{"op": "pick_list.create", "name": "self_test_<run>_as131 list", "values": ["One", "Two"]}` | super-admin | 200, 201 |  |
| 8 | push it down, forced: the frozen child skipped | `POST /api/v1/models/{own}/pushdown?wait=true` `{"mode": "forced", "note": "self_test_<run>_as131 forced"}` | super-admin | 200, 201 | an item with status = "skipped" |
| 9 | the frozen child stays without it | `GET /api/v1/models/{kid}/metamodel/pick-lists` | super-admin | 200 | does not hold "self_test_<run>_as131 list" |
| 10 | clean-up: unfreeze the child if a step froze it | `POST /api/v1/models/{kid}/unfreeze` | super-admin | 200, 409 |  |
| 11 | clean-up: commit what is pending | `POST /api/v1/models/{kid}/changes/commit` `{"message": "self_test_<run>_as131 done"}` | super-admin | 200, 201, 409 |  |
| 12 | clean-up: delete the child, its name typed | `DELETE /api/v1/models/{kid}?confirm=self_test_<run>_as131_child` | super-admin | 200, 204 |  |
| 13 | clean-up: the child is gone | `GET /api/v1/models/{kid}` | super-admin | 404 |  |
| 14 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as131 done"}` | super-admin | 200, 201, 409 |  |
| 15 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as131_model` | super-admin | 200, 204 |  |
| 16 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-132 Gap analysis: the parent against a child that added, changed and removed: each gap found as TOGAF names it (positive)

The child adds an application, changes one and removes another; the gap analysis of the parent (baseline) against the child (target) finds the new one New, the changed one Changed and the removed one Eliminated.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as132_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as132_model" |
| 4 | an application, app | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as132 app", "description": "first words"}` | super-admin | 200, 201 | keeps {ent} |
| 5 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as132 app"}` | super-admin | 200, 201 |  |
| 6 | an application, old | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as132 old", "description": "to go"}` | super-admin | 200, 201 | keeps {old} |
| 7 | commit it | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as132 old"}` | super-admin | 200, 201 |  |
| 8 | make a child of it, with its content (it merges back into it) | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as132_child", "parent": "{own}", "copy": "content", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {kid} (recorded as the run's test data) |
| 9 | the child names its parent | `GET /api/v1/models/{kid}` | super-admin | 200 | holds "self_test_<run>_as132_child" |
| 10 | the child's copy of app | `GET /api/v1/models/{kid}/entity-list?type=ApplicationComponent&limit=500` | super-admin | 200 | keeps {kx} |
| 11 | the child's copy of old | `GET /api/v1/models/{kid}/entity-list?type=ApplicationComponent&limit=500` | super-admin | 200 | keeps {kold} |
| 12 | the child adds an application | `POST /api/v1/models/{kid}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as132 new"}` | super-admin | 200, 201 | keeps {knew} |
| 13 | changes one | `PATCH /api/v1/models/{kid}/content/entities/{kx}` `{"description": "the child's words"}` | super-admin | 200 |  |
| 14 | removes another | `DELETE /api/v1/models/{kid}/content/entities/{kold}` | super-admin | 200, 204 |  |
| 15 | commit in the child | `POST /api/v1/models/{kid}/changes/commit` `{"message": "self_test_<run>_as132 child"}` | super-admin | 200, 201 |  |
| 16 | make the gap analysis, kept in the child | `POST /api/v1/gaps` `{"store_in": "{kid}", "name": "self_test_<run>_as132 gap", "baseline": {"kind": "model", "id": "{own}"}, "target": {"kind": "model", "id": "{kid}"}, "template": "all"}` | super-admin | 200, 201, 202 | waits for done; keeps {gtask} |
| 17 | the gap analyses list it | `GET /api/v1/gaps?model={kid}` | super-admin | 200 | keeps {gap} |
| 18 | the new application: New | `GET /api/v1/gaps/{gap}` | super-admin | 200 | an item with name = "self_test_<run>_as132 new", status = "new" |
| 19 | the changed one: Changed | `GET /api/v1/gaps/{gap}` | super-admin | 200 | an item with name = "self_test_<run>_as132 app", status = "changed" |
| 20 | the removed one: Eliminated | `GET /api/v1/gaps/{gap}` | super-admin | 200 | an item with name = "self_test_<run>_as132 old", status = "eliminated" |
| 21 | clean-up: delete the gap analysis | `DELETE /api/v1/gaps/{gap}` | super-admin | 200, 204 |  |
| 22 | clean-up: the gap analyses no longer list it | `GET /api/v1/gaps?model={kid}` | super-admin | 200 | does not hold "self_test_<run>_as132 gap" |
| 23 | clean-up: unfreeze the child if a step froze it | `POST /api/v1/models/{kid}/unfreeze` | super-admin | 200, 409 |  |
| 24 | clean-up: commit what is pending | `POST /api/v1/models/{kid}/changes/commit` `{"message": "self_test_<run>_as132 done"}` | super-admin | 200, 201, 409 |  |
| 25 | clean-up: delete the child, its name typed | `DELETE /api/v1/models/{kid}?confirm=self_test_<run>_as132_child` | super-admin | 200, 204 |  |
| 26 | clean-up: the child is gone | `GET /api/v1/models/{kid}` | super-admin | 404 |  |
| 27 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as132 done"}` | super-admin | 200, 201, 409 |  |
| 28 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as132_model` | super-admin | 200, 204 |  |
| 29 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-133 Imports: a second delivery with changed values, the source's values not winning (positive)

Model › Imports: a delivery accepted, then the same applications delivered again with changed values; the source's values do not win, so the preview changes only the one with an empty field to fill (the Broker Portal's vendor) and EA Explorer's words stay.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as133_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as133_model" |
| 4 | add an import source | `POST /api/v1/models/{own}/import-sources` `{"name": "self_test_<run>_as133 CMDB", "values_win": false}` | super-admin | 200, 201 | keeps {src} |
| 5 | the source reads back as asked | `GET /api/v1/models/{own}/import-sources` | super-admin | 200 | an item with name = "self_test_<run>_as133 CMDB", values_win = false |
| 6 | deliver the first file | `POST /api/v1/import-sources/{src}/deliveries` (uploads deliveries/good.xlsx) | super-admin | 200, 201, 202 | waits for previewed; keeps {load} |
| 7 | the preview adds the three applications | `GET /api/v1/loads/{load}` | super-admin | 200 | an item with entity_type = "ApplicationComponent", new = 3 |
| 8 | accept it (committed as the load) | `POST /api/v1/loads/{load}/accept` `{}` | super-admin | 200, 202 | waits for added |
| 9 | every row of it was made | `GET /api/v1/loads/{load}` | super-admin | 200 | does not hold "could not be made" |
| 10 | deliver the changed values | `POST /api/v1/import-sources/{src}/deliveries` (uploads deliveries/values-win.xlsx) | super-admin | 200, 201, 202 | waits for previewed; keeps {again} |
| 11 | the preview changes 1 applications | `GET /api/v1/loads/{again}` | super-admin | 200 | an item with entity_type = "ApplicationComponent", changed = 1 |
| 12 | accept it (committed as the load) | `POST /api/v1/loads/{again}/accept` `{}` | super-admin | 200, 202 | waits for added |
| 13 | the application holds the words expected | `GET /api/v1/models/{own}/entities?type=ApplicationComponent&limit=500` | super-admin | 200 | an item with name = "Self-test data Quote Optimiser", description = "Prices quotes for brokers" |
| 14 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as133 done"}` | super-admin | 200, 201, 409 |  |
| 15 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as133_model` | super-admin | 200, 204 |  |
| 16 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-134 Imports: a second delivery with changed values, the source's values winning (positive)

Model › Imports: a delivery accepted, then the same applications delivered again with changed values; the source's values win, so the preview changes the three applications and they take the new words.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as134_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as134_model" |
| 4 | add an import source | `POST /api/v1/models/{own}/import-sources` `{"name": "self_test_<run>_as134 CMDB", "values_win": true}` | super-admin | 200, 201 | keeps {src} |
| 5 | the source reads back as asked | `GET /api/v1/models/{own}/import-sources` | super-admin | 200 | an item with name = "self_test_<run>_as134 CMDB", values_win = true |
| 6 | deliver the first file | `POST /api/v1/import-sources/{src}/deliveries` (uploads deliveries/good.xlsx) | super-admin | 200, 201, 202 | waits for previewed; keeps {load} |
| 7 | the preview adds the three applications | `GET /api/v1/loads/{load}` | super-admin | 200 | an item with entity_type = "ApplicationComponent", new = 3 |
| 8 | accept it (committed as the load) | `POST /api/v1/loads/{load}/accept` `{}` | super-admin | 200, 202 | waits for added |
| 9 | every row of it was made | `GET /api/v1/loads/{load}` | super-admin | 200 | does not hold "could not be made" |
| 10 | deliver the changed values | `POST /api/v1/import-sources/{src}/deliveries` (uploads deliveries/values-win.xlsx) | super-admin | 200, 201, 202 | waits for previewed; keeps {again} |
| 11 | the preview changes 3 applications | `GET /api/v1/loads/{again}` | super-admin | 200 | an item with entity_type = "ApplicationComponent", changed = 3 |
| 12 | accept it (committed as the load) | `POST /api/v1/loads/{again}/accept` `{}` | super-admin | 200, 202 | waits for added |
| 13 | the application holds the words expected | `GET /api/v1/models/{own}/entities?type=ApplicationComponent&limit=500` | super-admin | 200 | an item with name = "Self-test data Quote Optimiser", description = "Prices quotes for brokers (from the source)" |
| 14 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as134 done"}` | super-admin | 200, 201, 409 |  |
| 15 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as134_model` | super-admin | 200, 204 |  |
| 16 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-135 Imports: a delivery committed while someone has an uncommitted change: their commit clashes (positive)

The Committer changes a delivered application but has not committed; a delivery whose values win changes the same description and is accepted (committed); the Committer's commit then clashes with the delivery's words and is settled by taking them.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as135_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as135_model" |
| 4 | give the run's committer a role on the model | `POST /api/v1/models/{own}/people` `{"username": "svc-self-test-<run>-committer", "role": "committer"}` | super-admin | 200, 201 |  |
| 5 | add an import source whose values win | `POST /api/v1/models/{own}/import-sources` `{"name": "self_test_<run>_as135 CMDB", "values_win": true}` | super-admin | 200, 201 | keeps {src} |
| 6 | deliver the first file | `POST /api/v1/import-sources/{src}/deliveries` (uploads deliveries/good.xlsx) | super-admin | 200, 201, 202 | waits for previewed; keeps {load} |
| 7 | the preview adds the three applications | `GET /api/v1/loads/{load}` | super-admin | 200 | an item with entity_type = "ApplicationComponent", new = 3 |
| 8 | accept it (committed as the load) | `POST /api/v1/loads/{load}/accept` `{}` | super-admin | 200, 202 | waits for added |
| 9 | every row of it was made | `GET /api/v1/loads/{load}` | super-admin | 200 | does not hold "could not be made" |
| 10 | the delivered application | `GET /api/v1/models/{own}/entity-list?type=ApplicationComponent&limit=500` | super-admin | 200 | keeps {ent} |
| 11 | the Committer changes it (not committed) | `PATCH /api/v1/models/{own}/content/entities/{ent}` `{"description": "the committer's words"}` | committer | 200 |  |
| 12 | deliver the changed values | `POST /api/v1/import-sources/{src}/deliveries` (uploads deliveries/values-win.xlsx) | super-admin | 200, 201, 202 | waits for previewed; keeps {again} |
| 13 | accept it (committed as the load) | `POST /api/v1/loads/{again}/accept` `{}` | super-admin | 200, 202 | waits for added |
| 14 | the Committer's commit clashes with the delivery's words | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as135 mine"}` | committer | 409 | holds "(from the source)"; holds "the committer's words"; keeps {chg} |
| 15 | commit again, the delivery's words kept | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as135 theirs", "resolutions": {"{chg}": {"fields": {"description": "theirs"}}}}` | committer | 200, 201 |  |
| 16 | the application holds the delivery's words | `GET /api/v1/models/{own}/entities/{ent}` | super-admin | 200 | description = "Prices quotes for brokers (from the source)" |
| 17 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as135 done"}` | super-admin | 200, 201, 409 |  |
| 18 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as135_model` | super-admin | 200, 204 |  |
| 19 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-136 Project › Governance: a risk approved by both sign-off people in turn, the sender told (positive)

Two sign-off people, both needed: the Architect logs a risk and sends it for approval; the Stakeholder finds it in their notifications and approves (still waiting, one of two); the Committer, on the project but not signing off, and the Stakeholder deciding twice are refused; the Architect approves; the record is Approved, the Architect is told, and the history holds each step.

Kept for the run's end: the project and its model (no delete in the API; removed with the run's test data).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the wizard lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a project: the Architect and the Stakeholder sign off, 2 needed | `POST /api/v1/projects` `{"name": "self_test_<run>_as136 project", "purpose": "project", "description": "made by an API scenario", "models": [{"how": "created", "start": "empty", "from": "{root}", "name": "self_test_<run>_as136 project model", "role": "current", "home": true}], "members": [{"username": "svc-self-test-<run>-architect", "role": "architect"}, {"username": "svc-self-test-<run>-report-viewer", "role": "stakeholder"}, {"username": "svc-self-test-<run>-committer", "role": "architect"}], "signoff": {"": ["svc-self-test-<run>-architect", "svc-self-test-<run>-report-viewer"]}, "signoff_quorum": 2, "views": [], "items": []}` | super-admin | 200, 201, 202 | waits for done; keeps {ptask} |
| 3 | the projects list holds it | `GET /api/v1/projects?test_data=1` | super-admin | 200 | keeps {proj} (recorded as the run's test data) |
| 4 | its people and who signs off | `GET /api/v1/projects/{proj}` | super-admin | 200 | holds "svc-self-test-<run>-architect"; holds "svc-self-test-<run>-report-viewer"; holds "svc-self-test-<run>-committer"; keeps {pmodel} (recorded as the run's test data) |
| 5 | the Architect logs a risk | `POST /api/v1/projects/{proj}/governance` `{"kind": "Risk", "title": "self_test_<run>_as136 vendor exit"}` | architect | 200, 201 | keeps {rec} |
| 6 | and sends it for approval | `POST /api/v1/projects/{proj}/governance/{rec}/approval` `{"action": "send", "note": "self_test_<run>_as136 please"}` | architect | 200, 201 | holds "2 of 2" |
| 7 | the Stakeholder is asked, in their notifications | `GET /api/v1/me/notifications` | report-viewer | 200 | holds "self_test_<run>_as136 vendor exit" |
| 8 | the Stakeholder approves: one of the two | `POST /api/v1/projects/{proj}/governance/{rec}/approval` `{"action": "approve", "comment": "self_test_<run>_as136 fine"}` | report-viewer | 200, 201 | holds "1 of the 2" |
| 9 | the Committer, not a sign-off person, approves | `POST /api/v1/projects/{proj}/governance/{rec}/approval` `{"action": "approve"}` | committer | 403 | says "not one of its sign-off people" |
| 10 | the Stakeholder approves again | `POST /api/v1/projects/{proj}/governance/{rec}/approval` `{"action": "approve"}` | report-viewer | 409 | says "decided already" |
| 11 | still waiting for approval | `GET /api/v1/projects/{proj}/governance` | architect | 200 | an item with title = "self_test_<run>_as136 vendor exit", approval = "Waiting for approval" |
| 12 | the Architect approves | `POST /api/v1/projects/{proj}/governance/{rec}/approval` `{"action": "approve", "comment": "self_test_<run>_as136 agreed"}` | architect | 200, 201 | holds "is approved" |
| 13 | the record is Approved | `GET /api/v1/projects/{proj}/governance` | architect | 200 | an item with title = "self_test_<run>_as136 vendor exit", approval = "Approved" |
| 14 | the Architect is told | `GET /api/v1/me/notifications` | architect | 200 | holds "is approved" |
| 15 | its history holds each step | `GET /api/v1/projects/{proj}/governance/{rec}/history` | architect | 200 | holds "sent for approval"; holds "self_test_<run>_as136 fine"; holds "approval approved" |

## AS-137 Project › Governance: a risk rejected with a reason, changed and sent again, then approved (positive)

One sign-off person needed: the Stakeholder rejects with no reason (refused), then with one: any rejection rejects it; the Architect changes the record and sends it again; approved this time.

Kept for the run's end: the project and its model (no delete in the API; removed with the run's test data).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the wizard lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a project: the Architect and the Stakeholder sign off, 1 needed | `POST /api/v1/projects` `{"name": "self_test_<run>_as137 project", "purpose": "project", "description": "made by an API scenario", "models": [{"how": "created", "start": "empty", "from": "{root}", "name": "self_test_<run>_as137 project model", "role": "current", "home": true}], "members": [{"username": "svc-self-test-<run>-architect", "role": "architect"}, {"username": "svc-self-test-<run>-report-viewer", "role": "stakeholder"}, {"username": "svc-self-test-<run>-committer", "role": "architect"}], "signoff": {"": ["svc-self-test-<run>-architect", "svc-self-test-<run>-report-viewer"]}, "signoff_quorum": 1, "views": [], "items": []}` | super-admin | 200, 201, 202 | waits for done; keeps {ptask} |
| 3 | the projects list holds it | `GET /api/v1/projects?test_data=1` | super-admin | 200 | keeps {proj} (recorded as the run's test data) |
| 4 | its people and who signs off | `GET /api/v1/projects/{proj}` | super-admin | 200 | holds "svc-self-test-<run>-architect"; holds "svc-self-test-<run>-report-viewer"; holds "svc-self-test-<run>-committer"; keeps {pmodel} (recorded as the run's test data) |
| 5 | the Architect logs a risk | `POST /api/v1/projects/{proj}/governance` `{"kind": "Risk", "title": "self_test_<run>_as137 data loss"}` | architect | 200, 201 | keeps {rec} |
| 6 | and sends it for approval | `POST /api/v1/projects/{proj}/governance/{rec}/approval` `{"action": "send"}` | architect | 200, 201 | holds "1 of 2" |
| 7 | the Stakeholder rejects it with no reason | `POST /api/v1/projects/{proj}/governance/{rec}/approval` `{"action": "reject"}` | report-viewer | 400 | says "Say why it is rejected." |
| 8 | rejects it, saying why | `POST /api/v1/projects/{proj}/governance/{rec}/approval` `{"action": "reject", "comment": "self_test_<run>_as137 no owner yet"}` | report-viewer | 200, 201 | holds "is rejected" |
| 9 | the record is Rejected | `GET /api/v1/projects/{proj}/governance` | architect | 200 | an item with title = "self_test_<run>_as137 data loss", approval = "Rejected" |
| 10 | the Architect gives it an owner | `PUT /api/v1/projects/{proj}/governance/{rec}` `{"owner": "self_test_<run>_as137 owner"}` | architect | 200 |  |
| 11 | and sends it again | `POST /api/v1/projects/{proj}/governance/{rec}/approval` `{"action": "send"}` | architect | 200, 201 | holds "1 of 2" |
| 12 | the Stakeholder approves | `POST /api/v1/projects/{proj}/governance/{rec}/approval` `{"action": "approve"}` | report-viewer | 200, 201 | holds "is approved" |
| 13 | the record is Approved, with its owner | `GET /api/v1/projects/{proj}/governance` | architect | 200 | an item with title = "self_test_<run>_as137 data loss", approval = "Approved", owner = "self_test_<run>_as137 owner" |
| 14 | its history keeps the rejection's reason | `GET /api/v1/projects/{proj}/governance/{rec}/history` | architect | 200 | holds "self_test_<run>_as137 no owner yet" |

## AS-138 Project › Governance: a dispensation accepted through the project's sign-off (positive)

A dispensation in the project's log, with its fields and an end date: sent for approval it becomes Proposed; once both sign-off people approve it is Accepted (an ADR or a dispensation is accepted through the sign-off).

Kept for the run's end: the project and its model (no delete in the API; removed with the run's test data).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the wizard lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a project: the Architect and the Stakeholder sign off, 2 needed | `POST /api/v1/projects` `{"name": "self_test_<run>_as138 project", "purpose": "project", "description": "made by an API scenario", "models": [{"how": "created", "start": "empty", "from": "{root}", "name": "self_test_<run>_as138 project model", "role": "current", "home": true}], "members": [{"username": "svc-self-test-<run>-architect", "role": "architect"}, {"username": "svc-self-test-<run>-report-viewer", "role": "stakeholder"}, {"username": "svc-self-test-<run>-committer", "role": "architect"}], "signoff": {"": ["svc-self-test-<run>-architect", "svc-self-test-<run>-report-viewer"]}, "signoff_quorum": 2, "views": [], "items": []}` | super-admin | 200, 201, 202 | waits for done; keeps {ptask} |
| 3 | the projects list holds it | `GET /api/v1/projects?test_data=1` | super-admin | 200 | keeps {proj} (recorded as the run's test data) |
| 4 | its people and who signs off | `GET /api/v1/projects/{proj}` | super-admin | 200 | holds "svc-self-test-<run>-architect"; holds "svc-self-test-<run>-report-viewer"; holds "svc-self-test-<run>-committer"; keeps {pmodel} (recorded as the run's test data) |
| 5 | the Architect logs a dispensation | `POST /api/v1/projects/{proj}/governance` `{"kind": "Dispensation", "title": "self_test_<run>_as138 ledger waiver", "owner": "self_test_<run>_as138 owner", "sponsor": "self_test_<run>_as138 sponsor", "fields": {"waived": "TLS 1.3 everywhere", "systems": "the legacy ledger", "justification": "vendor end of life", "risks": "older ciphers", "remediation": "replace the ledger"}, "expires_on": "<today + 10 days>"}` | architect | 200, 201 | keeps {rec} |
| 6 | and sends it for approval | `POST /api/v1/projects/{proj}/governance/{rec}/approval` `{"action": "send"}` | architect | 200, 201 | holds "2 of 2" |
| 7 | it is Proposed while it waits | `GET /api/v1/projects/{proj}/governance` | architect | 200 | an item with title = "self_test_<run>_as138 ledger waiver", status = "Proposed" |
| 8 | the Stakeholder approves | `POST /api/v1/projects/{proj}/governance/{rec}/approval` `{"action": "approve"}` | report-viewer | 200, 201 | holds "1 of the 2" |
| 9 | the Architect approves | `POST /api/v1/projects/{proj}/governance/{rec}/approval` `{"action": "approve"}` | architect | 200, 201 | holds "is approved" |
| 10 | the dispensation is Accepted | `GET /api/v1/projects/{proj}/governance` | architect | 200 | an item with title = "self_test_<run>_as138 ledger waiver", status = "Accepted", approval = "Approved" |

## AS-139 Project › Governance: who may do what: the Stakeholder only reads, someone with no role sees nothing, nothing is decided before it is asked (negative)

In a project with sign-off people: the Stakeholder reads the log but may not log a record; someone with no role on the project may not read it; a record not sent for approval cannot be decided; a decision that is not approve or reject is refused; and a record sent twice is refused while it waits.

Kept for the run's end: the project and its model (no delete in the API; removed with the run's test data).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the wizard lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a project: the Architect and the Stakeholder sign off, 2 needed | `POST /api/v1/projects` `{"name": "self_test_<run>_as139 project", "purpose": "project", "description": "made by an API scenario", "models": [{"how": "created", "start": "empty", "from": "{root}", "name": "self_test_<run>_as139 project model", "role": "current", "home": true}], "members": [{"username": "svc-self-test-<run>-architect", "role": "architect"}, {"username": "svc-self-test-<run>-report-viewer", "role": "stakeholder"}, {"username": "svc-self-test-<run>-committer", "role": "architect"}], "signoff": {"": ["svc-self-test-<run>-architect", "svc-self-test-<run>-report-viewer"]}, "signoff_quorum": 2, "views": [], "items": []}` | super-admin | 200, 201, 202 | waits for done; keeps {ptask} |
| 3 | the projects list holds it | `GET /api/v1/projects?test_data=1` | super-admin | 200 | keeps {proj} (recorded as the run's test data) |
| 4 | its people and who signs off | `GET /api/v1/projects/{proj}` | super-admin | 200 | holds "svc-self-test-<run>-architect"; holds "svc-self-test-<run>-report-viewer"; holds "svc-self-test-<run>-committer"; keeps {pmodel} (recorded as the run's test data) |
| 5 | the Architect logs a risk | `POST /api/v1/projects/{proj}/governance` `{"kind": "Risk", "title": "self_test_<run>_as139 supplier"}` | architect | 200, 201 | keeps {rec} |
| 6 | the Stakeholder reads the log | `GET /api/v1/projects/{proj}/governance` | report-viewer | 200 | holds "self_test_<run>_as139 supplier" |
| 7 | the Stakeholder logs one | `POST /api/v1/projects/{proj}/governance` `{"kind": "Risk", "title": "self_test_<run>_as139 never"}` | report-viewer | refused (401, 403, 404) |  |
| 8 | someone with no role reads the log | `GET /api/v1/projects/{proj}/governance` | no-role | refused (401, 403, 404) |  |
| 9 | the Stakeholder approves it before it is asked | `POST /api/v1/projects/{proj}/governance/{rec}/approval` `{"action": "approve"}` | report-viewer | 409 | says "not waiting for approval" |
| 10 | the Architect sends it for approval | `POST /api/v1/projects/{proj}/governance/{rec}/approval` `{"action": "send"}` | architect | 200, 201 | holds "2 of 2" |
| 11 | and sends it again while it waits | `POST /api/v1/projects/{proj}/governance/{rec}/approval` `{"action": "send"}` | architect | 409 | says "already waiting for approval" |
| 12 | a decision that is not approve or reject | `POST /api/v1/projects/{proj}/governance/{rec}/approval` `{"action": "maybe"}` | report-viewer | 400 | says "action is send, approve or reject" |
| 13 | nothing refused was logged | `GET /api/v1/projects/{proj}/governance` | architect | 200 | does not hold "self_test_<run>_as139 never" |

## AS-140 Project › Plan, Tasks, Stakeholders: the Project Manager runs the project: a task, a stakeholder, a milestone (positive)

As the project's Project Manager (a role on the project only, no role on its models): the project page says they manage and plan it; a task added and moved to Done; a stakeholder added; a milestone added on the Project plan tab and read back. Then each taken out.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the project page: may manage and plan, may not contribute content | `GET /api/v1/projects/{project}` | project-manager | 200 | may_manage = true; may_plan = true; may_contribute = false |
| 2 | add a task | `POST /api/v1/projects/{project}/tasks` `{"title": "self_test_<run>_as140 task", "notes_html": "<p>run by the manager</p>"}` | project-manager | 200, 201 | keeps {task} |
| 3 | move it to Done | `PUT /api/v1/projects/{project}/tasks/{task}` `{"status": "Done"}` | project-manager | 200 |  |
| 4 | the list holds it Done | `GET /api/v1/projects/{project}/tasks` | project-manager | 200 | an item with title = "self_test_<run>_as140 task", status = "Done" |
| 5 | add a stakeholder | `POST /api/v1/projects/{project}/stakeholders` `{"name": "self_test_<run>_as140 claims office", "power": "High", "interest": "High"}` | project-manager | 200, 201 | keeps {sh} |
| 6 | the matrix holds it | `GET /api/v1/projects/{project}/stakeholders` | project-manager | 200 | an item with name = "self_test_<run>_as140 claims office" |
| 7 | add a milestone | `POST /api/v1/projects/{project}/plan/milestones` `{"name": "self_test_<run>_as140 go-live", "due_on": "2030-06-30"}` | project-manager | 200, 201 | keeps {ms} |
| 8 | the Project plan tab holds it | `GET /api/v1/projects/{project}/plan` | project-manager | 200 | holds "self_test_<run>_as140 go-live" |
| 9 | clean-up: delete the task | `DELETE /api/v1/projects/{project}/tasks/{task}` | super-admin | 200, 204 |  |
| 10 | clean-up: take the stakeholder out | `DELETE /api/v1/projects/{project}/stakeholders/{sh}` | super-admin | 200, 204 |  |
| 11 | clean-up: take the milestone out | `DELETE /api/v1/projects/{project}/plan/milestones/{ms}` | super-admin | 200, 204 |  |
| 12 | clean-up: the tasks no longer hold it | `GET /api/v1/projects/{project}/tasks` | super-admin | 200 | does not hold "self_test_<run>_as140 task" |

## AS-141 Project › People, Principles, Standards, Models: the Project Manager may not change content or raise anyone's rights (negative)

As the project's Project Manager: a principle and a standard (architecture content) are refused; an entity on the run's model is refused (no model role); making themselves Project Admin on the People step is refused with why. Nothing refused is saved.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | add a principle | `POST /api/v1/projects/{project}/principles` `{"name": "self_test_<run>_as141 never", "statement": "<p>x</p>"}` | project-manager | refused (401, 403, 404) |  |
| 2 | add a standard | `POST /api/v1/projects/{project}/standards` `{"name": "self_test_<run>_as141 never", "area": "Technology"}` | project-manager | refused (401, 403, 404) |  |
| 3 | add an entity to the run's model | `POST /api/v1/models/{model}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as141 never"}` | project-manager | refused (401, 403, 404) |  |
| 4 | make themselves Project Admin | `PUT /api/v1/projects/{project}/people` `{"members": [{"username": "svc-self-test-<run>-project-manager", "role": "project-admin"}]}` | project-manager | 403 | says "A Project Manager" |
| 5 | no principle was saved | `GET /api/v1/projects/{project}` | super-admin | 200 | does not hold "self_test_<run>_as141 never" |
| 6 | no standard was saved | `GET /api/v1/projects/{project}/standards` | super-admin | 200 | does not hold "self_test_<run>_as141 never" |

## AS-142 Projects › Establish or evolve the EA capability: its twelve key questions suggested, the home's warning, one accepted and one taken out (positive)

New project › Establish or evolve the EA capability: the template offers twelve key questions (what the capability supports, its parts, the type of team, how success is measured...); the project is made with them as the wizard sends them, each with the suggestion's key; its page warns that twelve are not accepted; the type of team is answered and its acceptance recorded, and the warning holds it no more; the success measures question is taken out, and the warning names it removed. A warning only: nothing is blocked. The API has no delete for a project: it and its model are recorded as the run's test data and removed at the run's end.

Kept for the run's end: the project and its model (no delete in the API; removed with the run's test data).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the template offers its key questions | `GET /api/v1/projects/templates` | super-admin | 200 | holds "How will the EA team be organised: function-centric, strategy-centric or IT-centric?"; an item with key = "success-measures" |
| 2 | the wizard lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 3 | make the project from the template, with its questions | `POST /api/v1/projects` `{"name": "self_test_<run>_as142 EA capability", "purpose": "strategy", "template": "ea-capability", "description": "made by an API scenario", "models": [{"how": "created", "start": "empty", "from": "{root}", "name": "self_test_<run>_as142 EA practice to be", "role": "target", "home": true}], "members": [], "views": [], "items": [], "key_questions": [{"question": "Which work will the EA capability support: strategy, portfolio, projects or solutions, and which comes first?", "asked_by": "Chief Information Officer", "approach": "Name each kind of work it supports (strategy, portfolio, projects, solutions), the decisions it informs in each, and the order of priority. Record them as the goals of the target EA practice model and in the charter.", "views": [], "template_key": "what-it-serves"}, {"question": "What is the EA capability expected to achieve, for whom, and why now?", "asked_by": "Chief Information Officer", "approach": "The business outcomes it serves, the sponsor who expects each, and what it costs the organisation not to have it; written as goals and outcomes.", "views": [], "template_key": "expected-outcomes"}, {"question": "How broad and how deep should the architecture work go?", "asked_by": "Chief Architect", "approach": "Which parts of the enterprise (business units, value streams), which domains (business, data, application, technology) and to what level of detail for each; shown on a capability map. Say how far ahead the plans look.", "views": [], "template_key": "depth-and-breadth"}, {"question": "Which parts of the EA capability are in place today, and which must be built or improved?", "asked_by": "Chief Architect", "approach": "For each part of the capability (purpose and objectives, principles, governance, processes and their touch-points, the team and its skills, content framework and metamodel, repository and tools): today's state, the target and the gap, with its priority. Use the maturity survey and a capability heat map of the EA practice.", "views": [], "template_key": "capability-model"}, {"question": "How will the EA team be organised: function-centric, strategy-centric or IT-centric?", "asked_by": "Chief Information Officer", "approach": "Choose one and say why it fits today's objectives. Function-centric: architects sit in the business functions they serve. Strategy-centric: the team reports to strategy and serves the whole enterprise. IT-centric: the team sits within IT delivery. Say who it reports to and when the choice is reviewed, since a team can move from one model to another as objectives change. Show it on an organisation map.", "views": [], "template_key": "team-type"}, {"question": "Which roles and skills does the capability need, how many people, and how will the gaps be filled?", "asked_by": "Chief Architect", "approach": "Roles and responsibilities, the skills each needs (technical, business and people skills), the people needed against the people there are, and how the gap is closed: recruiting, training, mentoring or contracting.", "views": [], "template_key": "roles-skills-capacity"}, {"question": "How will architecture decisions be governed?", "asked_by": "Architecture board", "approach": "Who decides what, through which board and how often; how compliance is checked and dispensations are granted; how decisions and risks are recorded and reported.", "views": [], "template_key": "governance"}, {"question": "Where does architecture join the organisation's existing processes?", "asked_by": "Programme management office", "approach": "The points where architecture gives input or approval in strategy planning, portfolio and programme management, project start-up, budgeting, operations and risk management, with who is involved at each.", "views": [], "template_key": "touch-points"}, {"question": "Which architecture principles will guide decisions, and who agreed them?", "asked_by": "Architecture board", "approach": "The principles, each with its rationale and implications, agreed by the architecture board and the sponsor; kept on the project's Principles tab.", "views": [], "template_key": "principles"}, {"question": "What will the repository hold, in which framework, with which tools, and who keeps it current?", "asked_by": "Architects", "approach": "The content framework and metamodel (as shipped, or tailored), the information the capability manages and its sources, the tools, and who owns keeping each part current; connectors where a system already holds the data.", "views": [], "template_key": "content-and-repository"}, {"question": "How will success be measured?", "asked_by": "Chief Information Officer", "approach": "Three to six measures tied to the objectives (for example: investment decisions informed by architecture before funding, applications retired or reused, time to approve a design, stakeholder satisfaction, maturity score), each with a baseline, a target, an owner and how often it is reviewed. Add them as the project's own KPIs so they are tracked over time.", "views": [], "template_key": "success-measures"}, {"question": "In which order will the capability be built, and what does each step deliver?", "asked_by": "Chief Architect", "approach": "A roadmap of work packages from today's capability to the target, each tied to a gap and an objective, with early steps that show value quickly; and how the capability is sustained and promoted once it is in place.", "views": [], "template_key": "roadmap"}]}` | super-admin | 200, 201, 202 | waits for done; keeps {ptask} |
| 4 | the projects list holds it | `GET /api/v1/projects?test_data=1` | super-admin | 200 | keeps {proj} (recorded as the run's test data) |
| 5 | its page warns: twelve not accepted, the type of team among them | `GET /api/v1/projects/{proj}` | super-admin | 200 | template_checks.total = 12; an item with key = "team-type", state = "open"; keeps {pmodel} (recorded as the run's test data) |
| 6 | its questions: the type of team one, known by its key | `GET /api/v1/projects/{proj}/key-questions` | super-admin | 200 | keeps {kq} |
| 7 | answer it | `POST /api/v1/projects/{proj}/key-questions/{kq}/answer` `{"answer": "<p>Strategy-centric, reporting to the strategy office</p>", "links": [{"url": "#/projects", "label": "the steering meeting's minutes"}]}` | super-admin | 200 |  |
| 8 | the warning says it waits for acceptance | `GET /api/v1/projects/{proj}` | super-admin | 200 | an item with key = "team-type", state = "answered" |
| 9 | record the CIO's acceptance | `POST /api/v1/projects/{proj}/key-questions/{kq}/record` `{"by": "self_test_<run>_as142 CIO", "decision": "accepted", "note": "agreed at the steering meeting"}` | super-admin | 200 |  |
| 10 | the warning holds it no more: eleven left | `GET /api/v1/projects/{proj}` | super-admin | 200 | template_checks.total = 12; no item with key = "team-type" |
| 11 | the success measures question, known by its key | `GET /api/v1/projects/{proj}/key-questions` | super-admin | 200 | keeps {kq2} |
| 12 | take it out | `DELETE /api/v1/projects/{proj}/key-questions/{kq2}` | super-admin | 200, 204 |  |
| 13 | the warning names it removed | `GET /api/v1/projects/{proj}` | super-admin | 200 | an item with key = "success-measures", state = "removed" |

## AS-143 Project › Key questions: a suggestion's key is only bookkeeping: trimmed, refused to the Stakeholder, no warning on a project of no such kind (negative)

What can be abused (D1262): a key question sent with a made-up template_key of 80 characters keeps 60; the project's Stakeholder may not add one; the run's project, made from a template that suggests no questions, shows no warning.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | ask one with a made-up 80-character key | `POST /api/v1/projects/{project}/key-questions` `{"question": "self_test_<run>_as143 our own question", "template_key": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"}` | architect | 200, 201 | keeps {kq} |
| 2 | it keeps 60 characters of it | `GET /api/v1/projects/{project}/key-questions` | architect | 200 | an item with template_key = "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx" |
| 3 | the Stakeholder adds one marked as suggested | `POST /api/v1/projects/{project}/key-questions` `{"question": "self_test_<run>_as143 never", "template_key": "team-type"}` | report-viewer | refused (401, 403, 404) |  |
| 4 | none was saved | `GET /api/v1/projects/{project}/key-questions` | architect | 200 | does not hold "self_test_<run>_as143 never" |
| 5 | the project page warns about nothing | `GET /api/v1/projects/{project}` | architect | 200 | holds ""template_checks": null" |
| 6 | clean-up: remove it | `DELETE /api/v1/projects/{project}/key-questions/{kq}` | super-admin | 200, 204 |  |
| 7 | clean-up: the key questions no longer hold it | `GET /api/v1/projects/{project}/key-questions` | architect | 200 | does not hold "self_test_<run>_as143 our own question" |

## AS-144 Project › Architecture › Trade-offs: a trade-off weighed, two options combined, what it meets, signed off by both sign-off people and locked (positive)

D1263: the Architect makes a trade-off that answers a key question, with two weighted criteria and three options scored 1 to 5 (73/81/72 on the screens' example; here 37, 36 and 35 of 45); selects A for retention and B for cost (combined 41 of 45), and the key question, only option C's, shows not met; the comparison downloads as Excel; sent for sign-off it becomes an Architecture Decision Record in the Governance log; the Committer, not signing off, is refused; the Stakeholder and the Architect sign off, the record is Approved and the trade-off locked: changing or removing it is refused.

Kept for the run's end: the project and its model (no delete in the API; removed with the run's test data).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the wizard lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a project: the Architect and the Stakeholder sign off, 2 needed | `POST /api/v1/projects` `{"name": "self_test_<run>_as144 project", "purpose": "project", "description": "made by an API scenario", "models": [{"how": "created", "start": "empty", "from": "{root}", "name": "self_test_<run>_as144 project model", "role": "current", "home": true}], "members": [{"username": "svc-self-test-<run>-architect", "role": "architect"}, {"username": "svc-self-test-<run>-report-viewer", "role": "stakeholder"}, {"username": "svc-self-test-<run>-committer", "role": "architect"}], "signoff": {"": ["svc-self-test-<run>-architect", "svc-self-test-<run>-report-viewer"]}, "signoff_quorum": 2, "views": [], "items": []}` | super-admin | 200, 201, 202 | waits for done; keeps {ptask} |
| 3 | the projects list holds it | `GET /api/v1/projects?test_data=1` | super-admin | 200 | keeps {proj} (recorded as the run's test data) |
| 4 | its people and who signs off | `GET /api/v1/projects/{proj}` | super-admin | 200 | holds "svc-self-test-<run>-architect"; holds "svc-self-test-<run>-report-viewer"; holds "svc-self-test-<run>-committer"; keeps {pmodel} (recorded as the run's test data) |
| 5 | the Architect asks a key question | `POST /api/v1/projects/{proj}/key-questions` `{"question": "self_test_<run>_as144 where do claim documents live?"}` | architect | 200, 201 | keeps {kq} |
| 6 | the trade-off may point to it | `GET /api/v1/projects/{proj}/tradeoffs/linkable` | architect | 200 | holds "self_test_<run>_as144 where do claim documents live?" |
| 7 | make a trade-off that answers it | `POST /api/v1/projects/{proj}/tradeoffs` `{"question": "self_test_<run>_as144 where should claim documents live", "phase": "C", "answers": [{"kind": "question", "ref": "{kq}"}]}` | architect | 200, 201 | holds "TO-001"; keeps {to} |
| 8 | its criteria and three options, scored | `PUT /api/v1/projects/{proj}/tradeoffs/{to}` `{"criteria": [{"id": "keep", "name": "Keeps documents 7 years", "weight": 5, "sources": [{"kind": "question", "ref": "{kq}"}]}, {"id": "cost", "name": "Five-year cost", "weight": 4}], "options": [{"id": "a", "name": "Extend the current system", "scores": {"keep": 5, "cost": 3}, "pros": ["Approved by Legal"]}, {"id": "b", "name": "Cloud document store", "scores": {"keep": 4, "cost": 4}, "cons": ["New skills"]}, {"id": "c", "name": "The platform's own storage", "scores": {"keep": 3, "cost": 5}, "links": [{"kind": "question", "ref": "{kq}", "effect": "satisfies"}]}]}` | architect | 200 | holds "saved" |
| 9 | weighed: each option's weighted score of 45 | `GET /api/v1/projects/{proj}/tradeoffs/{to}` | architect | 200 | holds ""total": 37"; holds ""total": 36"; holds ""total": 35"; status = "weighed"; evaluation.max = 45 |
| 10 | select A for retention and B for cost, and say why | `PUT /api/v1/projects/{proj}/tradeoffs/{to}` `{"options": [{"id": "a", "name": "Extend the current system", "scores": {"keep": 5, "cost": 3}, "pros": ["Approved by Legal"], "selected": true, "taken_for": ["keep"], "part": "its retention rules"}, {"id": "b", "name": "Cloud document store", "scores": {"keep": 4, "cost": 4}, "cons": ["New skills"], "selected": true, "taken_for": ["cost"]}, {"id": "c", "name": "The platform's own storage", "scores": {"keep": 3, "cost": 5}, "links": [{"kind": "question", "ref": "{kq}", "effect": "satisfies"}]}], "why": "self_test_<run>_as144 B is cheapest; A's rules are kept"}` | architect | 200 |  |
| 11 | what the selection meets: both criteria, 41 of 45; the key question not met | `GET /api/v1/projects/{proj}/tradeoffs/{to}` | architect | 200 | status = "decided"; evaluation.selection.score = 41; evaluation.selection.criteria_counts.met = 2; evaluation.selection.item_counts.not met = 1 |
| 12 | the comparison as Excel | `GET /api/v1/projects/{proj}/tradeoffs/{to}/export` | architect | 200 | holds "PK" |
| 13 | send it for sign-off | `POST /api/v1/projects/{proj}/tradeoffs/{to}/signoff` `{"action": "send", "note": "self_test_<run>_as144 please"}` | architect | 200 | holds "TO-001"; holds "2 of 2" |
| 14 | waiting, its decision record in the Governance log | `GET /api/v1/projects/{proj}/tradeoffs/{to}` | architect | 200 | status = "waiting"; signoff.quorum = 2 |
| 15 | the Governance log holds it as an Architecture Decision Record | `GET /api/v1/projects/{proj}/governance` | architect | 200 | holds "self_test_<run>_as144 where should claim documents live"; an item with kind = "Architecture Decision Record", approval = "Waiting for approval" |
| 16 | the Stakeholder is asked, in their notifications | `GET /api/v1/me/notifications` | report-viewer | 200 | holds "self_test_<run>_as144 where should claim documents live" |
| 17 | the Committer, not a sign-off person, signs off | `POST /api/v1/projects/{proj}/tradeoffs/{to}/signoff` `{"action": "approve"}` | committer | 403 | says "not one of its sign-off people" |
| 18 | the Stakeholder signs off: one of the two | `POST /api/v1/projects/{proj}/tradeoffs/{to}/signoff` `{"action": "approve", "comment": "self_test_<run>_as144 fine"}` | report-viewer | 200 | holds "1 of the 2" |
| 19 | the Architect signs off | `POST /api/v1/projects/{proj}/tradeoffs/{to}/signoff` `{"action": "approve", "comment": "self_test_<run>_as144 agreed"}` | architect | 200 | holds "is approved" |
| 20 | signed off and locked | `GET /api/v1/projects/{proj}/tradeoffs/{to}` | architect | 200 | status = "signed_off"; locked = true |
| 21 | the decision record is Approved | `GET /api/v1/projects/{proj}/governance` | architect | 200 | an item with kind = "Architecture Decision Record", approval = "Approved" |
| 22 | change it after sign-off | `PUT /api/v1/projects/{proj}/tradeoffs/{to}` `{"notes": "self_test_<run>_as144 later"}` | architect | 409 | says "it is locked" |
| 23 | remove it after sign-off | `DELETE /api/v1/projects/{proj}/tradeoffs/{to}` | architect | 409 | says "it is kept" |
| 24 | the list shows it signed off | `GET /api/v1/projects/{proj}/tradeoffs` | architect | 200 | an item with ref = "TO-001", status = "signed_off" |

## AS-145 Project › Architecture › Trade-offs: wrong scores, links outside the project, the Stakeholder and a sign-off out of turn are refused; nothing changes (negative)

What can be abused (D1263): a weight or score outside 1 to 5; a link to a principle or a requirement the project does not have (so no name outside it is read); an option scored on a criterion the trade-off does not have; a phase that is not one; sending with nothing selected; an action that is not one; approving when nothing waits; the Stakeholder making or changing one. Each refused with words a person reads, and the trade-off reads back unchanged.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the Stakeholder makes a trade-off | `POST /api/v1/projects/{project}/tradeoffs` `{"question": "self_test_<run>_as145 never"}` | report-viewer | refused (401, 403, 404) |  |
| 2 | none was made | `GET /api/v1/projects/{project}/tradeoffs` | architect | 200 | does not hold "self_test_<run>_as145 never" |
| 3 | no question | `POST /api/v1/projects/{project}/tradeoffs` `{"question": " "}` | architect | 400 | says "Write the architecture question" |
| 4 | the Architect makes one | `POST /api/v1/projects/{project}/tradeoffs` `{"question": "self_test_<run>_as145 single cloud or two?"}` | architect | 200, 201 | keeps {to} |
| 5 | one criterion | `PUT /api/v1/projects/{project}/tradeoffs/{to}` `{"criteria": [{"id": "rto", "name": "self_test_<run>_as145 back in 4 hours", "weight": 5}]}` | architect | 200 |  |
| 6 | read it as it is | `GET /api/v1/projects/{project}/tradeoffs/{to}` | architect | 200 | keeps {before} |
| 7 | a weight of 7 | `PUT /api/v1/projects/{project}/tradeoffs/{to}` `{"criteria": [{"name": "x", "weight": 7}]}` | architect | 400 | says "from 1 to 5" |
| 8 | a principle the project does not have | `PUT /api/v1/projects/{project}/tradeoffs/{to}` `{"criteria": [{"name": "x", "sources": [{"kind": "principle", "ref": "999999999"}]}]}` | architect | 400 | says "No such principle in this project" |
| 9 | a requirement outside the project | `PUT /api/v1/projects/{project}/tradeoffs/{to}` `{"criteria": [{"name": "x", "sources": [{"kind": "requirement", "ref": "00000000-0000-0000-0000-000000000000"}]}]}` | architect | 400 | says "No such requirement in this project" |
| 10 | an option scored on a criterion it does not have | `PUT /api/v1/projects/{project}/tradeoffs/{to}` `{"options": [{"name": "One cloud", "scores": {"nope": 3}}]}` | architect | 400 | says "does not have" |
| 11 | a score of 0 | `PUT /api/v1/projects/{project}/tradeoffs/{to}` `{"options": [{"name": "One cloud", "scores": {"rto": 0}}]}` | architect | 400 | says "from 1 to 5" |
| 12 | a phase that is not one | `PUT /api/v1/projects/{project}/tradeoffs/{to}` `{"phase": "Z"}` | architect | 400 | says "The ADM phase is one of" |
| 13 | send it with nothing selected | `POST /api/v1/projects/{project}/tradeoffs/{to}/signoff` `{"action": "send"}` | architect | 400 | says "select what is chosen first" |
| 14 | an action that is not one | `POST /api/v1/projects/{project}/tradeoffs/{to}/signoff` `{"action": "bribe"}` | architect | 400 | says "send, approve, reject or record" |
| 15 | approve when nothing waits | `POST /api/v1/projects/{project}/tradeoffs/{to}/signoff` `{"action": "approve"}` | architect | 409 | says "not waiting for sign-off" |
| 16 | the Stakeholder changes it | `PUT /api/v1/projects/{project}/tradeoffs/{to}` `{"notes": "self_test_<run>_as145 never"}` | report-viewer | refused (401, 403, 404) |  |
| 17 | it reads back unchanged | `GET /api/v1/projects/{project}/tradeoffs/{to}` | architect | 200 | does not hold "self_test_<run>_as145 never"; the same as {before} |
| 18 | no such trade-off | `GET /api/v1/projects/{project}/tradeoffs/00000000-0000-0000-0000-000000000000` | architect | 404 |  |
| 19 | clean-up: remove it | `DELETE /api/v1/projects/{project}/tradeoffs/{to}` | architect | 200, 204 | holds "removed" |
| 20 | clean-up: the list no longer holds it | `GET /api/v1/projects/{project}/tradeoffs` | architect | 200 | does not hold "self_test_<run>_as145 single cloud or two?" |

## AS-146 Models › Download, Upload › XML: a model as EA Explorer's XML and as ArchiMate 4, another tool's file read, a custom format added, used both ways and removed (positive)

Release 19.8 (D1255): the formats list the two built in; the run model downloads as EA Explorer's own XML (eax-model/1) and as the ArchiMate 4 exchange draft; a model of another tool in the draft is read (its elements and relationship); the Model Admin adds a custom format (an XSD and two XSLTs under the self-test's namespace), the model downloads in it, a file in it is read back by its namespace, its files read, and it is removed.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the XML formats, the built-in two | `GET /api/v1/exchange-formats` | architect | 200 | holds ""eax""; holds ""archimate4-draft"" |
| 2 | the model as EA Explorer's own XML | `GET /api/v1/models/{model}/package?format=xml&xml_format=eax` | architect | 200 | holds "urn:eaexplorer:model:1"; holds "<entities" |
| 3 | the model as the ArchiMate 4 exchange draft | `GET /api/v1/models/{model}/package?format=xml&xml_format=archimate4-draft` | architect | 200 | holds "urn:archimate4-exchange:draft-1" |
| 4 | another tool's ArchiMate 4 file is read | `POST /api/v1/packages/analyse?wait=true` (uploads xml/archimate4-model.xml) | architect | 200, 201 | holds "Self-test data model from another tool" |
| 5 | a custom format left by a run that stopped is removed first | `DELETE /api/v1/exchange-formats/selftest-acme` | model-admin | 200, 204, 404 |  |
| 6 | the Model Admin adds a custom format | `POST /api/v1/exchange-formats` | model-admin | 200, 201 | holds "urn:eax-selftest:acme-cmdb:1" |
| 7 | it is listed, not built in | `GET /api/v1/exchange-formats` | architect | 200 | an item with code = "selftest-acme", builtin = false |
| 8 | its XSD and XSLTs read back | `GET /api/v1/exchange-formats/selftest-acme` | architect | 200 | holds "targetNamespace"; holds "xsl:stylesheet" |
| 9 | the model downloads in it | `GET /api/v1/models/{model}/package?format=xml&xml_format=selftest-acme` | architect | 200 | holds "urn:eax-selftest:acme-cmdb:1" |
| 10 | a file in it is read, known by its namespace | `POST /api/v1/packages/analyse?wait=true` (uploads xml/acme-cmdb-model.xml) | architect | 200, 201 | holds "Self-test data model from another tool"; counts.entities = 2; counts.relationships = 1; errors = 0 |
| 11 | clean-up: remove the custom format | `DELETE /api/v1/exchange-formats/selftest-acme` | model-admin | 200, 204, 404 |  |
| 12 | clean-up: the formats no longer list it | `GET /api/v1/exchange-formats` | architect | 200 | does not hold "selftest-acme" |

## AS-147 Models › Download, Upload › XML: a DOCTYPE, a format nobody has, a format added by someone who may not, a code or namespace taken, a built-in format removed: each refused (negative)

What can be abused (D1255): an uploaded file with a DOCTYPE and entities (a billion laughs and a file entity: refused before it is read); a Report Viewer adding a format (only a Model Admin of any model or a Super Admin); a custom format taking a built-in code; a code that is not one; a built-in format removed; a format that does not exist asked for. The formats read back unchanged.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | a file with a DOCTYPE and entities | `POST /api/v1/packages/analyse?wait=true` (uploads xml/doctype-entities.xml) | architect | 400 | says "DOCTYPE or entities" |
| 2 | a format nobody has | `GET /api/v1/models/{model}/package?format=xml&xml_format=nope-self_test_<run>_as147` | architect | 404 | says "There is no XML format" |
| 3 | the files of a format nobody has | `GET /api/v1/exchange-formats/nope-self_test_<run>_as147` | architect | 404 |  |
| 4 | a Report Viewer adds a format | `POST /api/v1/exchange-formats` | report-viewer | 403 | says "Only a Model Admin" |
| 5 | a custom format with a built-in code | `POST /api/v1/exchange-formats` | model-admin | 409 | says "already a format" |
| 6 | a code that is not one | `POST /api/v1/exchange-formats` | model-admin | 400 | says "small letters, digits or dashes" |
| 7 | an XSD missing | `POST /api/v1/exchange-formats` | model-admin | 400 | says "is missing" |
| 8 | remove a built-in format | `DELETE /api/v1/exchange-formats/archimate4-draft` | model-admin | 409 | says "comes with EA Explorer" |
| 9 | the formats read back unchanged | `GET /api/v1/exchange-formats` | architect | 200 | holds ""eax""; holds ""archimate4-draft""; does not hold "selftest-never"; does not hold "self_test_<run>_as147 never" |

## AS-148 Model › KPIs on known data: the KPIs count what is there: entities, by type, and the orphans (positive)

Seven entities committed: three applications, two nodes, a capability with a child capability; one Association between two applications. The KPIs now: 7 entities; by type Application Component 3, then Capability 2 and Node 2 (most first, then by name); orphans 3 (the third application and both nodes: no relationship, no parent, no children; a capability with a child, and the child, are not orphans).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as148_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as148_model" |
| 4 | an application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as148 portal"}` | super-admin | 200, 201 | keeps {a1} |
| 5 | a second application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as148 ledger"}` | super-admin | 200, 201 | keeps {a2} |
| 6 | a third application, on its own | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as148 archive"}` | super-admin | 200, 201 | keeps {a3} |
| 7 | a node | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Node", "name": "self_test_<run>_as148 server one"}` | super-admin | 200, 201 | keeps {n1} |
| 8 | a second node | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Node", "name": "self_test_<run>_as148 server two"}` | super-admin | 200, 201 | keeps {n2} |
| 9 | a capability | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Capability", "name": "self_test_<run>_as148 claims"}` | super-admin | 200, 201 | keeps {c1} |
| 10 | its child capability | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Capability", "name": "self_test_<run>_as148 claims intake", "parent": "{c1}"}` | super-admin | 200, 201 | keeps {c2} |
| 11 | relate the first two applications | `POST /api/v1/models/{own}/content/relationships` `{"relationship_type": "Association", "source": "{a1}", "target": "{a2}"}` | super-admin | 200, 201 |  |
| 12 | commit it (the known content) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as148 the known content"}` | super-admin | 200, 201 |  |
| 13 | the KPIs: 7 entities | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | kpis.0.code = "entities"; kpis.0.dimensions.0.now = 7 |
| 14 | by type: Application Component 3 first, then Capability 2 and Node 2 | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | kpis.1.code = "entities_by_type"; kpis.1.dimensions.0.dimension = "Application Component"; kpis.1.dimensions.0.now = 3; kpis.1.dimensions.1.dimension = "Capability"; kpis.1.dimensions.1.now = 2; kpis.1.dimensions.2.dimension = "Node"; kpis.1.dimensions.2.now = 2 |
| 15 | orphans: 3 | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | kpis.6.code = "orphans"; kpis.6.dimensions.0.now = 3 |
| 16 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as148 done"}` | super-admin | 200, 201, 409 |  |
| 17 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as148_model` | super-admin | 200, 204 |  |
| 18 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-149 Model › KPIs on known data: applications grouped by TIME and by lifecycle, an empty value as Not set (positive)

Four applications: Invest and Production, Invest and Production, Tolerate and Retired, and one with neither. Applications by TIME: Invest 2, then Not set 1 and Tolerate 1 (most first, then by name); by lifecycle: Production 2, then Not set 1 and Retired 1.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as149_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as149_model" |
| 4 | an application: Invest, Production | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as149 portal", "values": {"TimeClassification": "Invest", "Lifecycle": "Production"}}` | super-admin | 200, 201 | keeps {a1} |
| 5 | a second: Invest, Production | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as149 ledger", "values": {"TimeClassification": "Invest", "Lifecycle": "Production"}}` | super-admin | 200, 201 | keeps {a2} |
| 6 | a third: Tolerate, Retired | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as149 archive", "values": {"TimeClassification": "Tolerate", "Lifecycle": "Retired"}}` | super-admin | 200, 201 | keeps {a3} |
| 7 | a fourth with neither | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as149 new idea"}` | super-admin | 200, 201 | keeps {a4} |
| 8 | commit it (the known content) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as149 the known content"}` | super-admin | 200, 201 |  |
| 9 | by TIME: Invest 2, Not set 1, Tolerate 1 | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | kpis.2.code = "applications_by_time"; kpis.2.dimensions.0.dimension = "Invest"; kpis.2.dimensions.0.now = 2; kpis.2.dimensions.1.dimension = "Not set"; kpis.2.dimensions.1.now = 1; kpis.2.dimensions.2.dimension = "Tolerate"; kpis.2.dimensions.2.now = 1 |
| 10 | by lifecycle: Production 2, Not set 1, Retired 1 | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | kpis.3.code = "applications_by_lifecycle"; kpis.3.dimensions.0.dimension = "Production"; kpis.3.dimensions.0.now = 2; kpis.3.dimensions.1.dimension = "Not set"; kpis.3.dimensions.1.now = 1; kpis.3.dimensions.2.dimension = "Retired"; kpis.3.dimensions.2.now = 1 |
| 11 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as149 done"}` | super-admin | 200, 201, 409 |  |
| 12 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as149_model` | super-admin | 200, 204 |  |
| 13 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-150 Model › KPIs on known data: the annual cost added up, and technology past or near its end of life (positive)

Annual costs of 1000 and 2500.5 (applications) and 300 (a node): total 3800.5. Three nodes retiring in 2020 (past), in ten days (within twelve months) and in 2099 (neither); an application retiring in 2020 is not technology and is not counted: past end of life 1, reaching it within twelve months 1.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as150_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as150_model" |
| 4 | an application costing 1000 | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as150 portal", "values": {"AnnualCost": 1000}}` | super-admin | 200, 201 | keeps {a1} |
| 5 | an application costing 2500.5, retired in 2020 | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as150 ledger", "values": {"AnnualCost": 2500.5, "RetirementDate": "2020-01-01"}}` | super-admin | 200, 201 | keeps {a2} |
| 6 | a node costing 300, retired in 2020 | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Node", "name": "self_test_<run>_as150 old server", "values": {"AnnualCost": 300, "RetirementDate": "2020-01-01"}}` | super-admin | 200, 201 | keeps {n1} |
| 7 | a node retiring in ten days | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Node", "name": "self_test_<run>_as150 ageing server", "values": {"RetirementDate": "<today + 10 days>"}}` | super-admin | 200, 201 | keeps {n2} |
| 8 | a node retiring in 2099 | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Node", "name": "self_test_<run>_as150 new server", "values": {"RetirementDate": "2099-01-01"}}` | super-admin | 200, 201 | keeps {n3} |
| 9 | commit it (the known content) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as150 the known content"}` | super-admin | 200, 201 |  |
| 10 | total annual cost 3800.5 | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | kpis.4.code = "total_cost"; kpis.4.dimensions.0.now = 3800.5 |
| 11 | technology past end of life 1 | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | kpis.7.code = "eol_technology"; kpis.7.dimensions.0.now = 1 |
| 12 | technology reaching it within twelve months 1 | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | kpis.8.code = "eol_technology_soon"; kpis.8.dimensions.0.now = 1 |
| 13 | the data quality score is empty: never measured | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | kpis.5.code = "quality_score"; kpis.5.dimensions.0.now = null |
| 14 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as150 done"}` | super-admin | 200, 201, 409 |  |
| 15 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as150_model` | super-admin | 200, 204 |  |
| 16 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-151 Model › KPIs on known data: a Model Admin's own KPIs: a count with a filter and a sum with a filter (positive)

Three applications: Production and Invest costing 1000, Production and Invest costing 2500.5, Retired and Tolerate costing 300. Own KPIs (by name, after the nine standard ones): a count of applications in Production 2; the annual cost of those to Invest in 3500.5; a count of those costing more than 900 2.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as151_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as151_model" |
| 4 | an application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as151 portal", "values": {"Lifecycle": "Production", "TimeClassification": "Invest", "AnnualCost": 1000}}` | super-admin | 200, 201 | keeps {a1} |
| 5 | a second application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as151 ledger", "values": {"Lifecycle": "Production", "TimeClassification": "Invest", "AnnualCost": 2500.5}}` | super-admin | 200, 201 | keeps {a2} |
| 6 | a third application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as151 archive", "values": {"Lifecycle": "Retired", "TimeClassification": "Tolerate", "AnnualCost": 300}}` | super-admin | 200, 201 | keeps {a3} |
| 7 | commit it (the known content) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as151 the known content"}` | super-admin | 200, 201 |  |
| 8 | a KPI: applications in Production | `POST /api/v1/models/{own}/kpis/definitions` `{"name": "self_test_<run>_as151 a in production", "kind": "count", "entity_type_code": "ApplicationComponent", "filter_attribute": "Lifecycle", "filter_op": "equals", "filter_value": "Production"}` | super-admin | 200, 201 | keeps {k1} |
| 9 | a KPI: the cost of those to Invest in | `POST /api/v1/models/{own}/kpis/definitions` `{"name": "self_test_<run>_as151 b invest cost", "kind": "sum", "entity_type_code": "ApplicationComponent", "attribute_code": "AnnualCost", "filter_attribute": "TimeClassification", "filter_op": "equals", "filter_value": "Invest"}` | super-admin | 200, 201 | keeps {k2} |
| 10 | a KPI: those costing more than 900 | `POST /api/v1/models/{own}/kpis/definitions` `{"name": "self_test_<run>_as151 c dear", "kind": "count", "entity_type_code": "ApplicationComponent", "filter_attribute": "AnnualCost", "filter_op": "more-than", "filter_value": "900"}` | super-admin | 200, 201 | keeps {k3} |
| 11 | in Production 2, Invest cost 3500.5, dear 2 | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | kpis.9.name = "self_test_<run>_as151 a in production"; kpis.9.dimensions.0.now = 2; kpis.10.name = "self_test_<run>_as151 b invest cost"; kpis.10.dimensions.0.now = 3500.5; kpis.11.name = "self_test_<run>_as151 c dear"; kpis.11.dimensions.0.now = 2 |
| 12 | clean-up: stop keeping the first | `POST /api/v1/models/{own}/kpis/definitions/{k1}/delete` | super-admin | 200 |  |
| 13 | clean-up: stop keeping the second | `POST /api/v1/models/{own}/kpis/definitions/{k2}/delete` | super-admin | 200 |  |
| 14 | clean-up: stop keeping the third | `POST /api/v1/models/{own}/kpis/definitions/{k3}/delete` | super-admin | 200 |  |
| 15 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as151 done"}` | super-admin | 200, 201, 409 |  |
| 16 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as151_model` | super-admin | 200, 204 |  |
| 17 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-152 Model › KPIs on known data: an own KPI that cannot be worked out is refused: nothing kept (negative)

Model › KPIs › Add: a sum over a text attribute, a filter on an attribute the type has not got, a filter with no value, a comparison that is not one, and someone with no role on the model.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as152_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as152_model" |
| 4 | an application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as152 portal"}` | super-admin | 200, 201 | keeps {a1} |
| 5 | commit it (one application) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as152 one application"}` | super-admin | 200, 201 |  |
| 6 | a sum over a text attribute | `POST /api/v1/models/{own}/kpis/definitions` `{"name": "self_test_<run>_as152 never", "kind": "sum", "entity_type_code": "ApplicationComponent", "attribute_code": "Owner"}` | super-admin | 400 | says "A sum adds up a number attribute of Application Component" |
| 7 | a filter on an attribute applications have not got | `POST /api/v1/models/{own}/kpis/definitions` `{"name": "self_test_<run>_as152 never", "kind": "count", "entity_type_code": "ApplicationComponent", "filter_attribute": "CapabilityLevel", "filter_op": "equals", "filter_value": "1"}` | super-admin | 400 | says "Choose the attribute of Application Component to filter on." |
| 8 | a filter with no value | `POST /api/v1/models/{own}/kpis/definitions` `{"name": "self_test_<run>_as152 never", "kind": "count", "entity_type_code": "ApplicationComponent", "filter_attribute": "Lifecycle", "filter_op": "equals"}` | super-admin | 400 | says "Give the value the filter compares with." |
| 9 | a comparison that is not one | `POST /api/v1/models/{own}/kpis/definitions` `{"name": "self_test_<run>_as152 never", "kind": "count", "entity_type_code": "ApplicationComponent", "filter_attribute": "Lifecycle", "filter_op": "about", "filter_value": "Production"}` | super-admin | 400 | says "Choose how the filter compares." |
| 10 | someone with no role adds one | `POST /api/v1/models/{own}/kpis/definitions` `{"name": "self_test_<run>_as152 never", "kind": "count", "entity_type_code": "ApplicationComponent"}` | no-role | refused (401, 403, 404) |  |
| 11 | the KPIs hold none of them | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | does not hold "self_test_<run>_as152 never" |
| 12 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as152 done"}` | super-admin | 200, 201, 409 |  |
| 13 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as152_model` | super-admin | 200, 204 |  |
| 14 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-153 Model › KPIs on known data: only committed content is counted, by the KPIs and by the reports (positive)

One application committed: 1 entity, and the report designer's preview over Reports' own views counts 1. A second application saved but not committed: still 1 and 1 (the reports and the KPIs read committed content only). Once it is committed: 2 and 2.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as153_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as153_model" |
| 4 | an application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as153 portal"}` | super-admin | 200, 201 | keeps {a1} |
| 5 | commit it (the first) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as153 the first"}` | super-admin | 200, 201 |  |
| 6 | the designer offers applications | `GET /api/v1/models/{own}/report-designer` | super-admin | 200 | keeps {rdtype} |
| 7 | the KPIs: 1 entity | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | kpis.0.dimensions.0.now = 1 |
| 8 | the preview counts 1 | `POST /api/v1/models/{own}/report-designs/preview` `{"spec": {"entity_type": "{rdtype}", "columns": ["name"]}}` | super-admin | 200 | count = 1 |
| 9 | a second application, not committed | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as153 ledger"}` | super-admin | 200, 201 | keeps {a2} |
| 10 | the KPIs: still 1 | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | kpis.0.dimensions.0.now = 1 |
| 11 | the preview: still 1, without it | `POST /api/v1/models/{own}/report-designs/preview` `{"spec": {"entity_type": "{rdtype}", "columns": ["name"]}}` | super-admin | 200 | does not hold "self_test_<run>_as153 ledger"; count = 1 |
| 12 | commit it (the second) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as153 the second"}` | super-admin | 200, 201 |  |
| 13 | the KPIs: 2 | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | kpis.0.dimensions.0.now = 2 |
| 14 | the preview: 2, with it | `POST /api/v1/models/{own}/report-designs/preview` `{"spec": {"entity_type": "{rdtype}", "columns": ["name"]}}` | super-admin | 200 | holds "self_test_<run>_as153 ledger"; count = 2 |
| 15 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as153 done"}` | super-admin | 200, 201, 409 |  |
| 16 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as153_model` | super-admin | 200, 204 |  |
| 17 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-154 Model › Tree on known data: the tree counts each type's entities and lists them by name (positive)

Three applications saved as c hub, a ledger, b portal, and one node. The tree's types: Application Component 3, Node 1, Capability 0. The applications' page: 3, by name (a ledger, b portal, c hub); filtered by 'hub': 1.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as154_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as154_model" |
| 4 | an application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as154 c hub"}` | super-admin | 200, 201 | keeps {a1} |
| 5 | a second application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as154 a ledger"}` | super-admin | 200, 201 | keeps {a2} |
| 6 | a third application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as154 b portal"}` | super-admin | 200, 201 | keeps {a3} |
| 7 | a node | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Node", "name": "self_test_<run>_as154 server"}` | super-admin | 200, 201 | keeps {n1} |
| 8 | commit it (the known content) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as154 the known content"}` | super-admin | 200, 201 |  |
| 9 | the types: Application Component 3 | `GET /api/v1/models/{own}/tree/types` | super-admin | 200 | an item with code = "ApplicationComponent", entities = 3 |
| 10 | the types: Node 1 | `GET /api/v1/models/{own}/tree/types` | super-admin | 200 | an item with code = "Node", entities = 1 |
| 11 | the types: Capability 0 | `GET /api/v1/models/{own}/tree/types` | super-admin | 200 | an item with code = "Capability", entities = 0 |
| 12 | the applications' page: 3, by name | `GET /api/v1/models/{own}/tree/types/ApplicationComponent` | super-admin | 200 | total = 3; entities.0.name = "self_test_<run>_as154 a ledger"; entities.1.name = "self_test_<run>_as154 b portal"; entities.2.name = "self_test_<run>_as154 c hub" |
| 13 | filtered by 'hub': 1 | `GET /api/v1/models/{own}/tree/types/ApplicationComponent?q=hub` | super-admin | 200 | total = 1; entities.0.name = "self_test_<run>_as154 c hub" |
| 14 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as154 done"}` | super-admin | 200, 201, 409 |  |
| 15 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as154_model` | super-admin | 200, 204 |  |
| 16 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-155 Model › Tree on known data: an entity in the tree: its description, what it is part of, its relationships both ways (positive)

A capability with a child, and two applications, the first serving the second. The child shows its description and Part of its parent; the first application shows the second as a relationship out (serves), the second shows the first as one in.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as155_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as155_model" |
| 4 | a capability | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Capability", "name": "self_test_<run>_as155 claims"}` | super-admin | 200, 201 | keeps {c1} |
| 5 | its child, described | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Capability", "name": "self_test_<run>_as155 claims intake", "parent": "{c1}", "description": "self_test_<run>_as155 takes claims in"}` | super-admin | 200, 201 | keeps {c2} |
| 6 | an application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as155 portal"}` | super-admin | 200, 201 | keeps {a1} |
| 7 | a second application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as155 ledger"}` | super-admin | 200, 201 | keeps {a2} |
| 8 | the first serves the second | `POST /api/v1/models/{own}/content/relationships` `{"relationship_type": "Serving", "source": "{a1}", "target": "{a2}"}` | super-admin | 200, 201 |  |
| 9 | commit it (the known content) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as155 the known content"}` | super-admin | 200, 201 |  |
| 10 | the child: its description and what it is part of | `GET /api/v1/models/{own}/tree/entities/{c2}` | super-admin | 200 | holds "self_test_<run>_as155 takes claims in"; name = "self_test_<run>_as155 claims intake"; parent = "self_test_<run>_as155 claims"; an item with key = "Part of", value = "self_test_<run>_as155 claims" |
| 11 | the first application: the second, out | `GET /api/v1/models/{own}/tree/entities/{a1}` | super-admin | 200 | relations.out.0.other = "self_test_<run>_as155 ledger" |
| 12 | the second application: the first, in | `GET /api/v1/models/{own}/tree/entities/{a2}` | super-admin | 200 | relations.in.0.other = "self_test_<run>_as155 portal" |
| 13 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as155 done"}` | super-admin | 200, 201, 409 |  |
| 14 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as155_model` | super-admin | 200, 204 |  |
| 15 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-156 Model › Views on known data: a view of applications and nodes, serving only: what it shows (positive)

Two applications, a node and a capability; the node serves the first application; the applications are associated; the capability is associated with the first. A view of Application Component and Node with Serving only: 2 applications and 1 node, the capability left out, the one Serving relationship and no Association; coloured by Lifecycle.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as156_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as156_model" |
| 4 | an application in Production | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as156 portal", "values": {"Lifecycle": "Production"}}` | super-admin | 200, 201 | keeps {a1} |
| 5 | a second application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as156 ledger"}` | super-admin | 200, 201 | keeps {a2} |
| 6 | a node | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Node", "name": "self_test_<run>_as156 server"}` | super-admin | 200, 201 | keeps {n1} |
| 7 | a capability (not in the view) | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Capability", "name": "self_test_<run>_as156 claims"}` | super-admin | 200, 201 | keeps {c1} |
| 8 | the node serves the first application | `POST /api/v1/models/{own}/content/relationships` `{"relationship_type": "Serving", "source": "{n1}", "target": "{a1}"}` | super-admin | 200, 201 |  |
| 9 | the two applications are associated | `POST /api/v1/models/{own}/content/relationships` `{"relationship_type": "Association", "source": "{a1}", "target": "{a2}"}` | super-admin | 200, 201 |  |
| 10 | the capability is associated with the first application | `POST /api/v1/models/{own}/content/relationships` `{"relationship_type": "Association", "source": "{c1}", "target": "{a1}"}` | super-admin | 200, 201 |  |
| 11 | commit it (the known content) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as156 the known content"}` | super-admin | 200, 201 |  |
| 12 | draw the view | `POST /api/v1/models/{own}/views/render` `{"name": "self_test_<run>_as156 view", "element_types": ["ApplicationComponent", "Node"], "relationship_types": ["Serving"], "heat_attribute": "Lifecycle"}` | super-admin | 200 | does not hold "self_test_<run>_as156 claims"; an item with code = "ApplicationComponent", count = 2 |
| 13 | 1 node | `POST /api/v1/models/{own}/views/render` `{"name": "self_test_<run>_as156 view", "element_types": ["ApplicationComponent", "Node"], "relationship_types": ["Serving"], "heat_attribute": "Lifecycle"}` | super-admin | 200 | heat_attribute = "Lifecycle"; an item with code = "Node", count = 1 |
| 14 | the Serving relationship only | `POST /api/v1/models/{own}/views/render` `{"name": "self_test_<run>_as156 view", "element_types": ["ApplicationComponent", "Node"], "relationship_types": ["Serving"], "heat_attribute": "Lifecycle"}` | super-admin | 200 | holds ""relationship_type_code": "Serving""; does not hold ""relationship_type_code": "Association"" |
| 15 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as156 done"}` | super-admin | 200, 201, 409 |  |
| 16 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as156_model` | super-admin | 200, 204 |  |
| 17 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-157 Model › Views on known data: an organisation's own view counts the model's entities, and follows a change (positive)

The same known content. A view of the organisation's own over Application Component and Node: the model's list of views counts 3 for it (applications and node present); opened on the model, 3 elements. Narrowed to Node: 1. Then deleted.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as157_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as157_model" |
| 4 | an application in Production | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as157 portal", "values": {"Lifecycle": "Production"}}` | super-admin | 200, 201 | keeps {a1} |
| 5 | a second application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as157 ledger"}` | super-admin | 200, 201 | keeps {a2} |
| 6 | a node | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Node", "name": "self_test_<run>_as157 server"}` | super-admin | 200, 201 | keeps {n1} |
| 7 | a capability (not in the view) | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Capability", "name": "self_test_<run>_as157 claims"}` | super-admin | 200, 201 | keeps {c1} |
| 8 | the node serves the first application | `POST /api/v1/models/{own}/content/relationships` `{"relationship_type": "Serving", "source": "{n1}", "target": "{a1}"}` | super-admin | 200, 201 |  |
| 9 | the two applications are associated | `POST /api/v1/models/{own}/content/relationships` `{"relationship_type": "Association", "source": "{a1}", "target": "{a2}"}` | super-admin | 200, 201 |  |
| 10 | the capability is associated with the first application | `POST /api/v1/models/{own}/content/relationships` `{"relationship_type": "Association", "source": "{c1}", "target": "{a1}"}` | super-admin | 200, 201 |  |
| 11 | commit it (the known content) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as157 the known content"}` | super-admin | 200, 201 |  |
| 12 | add the view | `POST /api/v1/views` `{"code": "KD-<RUN>", "name": "self_test_<run>_as157 landscape", "element_types": ["ApplicationComponent", "Node"], "purpose": "batch 7"}` | super-admin | 200, 201 |  |
| 13 | the model's views count 3 for it | `GET /api/v1/models/{own}/views` | super-admin | 200 | an item with code = "KD-<RUN>", entities = 3, types_present = ["ApplicationComponent", "Node"] |
| 14 | opened on the model: the two types and the node's relationship | `GET /api/v1/models/{own}/views/KD-<RUN>` | super-admin | 200 | holds "self_test_<run>_as157 portal"; holds "self_test_<run>_as157 server"; an item with code = "ApplicationComponent", count = 2 |
| 15 | narrow it to Node | `PUT /api/v1/views/KD-<RUN>` `{"code": "KD-<RUN>", "name": "self_test_<run>_as157 landscape", "element_types": ["Node"], "purpose": "batch 7"}` | super-admin | 200 |  |
| 16 | the model's views count 1 for it | `GET /api/v1/models/{own}/views` | super-admin | 200 | an item with code = "KD-<RUN>", entities = 1, types_present = ["Node"] |
| 17 | opened again: the node only | `GET /api/v1/models/{own}/views/KD-<RUN>` | super-admin | 200 | holds "self_test_<run>_as157 server"; does not hold "self_test_<run>_as157 portal" |
| 18 | clean-up: delete the view | `DELETE /api/v1/views/KD-<RUN>` | super-admin | 200, 204, 404 |  |
| 19 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as157 done"}` | super-admin | 200, 201, 409 |  |
| 20 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as157_model` | super-admin | 200, 204 |  |
| 21 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-158 Model › Views on known data: a built-in view changed or deleted, a view not there, a view of nothing: each refused (negative)

A built-in view (VP-01) changed and deleted: refused, it is ArchiMate's; a model opened through a view that does not exist; a view drawn with no element types; a view code in the wrong form.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as158_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as158_model" |
| 4 | change a built-in view | `PUT /api/v1/views/VP-01` `{"code": "KX-<RUN>", "name": "self_test_<run>_as158 never", "element_types": ["Node"]}` | super-admin | 403 | says "is a built-in view and cannot be changed" |
| 5 | delete a built-in view | `DELETE /api/v1/views/VP-01` | super-admin | 403 | says "is a built-in view and cannot be deleted" |
| 6 | open the model through a view that is not there | `GET /api/v1/models/{own}/views/ZZ-NOWHERE` | super-admin | 404 | says "No view" |
| 7 | draw a view of nothing | `POST /api/v1/models/{own}/views/render` `{"name": "self_test_<run>_as158 never", "element_types": []}` | super-admin | 400 | says "The view shows no element types" |
| 8 | a code in the wrong form | `POST /api/v1/views` `{"code": "lower-case", "name": "self_test_<run>_as158 never", "element_types": ["Node"]}` | super-admin | 400 | says "Give the view a code of 2 to 4 capital letters" |
| 9 | VP-01 is still built in and as it was | `GET /api/v1/views/VP-01` | super-admin | 200 | does not hold "self_test_<run>_as158 never"; is_builtin = true |
| 10 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as158 done"}` | super-admin | 200, 201, 409 |  |
| 11 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as158_model` | super-admin | 200, 204 |  |
| 12 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-159 Model › Heat map on known data: coloured by a pick list: the legend in the list's order, each entity its colour, a cleared value no longer coloured (positive)

Lifecycle's six values (Plan to Retired) spread over the five colours low to high: Production the middle (90C2F0), Retired the highest (66BB6A). Three applications: Production, Retired, Production; the third's value cleared and committed: it is no longer coloured (a cleared value is not shown, as the views do).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as159_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as159_model" |
| 4 | an application in Production | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as159 portal", "values": {"Lifecycle": "Production"}}` | super-admin | 200, 201 | keeps {a1} |
| 5 | an application Retired | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as159 archive", "values": {"Lifecycle": "Retired"}}` | super-admin | 200, 201 | keeps {a2} |
| 6 | a third in Production | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as159 ledger", "values": {"Lifecycle": "Production"}}` | super-admin | 200, 201 | keeps {a3} |
| 7 | commit it (the known content) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as159 the known content"}` | super-admin | 200, 201 |  |
| 8 | the legend in the list's order | `GET /api/v1/models/{own}/heat-map?attribute=Lifecycle` | super-admin | 200 | legend.0.label = "Plan"; legend.0.colour = "E57373"; legend.2.label = "Production"; legend.2.colour = "90C2F0"; legend.5.label = "Retired"; legend.5.colour = "66BB6A" |
| 9 | each application its value and colour | `GET /api/v1/models/{own}/heat-map?attribute=Lifecycle` | super-admin | 200 | values.{a1} = "Production"; colours.{a1} = "90C2F0"; values.{a2} = "Retired"; colours.{a2} = "66BB6A"; values.{a3} = "Production" |
| 10 | clear the third's lifecycle | `PATCH /api/v1/models/{own}/content/entities/{a3}` `{"values": {"Lifecycle": ""}}` | super-admin | 200 |  |
| 11 | commit it (the third cleared) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as159 the third cleared"}` | super-admin | 200, 201 |  |
| 12 | the third is no longer coloured; the others are | `GET /api/v1/models/{own}/heat-map?attribute=Lifecycle` | super-admin | 200 | does not hold "{a3}"; values.{a1} = "Production"; values.{a2} = "Retired" |
| 13 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as159 done"}` | super-admin | 200, 201, 409 |  |
| 14 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as159_model` | super-admin | 200, 204 |  |
| 15 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-160 Model › Heat map on known data: coloured by a number: given ranges, and five equal bands (positive)

Annual costs 500, 1000 and 4000. Ranges 0 to 1000 and 1000 to 5000: 500 in the first (E57373), 1000 in the second (a range takes its start, not its end; F4A261), 4000 in the second (the last range takes its end too). With no ranges, five equal bands from 500 to 4000 (700 each): 500 and 1000 in the first, 4000 in the last (66BB6A).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as160_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as160_model" |
| 4 | an application costing 500 | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as160 portal", "values": {"AnnualCost": 500}}` | super-admin | 200, 201 | keeps {a1} |
| 5 | one costing 1000 | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as160 ledger", "values": {"AnnualCost": 1000}}` | super-admin | 200, 201 | keeps {a2} |
| 6 | one costing 4000 | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as160 hub", "values": {"AnnualCost": 4000}}` | super-admin | 200, 201 | keeps {a3} |
| 7 | commit it (the known content) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as160 the known content"}` | super-admin | 200, 201 |  |
| 8 | two ranges | `GET /api/v1/models/{own}/heat-map?attribute=AnnualCost&ranges=0:1000,1000:5000` | super-admin | 200 | legend.0.label = "0 to 1,000"; legend.1.label = "1,000 to 5,000"; colours.{a1} = "E57373"; colours.{a2} = "F4A261"; colours.{a3} = "F4A261"; values.{a2} = 1000 |
| 9 | five equal bands | `GET /api/v1/models/{own}/heat-map?attribute=AnnualCost` | super-admin | 200 | legend.0.from = 500; legend.4.to = 4000; colours.{a1} = "E57373"; colours.{a2} = "E57373"; colours.{a3} = "66BB6A" |
| 10 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as160 done"}` | super-admin | 200, 201, 409 |  |
| 11 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as160_model` | super-admin | 200, 204 |  |
| 12 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-161 Model › Heat map on known data: a heat map by an attribute not there, by a date, or with ranges that are not ranges: refused (negative)

The heat map asked for an attribute the model has not got, for Retirement Date (a date: a heat map colours by a pick list, text or a number), and with ranges written wrongly.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as161_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as161_model" |
| 4 | an attribute the model has not got | `GET /api/v1/models/{own}/heat-map?attribute=NoSuchAttribute` | super-admin | 404 | says "No attribute" |
| 5 | a date | `GET /api/v1/models/{own}/heat-map?attribute=RetirementDate` | super-admin | 400 | says "A heat map colours by a pick list, text or a number" |
| 6 | ranges written wrongly | `GET /api/v1/models/{own}/heat-map?attribute=AnnualCost&ranges=low-high` | super-admin | 400 | says "ranges: from:to pairs" |
| 7 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as161 done"}` | super-admin | 200, 201, 409 |  |
| 8 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as161_model` | super-admin | 200, 204 |  |
| 9 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-162 Model › Value stream map on known data: a value stream's stages in the order they flow, each with the capabilities that serve it (positive)

A value stream with three stages, named so that their names sort against the flow (c apply, a check, b welcome) and joined by Flow apply to check to welcome; a capability serving the check. The map: the stages c apply, a check, b welcome, in that order; the capability under the second.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as162_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as162_model" |
| 4 | a value stream | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ValueStream", "name": "self_test_<run>_as162 onboard"}` | super-admin | 200, 201 | keeps {vs} |
| 5 | its first stage | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ValueStream", "name": "self_test_<run>_as162 onboard: c apply", "parent": "{vs}"}` | super-admin | 200, 201 | keeps {s1} |
| 6 | its second stage | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ValueStream", "name": "self_test_<run>_as162 onboard: a check", "parent": "{vs}"}` | super-admin | 200, 201 | keeps {s2} |
| 7 | its third stage | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ValueStream", "name": "self_test_<run>_as162 onboard: b welcome", "parent": "{vs}"}` | super-admin | 200, 201 | keeps {s3} |
| 8 | the first flows to the second | `POST /api/v1/models/{own}/content/relationships` `{"relationship_type": "Flow", "source": "{s1}", "target": "{s2}"}` | super-admin | 200, 201 |  |
| 9 | the second flows to the third | `POST /api/v1/models/{own}/content/relationships` `{"relationship_type": "Flow", "source": "{s2}", "target": "{s3}"}` | super-admin | 200, 201 |  |
| 10 | a capability | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Capability", "name": "self_test_<run>_as162 identity checks"}` | super-admin | 200, 201 | keeps {c1} |
| 11 | the capability serves the second stage | `POST /api/v1/models/{own}/content/relationships` `{"relationship_type": "Serving", "source": "{c1}", "target": "{s2}"}` | super-admin | 200, 201 |  |
| 12 | commit it (the known content) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as162 the known content"}` | super-admin | 200, 201 |  |
| 13 | the stages in flow order, the capability under the second | `GET /api/v1/models/{own}/maps/value-streams` | super-admin | 200 | value_streams.0.name = "self_test_<run>_as162 onboard"; value_streams.0.stages.0.name = "c apply"; value_streams.0.stages.1.name = "a check"; value_streams.0.stages.2.name = "b welcome"; value_streams.0.stages.1.capabilities.0.name = "self_test_<run>_as162 identity checks" |
| 14 | only the stream itself at the top | `GET /api/v1/models/{own}/maps/value-streams` | super-admin | 200 | does not hold ""name": "self_test_<run>_as162 onboard: c apply"" |
| 15 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as162 done"}` | super-admin | 200, 201, 409 |  |
| 16 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as162_model` | super-admin | 200, 204 |  |
| 17 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-163 Model › Roadmap on known data: the roadmap: the plateau first, work packages by start date (no date last), then deliverables, each with what it delivers (positive)

A plateau; three work packages starting 1 March 2027 (b build), 1 January 2027 (a design) and with no date (c later); a deliverable the build realizes, which realizes the plateau. The roadmap: the plateau, then a design, b build, c later, then the deliverable; the build delivers the deliverable, the deliverable the plateau.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as163_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as163_model" |
| 4 | a plateau | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Plateau", "name": "self_test_<run>_as163 target state"}` | super-admin | 200, 201 | keeps {p1} |
| 5 | a work package from March | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "WorkPackage", "name": "self_test_<run>_as163 b build", "values": {"StartDate": "2027-03-01", "EndDate": "2027-06-30"}}` | super-admin | 200, 201 | keeps {w1} |
| 6 | a work package from January | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "WorkPackage", "name": "self_test_<run>_as163 a design", "values": {"StartDate": "2027-01-01"}}` | super-admin | 200, 201 | keeps {w2} |
| 7 | a work package with no dates | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "WorkPackage", "name": "self_test_<run>_as163 c later"}` | super-admin | 200, 201 | keeps {w3} |
| 8 | a deliverable | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Deliverable", "name": "self_test_<run>_as163 portal live"}` | super-admin | 200, 201 | keeps {d1} |
| 9 | the build realizes the deliverable | `POST /api/v1/models/{own}/content/relationships` `{"relationship_type": "Realization", "source": "{w1}", "target": "{d1}"}` | super-admin | 200, 201 |  |
| 10 | the deliverable realizes the plateau | `POST /api/v1/models/{own}/content/relationships` `{"relationship_type": "Realization", "source": "{d1}", "target": "{p1}"}` | super-admin | 200, 201 |  |
| 11 | commit it (the known content) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as163 the known content"}` | super-admin | 200, 201 |  |
| 12 | in order, with their dates | `GET /api/v1/models/{own}/maps/roadmap` | super-admin | 200 | items.0.name = "self_test_<run>_as163 target state"; items.1.name = "self_test_<run>_as163 a design"; items.1.start_date = "2027-01-01"; items.2.name = "self_test_<run>_as163 b build"; items.2.end_date = "2027-06-30"; items.3.name = "self_test_<run>_as163 c later"; items.3.start_date = null; items.4.name = "self_test_<run>_as163 portal live" |
| 13 | what each delivers | `GET /api/v1/models/{own}/maps/roadmap` | super-admin | 200 | items.2.delivers.0.name = "self_test_<run>_as163 portal live"; items.4.delivers.0.name = "self_test_<run>_as163 target state" |
| 14 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as163 done"}` | super-admin | 200, 201, 409 |  |
| 15 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as163_model` | super-admin | 200, 204 |  |
| 16 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-164 Reports › Designer on known data: the preview over Reports' views counts the model's applications, and a filter on lifecycle (positive)

Three applications: two in Production, one Retired. The preview of applications counts 3 and names all three; filtered on Lifecycle is Production: 2, the Retired one left out; is not Production: 1.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as164_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as164_model" |
| 4 | an application in Production | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as164 portal", "values": {"Lifecycle": "Production"}}` | super-admin | 200, 201 | keeps {a1} |
| 5 | a second in Production | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as164 ledger", "values": {"Lifecycle": "Production"}}` | super-admin | 200, 201 | keeps {a2} |
| 6 | one Retired | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as164 archive", "values": {"Lifecycle": "Retired"}}` | super-admin | 200, 201 | keeps {a3} |
| 7 | commit it (the known content) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as164 the known content"}` | super-admin | 200, 201 |  |
| 8 | the designer offers applications | `GET /api/v1/models/{own}/report-designer` | super-admin | 200 | keeps {rdtype} |
| 9 | and the column of their lifecycle | `GET /api/v1/models/{own}/report-designer` | super-admin | 200 | keeps {lccol} |
| 10 | the preview: 3, all named | `POST /api/v1/models/{own}/report-designs/preview` `{"spec": {"entity_type": "{rdtype}", "columns": ["name"]}}` | super-admin | 200 | holds "self_test_<run>_as164 portal"; holds "self_test_<run>_as164 ledger"; holds "self_test_<run>_as164 archive"; count = 3 |
| 11 | Lifecycle is Production: 2 | `POST /api/v1/models/{own}/report-designs/preview` `{"spec": {"entity_type": "{rdtype}", "columns": ["name"], "filters": [{"field": "{lccol}", "op": "equals", "value": "Production"}]}}` | super-admin | 200 | does not hold "self_test_<run>_as164 archive"; count = 2 |
| 12 | Lifecycle is not Production: 1 | `POST /api/v1/models/{own}/report-designs/preview` `{"spec": {"entity_type": "{rdtype}", "columns": ["name"], "filters": [{"field": "{lccol}", "op": "not-equals", "value": "Production"}]}}` | super-admin | 200 | holds "self_test_<run>_as164 archive"; count = 1 |
| 13 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as164 done"}` | super-admin | 200, 201, 409 |  |
| 14 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as164_model` | super-admin | 200, 204 |  |
| 15 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-165 Reports › Designer on known data: a preview of no type, a column the type has not got, a filter with no value, a relationship the model does not allow: refused (negative)

The designer's preview sent with no entity type, a filter on a column applications have not got, a filter with no value, and a related type joined by a relationship the metamodel does not allow.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as165_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as165_model" |
| 4 | an application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as165 portal"}` | super-admin | 200, 201 | keeps {a1} |
| 5 | commit it (one application) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as165 one application"}` | super-admin | 200, 201 |  |
| 6 | no entity type | `POST /api/v1/models/{own}/report-designs/preview` `{"spec": {"columns": ["name"]}}` | super-admin | 400 | says "Choose the entity type the report is about." |
| 7 | a column applications have not got | `POST /api/v1/models/{own}/report-designs/preview` `{"spec": {"entity_type": "ApplicationComponent", "filters": [{"field": "no_such_column", "op": "equals", "value": "x"}]}}` | super-admin | 400 | says "'no_such_column' is not a column of Application Component." |
| 8 | a filter with no value | `POST /api/v1/models/{own}/report-designs/preview` `{"spec": {"entity_type": "ApplicationComponent", "filters": [{"field": "name", "op": "equals", "value": ""}]}}` | super-admin | 400 | says "Give the value each filter compares with." |
| 9 | a relationship the metamodel does not allow | `POST /api/v1/models/{own}/report-designs/preview` `{"spec": {"entity_type": "ApplicationComponent", "related": [{"relationship_type": "Influence", "direction": "outgoing", "other_type": "Node"}]}}` | super-admin | 400 | says "is not related to Application Component by Influence" |
| 10 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as165 done"}` | super-admin | 200, 201, 409 |  |
| 11 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as165_model` | super-admin | 200, 204 |  |
| 12 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-166 Model › KPIs on known data: a deletion counted: the entities go down and a type emptied is no longer counted (positive)

Two applications and a node committed: 3 entities, Node 1. The node deleted and committed: 2 entities, and Node is no longer a dimension of Entities by type (it was never kept in a snapshot).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as166_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as166_model" |
| 4 | an application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as166 portal"}` | super-admin | 200, 201 | keeps {a1} |
| 5 | a second application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as166 ledger"}` | super-admin | 200, 201 | keeps {a2} |
| 6 | a node | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Node", "name": "self_test_<run>_as166 server"}` | super-admin | 200, 201 | keeps {n1} |
| 7 | commit it (the known content) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as166 the known content"}` | super-admin | 200, 201 |  |
| 8 | 3 entities, Node 1 | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | kpis.0.dimensions.0.now = 3; kpis.1.dimensions.1.dimension = "Node"; kpis.1.dimensions.1.now = 1 |
| 9 | delete the node | `DELETE /api/v1/models/{own}/content/entities/{n1}` | super-admin | 200, 204 |  |
| 10 | commit it (the node deleted) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as166 the node deleted"}` | super-admin | 200, 201 |  |
| 11 | 2 entities, no Node | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | does not hold ""dimension": "Node""; kpis.0.dimensions.0.now = 2 |
| 12 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as166 done"}` | super-admin | 200, 201, 409 |  |
| 13 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as166_model` | super-admin | 200, 204 |  |
| 14 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-167 Model › KPIs on known data: a tag keeps the KPIs as they were; the value now moves on (positive)

One application committed, then the model tagged: the tag keeps a snapshot named after it with 1 entity. A second application committed: the snapshot still says 1, the value now 2.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as167_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as167_model" |
| 4 | an application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as167 portal"}` | super-admin | 200, 201 | keeps {a1} |
| 5 | commit it (the first) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as167 the first"}` | super-admin | 200, 201 |  |
| 6 | tag the model | `POST /api/v1/models/{own}/tags?wait=true` `{"name": "self_test_<run>_as167 baseline"}` | super-admin | 200, 201, 202 | keeps {tag} |
| 7 | a second application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as167 ledger"}` | super-admin | 200, 201 | keeps {a2} |
| 8 | commit it (the second) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as167 the second"}` | super-admin | 200, 201 |  |
| 9 | the snapshot named after the tag says 1; now 2 | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | snapshots.0.tag = "self_test_<run>_as167 baseline"; snapshots.0.reason = "tag"; kpis.0.dimensions.0.series.0 = 1; kpis.0.dimensions.0.now = 2 |
| 10 | clean-up: remove the tag | `DELETE /api/v1/models/{own}/tags/{tag}` | super-admin | 200, 204, 404 |  |
| 11 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as167 done"}` | super-admin | 200, 201, 409 |  |
| 12 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as167_model` | super-admin | 200, 204 |  |
| 13 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-168 Model › Reports on known data: someone with no role on the model is shown none of its reports (negative)

A model of the scenario's own with an application: its KPIs, tree, a view, heat map, value stream map and roadmap asked for by someone with no role on it: none is shown.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as168_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as168_model" |
| 4 | an application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as168 portal", "values": {"Lifecycle": "Production"}}` | super-admin | 200, 201 | keeps {a1} |
| 5 | commit it (one application) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as168 one application"}` | super-admin | 200, 201 |  |
| 6 | the KPIs | `GET /api/v1/models/{own}/kpis` | no-role | refused (401, 403, 404) |  |
| 7 | the tree's types | `GET /api/v1/models/{own}/tree/types` | no-role | refused (401, 403, 404) |  |
| 8 | a view drawn | `POST /api/v1/models/{own}/views/render` `{"name": "self_test_<run>_as168 view", "element_types": ["ApplicationComponent"]}` | no-role | refused (401, 403, 404) |  |
| 9 | the heat map | `GET /api/v1/models/{own}/heat-map?attribute=Lifecycle` | no-role | refused (401, 403, 404) |  |
| 10 | the value stream map | `GET /api/v1/models/{own}/maps/value-streams` | no-role | refused (401, 403, 404) |  |
| 11 | the roadmap | `GET /api/v1/models/{own}/maps/roadmap` | no-role | refused (401, 403, 404) |  |
| 12 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as168 done"}` | super-admin | 200, 201, 409 |  |
| 13 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as168_model` | super-admin | 200, 204 |  |
| 14 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-169 Model › Value stream map on known data: a value stream with no stages is its own one stage, with the capability that serves it (positive)

A value stream with no stages, a capability serving it, and a second capability serving nothing. The map: one stream whose only stage is itself, with the first capability; the second capability is not on the map.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as169_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as169_model" |
| 4 | a value stream | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ValueStream", "name": "self_test_<run>_as169 renew a policy"}` | super-admin | 200, 201 | keeps {vs} |
| 5 | a capability | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Capability", "name": "self_test_<run>_as169 pricing"}` | super-admin | 200, 201 | keeps {c1} |
| 6 | a capability serving nothing | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Capability", "name": "self_test_<run>_as169 payroll"}` | super-admin | 200, 201 | keeps {c2} |
| 7 | the first serves the stream | `POST /api/v1/models/{own}/content/relationships` `{"relationship_type": "Serving", "source": "{c1}", "target": "{vs}"}` | super-admin | 200, 201 |  |
| 8 | commit it (the known content) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as169 the known content"}` | super-admin | 200, 201 |  |
| 9 | one stage, the stream itself, with its capability | `GET /api/v1/models/{own}/maps/value-streams` | super-admin | 200 | does not hold "self_test_<run>_as169 payroll"; value_streams.0.name = "self_test_<run>_as169 renew a policy"; value_streams.0.stages.0.name = "self_test_<run>_as169 renew a policy"; value_streams.0.stages.0.capabilities.0.name = "self_test_<run>_as169 pricing" |
| 10 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as169 done"}` | super-admin | 200, 201, 409 |  |
| 11 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as169_model` | super-admin | 200, 204 |  |
| 12 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-170 Model › Reports on known data: the reports of a model that is not there: not found (negative)

The KPIs, tree, a view, heat map, value stream map and roadmap asked for a model id nothing has: 404 each.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the KPIs | `GET /api/v1/models/00000000-0000-0000-0000-000000000000/kpis` | super-admin | 404 |  |
| 2 | the tree's types | `GET /api/v1/models/00000000-0000-0000-0000-000000000000/tree/types` | super-admin | 404 |  |
| 3 | a view drawn | `POST /api/v1/models/00000000-0000-0000-0000-000000000000/views/render` `{"name": "self_test_<run>_as170 view", "element_types": ["ApplicationComponent"]}` | super-admin | 404 |  |
| 4 | the heat map | `GET /api/v1/models/00000000-0000-0000-0000-000000000000/heat-map?attribute=Lifecycle` | super-admin | 404 |  |
| 5 | the value stream map | `GET /api/v1/models/00000000-0000-0000-0000-000000000000/maps/value-streams` | super-admin | 404 |  |
| 6 | the roadmap | `GET /api/v1/models/00000000-0000-0000-0000-000000000000/maps/roadmap` | super-admin | 404 |  |

## AS-171 Model › KPIs on known data: an own KPI changed: its value follows the new filter; is empty and is not empty (positive)

Three applications costing 500, 1000 and none. A count of those costing more than 900: 1; changed to less than 900: 1 (500; one with no cost is not compared); to cost is empty: 1; to cost is not empty: 2.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as171_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as171_model" |
| 4 | an application costing 500 | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as171 portal", "values": {"AnnualCost": 500}}` | super-admin | 200, 201 | keeps {a1} |
| 5 | one costing 1000 | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as171 ledger", "values": {"AnnualCost": 1000}}` | super-admin | 200, 201 | keeps {a2} |
| 6 | one with no cost | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as171 idea"}` | super-admin | 200, 201 | keeps {a3} |
| 7 | commit it (the known content) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as171 the known content"}` | super-admin | 200, 201 |  |
| 8 | a KPI: costing more than 900 | `POST /api/v1/models/{own}/kpis/definitions` `{"name": "self_test_<run>_as171 cost check", "kind": "count", "entity_type_code": "ApplicationComponent", "filter_attribute": "AnnualCost", "filter_op": "more-than", "filter_value": "900"}` | super-admin | 200, 201 | keeps {k1} |
| 9 | more than 900: 1 | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | kpis.9.name = "self_test_<run>_as171 cost check"; kpis.9.dimensions.0.now = 1 |
| 10 | change it to less than 900 | `PUT /api/v1/models/{own}/kpis/definitions/{k1}` `{"name": "self_test_<run>_as171 cost check", "kind": "count", "entity_type_code": "ApplicationComponent", "filter_attribute": "AnnualCost", "filter_op": "less-than", "filter_value": "900"}` | super-admin | 200 |  |
| 11 | less than 900: 1 | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | kpis.9.dimensions.0.now = 1 |
| 12 | change it to cost is empty | `PUT /api/v1/models/{own}/kpis/definitions/{k1}` `{"name": "self_test_<run>_as171 cost check", "kind": "count", "entity_type_code": "ApplicationComponent", "filter_attribute": "AnnualCost", "filter_op": "empty"}` | super-admin | 200 |  |
| 13 | cost is empty: 1 | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | kpis.9.dimensions.0.now = 1 |
| 14 | change it to cost is not empty | `PUT /api/v1/models/{own}/kpis/definitions/{k1}` `{"name": "self_test_<run>_as171 cost check", "kind": "count", "entity_type_code": "ApplicationComponent", "filter_attribute": "AnnualCost", "filter_op": "not-empty"}` | super-admin | 200 |  |
| 15 | cost is not empty: 2 | `GET /api/v1/models/{own}/kpis` | super-admin | 200 | kpis.9.dimensions.0.now = 2 |
| 16 | clean-up: stop keeping it | `POST /api/v1/models/{own}/kpis/definitions/{k1}/delete` | super-admin | 200 |  |
| 17 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as171 done"}` | super-admin | 200, 201, 409 |  |
| 18 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as171_model` | super-admin | 200, 204 |  |
| 19 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-172 Model › Views on known data: a view with no relationship types shows every relationship between its elements, and none to what it leaves out (positive)

The same known content, drawn over Application Component and Node with no relationship type chosen: the Serving and the Association between the applications are shown, the capability's Association is not (the capability is not in the view).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the New model dialog lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make a model from it, its metamodel only | `POST /api/v1/models` `{"kind": "project", "name": "self_test_<run>_as172_model", "source": "{root}", "copy": "metamodel", "icon": "building", "wait": true, "description": "made by an API scenario"}` | super-admin | 200, 201 | keeps {own} (recorded as the run's test data) |
| 3 | open it: the model page reads it | `GET /api/v1/models/{own}` | super-admin | 200 | holds "self_test_<run>_as172_model" |
| 4 | an application in Production | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as172 portal", "values": {"Lifecycle": "Production"}}` | super-admin | 200, 201 | keeps {a1} |
| 5 | a second application | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "ApplicationComponent", "name": "self_test_<run>_as172 ledger"}` | super-admin | 200, 201 | keeps {a2} |
| 6 | a node | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Node", "name": "self_test_<run>_as172 server"}` | super-admin | 200, 201 | keeps {n1} |
| 7 | a capability (not in the view) | `POST /api/v1/models/{own}/content/entities` `{"entity_type": "Capability", "name": "self_test_<run>_as172 claims"}` | super-admin | 200, 201 | keeps {c1} |
| 8 | the node serves the first application | `POST /api/v1/models/{own}/content/relationships` `{"relationship_type": "Serving", "source": "{n1}", "target": "{a1}"}` | super-admin | 200, 201 |  |
| 9 | the two applications are associated | `POST /api/v1/models/{own}/content/relationships` `{"relationship_type": "Association", "source": "{a1}", "target": "{a2}"}` | super-admin | 200, 201 |  |
| 10 | the capability is associated with the first application | `POST /api/v1/models/{own}/content/relationships` `{"relationship_type": "Association", "source": "{c1}", "target": "{a1}"}` | super-admin | 200, 201 |  |
| 11 | commit it (the known content) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as172 the known content"}` | super-admin | 200, 201 |  |
| 12 | both relationships between its elements | `POST /api/v1/models/{own}/views/render` `{"name": "self_test_<run>_as172 view", "element_types": ["ApplicationComponent", "Node"]}` | super-admin | 200 | holds ""relationship_type_code": "Serving""; holds ""relationship_type_code": "Association""; does not hold "self_test_<run>_as172 claims" |
| 13 | 3 elements: 2 applications and 1 node | `POST /api/v1/models/{own}/views/render` `{"name": "self_test_<run>_as172 view", "element_types": ["ApplicationComponent", "Node"]}` | super-admin | 200 | an item with code = "Node", count = 1 |
| 14 | clean-up: commit what is pending (none may be left before a delete) | `POST /api/v1/models/{own}/changes/commit` `{"message": "self_test_<run>_as172 done"}` | super-admin | 200, 201, 409 |  |
| 15 | clean-up: delete the model, its name typed to confirm | `DELETE /api/v1/models/{own}?confirm=self_test_<run>_as172_model` | super-admin | 200, 204 |  |
| 16 | clean-up: the model is gone | `GET /api/v1/models/{own}` | super-admin | 404 |  |

## AS-173 Reference library › ArchiMate books: ArchiMate books as a zip: folders kept, licensed, not for AI, found by their text, the same zip again changes nothing (positive)

A zip of two books in two folders (Specification, Guides) uploaded as ArchiMate books into a folder of the scenario's own: 2 added; each under its own sub-folder, tagged ArchiMate book and Licensed copy, its description saying NOT FOR AI USE; a word inside the specification finds it; the same zip again: 2 unchanged, none added.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | upload the ArchiMate books as a zip | `POST /api/v1/reference-library/collections/archimate` | super-admin | 200, 201 | holds "The ArchiMate books are in"; added = 2; collection = "archimate" |
| 2 | the specification is in its sub-folder | `GET /api/v1/reference-library?folder=self_test_%3Crun%3E_as173_library/Self-test%20data%20books/Specification` | architect | 200 | keeps {spec} |
| 3 | tagged ArchiMate book and Licensed copy, and kept from AI | `GET /api/v1/reference-library/{spec}` | architect | 200 | holds "ArchiMate book"; holds "Licensed copy"; holds "NOT FOR AI USE" |
| 4 | the guide is in its own | `GET /api/v1/reference-library?folder=self_test_%3Crun%3E_as173_library/Self-test%20data%20books/Guides` | architect | 200 | keeps {guide} |
| 5 | a word inside the specification finds it | `GET /api/v1/reference-library?q=kingfisherwren` | architect | 200 | holds "Self-test data specification" |
| 6 | the same zip again changes nothing | `POST /api/v1/reference-library/collections/archimate` | super-admin | 200, 201 | added = 0; unchanged = 2 |
| 7 | clean-up: remove spec | `DELETE /api/v1/reference-library/{spec}` | super-admin | 200, 204, 404 |  |
| 8 | clean-up: remove guide | `DELETE /api/v1/reference-library/{guide}` | super-admin | 200, 204, 404 |  |
| 9 | clean-up: remove its folders | `POST /api/v1/reference-library/folders` `{"path": "self_test_<run>_as173_library", "delete": true}` | super-admin | 200, 201, 404, 409 |  |
| 10 | clean-up: the library holds nothing of it | `GET /api/v1/reference-library` | super-admin | 200 | does not hold "self_test_<run>_as173_library" |

## AS-174 Reference library › TOGAF books: TOGAF books as a folder, the licence allowing AI: the folder's own name dropped, its sub-folders kept (positive)

A folder (Self-test data TOGAF, holding a notes file and a Part 1 sub-folder with a file) uploaded as TOGAF books with ai=true: 2 added; the notes at the scenario's folder (the chosen folder's own name is the collection's), the part under Part 1; tagged TOGAF book and Licensed copy, and not marked NOT FOR AI.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | upload the TOGAF books as a folder | `POST /api/v1/reference-library/collections/togaf` (uploads a folder: Self-test data TOGAF/Self-test data notes.md, Self-test data TOGAF/Part 1/Self-test data part one.md) | super-admin | 200, 201 | holds "The TOGAF books are in"; added = 2; collection = "togaf" |
| 2 | the notes are at the folder's top | `GET /api/v1/reference-library?folder=self_test_%3Crun%3E_as174_library` | architect | 200 | keeps {notes} |
| 3 | tagged TOGAF book and Licensed copy, not kept from AI | `GET /api/v1/reference-library/{notes}` | architect | 200 | holds "TOGAF book"; holds "Licensed copy"; does not hold "NOT FOR AI" |
| 4 | the part is under Part 1 | `GET /api/v1/reference-library?folder=self_test_%3Crun%3E_as174_library/Part%201` | architect | 200 | keeps {part} |
| 5 | clean-up: remove notes | `DELETE /api/v1/reference-library/{notes}` | super-admin | 200, 204, 404 |  |
| 6 | clean-up: remove part | `DELETE /api/v1/reference-library/{part}` | super-admin | 200, 204, 404 |  |
| 7 | clean-up: remove its folders | `POST /api/v1/reference-library/folders` `{"path": "self_test_<run>_as174_library", "delete": true}` | super-admin | 200, 201, 404, 409 |  |
| 8 | clean-up: the library holds nothing of it | `GET /api/v1/reference-library` | super-admin | 200 | does not hold "self_test_<run>_as174_library" |

## AS-175 Reference library › Other reference material: other material as a folder, with a tag of its own: not marked licensed (positive)

One file of a folder uploaded as other reference material tagged Regulation: 1 added, tagged Reference material and Regulation, neither Licensed copy nor NOT FOR AI.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | upload other material as a folder | `POST /api/v1/reference-library/collections/other` (uploads a folder: Self-test data other/Regulations/Self-test data notes.md) | super-admin | 200, 201 | added = 1; collection = "other" |
| 2 | it is in the folder, under Regulations | `GET /api/v1/reference-library?folder=self_test_%3Crun%3E_as175_library/Regulations` | architect | 200 | keeps {note} |
| 3 | it is tagged, and not licensed | `GET /api/v1/reference-library/{note}` | architect | 200 | holds "Reference material"; holds "Regulation"; does not hold "Licensed copy"; does not hold "NOT FOR AI" |
| 4 | clean-up: remove note | `DELETE /api/v1/reference-library/{note}` | super-admin | 200, 204, 404 |  |
| 5 | clean-up: remove its folders | `POST /api/v1/reference-library/folders` `{"path": "self_test_<run>_as175_library", "delete": true}` | super-admin | 200, 201, 404, 409 |  |
| 6 | clean-up: the library holds nothing of it | `GET /api/v1/reference-library` | super-admin | 200 | does not hold "self_test_<run>_as175_library" |

## AS-176 Reference library › collections: an Architect uploading, a collection nobody has, a zip or a folder that climbs out, a folder's paths missing: each refused, nothing stored (negative)

What can be abused (D1269): an Architect uploads books (only Super Admins); a collection that does not exist; a zip whose path climbs out of its folder; a folder whose path does (../); a folder's files sent without their paths. The library holds nothing of the scenario afterwards.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | an Architect uploads ArchiMate books | `POST /api/v1/reference-library/collections/archimate` | architect | 403 |  |
| 2 | a collection nobody has | `POST /api/v1/reference-library/collections/secrets` | super-admin | 400 | says "Upload to one of" |
| 3 | a zip whose path climbs out | `POST /api/v1/reference-library/collections/other` | super-admin | 400 | says "leaves its folder" |
| 4 | a folder whose path climbs out | `POST /api/v1/reference-library/collections/other` (uploads a folder: Top/../../Self-test data notes.md) | super-admin | 400 | says "leaves it" |
| 5 | a folder's files without their paths | `POST /api/v1/reference-library/collections/other` | super-admin | 400 | says "needs its path" |
| 6 | the library holds no folder of it | `GET /api/v1/reference-library` | super-admin | 200 | does not hold "self_test_<run>_as176_library" |
| 7 | clean-up: remove its folder, if one was made | `POST /api/v1/reference-library/folders` `{"path": "self_test_<run>_as176_library", "delete": true}` | super-admin | 200, 201, 404, 409 |  |

## AS-177 Project › Sprints: an Agile project's backlog, two sprints planned and reviewed: one item accepted, one back to the backlog and taken out (positive)

Sprints.jsx on an Agile project of its own (D858, D879): the backlog starts empty at the template's 14 days; two items added by title, the second given the higher priority and so listed first; the usual length set to 10 days and the backlog prioritised by risk; Sprint 1 planned with its goal, phases B and C, a named accepter and the first item, its dates moved, and reviewed with the demo and retrospective: the item accepted; Sprint 2 planned with the second item and reviewed with it not accepted: it goes back to the backlog, counted as returned once, and is taken out. Every change read back from the Sprints tab's own read.

Kept for the run's end: the project and its model (no delete in the API; removed with the run's test data).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the wizard lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make the project from the Agile template, with its target model | `POST /api/v1/projects` `{"name": "self_test_<run>_as177 agile", "purpose": "project", "template": "agile", "description": "made by an API scenario", "models": [{"how": "created", "start": "empty", "from": "{root}", "name": "self_test_<run>_as177 agile target", "role": "target", "home": true}], "members": [], "views": [], "items": []}` | super-admin | 200, 201, 202 | waits for done; keeps {ptask} |
| 3 | the projects list holds it | `GET /api/v1/projects?test_data=1` | super-admin | 200 | keeps {proj} (recorded as the run's test data) |
| 4 | its target model | `GET /api/v1/projects/{proj}` | super-admin | 200 | holds "self_test_<run>_as177 agile"; keeps {pmodel} (recorded as the run's test data) |
| 5 | the Sprints tab: no sprint, an empty backlog, the template's 14 days | `GET /api/v1/projects/{proj}/agile` | super-admin | 200 | holds ""backlog": []"; holds ""sprints": []"; sprint_days = 14; accepted = 0; priority_rule = "value" |
| 6 | add an item by its title | `POST /api/v1/projects/{proj}/agile/backlog` `{"title": "self_test_<run>_as177 capability map", "priority": 5}` | super-admin | 200, 201 | added.0.kind = "item"; added.0.status = "backlog"; keeps {i1} |
| 7 | add a second | `POST /api/v1/projects/{proj}/agile/backlog` `{"title": "self_test_<run>_as177 data flows", "priority": 3}` | super-admin | 200, 201 | keeps {i2} |
| 8 | give the second the higher priority | `PATCH /api/v1/projects/{proj}/agile/backlog/{i2}` `{"priority": 9}` | super-admin | 200, 201 | priority = 9 |
| 9 | the backlog lists it first | `GET /api/v1/projects/{proj}/agile` | super-admin | 200 | backlog.0.id = "{i2}"; backlog.1.id = "{i1}" |
| 10 | sprints usually 10 days | `PUT /api/v1/projects/{proj}/agile/sprint-length` `{"days": 10}` | super-admin | 200 |  |
| 11 | prioritised by risk | `PUT /api/v1/projects/{proj}/agile/priority-rule` `{"rule": "risk"}` | super-admin | 200 |  |
| 12 | both read back | `GET /api/v1/projects/{proj}/agile` | super-admin | 200 | sprint_days = 10; priority_rule = "risk" |
| 13 | plan Sprint 1: its goal, phases B and C, who accepts, the first item | `POST /api/v1/projects/{proj}/agile/sprints` `{"goal": "self_test_<run>_as177 the capability map agreed", "phases": ["B", "C"], "accepter": "self_test_<run>_as177 product owner", "items": ["{i1}"], "starts_on": "2030-01-07", "ends_on": "2030-01-16"}` | super-admin | 200, 201 | holds "Sprint 1 planned: 1 item(s), phases B, C"; seq = 1; status = "open"; phases = ["B", "C"]; accepter = "self_test_<run>_as177 product owner"; keeps {s1} |
| 14 | its own dates moved while it is open | `PATCH /api/v1/projects/{proj}/agile/sprints/{s1}` `{"starts_on": "2030-01-07", "ends_on": "2030-01-18"}` | super-admin | 200, 201 | ends_on = "2030-01-18" |
| 15 | the tab shows it open with the item, and the backlog without it | `GET /api/v1/projects/{proj}/agile` | super-admin | 200 | backlog.0.id = "{i2}"; an item with id = "{s1}", status = "open"; no item with id = "{i1}", status = "backlog" |
| 16 | review it: the demo, the item accepted, the retrospective | `POST /api/v1/projects/{proj}/agile/sprints/{s1}/review` `{"decisions": {"{i1}": {"accepted": true, "note": "agreed by the board"}}, "demo": "self_test_<run>_as177 map shown", "retrospective": "self_test_<run>_as177 smaller items next time", "note": "self_test_<run>_as177 done"}` | super-admin | 200, 201 | holds "1 accepted, 0 back to the backlog"; status = "reviewed"; demo_note = "self_test_<run>_as177 map shown"; retrospective = "self_test_<run>_as177 smaller items next time" |
| 17 | one accepted; the sprint reviewed with its decision | `GET /api/v1/projects/{proj}/agile` | super-admin | 200 | accepted = 1; an item with id = "{i1}", accepted = true, decision_note = "agreed by the board" |
| 18 | plan Sprint 2 with the second item | `POST /api/v1/projects/{proj}/agile/sprints` `{"goal": "self_test_<run>_as177 the data flows drawn", "phases": ["C"], "accepter": "self_test_<run>_as177 product owner", "items": ["{i2}"], "starts_on": "2030-01-21", "ends_on": "2030-01-30"}` | super-admin | 200, 201 | seq = 2; keeps {s2} |
| 19 | review it: the item not accepted | `POST /api/v1/projects/{proj}/agile/sprints/{s2}/review` `{"decisions": {"{i2}": false}, "note": "self_test_<run>_as177 not finished"}` | super-admin | 200, 201 | holds "0 accepted, 1 back to the backlog" |
| 20 | it is back in the backlog, returned once | `GET /api/v1/projects/{proj}/agile` | super-admin | 200 | backlog.0.id = "{i2}"; backlog.0.returned = 1; backlog.0.status = "backlog"; accepted = 1 |
| 21 | take it out of the backlog | `DELETE /api/v1/projects/{proj}/agile/backlog/{i2}` | super-admin | 200, 204 |  |
| 22 | the backlog is empty; both sprints are kept, reviewed | `GET /api/v1/projects/{proj}/agile` | super-admin | 200 | holds ""backlog": []"; an item with id = "{s2}", status = "reviewed" |

## AS-178 Project › Sprints: a backlog and sprints sent wrong, out of turn or by someone not on the project: each refused in words, nothing changed (negative)

Sprints.jsx's calls sent wrong on an Agile project of its own: nothing to add, a requirement or a deliverable that is not there, an item that is not there, a sprint length of 0 days or in words, an unknown way to prioritise; a sprint with no goal, no phases, no accepter, no items, ending before it starts or picking an item not in the backlog; a second sprint while one is open; an item taken out while a sprint has it; a review that decides nothing, a second review, and dates moved after it; and someone with no role on the project planning a sprint. Read back at the end: one sprint, reviewed, one item accepted.

Kept for the run's end: the project and its model (no delete in the API; removed with the run's test data).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the wizard lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make the project from the Agile template, with its target model | `POST /api/v1/projects` `{"name": "self_test_<run>_as178 agile", "purpose": "project", "template": "agile", "description": "made by an API scenario", "models": [{"how": "created", "start": "empty", "from": "{root}", "name": "self_test_<run>_as178 agile target", "role": "target", "home": true}], "members": [], "views": [], "items": []}` | super-admin | 200, 201, 202 | waits for done; keeps {ptask} |
| 3 | the projects list holds it | `GET /api/v1/projects?test_data=1` | super-admin | 200 | keeps {proj} (recorded as the run's test data) |
| 4 | its target model | `GET /api/v1/projects/{proj}` | super-admin | 200 | holds "self_test_<run>_as178 agile"; keeps {pmodel} (recorded as the run's test data) |
| 5 | nothing to add | `POST /api/v1/projects/{proj}/agile/backlog` `{}` | super-admin | 400 | says "Choose what to add" |
| 6 | a requirement that is not in the project's models | `POST /api/v1/projects/{proj}/agile/backlog` `{"entities": ["00000000-0000-0000-0000-000000000000"]}` | super-admin | 400 | says "is not a requirement, epic or feature" |
| 7 | a deliverable that is not there | `POST /api/v1/projects/{proj}/agile/backlog` `{"item": 999999999}` | super-admin | 404 | says "No such deliverable" |
| 8 | the priority of an item that is not there | `PATCH /api/v1/projects/{proj}/agile/backlog/00000000-0000-0000-0000-000000000000` `{"priority": 1}` | super-admin | 404 | says "No such backlog item" |
| 9 | a sprint of 0 days | `PUT /api/v1/projects/{proj}/agile/sprint-length` `{"days": 0}` | super-admin | 400 | says "A sprint is 1 to 90 days long" |
| 10 | a sprint length in words | `PUT /api/v1/projects/{proj}/agile/sprint-length` `{"days": "two weeks"}` | super-admin | 400 | says "a whole number of days" |
| 11 | an unknown way to prioritise | `PUT /api/v1/projects/{proj}/agile/priority-rule` `{"rule": "loudest"}` | super-admin | 400 | says "Prioritise by one of" |
| 12 | add the one item | `POST /api/v1/projects/{proj}/agile/backlog` `{"title": "self_test_<run>_as178 the only item"}` | super-admin | 200, 201 | keeps {i1} |
| 13 | a sprint with no goal | `POST /api/v1/projects/{proj}/agile/sprints` `{"goal": "", "phases": ["B"], "accepter": "self_test_<run>_as178 product owner", "items": ["{i1}"], "starts_on": "2030-02-04", "ends_on": "2030-02-13"}` | super-admin | 400 | says "Give the sprint its goal" |
| 14 | a sprint with no ADM phases | `POST /api/v1/projects/{proj}/agile/sprints` `{"goal": "self_test_<run>_as178 goal", "phases": [], "accepter": "self_test_<run>_as178 product owner", "items": ["{i1}"], "starts_on": "2030-02-04", "ends_on": "2030-02-13"}` | super-admin | 400 | says "Agree the ADM phases" |
| 15 | a sprint nobody accepts | `POST /api/v1/projects/{proj}/agile/sprints` `{"goal": "self_test_<run>_as178 goal", "phases": ["B"], "accepter": "", "items": ["{i1}"], "starts_on": "2030-02-04", "ends_on": "2030-02-13"}` | super-admin | 400 | says "Name who accepts" |
| 16 | a sprint with no items | `POST /api/v1/projects/{proj}/agile/sprints` `{"goal": "self_test_<run>_as178 goal", "phases": ["B"], "accepter": "self_test_<run>_as178 product owner", "items": [], "starts_on": "2030-02-04", "ends_on": "2030-02-13"}` | super-admin | 400 | says "Pick at least one backlog item" |
| 17 | a sprint that ends before it starts | `POST /api/v1/projects/{proj}/agile/sprints` `{"goal": "self_test_<run>_as178 goal", "phases": ["B"], "accepter": "self_test_<run>_as178 product owner", "items": ["{i1}"], "starts_on": "2030-02-04", "ends_on": "2030-02-01"}` | super-admin | 400 | says "ends on or after the day it starts" |
| 18 | a sprint picking an item not in the backlog | `POST /api/v1/projects/{proj}/agile/sprints` `{"goal": "self_test_<run>_as178 goal", "phases": ["B"], "accepter": "self_test_<run>_as178 product owner", "items": ["00000000-0000-0000-0000-000000000000"], "starts_on": "2030-02-04", "ends_on": "2030-02-13"}` | super-admin | 400 | says "not waiting in the backlog" |
| 19 | someone with no role on the project plans a sprint | `POST /api/v1/projects/{proj}/agile/sprints` `{"goal": "self_test_<run>_as178 goal", "phases": ["B"], "accepter": "self_test_<run>_as178 product owner", "items": ["{i1}"], "starts_on": "2030-02-04", "ends_on": "2030-02-13"}` | no-role | refused (401, 403, 404) |  |
| 20 | nothing was planned: no sprint | `GET /api/v1/projects/{proj}/agile` | super-admin | 200 | holds ""sprints": []"; backlog.0.id = "{i1}" |
| 21 | plan the sprint properly | `POST /api/v1/projects/{proj}/agile/sprints` `{"goal": "self_test_<run>_as178 goal", "phases": ["B"], "accepter": "self_test_<run>_as178 product owner", "items": ["{i1}"], "starts_on": "2030-02-04", "ends_on": "2030-02-13"}` | super-admin | 200, 201 | seq = 1; keeps {s1} |
| 22 | a second sprint while it is open | `POST /api/v1/projects/{proj}/agile/sprints` `{"goal": "self_test_<run>_as178 goal", "phases": ["B"], "accepter": "self_test_<run>_as178 product owner", "items": [], "starts_on": "2030-02-04", "ends_on": "2030-02-13"}` | super-admin | 409 | says "A sprint is still open" |
| 23 | take its item out of the backlog while the sprint has it | `DELETE /api/v1/projects/{proj}/agile/backlog/{i1}` | super-admin | 404 | says "an item in a sprint stays until the review" |
| 24 | a review that decides nothing | `POST /api/v1/projects/{proj}/agile/sprints/{s1}/review` `{"decisions": {}}` | super-admin | 400 | says "Decide every item of the sprint" |
| 25 | the review | `POST /api/v1/projects/{proj}/agile/sprints/{s1}/review` `{"decisions": {"{i1}": true}}` | super-admin | 200, 201 | status = "reviewed" |
| 26 | a second review | `POST /api/v1/projects/{proj}/agile/sprints/{s1}/review` `{"decisions": {"{i1}": false}}` | super-admin | 409 | says "was reviewed already" |
| 27 | its dates moved after the review | `PATCH /api/v1/projects/{proj}/agile/sprints/{s1}` `{"ends_on": "2030-03-01"}` | super-admin | 409 | says "A reviewed sprint keeps its dates" |
| 28 | read back: one sprint, reviewed, its item accepted; nothing else changed | `GET /api/v1/projects/{proj}/agile` | super-admin | 200 | holds ""backlog": []"; accepted = 1; sprints.0.id = "{s1}"; sprints.0.status = "reviewed"; sprints.0.ends_on = "2030-02-13"; sprint_days = 14; priority_rule = "value" |

## AS-179 Project › Scenario planning: a study made with the AI through MCP, part by part, previewed and confirmed: worked out, finished, shown on the tab, a signpost marked (positive)

The scenario planning wizard as the person's AI runs it over MCP (mcp_scenario_planning.py, D857), in a project of its own: the templates read; version 1 started on the single-uncertainty template; the driving force, the uncertainty, two futures, a signpost, two players and their price war, two options and their four scores saved, each previewed and then confirmed; the working read (nothing still needed; Buy the most robust; each player's dominant option); finished with Buy recommended; the Scenario planning tab's read shows version 1 finished with every part and its working, and the signpost due; the signpost marked seen, and the tab shows the mark.

Kept for the run's end: the project and its model (no delete in the API; removed with the run's test data).

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | the wizard lists the root metamodels: the ArchiMate 4 one | `GET /api/v1/models` | super-admin | 200 | keeps {root} |
| 2 | make the project | `POST /api/v1/projects` `{"name": "self_test_<run>_as179 planning", "purpose": "strategy", "description": "made by an API scenario", "models": [{"how": "created", "start": "empty", "from": "{root}", "name": "self_test_<run>_as179 planning model", "role": "current", "home": true}], "members": [], "views": [], "items": []}` | super-admin | 200, 201, 202 | waits for done; keeps {ptask} |
| 3 | the projects list holds it | `GET /api/v1/projects?test_data=1` | super-admin | 200 | keeps {proj} (recorded as the run's test data) |
| 4 | its model | `GET /api/v1/projects/{proj}` | super-admin | 200 | keeps {pmodel} (recorded as the run's test data) |
| 5 | the templates | `MCP sp_templates` `{}` | super-admin | 200 | holds "single"; holds "One uncertainty, low to high" |
| 6 | the tab before: no study yet | `GET /api/v1/projects/{proj}/scenario-planning` | super-admin | 200 | holds ""latest": null"; holds ""draft": null"; holds ""versions": []" |
| 7 | start version 1 (previewed, then confirmed) | `MCP sp_start` (previewed, then confirmed) `{"project": "{proj}", "question": "self_test_<run>_as179 where should the claims platform run?", "template": "single"}` | super-admin | 200 | version = 1; status = "draft" |
| 8 | save the forces (previewed, then confirmed) | `MCP sp_save` (previewed, then confirmed) `{"project": "{proj}", "part": "forces", "items": [{"name": "Cloud prices", "kind": "economic", "impact": 4, "uncertainty": 5, "note": "Self-test"}]}` | super-admin | 200 | saved = "forces"; count = 1 |
| 9 | save the uncertainties (previewed, then confirmed) | `MCP sp_save` (previewed, then confirmed) `{"project": "{proj}", "part": "uncertainties", "items": [{"name": "Cloud prices", "low": "Prices fall", "high": "Prices rise", "force": "Cloud prices"}]}` | super-admin | 200 | saved = "uncertainties"; count = 1 |
| 10 | save the futures (previewed, then confirmed) | `MCP sp_save` (previewed, then confirmed) `{"project": "{proj}", "part": "futures", "items": [{"name": "Cheap cloud", "story": "Prices fall by a third.", "true": ["Three providers compete"], "when": "2028", "positions": {"Cloud prices": "low"}}, {"name": "Dear cloud", "story": "Prices rise by a quarter.", "true": ["One provider leads"], "when": "2028", "positions": {"Cloud prices": "high"}}]}` | super-admin | 200 | saved = "futures"; count = 2 |
| 11 | save the signposts (previewed, then confirmed) | `MCP sp_save` (previewed, then confirmed) `{"project": "{proj}", "part": "signposts", "items": [{"future": "Cheap cloud", "sign": "A provider cuts its prices by a fifth", "watch": "The providers' price lists", "level": "20%"}]}` | super-admin | 200 | saved = "signposts"; count = 1 |
| 12 | save the players (previewed, then confirmed) | `MCP sp_save` (previewed, then confirmed) `{"project": "{proj}", "part": "players", "items": [{"name": "Us", "kind": "organisation", "goals": "Low running cost"}, {"name": "Rival", "kind": "competitor", "goals": "Market share"}]}` | super-admin | 200 | saved = "players"; count = 2 |
| 13 | save the games (previewed, then confirmed) | `MCP sp_save` (previewed, then confirmed) `{"project": "{proj}", "part": "games", "items": [{"name": "Price war", "kind": "simultaneous", "players": ["Us", "Rival"], "options": {"Us": ["Hold", "Cut"], "Rival": ["Hold", "Cut"]}, "payoffs": [{"options": {"Us": "Hold", "Rival": "Hold"}, "values": {"Us": 3, "Rival": 3}}, {"options": {"Us": "Hold", "Rival": "Cut"}, "values": {"Us": 0, "Rival": 5}}, {"options": {"Us": "Cut", "Rival": "Hold"}, "values": {"Us": 5, "Rival": 0}}, {"options": {"Us": "Cut", "Rival": "Cut"}, "values": {"Us": 1, "Rival": 1}}]}]}` | super-admin | 200 | saved = "games"; count = 1 |
| 14 | save the options (previewed, then confirmed) | `MCP sp_save` (previewed, then confirmed) `{"project": "{proj}", "part": "options", "items": [{"name": "Build", "description": "Run it ourselves"}, {"name": "Buy", "description": "A hosted service"}]}` | super-admin | 200 | saved = "options"; count = 2 |
| 15 | save the scores (previewed, then confirmed) | `MCP sp_save` (previewed, then confirmed) `{"project": "{proj}", "part": "scores", "items": [{"option": "Build", "future": "Cheap cloud", "value": 2, "why": "Our own hardware costs the same"}, {"option": "Build", "future": "Dear cloud", "value": 4, "why": "Our own hardware is cheaper then"}, {"option": "Buy", "future": "Cheap cloud", "value": 3, "why": "Cheaper"}, {"option": "Buy", "future": "Dear cloud", "value": 3, "why": "The contract fixes the price"}]}` | super-admin | 200 | saved = "scores"; count = 4 |
| 16 | the working: nothing still needed | `MCP sp_work_out` `{"project": "{proj}"}` | super-admin | 200 | holds "Most robust: Buy (its worst case, 3, is the best of the options' worst cases)."; holds "Us does best with Cut whatever the others do (a dominant option)."; status = "draft"; still_needed = [] |
| 17 | finish it, Buy recommended (previewed, then confirmed) | `MCP sp_finish` (previewed, then confirmed) `{"project": "{proj}", "recommendation": "Buy: its worst case is the best of the options' worst cases.", "recommended": "Buy"}` | super-admin | 200 | version = 1; status = "done" |
| 18 | the tab: version 1 finished with every part, its working and the signpost due | `GET /api/v1/projects/{proj}/scenario-planning` | super-admin | 200 | holds "self_test_<run>_as179 where should the claims platform run?"; holds "Cheap cloud"; holds "Dear cloud"; holds "A provider cuts its prices by a fifth"; holds "Price war"; holds "Most robust: Buy (its worst case, 3, is the best of the options' worst cases)."; holds "Us does best with Cut whatever the others do (a dominant option)."; latest.version = 1; latest.status = "done"; latest.recommended = "Buy"; latest.template = "single"; signposts_due = 1; draft = null |
| 19 | version 1 read on its own | `GET /api/v1/projects/{proj}/scenario-planning/1` | super-admin | 200 | version = 1; status = "done"; signposts.0.ref = "SP-1" |
| 20 | mark the signpost seen (previewed, then confirmed) | `MCP sp_mark_signposts` (previewed, then confirmed) `{"project": "{proj}", "marks": [{"signpost": "SP-1", "seen": true, "note": "self_test_<run>_as179 prices cut"}]}` | super-admin | 200 | marked = 1; seen = ["SP-1"] |
| 21 | the tab shows the mark, and nothing is due | `GET /api/v1/projects/{proj}/scenario-planning` | super-admin | 200 | holds "self_test_<run>_as179 prices cut"; signposts_due = 0 |

## AS-180 Project › Scenario planning: a study sent wrong, out of turn or by someone who may not: each refused in words, nothing saved, the draft thrown away (negative)

The MCP tools sent wrong in the run's project (it holds the run's finished study, sp_study.py): a part saved and a study finished with no draft open; a signpost that is not one marked; a study with no question or an unknown template; then a draft started, and a second one refused while it is open; a part that is not one; a future placed on an uncertainty not saved; a signpost for a future not saved; a score for an option not saved; finishing while the template still needs its parts; and the Stakeholder starting one. The tab still shows the run's finished study, untouched; the draft is thrown away in the clean-up.

| # | Step | Call | As | Passes on | Checks |
|---|---|---|---|---|---|
| 1 | save a part with no draft open | `MCP sp_save` (previewed, then confirmed) `{"project": "{project}", "part": "forces", "items": []}` | super-admin | 400 | says "No draft study is open" |
| 2 | finish with no draft open | `MCP sp_finish` (previewed, then confirmed) `{"project": "{project}", "recommendation": "x"}` | super-admin | 400 | says "No draft study is open" |
| 3 | mark a signpost that is not one | `MCP sp_mark_signposts` (previewed, then confirmed) `{"project": "{project}", "marks": [{"signpost": "SP-99", "seen": true}]}` | super-admin | 400 | says "is not one of the signposts" |
| 4 | mark one with seen in words | `MCP sp_mark_signposts` (previewed, then confirmed) `{"project": "{project}", "marks": [{"signpost": "SP-1", "seen": "yes"}]}` | super-admin | 400 | says "seen is true or false" |
| 5 | a study with no question | `MCP sp_start` `{"project": "{project}", "question": "", "template": "single"}` | super-admin | 400 | says "Say what question the study answers" |
| 6 | an unknown template | `MCP sp_start` `{"project": "{project}", "question": "self_test_<run>_as180 q", "template": "crystal-ball"}` | super-admin | 400 | says "A template is one of" |
| 7 | the Stakeholder starts one (they may only read the project) | `MCP sp_start` `{"project": "{project}", "question": "self_test_<run>_as180 never", "template": "single"}` | report-viewer | 400 |  |
| 8 | start a draft (previewed, then confirmed) | `MCP sp_start` (previewed, then confirmed) `{"project": "{project}", "question": "self_test_<run>_as180 q", "template": "single"}` | super-admin | 200 | status = "draft" |
| 9 | a second draft while it is open | `MCP sp_start` `{"project": "{project}", "question": "self_test_<run>_as180 again", "template": "single"}` | super-admin | 400 | says "A draft study is open" |
| 10 | a part that is not one | `MCP sp_save` `{"project": "{project}", "part": "omens", "items": []}` | super-admin | 400 | says "A part is one of" |
| 11 | a future on an uncertainty not saved | `MCP sp_save` `{"project": "{project}", "part": "futures", "items": [{"name": "Somewhere", "positions": {"Weather": "low"}}]}` | super-admin | 400 | says "which is not one of the uncertainties saved" |
| 12 | a signpost for a future not saved | `MCP sp_save` `{"project": "{project}", "part": "signposts", "items": [{"future": "Nowhere", "sign": "x"}]}` | super-admin | 400 | says "belongs to one of the futures saved" |
| 13 | a score for an option not saved | `MCP sp_save` `{"project": "{project}", "part": "scores", "items": [{"option": "Nothing", "future": "Nowhere", "value": 1}]}` | super-admin | 400 | says "is for one of the options saved" |
| 14 | a force of an unknown kind | `MCP sp_save` `{"project": "{project}", "part": "forces", "items": [{"name": "x", "kind": "magic", "impact": 3, "uncertainty": 3}]}` | super-admin | 400 | says "A force's kind is one of" |
| 15 | finish while the template still needs its parts | `MCP sp_finish` (previewed, then confirmed) `{"project": "{project}", "recommendation": "x"}` | super-admin | 400 | says "The study still needs" |
| 16 | the tab: the run's study still shown, the draft holding nothing | `GET /api/v1/projects/{project}/scenario-planning` | super-admin | 200 | does not hold "self_test_<run>_as180 never"; latest.question = "Self-test: where should the claims platform run?"; latest.status = "done"; draft.question = "self_test_<run>_as180 q"; draft.forces = []; draft.futures = [] |
| 17 | clean-up: throw the draft away (previewed, then confirmed) | `MCP sp_discard` (previewed, then confirmed) `{"project": "{project}"}` | super-admin | 200, 400 |  |
| 18 | clean-up: no draft is left | `GET /api/v1/projects/{project}/scenario-planning` | super-admin | 200 | draft = null |
