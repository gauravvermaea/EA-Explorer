---
title: Read a model in Excel
summary: The model's tables in Excel through its OData feed, refreshed when you choose, with your own rights.
group: Taking data out
roles: user, developer
screen: #/metamodel/{m}/odata
---

## Why do this

Every model publishes an OData feed: its entity types as tables that Excel reads directly. You get the list you need (applications by owner, servers by lifecycle) as a live table, and **Refresh All** brings in what has been committed since, with no export to repeat. See [[bringing-data-in-and-out]].

The feed is read as you, so the workbook shows only what the person who refreshes it may read. A workbook shared with others refreshes with each person's own sign-in.

**In TOGAF terms:** Communicating the architecture: views and data for stakeholders and other systems. See [[ea-explorer-and-togaf]].

**The goal:** An Excel workbook reads the model's live, committed data.

> **Before you start** Excel for Windows (Microsoft 365, or 2016 and later), and read access to the model.

## Steps

1. Open the model, **Reports › OData**, and copy the address (it ends in `/api/v1/odata/models/<model id>/`).
2. In Excel: **Data › Get Data › From Other Sources › From OData Feed**, and paste the address.
3. Choose **Basic**: your user name and password, or the user name and a token as the password.
4. Tick the tables you need, then **Load**: each becomes a table on its own sheet.
5. Use **Data › Refresh All** whenever you want what has been committed since.

## What the feed holds

| Table | Rows |
| --- | --- |
| One per entity type, named by its code (such as `ApplicationComponent`) | Its entities: `Id`, `DisplayId`, `Name`, `Description`, `EntityType`, `Domain`, `Parent`, `Status`, who made and changed it and when, a `Link` back to EA Explorer, and one column per attribute (owner, cost, lifecycle ...) |
| `Entities` | Every entity of the model |
| `Relationships` | Every relationship: its type and verb, and its two ends by id and by name |

Only committed content is in it, never anyone's uncommitted changes, and you see only what you may read. Rows come 5,000 at a time; Excel follows the next link by itself.

## Worked example: ask the feed for less

The feed takes the usual OData options, so a workbook can ask only for what it shows (paste it as the address in step 2):

```
https://ea.example.com/api/v1/odata/models/<model id>/ApplicationComponent?$select=Name,Owner,Lifecycle&$filter=Lifecycle eq 'Retire'&$orderby=Name
```

`$filter` takes `eq`, `ne`, `gt`, `ge`, `lt`, `le`, `and`, `or`, `not`, brackets, `contains()`, `startswith()`, `endswith()`, `null`, `true` and `false`; anything else is refused with a message saying so. `$top`, `$skip` and `$count` work too. The column names are on the `$metadata` address.

## What happens after

- **Refresh All** reads the feed again: what has been committed since is in it.
- Your formulas and charts on other sheets keep working on the refreshed tables.

## If something goes wrong

| What you see | Why | What to do |
| --- | --- | --- |
| Excel asks again for the sign-in | The password or token was refused | Use Basic, your user name, and a token that is not expired |
| A table is missing | No entity of that type is committed yet, or you may not read the model | Commit the content; check your roles on the model |
| "… is not understood" on a `$filter` | It uses a form the feed does not take | Use the forms listed above |
| New entities do not show | They are not committed yet | Commit them, then refresh |

## Related

- [Read a model in Power BI](read-a-model-in-power-bi.md)
- [Read an OData feed from another system](read-an-odata-feed-from-another-system.md)
