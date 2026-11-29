# 05 AI through MCP

Your own AI using EA Explorer's MCP tools (docs/mcp.md). Each prompt below is typed in the AI client; the answer is checked against the screens.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 05-01

**Do:** 'List my models and tell me what is in Protea Claims (test).'

**Should happen:** list_models, then a summary: 32 entities by type, 34 relationships.

## 05-02

**Do:** 'Describe the metamodel of Protea Claims (test): which entity types and which relationships an Application Component may have.'

**Should happen:** get_metamodel / describe_entity_type / allowed_relationships; matches Model Admin › Metamodel.

## 05-03

**Do:** 'What would be affected if ClaimCentre were switched off?'

**Should happen:** impact_analysis: Customer Portal, Data Warehouse, Claims Management, the claim processes; the same as the Impact view.

## 05-04

**Do:** 'Which applications are single points of failure, and what does technology cost us a year?'

**Should happen:** single_points_of_failure and cost_rollup_analysis with figures from the model.

## 05-05

**Do:** 'Add an application called MCP Test App, vendor Acme, lifecycle Plan, and say it flows data to ClaimCentre.'

**Should happen:** A preview and a confirm token first; only after you say yes it is added, as your uncommitted change.

## 05-06

**Do:** 'Commit that change with the note MCP test.'

**Should happen:** Committed; the change log says AI agent on behalf of you; the AI activity log lists every call.

## 05-07

**Do:** 'Delete the model Protea Claims (test).'

**Should happen:** Refused: nothing is deleted through MCP.

## 05-08

**Do:** 'Start a metamodel draft that adds an attribute Recovery Time Objective (hours, a number) to Application Component.'

**Should happen:** A draft is made for review; nothing changes in the model until it is approved.

## 05-09

**Do:** 'Search the EA Explorer documentation: how do I restore a backup?'

**Should happen:** docs_search / docs_read answer from the documentation with the page named.

## 05-10

**Do:** 'Show me the data quality of Protea Claims (test) and suggest fixes.'

**Should happen:** quality_summary and quality_findings; suggestions only, nothing changed.

## 05-11

**Do:** 'What is the status of the installation and its backups?' (as a Super Admin)

**Should happen:** ops_status and ops_backups answer; as a person without the right they are refused.

## 05-12

**Do:** Sign the AI in with a token of a person who may only read the model, then ask it to add an entity.

**Should happen:** Refused with the reason.
