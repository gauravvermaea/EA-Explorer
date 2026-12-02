---
title: Read the organisation's governance log
summary: Every decision, dispensation and review across projects.
group: Projects
roles: user, project-admin, executive
screen: #/governance
---

## Why do this

The governance log is the memory of architecture decisions across projects. Reading it before deciding avoids contradicting an earlier decision without knowing it. See [[governance-and-sign-off]].

A project carries one pass of the ADM from vision to sign-off. Each task here is one of the steps along that route, and the project keeps them together so the whole story can be read later.

**In TOGAF terms:** Architecture governance: the governance log. See [[ea-explorer-and-togaf]].

**The goal:** You see the organisation's decisions and their reasons.

## Steps

1. Open **Enterprise Repository › Governance Log**.
2. Filter by kind, status or project.
3. Open a record for its evidence.

## On this screen

**Governance Log**: The organisation's own architecture decision records (ADRs) and dispensations (waivers), outside any project, and a report of every project's. The Architecture Board accepts or rejects them; in a project, its sign-off people do. 1. The Architecture Board (or a Super Admin) logs an ADR or a dispensation: the title, status, owner, its ADM phase and the template's fields. ADRs and dispensations are numbered per year across the organisation: ADR-2026-001, DISP-2026-001. 2. Fields marked * are needed before it is proposed: for an ADR its record type, the context and problem, the options with their pros and cons, the decision, why, and the consequences; for a dispensation its sponsor, what it waives, the systems it covers, the justification, the risks, the remediation plan and its expiry date. 3. Open a saved record to link it: to elements of a model (it affects them), stakeholder requirements, principles, standards, and other records (supersedes, depends on). Superseding an accepted ADR marks it Superseded. Each element shows its records on its Linked decisions and dispensations tab. 4. A member of the Architecture Board opens a Draft or Proposed record and Accepts it, or Rejects it with a comment. 5. A dispensation's owner, sponsor, the project's Project Admins and Lead Architects and the Board are told 30 days before it ends (a setting) and again on the day, when it becomes Expired. Those ending soon are listed at the top. 6. Report (every project): decisions by status and project, active dispensations by expiry date. Excel and Power BI read the same through the OData feed /api/v1/odata/governance/; Reports through rpt.v_governance_decisions.

