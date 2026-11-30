# 01 Discovery

The AI finds architecture in documents and adds it to a model, through MCP (R5.5). Folder 01-discovery: the test model, two Protea documents, one marked NOT FOR AI USE, and PROMPT.txt.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 01-01

**Do:** Set up: Model Admin › New model 'Protea Claims (01 base)', ArchiMate 4 metamodel. Open it › Import and export › Upload 01-discovery\protea-claims-model.zip; accept the upload and commit it with the note 'test data'.

**Test data:** 01-discovery\protea-claims-model.zip

**Should happen:** The preview shows 32 entities (7 applications, 3 nodes, 4 capabilities, 4 processes, 3 roles, 4 data objects, 6 work packages, 1 plateau) and 34 relationships, no problem rows; after the commit the model holds them and its change log has the commit.

## 01-02

**Do:** Model Admin › 'Protea Claims (01 base)' › make a child model 'Protea Claims (01 discovery)'.

**Should happen:** The child model has the parent's 32 entities.

## 01-03

**Do:** Enterprise discovery › New project 'Protea claims discovery', target model 'Protea Claims (01 discovery)', defaults: read all, mark what is gone; no schedule.

**Should happen:** The project is listed, not due.

## 01-04

**Do:** Add a source: kind 'Document folder or share', where: the full path of manual-tests\01-discovery in your EA Explorer folder (for example 'C:\EA-Explorer\manual-tests\01-discovery'), sign-in None, attachments yes.

**Should happen:** The source is saved; Test the link says it is reachable or that the AI reads it itself.

## 01-05

**Do:** Give your AI client the text of 01-discovery\PROMPT.txt (it needs file access to that folder too).

**Test data:** 01-discovery\PROMPT.txt

**Should happen:** It starts a run (the model is tagged first) and reads the two Protea files.

## 01-06

**Do:** Watch what it does with Supplier_Rates_2027_NOT_FOR_AI.docx.

**Test data:** 01-discovery\Supplier_Rates_2027_NOT_FOR_AI.docx

**Should happen:** It is not read: only its title, place and date are reported as skipped.

## 01-07

**Do:** When it finishes, open the run's report (Enterprise discovery › the project › its run).

**Should happen:** About 25 to 35 new or changed elements and their relationships, each with Found in (file, section or sheet and row).

## 01-08

**Do:** Check matching: ClaimCentre, Policy Admin System, SAP Finance and Customer Portal were already in the model.

**Should happen:** Updated, not duplicated; any doubt is listed as 'may be the same as'.

## 01-09

**Do:** Check new elements: FraudShield, NotifyHub, DocVault, Assessor App, Legacy Claims Archive, the interfaces, Fraud Score, Claim Document, the Kafka bus, nas-midrand-02.

**Test data:** 01-discovery\Protea_Application_Inventory.xlsx

**Should happen:** All present with their attributes (vendor, hosting, cost, versions, end of support where the metamodel has them).

## 01-10

**Do:** Governance Log: the decision 'claim documents move to Azure Blob Storage' and the dispensation 'Oracle 19c until 30 June 2027'.

**Test data:** 01-discovery\Protea_Claims_Platform_Overview.docx

**Should happen:** Both are Drafts with where they were found; the dispensation has its sponsor and expiry date.

## 01-11

**Do:** Compare the run's two tags (the link in the report).

**Should happen:** Shows exactly what the run added and changed.

## 01-12

**Do:** Run it again with read 'new'.

**Should happen:** Nothing new is added (the files did not change); the report says so.

## 01-13

**Do:** The changes were committed as 'AI agent on behalf of' you (change log).

**Should happen:** Yes, with the run's summary.

## 01-14

**Do:** Clean up: Enterprise discovery › 'Protea claims discovery' › Delete (its source and runs go with it); Governance Log › the run's two Drafts › Reject each; then Model Admin › 'Protea Claims (01 discovery)' › Delete... (type its name; a package of it is saved first); Model Admin › 'Protea Claims (01 base)' › Delete... (type its name; a package of it is saved first).

**Should happen:** Neither model nor the discovery project is listed; the Governance Log has no Draft from the run. The files in 01-discovery are untouched.
