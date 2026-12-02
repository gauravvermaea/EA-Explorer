---
title: Data quality: why it matters and how it is measured
summary: What good architecture data looks like, what goes wrong without it, and how EA Explorer scores and improves it.
group: Data quality
roles: model-admin, user, executive
---

## Why it matters

A repository is only worth what its data is worth. If owners are missing, a question about accountability has no
answer. If lifecycle dates are stale, a retirement plan is built on yesterday. If the same application is recorded
three times, impact analysis misses two thirds of the dependencies. People notice quickly when a repository is wrong,
and then they stop using it, and it decays further. Data quality is what keeps the repository trusted.

## What good looks like

- **Complete**: the attributes that matter are filled in (owner, status, cost where it is asked for).
- **Correct**: values follow the rules (a retirement date after the go-live date, an allowed value from the list).
- **Current**: entities have been looked at recently; nothing has gone stale.
- **Connected**: entities are related to what they should be; no orphans.
- **Unique**: each real thing is recorded once.

## How EA Explorer measures and improves it

Each model has a **quality score** built from those five, with weights its Model Admin sets
([[see-a-models-quality-score]], [[set-how-quality-is-measured]]). **Rules** check values as they are saved: an error
blocks a commit, a warning does not ([[add-a-quality-rule]], [[see-failing-checks]]). A **wizard** walks through what
is missing one entity at a time ([[run-the-data-quality-wizard]]), **duplicates** are found and merged
([[find-and-merge-duplicates]]), and System Admins see every model's score side by side ([[see-quality-across-models]]).

## An example

The Fynbos Mutual model shows a quality score of 61. Opening the tile shows why: 40% of applications have no
owner, 12 capabilities are orphans, and the duplicates check finds *Claims Hub* and *Claims-Hub*. The Model Admin adds
a rule that an application must have an owner (a warning at first, so no one is blocked), runs the data quality
wizard with the application owners for an hour, and merges the duplicates. A week later the score is 78, and the cost
by capability report, which had shown half the cost as unassigned, now adds up.

## Mistakes to avoid

- **Rules as errors on day one.** Start as warnings, fix the backlog, then make them errors.
- **Cleaning once a year.** Quality decays weekly; look weekly.

## Read next

- [[improve-data-quality]]
- [[metamodels]]
