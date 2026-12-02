---
title: Call the REST API
summary: Everything the screens do, from a script: read a model, add an entity, and see what came back, described with OpenAPI.
group: Access for systems
roles: developer, platform-developer
screen: /api/docs
---

## Why do this

The REST API is how scripts and other systems work with EA Explorer: every screen is built on it, so everything a person can do on a screen, a script can do with the same rules. A change made through the API is the caller's own, waits uncommitted like a person's, and is in the change log. See [[bringing-data-in-and-out]].

Calling it well comes down to three things: a credential limited to the job, the right address for the call, and reading what comes back, including the refusals, which always say why in plain words.

**In TOGAF terms:** Outside the method: this keeps the repository connected to the systems that feed it, so the Architecture Repository stays current. See [[ea-explorer-and-togaf]].

**The goal:** Another system reads or changes the repository through the API, and handles every answer.

> **Before you start** A token or API key with the areas the calls need (see [Get a token or an API key](get-a-token-or-api-key.md)),
> and your EA Explorer address, for example `https://ea.example.com`.

## Steps

1. Open `https://<your EA Explorer address>/api/docs`: every call, what it takes and what it returns.
2. Check your credential: `GET /api/v1/me` answers with the account it acts as.
3. Find the model: `GET /api/v1/models` lists the models the account may see, each with its `id` (`?search=` narrows it by name).
4. Make the call you need, sending the credential with each one.
5. Read the status and the body (below), and act on a refusal's words.

## Worked example: add an application to a model

Find the model, then add an entity to it. In curl:

```
curl -H "Authorization: Bearer $EAX_TOKEN" "https://ea.example.com/api/v1/models?search=Protea"

curl -X POST -H "Authorization: Bearer $EAX_TOKEN" -H "Content-Type: application/json" \
     -d '{"entity_type": "ApplicationComponent", "name": "Claims Portal", "description": "Where customers make a claim"}' \
     https://ea.example.com/api/v1/models/<model id>/content/entities
```

The same in Python, with the answers handled:

```
import os
import requests

EAX = "https://ea.example.com"
S = requests.Session()
S.headers["Authorization"] = f"Bearer {os.environ['EAX_TOKEN']}"

models = S.get(f"{EAX}/api/v1/models", params={"search": "Protea"}, timeout=30)
models.raise_for_status()
model = next(m for m in models.json() if m["name"] == "Protea Insurance (demo estate)")

new = S.post(f"{EAX}/api/v1/models/{model['id']}/content/entities", timeout=30, json={
    "entity_type": "ApplicationComponent",
    "name": "Claims Portal",
    "description": "Where customers make a claim",
})
if new.status_code == 201:
    print("added:", new.json())
else:
    print(new.status_code, new.json())   # the refusal says why, in words a person reads
```

What you send in `values` (owner, lifecycle, cost and so on) are the attributes of that entity type in the model's metamodel; `GET /api/v1/models/<model id>/forms/<entity type>` shows them, as the form on the screen does. An entity that breaks one of the model's rules is still saved, and the answer lists the rule in `saved_warnings`.

## What happens after

- The new entity is the caller's uncommitted change: only its owner sees it until it is committed (on the model's **Changes** tab, or by the commit calls on `/api/docs`).
- The change log records it under the account the credential belongs to.
- Webhooks tell other systems when it is committed (see [Receive webhooks](receive-webhooks.md)).

## Reading the answer

| Status | Means | What to do |
| --- | --- | --- |
| `200`, `201` | Done; the body is what was read or saved | Carry on |
| `400`, `422` | What was sent is missing something or wrong; the message names the field | Correct the field and send again |
| `401` | No credential, or it is unknown, revoked or expired | See [Get a token or an API key](get-a-token-or-api-key.md) |
| `403` | The credential or its owner may not do this; the message says which area, model or role | Use a credential with that right |
| `404` | Not there, or not something this account may see | Check the id, and the account's model roles |
| `409` | It clashes with something saved since, or a name is taken | Read it again, then decide |
| `5xx` | EA Explorer could not do it | Try again later; the message carries a code to look up in [Find what an error code means](find-what-an-error-code-means.md) |

Some lists that can be long take a `limit`, and some calls a search word (`q`); each call's page on `/api/docs` says what it takes.

## Related

- [Get a token or an API key](get-a-token-or-api-key.md)
- [Try the API in the browser](try-the-api-in-the-browser.md)
- [Receive webhooks](receive-webhooks.md)
