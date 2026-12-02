---
title: Push data with Python
summary: A push source and its Python kit: your records sent in one call, relationships included, proposed as a delivery for review.
group: Bringing data in
roles: developer
screen: #/metamodel/{m}/import/deliveries
---

## Why do this

Where a system can run a script, Python can read its data (a CMDB export, an HR list, a finance extract) and push it to a model in one call. EA Explorer works out what is new or changed since the last push and proposes it as a delivery: nothing goes into the model until a person has looked at it and accepted it. See [[bringing-data-in-and-out]].

The kit is a worked example, not a library: one short file that reads CSV files and makes the call, so the call itself is easy to follow and to copy into your own job. Relationships come with the records: a column named after a relationship type, holding the id of a record in another set of the same push.

**In TOGAF terms:** Supports the content of phases B, C and D (baseline architectures), keeping the Architecture Landscape current from the systems that already know it. See [[ea-explorer-and-togaf]].

**The goal:** A script sends records into a model, and a person accepts them as a delivery.

> **Before you start** Someone who may change the model sets up a **push** source on its **Import and export ›
> Discovery** tab. Python 3.10 or later on the machine that runs the job.

## Steps

1. On the push source's panel choose **Push with Python**, then **Download the Python kit (zip)**: `push_to_eax.py`, `requirements.txt` (pandas and requests), a `README.md` with this source's push address, and a sample CSV file for every entity type of the model.
2. Unzip it and set up Python once: `python -m venv .venv`, then `.\.venv\Scripts\Activate.ps1` (Windows) or `source .venv/bin/activate` (macOS, Linux), then `pip install -r requirements.txt`.
3. Push the samples to see it work: `python push_to_eax.py --url <push address> --token eaxt_...`
4. Open the model's **Deliveries**: the push waits there as a delivery. Look at what is new, changed and kept, then **Accept** or **Decline**.
5. Replace the samples with your own job: read your data into DataFrames and call `push_dataframes` (below).

## Worked example: your own job

```
import os
import pandas as pd
from push_to_eax import push_dataframes

URL = "https://ea.example.com/api/v1/import-sources/<source id>/push"   # in the kit's README

apps = pd.DataFrame([
    {"id": "APP-1", "name": "Claims Portal",  "Owner": "Claims IT", "Serving": "BP-1"},
    {"id": "APP-2", "name": "Policy Admin",   "Owner": "Policy IT", "Serving": "BP-1"},
])
processes = pd.DataFrame([{"id": "BP-1", "name": "Handle a claim"}])

answer = push_dataframes(URL, {"Application Component": apps, "Business Process": processes},
                         token=os.environ["EAX_TOKEN"])
print(answer)   # e.g. "3 new or changed found, 0 unchanged: a delivery waits for review"
```

- Each set's name is the name of the entity type it holds (the samples' file names show them). `id` is your own key for the record, unique in its set; `name` and `description` fill those; any other column is matched to the type's attributes by name.
- `Serving` is a relationship type: each cell holds the id of a record in another set of the **same** push, so send related sets together.
- Columns named after attributes (`Owner`) fill them; the samples show the names this model uses.

## Signing in

| How | Command line | From Python |
| --- | --- | --- |
| A token of your own (read-write on **Models and content**) | `--token eaxt_...` | `token="eaxt_..."` |
| A service account's API key, for a job that runs by itself | `--token eaxk_...` | `token="eaxk_..."` |
| User name and password (an EA Explorer or directory account) | `--user <name>` (asked for the password) | `push_dataframe(url, df, "name", "password")` |
| A client certificate a Super Admin or IT Admin has trusted | `--cert client.pem --key client.key`, on the machine-access port (9443) | `cert=("client.pem", "client.key")` |

On a laptop with its own certificate add `--no-verify` (or `verify=False`). For a job that runs every night, use a service account's API key, never a person's password.

## What happens after

- Each push is compared with the last: only what is new or changed is proposed; what is the same is counted as kept.
- A delivery never deletes: a record left out of a later push stays in the model, and a renamed record arrives as a new element.
- The delivery waits on the model's **Deliveries** until a Committer accepts or declines it. Accepted, it is committed as that person's load, and can be undone like any load.
- The push and the acceptance are both in the change log.

## If something goes wrong

| What you see | Why | What to do |
| --- | --- | --- |
| `401` | The token or password was refused | Check it is current; make a new token |
| `403` "… may only read Models and content." | The token is read only | Use a token with read-write on Models and content |
| A row shows as a problem in the delivery | A value does not fit its attribute (a date, a number, a list value) | Correct it at the source and push again; or [correct the row](correct-a-row-that-failed-to-load.md) |
| A relationship is missing | Its target id was not in the same push, or the metamodel does not allow it | Push both sets together; check the relationship type |
| An SSL error on a laptop | Its certificate is its own | `--no-verify`, or trust the laptop's certificate |

## Related

- [Accept a delivery](accept-a-delivery.md)
- [Set up a delivery source](set-up-a-delivery-source.md)
- [Get a token or an API key](get-a-token-or-api-key.md)
