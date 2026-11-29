# 00 Setup

Load the test model and project every other sheet uses. Do this first, once.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 00-01

**Do:** Start EA Explorer from a clean restart and sign in as the Super Admin.

**Should happen:** The home page opens; the heartbeat is green.

## 00-02

**Do:** Model Admin › New model: name it 'Protea Claims (test)', ArchiMate 4 metamodel.

**Should happen:** The model is made and empty.

## 00-03

**Do:** Open the model › Import and export › Upload: the CSV set data\protea-claims-model.zip.

**Test data:** data\protea-claims-model.zip

**Should happen:** A preview: 32 entities (7 applications, 3 nodes, 4 capabilities, 4 processes, 3 roles, 4 data objects, 6 work packages, 1 plateau) and 34 relationships; no problem rows.

## 00-04

**Do:** Accept the upload and commit it with the note 'test data'.

**Should happen:** The model shows 32 entities and 34 relationships; the change log has the commit.

## 00-05

**Do:** Projects › New project from a template (any EA project template): 'Protea claims modernisation (test)'; add the model 'Protea Claims (test)'.

**Should happen:** The project opens with the model in it.

## 00-06

**Do:** Connect your AI client to EA Explorer over MCP (docs/mcp.md: Claude Desktop or Claude Code, http://localhost/mcp, the development token from eax logins).

**Should happen:** The client lists the eaexplorer tools; asking 'list my models' shows Protea Claims (test).
