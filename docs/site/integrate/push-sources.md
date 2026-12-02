---
title: Push sources and the Python kit
summary: Send records over REST from any language; the Python kit shows the call with pandas.
group: Connectors
roles: developer
---

## Why push

When your connector can make an HTTP call, pushing is the most direct way in: no files, no folders, an answer at once.
What you push still arrives as a delivery for review.

## The call

A push source is set up on the model's **Discovery** tab. Its address takes your records:

```
POST /api/v1/import-sources/<source>/push
Content-Type: application/json

{"applications": [{"name": "Claims portal", "lifecycle_status": "Live"}],
 "servers":      [{"name": "srv-claims-01", "hosts": "Claims portal"}]}
```

Each key is a set (an entity type, mapped on the source's panel); related sets sent together let their links become
relationships. `{"value": [...], "set": "<set>"}` sends one set.

## Signing in

The model's service account, or anyone who may load into the model, with any of: a personal token or a service
account's API key as `Authorization: Bearer ...`; a user name and password as HTTP Basic; a client certificate on the
machine-access port (9443). See [[authentication-for-integrations]].

## The Python kit

The push source's panel has **Push with Python** and **Download the Python kit**: `push_to_eax.py` (reads the CSV files
in a folder with pandas and sends them in one call; `push_dataframe(url, df, username, password)` sends one
DataFrame), `requirements.txt`, a `README.md` with the command for this source, and sample CSVs for every type with a
relationship column the metamodel allows. The script has no checks on purpose: it shows the call for you to build on.
See [[push-data-with-python]].

## If something goes wrong

- **401 or 403**: the key is wrong, or its account may not load into the model.
- **A set is not mapped**: map it on the source's panel first.
- **Relationships not made**: send the related sets in the same call.

## A worked example

```python
import requests
url = "https://ea.example.com/api/v1/import-sources/<source>/push"
body = {"applications": [{"name": "Claims portal", "lifecycle_status": "Live"}]}
r = requests.post(url, json=body, headers={"Authorization": f"Bearer {API_KEY}"}, timeout=60)
print(r.status_code, r.json())
```
A 2xx answer means the records were taken and a delivery made; it waits for review on the model's Deliveries.

## Read next

- [[build-a-connector]]
