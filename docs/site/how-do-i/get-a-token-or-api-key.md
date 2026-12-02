---
title: Get a token or an API key
summary: A credential for a script or another system, limited to the areas, models and projects it needs, for a set time.
group: Access for systems
roles: developer, system-admin
screen: #/admin/machine-access
---

## Why do this

A script, a scheduled job or another system needs to call EA Explorer without a person typing a password. A token or an API key is that sign-in: it belongs to someone (you, or a service account), it can only do what you tick, and it can be stopped at once without touching anyone else. Sharing a person's password does none of that. See [[bringing-data-in-and-out]].

Every credential says, for each area of the API, whether it may read, read and write, or nothing at all, and it never gives more than its owner has. A token made by an Architect cannot change the metamodel even if "read-write" is ticked for it, because the Architect cannot.

**In TOGAF terms:** Outside the method: this keeps the repository connected to the systems that feed it, so the Architecture Repository stays current. See [[ea-explorer-and-togaf]].

**The goal:** A script or system can call EA Explorer with only the rights it needs, and you can see and stop it.

> **Before you start** For your own token: any signed-in person. For a service account's token or API key, or a
> client certificate: an IT Admin or Super Admin.

## Token, API key or certificate

| | Token | API key | Client certificate |
| --- | --- | --- | --- |
| Sent as | `Authorization: Bearer eaxt_…` | `X-API-Key: eaxk_…` (also accepted as a bearer token) | Mutual TLS on the machine-access port (9443 unless changed) |
| Lives for | 90 days unless you choose, at most 365 | 365 days unless you choose, at most 730 | 365 days, at most 730, never past the certificate's own end |
| Best for | Scripts, MCP clients, Excel and Power BI on the OData feed | Other systems that keep a fixed key | Systems whose security team issues certificates |
| Who makes it | Anyone, for themselves; admins for a service account | Same | Super Admins and IT Admins only |

## Steps

1. Open **Me › My tokens and keys** for your own, or **System Admin › Machine access** for a service account.
2. Choose **New**, pick its kind (token or API key) and give it a name that says what uses it, for example `nightly CMDB load`.
3. Tick the areas it needs, each **read** or **read-write**. Leave the rest empty: an area left empty is refused.
4. If it only ever touches one model or project, pick it under **Limit to**. If it only calls from known machines, add their addresses.
5. Choose how many days it lives, then **Create**.
6. Copy the secret now. It is shown once and kept only as a fingerprint; if you lose it, revoke it and make another.

## The areas

| Area | What it covers |
| --- | --- |
| Models and content | Models, entities, relationships, changes and commits, tags, views, sheets and loads, search |
| Metamodel | Entity and relationship types, attributes, rules, metamodel versions, drafts |
| Projects | Architecture projects, their steps, governance, the repository, tracking sheets, calendars |
| Documents | Project documents and files |
| Reports | Reports, quality, comparisons, gap analyses, KPI trends, the OData feed |
| Library | The model library, the project library and the reference library |
| Change log | The change log |
| Administration | Settings, users and roles, backups, jobs, the audit log, operations |
| MCP | The MCP server, for your AI assistant |

Read means GET (and HEAD or OPTIONS); anything else is a write. Two calls are always allowed, whatever is ticked: `GET /api/v1/me` (who am I) and `GET /api/v1/heartbeat` (is it up).

## Worked example: check the token works

With curl, on Linux, macOS or Windows:

```
curl -H "Authorization: Bearer eaxt_your_secret" https://ea.example.com/api/v1/me
```

The answer names the account the token acts as and its roles:

```
{"username": "svc-cmdb-load", "roles": ["Architect"], "models": [...], ...}
```

The same in Python:

```
import requests

EAX = "https://ea.example.com"
HEADERS = {"Authorization": "Bearer eaxt_your_secret"}   # or {"X-API-Key": "eaxk_your_key"}

me = requests.get(f"{EAX}/api/v1/me", headers=HEADERS, timeout=30)
me.raise_for_status()
print(me.json()["username"], me.json()["roles"])
```

Keep the secret out of the script itself: read it from an environment variable or your secret store, for example `os.environ["EAX_TOKEN"]`.

## What happens after

- **Machine access** (or **My tokens and keys**) shows when each credential was last used.
- Every change made with it is in the change log under its owner's name, so you can see what a system did.
- It stops working on its expiry date: make the next one before then.

## If something goes wrong

| What you see | Why | What to do |
| --- | --- | --- |
| `401` "Unknown credential." | The secret is wrong, or was copied with a space | Copy it again; if lost, revoke and make another |
| `401` "… was revoked." or "… expired on 2026-12-01." | It was stopped, or ran out | Make a new one |
| `403` "… has no access to Projects." | That area was left empty | Make a new credential with the area ticked |
| `403` "… may only read Models and content." | The area is read only and the call writes | Tick read-write for that area on a new credential |
| `403` "… is limited to other models." | The call is about a model it was not limited to | Add the model, or use a credential for it |
| `403` "… may only be used from …" | The call came from an address not on its list | Call from a listed machine, or change the list |

## Related

- [Call the REST API](call-the-rest-api.md)
- [Make a service account](make-a-service-account.md)
- [Revoke a token or API key](revoke-a-token.md)
