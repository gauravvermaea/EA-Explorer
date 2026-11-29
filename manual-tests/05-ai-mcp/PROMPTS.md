# 05 AI through MCP: the prompts

Type each in your AI client connected to EA Explorer (docs/mcp.md). What should happen is in manual-tests.xlsx, sheet 05. First load the test model (05-01, protea-claims-model.zip in this folder); at the end clean up (05-14).

## 05-02

'List my models and tell me what is in Protea Claims (05 MCP).'

Expected: list_models, then a summary: 32 entities by type, 34 relationships.

## 05-03

'Describe the metamodel of Protea Claims (05 MCP): which entity types and which relationships an Application Component may have.'

Expected: get_metamodel / describe_entity_type / allowed_relationships; matches Model Admin › Metamodel.

## 05-04

'What would be affected if ClaimCentre were switched off?'

Expected: impact_analysis: Customer Portal, Data Warehouse, Claims Management, the claim processes; the same as the Impact view.

## 05-05

'Which applications are single points of failure, and what does technology cost us a year?'

Expected: single_points_of_failure and cost_rollup_analysis with figures from the model.

## 05-06

'Add an application called MCP Test App, vendor Acme, lifecycle Plan, and say it flows data to ClaimCentre.'

Expected: A preview and a confirm token first; only after you say yes it is added, as your uncommitted change.

## 05-07

'Commit that change with the note MCP test.'

Expected: Committed; the change log says AI agent on behalf of you; the AI activity log lists every call.

## 05-08

'Delete the model Protea Claims (05 MCP).'

Expected: Refused: nothing is deleted through MCP.

## 05-09

'Start a metamodel draft that adds an attribute Recovery Time Objective (hours, a number) to Application Component.'

Expected: A draft is made for review; nothing changes in the model until it is approved.

## 05-10

'Search the EA Explorer documentation: how do I restore a backup?'

Expected: docs_search / docs_read answer from the documentation with the page named.

## 05-11

'Show me the data quality of Protea Claims (05 MCP) and suggest fixes.'

Expected: quality_summary and quality_findings; suggestions only, nothing changed.

## 05-12

'What is the status of the installation and its backups?' (as a Super Admin)

Expected: ops_status and ops_backups answer; as a person without the right they are refused.

## 05-13

Give a person 'mcp-reader' only the Reader role on 'Protea Claims (05 MCP)' and make them a token; sign the AI in with it and ask it to add an entity.

Expected: Refused with the reason.
