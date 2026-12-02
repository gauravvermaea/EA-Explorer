---
title: Read a model in Power BI
summary: The model's tables in Power BI through its OData feed, refreshed when you choose, with your own rights.
group: Taking data out
roles: user, developer
screen: #/metamodel/{m}/odata
---

## Why do this

Every model publishes an OData feed: its entity types as tables that Power BI reads directly. You build the report you need (spend by capability, applications by lifecycle, owners missing) on live data, and refreshing it brings in what has been committed since, with no export to repeat. See [[bringing-data-in-and-out]].

The feed is read as you, so a report shows only what its viewer may read. For a report refreshed on a schedule, give it a service account and a token of its own instead of a person's password.

**In TOGAF terms:** Communicating the architecture: views and data for stakeholders and other systems. See [[ea-explorer-and-togaf]].

**The goal:** A Power BI report reads the model's live, committed data.

> **Before you start** Power BI Desktop, and read access to the model. For a scheduled refresh: a token with the
> **Reports** area, read (see [Get a token or an API key](get-a-token-or-api-key.md)).

## Steps

1. Open the model, **Reports › OData**, and copy the address (it ends in `/api/v1/odata/models/<model id>/`).
2. In Power BI Desktop: **Get data › OData feed**, and paste the address.
3. Choose **Basic**: your user name and password, or the user name and a token as the password.
4. Tick the tables you need, then **Load** (or **Transform data** to shape them first).
5. Relate the tables on their ids, for example `Relationships.SourceId` to `ApplicationComponent.Id`.

## What the feed holds

| Table | Rows |
| --- | --- |
| One per entity type, named by its code (such as `ApplicationComponent`) | Its entities: `Id`, `DisplayId`, `Name`, `Description`, `EntityType`, `Domain`, `Parent`, `Status`, who made and changed it and when, a `Link` back to EA Explorer, and one column per attribute (owner, cost, lifecycle ...) |
| `Entities` | Every entity of the model |
| `Relationships` | Every relationship: its type and verb, and its two ends by id and by name |

Only committed content is in it, never anyone's uncommitted changes, and you see only what you may read. Rows come 5,000 at a time; Power BI and Excel follow the next link by themselves.

## Worked example: ask the feed for less

The feed takes the usual OData options, so a report can ask only for what it shows:

```
https://ea.example.com/api/v1/odata/models/<model id>/ApplicationComponent?$select=Name,Owner,Lifecycle&$filter=Lifecycle eq 'Retire'&$orderby=Name
```

`$filter` takes `eq`, `ne`, `gt`, `ge`, `lt`, `le`, `and`, `or`, `not`, brackets, `contains()`, `startswith()`, `endswith()`, `null`, `true` and `false`; anything else is refused with a message saying so. `$top`, `$skip` and `$count` work too. The column names are on the `$metadata` address.

## What happens after

- **Refresh** in Power BI reads the feed again: what has been committed since is in it.
- Published to the Power BI service, the report refreshes with the credential you gave it.

## If something goes wrong

| What you see | Why | What to do |
| --- | --- | --- |
| Power BI asks again for the sign-in | The password or token was refused | Use Basic, your user name, and a token that is not expired |
| A table is missing | No entity of that type is committed yet, or you may not read the model | Commit the content; check your roles on the model |
| "… is not understood" on a `$filter` | It uses a form the feed does not take | Use the forms listed above |
| New entities do not show | They are not committed yet | Commit them, then refresh |

## Related

- [Read a model in Excel](read-a-model-in-excel.md)
- [Read an OData feed from another system](read-an-odata-feed-from-another-system.md)
