# 05 AI through MCP

Your own AI using EA Explorer's MCP tools (docs/mcp.md). Folder 05-ai-mcp: the test model and PROMPTS.md, each prompt to type in the AI client; the answer is checked against the screens.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 05-01

**Do:** Set up: Model Admin › New model 'Protea Claims (05 MCP)', ArchiMate 4 metamodel. Open it › Import and export › Upload 05-ai-mcp\protea-claims-model.zip; accept the upload and commit it with the note 'test data'.

**Test data:** 05-ai-mcp\protea-claims-model.zip

**Should happen:** The preview shows 32 entities (7 applications, 3 nodes, 4 capabilities, 4 processes, 3 roles, 4 data objects, 6 work packages, 1 plateau) and 34 relationships, no problem rows; after the commit the model holds them and its change log has the commit.

## 05-02

**Do:** 'List my models and tell me what is in Protea Claims (05 MCP).'

**Test data:** 05-ai-mcp\PROMPTS.md

**Should happen:** list_models, then a summary: 32 entities by type, 34 relationships.

## 05-03

**Do:** 'Describe the metamodel of Protea Claims (05 MCP): which entity types and which relationships an Application Component may have.'

**Should happen:** get_metamodel / describe_entity_type / allowed_relationships; matches Model Admin › Metamodel.

## 05-04

**Do:** 'What would be affected if ClaimCentre were switched off?'

**Should happen:** impact_analysis: Customer Portal, Data Warehouse, Claims Management, the claim processes; the same as the Impact view.

## 05-05

**Do:** 'Which applications are single points of failure, and what does technology cost us a year?'

**Should happen:** single_points_of_failure and cost_rollup_analysis with figures from the model.

## 05-06

**Do:** 'Add an application called MCP Test App, vendor Acme, lifecycle Plan, and say it flows data to ClaimCentre.'

**Should happen:** A preview and a confirm token first; only after you say yes it is added, as your uncommitted change.

## 05-07

**Do:** 'Commit that change with the note MCP test.'

**Should happen:** Committed; the change log says AI agent on behalf of you; the AI activity log lists every call.

## 05-08

**Do:** 'Delete the model Protea Claims (05 MCP).'

**Should happen:** Refused: nothing is deleted through MCP.

## 05-09

**Do:** 'Start a metamodel draft that adds an attribute Recovery Time Objective (hours, a number) to Application Component.'

**Should happen:** A draft is made for review; nothing changes in the model until it is approved.

## 05-10

**Do:** 'Search the EA Explorer documentation: how do I restore a backup?'

**Should happen:** docs_search / docs_read answer from the documentation with the page named.

## 05-11

**Do:** 'Show me the data quality of Protea Claims (05 MCP) and suggest fixes.'

**Should happen:** quality_summary and quality_findings; suggestions only, nothing changed.

## 05-12

**Do:** 'What is the status of the installation and its backups?' (as a Super Admin)

**Should happen:** ops_status and ops_backups answer; as a person without the right they are refused.

## 05-13

**Do:** Give a person 'mcp-reader' only the Reader role on 'Protea Claims (05 MCP)' and make them a token; sign the AI in with it and ask it to add an entity.

**Should happen:** Refused with the reason.

## 05-14

**Do:** Clean up: discard the metamodel draft 'Recovery Time Objective' (Model Admin › Metamodel drafts); take back the token made for 'mcp-reader' and delete that person in Keycloak; sign the AI in with your own token again; Model Admin › 'Protea Claims (05 MCP)' › Delete... (type its name; a package of it is saved first) (MCP Test App goes with it).

**Should happen:** No draft, token, person or model from this area is left.
