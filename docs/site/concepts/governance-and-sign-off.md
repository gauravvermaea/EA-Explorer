---
title: Governance and sign-off
summary: How decisions, exceptions and approvals are recorded, and why that record matters.
group: Projects
roles: executive, project-admin, user
---

## Why governance

Architecture is only useful if it is followed, and only followed if the decisions behind it are clear and fairly made.
Governance is the practice of recording those decisions, checking work against them, and agreeing exceptions openly
rather than letting them happen quietly. It protects the people making hard calls as much as the organisation.

## What EA Explorer records

- **The governance log**: decisions (with the options and reasons), dispensations (agreed exceptions, with an end
  date), compliance reviews and any records of your own kinds. See [[log-a-governance-record]] and [[read-the-governance-log]].
- **Sign-off**: each deliverable's approval or rejection, who decided, when, and the evidence (an email, the minutes).
  A project has sign-off people and a quorum. See [[record-a-sign-off]].
- **The architecture board**: the group that accepts the organisation's records ([[see-the-architecture-board]]).
- **History**: every committed change to a model, by whom and why ([[see-the-change-log]]).

For an executive, this is where approvals arrive and where the reasons behind a recommendation can be read.

## An example

At Fynbos Mutual the architecture board decides that brokers and customers will share one digital sales
platform. The architect logs it as a decision record with the two options considered and why one was chosen; the
board accepts it and it is numbered ADR-2026-014. When the vendor's design misses an authentication standard, a
dispensation is logged for six months with an owner. On its end date the owner and the board are told; the vendor
has fixed it, and the dispensation is closed. Anyone asking later why the platform is shared, or why the standard was
waived, finds the answer and who decided it.

## Mistakes to avoid

- **Recording decisions afterwards.** A record written months later is a story, not a record.
- **Dispensations without an end.** Every exception needs an end date and an owner.

## Read next

- [[track-deliverables-and-sign-off]]
- [[principles-and-standards]]
