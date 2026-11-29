# 01 Discovery

The AI finds architecture in documents and adds it to a model, through MCP (R5.5). Folder: 01-discovery.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 01-01

**Do:** Model Admin › the model 'Protea Claims (test)' › make a child model 'Protea Claims (discovery)'.

**Should happen:** The child model has the parent's 32 entities.

## 01-02

**Do:** Enterprise discovery › New project 'Protea claims discovery', target model 'Protea Claims (discovery)', defaults: read all, mark what is gone; no schedule.

**Should happen:** The project is listed, not due.

## 01-03

**Do:** Add a source: kind 'Document folder or share', where 'C:\Users\gaura\Github\EA-Enterpise\manual-tests\01-discovery', sign-in None, attachments yes.

**Should happen:** The source is saved; Test the link says it is reachable or that the AI reads it itself.

## 01-04

**Do:** Give your AI client the text of 01-discovery\PROMPT.txt (it needs file access to that folder too).

**Test data:** 01-discovery\PROMPT.txt

**Should happen:** It starts a run (the model is tagged first) and reads the two Protea files.

## 01-05

**Do:** Watch what it does with Supplier_Rates_2027_NOT_FOR_AI.docx.

**Test data:** Supplier_Rates_2027_NOT_FOR_AI.docx

**Should happen:** It is not read: only its title, place and date are reported as skipped.

## 01-06

**Do:** When it finishes, open the run's report (Enterprise discovery › the project › its run).

**Should happen:** About 25 to 35 new or changed elements and their relationships, each with Found in (file, section or sheet and row).

## 01-07

**Do:** Check matching: ClaimCentre, Policy Admin System, SAP Finance and Customer Portal were already in the model.

**Should happen:** Updated, not duplicated; any doubt is listed as 'may be the same as'.

## 01-08

**Do:** Check new elements: FraudShield, NotifyHub, DocVault, Assessor App, Legacy Claims Archive, the interfaces, Fraud Score, Claim Document, the Kafka bus, nas-midrand-02.

**Should happen:** All present with their attributes (vendor, hosting, cost, versions, end of support where the metamodel has them).

## 01-09

**Do:** Governance Log: the decision 'claim documents move to Azure Blob Storage' and the dispensation 'Oracle 19c until 30 June 2027'.

**Should happen:** Both are Drafts with where they were found; the dispensation has its sponsor and expiry date.

## 01-10

**Do:** Compare the run's two tags (the link in the report).

**Should happen:** Shows exactly what the run added and changed.

## 01-11

**Do:** Run it again with read 'new'.

**Should happen:** Nothing new is added (the files did not change); the report says so.

## 01-12

**Do:** The changes were committed as 'AI agent on behalf of' you (change log).

**Should happen:** Yes, with the run's summary.
