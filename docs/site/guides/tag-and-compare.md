---
title: Tag a model and compare
summary: A named moment of a model to go back to, and what changed since.
group: Versions and merging
roles: model-admin, user
---

## Why do this

Tags and comparison are how architecture shows change: baseline against target, before against after. See [[versions-tags-and-merging]].

A tag names a moment so you can come back to it: before a load, at a sign-off, at the end of a year. Comparing two tags, or a tag with now, answers what changed in between, which is the question every review, audit and steering committee asks.

**In TOGAF terms:** Phase H and the Architecture Repository: change to the baseline is controlled, recorded and reversible. See [[ea-explorer-and-togaf]].

**The goal:** You can name moments, compare them and go back.

> **Before you start** Tagging needs Model Admin on the model; comparing needs a role on both models.

## The ways to do it

1. **Tag it**: Model Admin › Wizards, **Tag it now**, with a name (for example *Baseline 2026*). Every wizard that
   changes a model tags it first.
2. **Compare**: Architecture Work › Compare and analyse › **Compare models**: two models, or one model at two tags. It
   shows what was added, changed and removed.
3. **Gap analysis**: the same menu, **Gap analysis**, between a baseline and a target, with resolutions and work
   packages.
4. **Go back**: the model's Tags tab, **Restore a tag** makes it the latest again.

## Check it worked

The tag is listed on the Tags tab; Compare between it and now shows only what changed since.

## If something goes wrong

- **The comparison is huge**: compare by type, or between two closer tags.
- **A tag was made at the wrong moment**: make another; tags cost nothing.

## An example

Before loading the 2027 costs, the Model Admin tags Protea Insurance *Before 2027 costs*. A month later finance
asks what changed: Compare between the tag and now lists the 212 cost values changed, by application.

## Each task, one page

1. [Tag a model](../how-do-i/tag-a-model.md)
2. [Compare two models or two moments](../how-do-i/compare-two-models.md)
3. [Run a gap analysis between two models](../how-do-i/run-a-gap-analysis-between-models.md)
4. [Make a model of the common elements](../how-do-i/make-a-model-of-common-elements.md)
5. [Put a model back to a tag](../how-do-i/go-back-to-a-tag.md)

## Related

- [Merge a child model back](../guides/merge-a-child-model-back.md)
