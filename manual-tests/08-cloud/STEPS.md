# 08 Cloud

EA Explorer on AWS and Azure as native containers (Release 14.10). In an account of its own: it costs money while it runs. Guide: the deploy repository's guides/cloud.md. Folder 08-cloud: the test model.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 08-01

**Do:** Install Terraform and the AWS CLI; aws sso login (or aws configure). In the deploy repository: ./eax-cloud check --cloud aws

**Should happen:** Terraform's version and who you are in AWS; nothing changed.

## 08-02

**Do:** ./eax-cloud deploy --cloud aws --domain <a name of yours> --region eu-west-1

**Should happen:** Terraform's plan shown; YES; the network, database, file share, secrets and containers made; the jobs run; the DNS records printed.

## 08-03

**Do:** Add the DNS records at your DNS provider; run the same deploy again.

**Should happen:** The certificate made, the https listener, EA Explorer answering at https://<your name>, the smoke test run.

## 08-04

**Do:** ./eax-cloud secret --cloud aws show EAX_FIRST_ADMIN_PASSWORD; sign in.

**Should happen:** The password on screen only; you are in.

## 08-05

**Do:** In the cloud installation: Model Admin › New model 'Protea Claims (08 cloud)', ArchiMate 4; Import and export › Upload 08-cloud\protea-claims-model.zip; accept and commit.

**Test data:** 08-cloud\protea-claims-model.zip

**Should happen:** The preview shows 32 entities (7 applications, 3 nodes, 4 capabilities, 4 processes, 3 roles, 4 data objects, 6 work packages, 1 plateau) and 34 relationships; the same counts as on the laptop.

## 08-06

**Do:** .\eax test smoke --url https://<your name>, then ./eax-cloud test --cloud aws --full

**Should happen:** The checks over the address pass; the self-test runs inside the cloud and its report is saved in work\tests\cloud-aws-full-<time>.

## 08-07

**Do:** ./eax-cloud backup --cloud aws

**Should happen:** A database snapshot and EA Explorer's own backup, checked.

## 08-08

**Do:** ./eax-cloud status and ./eax-cloud logs --cloud aws api

**Should happen:** Every service running; the api's log.

## 08-09

**Do:** Reports (reports.<your name>), Documents (docs.<your name>), Jenkins (jenkins.<your name>).

**Should happen:** Each opens and signs in. Known: Jenkins pipelines need an agent.

## 08-10

**Do:** ./eax-cloud teardown --cloud aws (type the domain).

**Should happen:** Everything removed (the test model with it); a final database snapshot kept.

## 08-11

**Do:** The same on Azure: az login, ./eax-cloud check --cloud azure, deploy, the CNAME and asuid TXT records, deploy again, the test model, test, backup, teardown.

**Test data:** 08-cloud\protea-claims-model.zip

**Should happen:** The same results (the test model: 32 entities and 34 relationships). Known: the Health page shows Sign-in, Diagrams and Entry point as down on Azure.

## 08-12

**Do:** Note what the trial cost (the cloud's billing page).

**Should happen:** Recorded in Notes.

## 08-13

**Do:** Clean up: after both teardowns, delete the DNS records you added (both clouds); in AWS delete the final RDS snapshot and in Azure the resource group's last backup when you no longer need them (they cost a little); check the billing page shows nothing still running.

**Should happen:** Nothing of EA Explorer left in either account; no DNS record points at it.
