---
title: Make a service account
summary: An identity for another system, with only the roles its job needs, then its token or API key.
group: Access for systems
roles: developer, system-admin
screen: #/admin/machine-access
---

## Why do this

A service account is an identity for a system rather than a person: the CMDB load, the Power BI refresh, the service desk's lookup. Giving each integration its own account means the change log says which system did what, and one can be stopped without touching the others or any person. See [[roles-and-access]].

The account has its own global roles, given when it is made, and model roles like a person. Its credentials never act with more than those roles, so a load that only adds applications to one model can be given exactly that.

**In TOGAF terms:** Outside the method: this keeps the repository connected to the systems that feed it, so the Architecture Repository stays current. See [[ea-explorer-and-togaf]].

**The goal:** Another system has its own account, with only the rights it needs, that you can see and stop.

> **Before you start** You need the Super Admin or IT Admin role. You can only give roles you hold yourself.

## Steps

1. Open **System Admin › Machine access** and choose **New service account**.
2. Give it a name that says what it is: `cmdb-load` becomes the account `svc-cmdb-load`. Say in the description which system uses it and who looks after that system.
3. Give it the fewest global roles that do the job (often none), and **Save**.
4. If it changes a model's content, give it a role on that model, as you would a person (the model's **People** tab).
5. Make its credential: **New**, with the owner `svc-cmdb-load`, the areas it needs and an expiry. Copy the secret: it is shown once.

## Worked example: the same from a script

An IT Admin's own token, with the Administration area read-write, can make the account and its key:

```
import os, requests

EAX = "https://ea.example.com"
S = requests.Session()
S.headers["Authorization"] = f"Bearer {os.environ['EAX_ADMIN_TOKEN']}"

S.post(f"{EAX}/api/v1/machine-access/service-accounts", timeout=30, json={
    "name": "cmdb-load", "description": "Nightly load from the CMDB; owner: the infrastructure team",
    "roles": []}).raise_for_status()

key = S.post(f"{EAX}/api/v1/machine-access/credentials", timeout=30, json={
    "kind": "api_key", "owner": "svc-cmdb-load", "name": "nightly CMDB load", "days": 365,
    "scopes": {"models": "read-write"}}).json()
print(key)   # the secret is in this answer, and nowhere else: put it in the CMDB job's secret store
```

## What happens after

- The account is listed on **Machine access** with its credentials, each one's expiry and when it was last used.
- Everything it changes is in the change log as `svc-cmdb-load`.
- Disabling the account stops all its credentials at once: calls with them are refused (`403`, "belongs to svc-cmdb-load, who is disabled").

## If something goes wrong

| What you see | Why | What to do |
| --- | --- | --- |
| "svc-… exists already." | The name is taken | Choose another name, or use the account that is there |
| "Give it a name of at least two letters" | The name was too short | Give it a longer name |
| "Only Super Admins and IT Admins make credentials for service accounts" | Your role does not allow it | Ask an IT Admin or Super Admin |
| Its calls are refused with `403` naming a model | The account has no role on that model | Give it a role on the model's **People** tab |

## Related

- [Get a token or API key](get-a-token-or-api-key.md)
- [Revoke a token or API key](revoke-a-token.md)
